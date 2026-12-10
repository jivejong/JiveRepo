import argparse
import sys

from harness.adapters import install_pre_commit_hook
from harness.gates import (
    check_b12_ratio,
    check_engineering_log,
    check_preflight,
    check_write_boundary,
    list_changed_paths,
    run_test_command,
)
from harness.resolver import (
    completed_stage4_slices_ordered,
    remaining_approved_ids,
    resolve_next_work_unit,
    resolve_stage4_next,
)
from harness.state import (
    HarnessError,
    ProjectContext,
    VALID_STAGES,
    append_status_log,
    compute_tree_fingerprint,
    ensure_harness_exclude,
    load_state,
    resolve_project,
    save_state,
)

PAUSE_STATUSES = frozenset({"HANDOFF_REQUIRED", "APPROVAL_REQUIRED", "ESCALATED"})


def _build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False, argument_default=argparse.SUPPRESS)
    common.add_argument("--project", "--repo", dest="project")
    common.add_argument("--prompt-dir", dest="prompt_dir")
    common.add_argument("--stage", dest="stage", choices=VALID_STAGES)
    common.add_argument("--session-id", dest="session_id")
    parser = argparse.ArgumentParser(prog="harness", parents=[common])
    sub = parser.add_subparsers(dest="command", required=True)
    p_install = sub.add_parser("install", parents=[common])
    p_install.add_argument("--test-cmd", default="")
    p_start = sub.add_parser("start", parents=[common])
    p_start.add_argument("target_stage", choices=VALID_STAGES)
    p_check = sub.add_parser("check", parents=[common])
    p_check.add_argument("--test-cmd", default=None)
    sub.add_parser("next", parents=[common])
    p_block = sub.add_parser("block", parents=[common])
    p_block.add_argument("finding_id")
    p_block.add_argument("-m", "--message", required=True)
    sub.add_parser("new-session", parents=[common])
    return parser


def _pause_message(state: dict) -> str:
    status = state.get("status", "")
    detail = state.get("last_error") or status
    if status == "HANDOFF_REQUIRED":
        return f"HANDOFF_REQUIRED: {detail}. Run /clear or start a new session."
    return f"{status}: {detail}"


def _cmd_install(ctx: ProjectContext, args: argparse.Namespace) -> int:
    hook_path = install_pre_commit_hook(ctx.git_dir)
    ensure_harness_exclude(ctx.git_dir)
    state = load_state(ctx.project_root)
    state["test_cmd"] = args.test_cmd
    save_state(ctx.project_root, state)
    print(f"Installed harness for {ctx.project_root} (hook: {hook_path})")
    return 0


def _cmd_start(ctx: ProjectContext, args: argparse.Namespace) -> int:
    stage = args.target_stage
    state = load_state(ctx.project_root)
    if state["status"] in PAUSE_STATUSES:
        print(_pause_message(state), file=sys.stderr)
        return 2
    if stage in ("5a", "5b", "6a", "6b") and state.get("session_stage") and state["session_stage"] != stage:
        reason = f"Cross-stage handoff required before entering stage {stage} after stage {state['session_stage']}"
        state["status"], state["last_error"] = "HANDOFF_REQUIRED", reason
        save_state(ctx.project_root, state)
        append_status_log(ctx.project_root, stage, "-", "HANDOFF_REQUIRED", reason)
        print(_pause_message(state), file=sys.stderr)
        return 2
    dirty = check_preflight(ctx, stage)
    if dirty:
        print(f"R-010: dirty working tree blocks start {stage}: {', '.join(dirty)}", file=sys.stderr)
        return 1
    ensure_harness_exclude(ctx.git_dir)
    state["active_stage"] = stage
    state["session_stage"] = stage
    state["status"] = "READY"
    state["close_out"] = False
    state["last_error"] = ""
    if hasattr(args, "session_id"):
        state["session_id"] = args.session_id
    if state.get("session_baseline_slices") is None and not state.get("completed_slices_in_session"):
        state["session_baseline_slices"] = completed_stage4_slices_ordered(ctx.project_root)
    state["target_id"] = resolve_next_work_unit(ctx, stage, state)[0]
    state["tree_fingerprint"] = compute_tree_fingerprint(ctx)
    save_state(ctx.project_root, state)
    print(f"Armed stage {stage} (READY) for {ctx.project_root}")
    return 0


def _cmd_next(ctx: ProjectContext, args: argparse.Namespace) -> int:
    state = load_state(ctx.project_root)
    if state["status"] in PAUSE_STATUSES:
        print(_pause_message(state), file=sys.stderr)
        return 2
    explicit_stage = getattr(args, "stage", None)
    stage = explicit_stage or state.get("active_stage")
    if not stage or (not explicit_stage and state["status"] == "IDLE"):
        print("IDLE: no active stage")
        return 0
    target_id, prompt_path = resolve_next_work_unit(ctx, stage, state)
    print(f"stage={stage} target={target_id or 'NONE'} prompt={prompt_path}")
    return 0


def _cmd_block(ctx: ProjectContext, args: argparse.Namespace) -> int:
    state = load_state(ctx.project_root)
    stage = state.get("active_stage")
    if stage not in ("5b", "6b"):
        print(f"R-004: block requires active stage 5b or 6b (got {stage or 'IDLE'})", file=sys.stderr)
        return 1
    if args.finding_id not in (state.get("approved_ids") or []):
        print(f"R-004: {args.finding_id} is not in approved_ids", file=sys.stderr)
        return 1
    reason = args.message.strip()
    if not reason:
        print("R-004: block reason must not be empty", file=sys.stderr)
        return 1
    dirty = check_preflight(ctx, stage)
    if dirty:
        print(f"R-004: dirty working tree blocks recording {args.finding_id}: {', '.join(dirty)}", file=sys.stderr)
        return 1
    blocked = dict(state.get("blocked_ids") or {})
    blocked[args.finding_id] = reason
    state["blocked_ids"] = blocked
    remaining = remaining_approved_ids(ctx, stage, state)
    state["target_id"] = remaining[0] if remaining else None
    save_state(ctx.project_root, state)
    append_status_log(ctx.project_root, stage, args.finding_id, "BLOCKED", reason)
    print(f"Blocked {args.finding_id}: {reason}")
    return 0


def _cmd_new_session(ctx: ProjectContext, args: argparse.Namespace) -> int:
    state = load_state(ctx.project_root)
    state["completed_slices_in_session"] = []
    state["slices_in_session"] = 0
    state["session_stage"] = None
    state["session_baseline_slices"] = completed_stage4_slices_ordered(ctx.project_root)
    if state["status"] == "HANDOFF_REQUIRED":
        state["status"] = "READY" if state.get("active_stage") else "IDLE"
        state["last_error"] = ""
    if hasattr(args, "session_id"):
        state["session_id"] = args.session_id
    save_state(ctx.project_root, state)
    print(f"New session ready (status={state['status']}) for {ctx.project_root}")
    return 0


def _record_stage4_progress(ctx: ProjectContext, state: dict) -> None:
    baseline = set(state.get("session_baseline_slices") or [])
    completed = list(state.get("completed_slices_in_session") or [])
    for sid in completed_stage4_slices_ordered(ctx.project_root):
        if sid in baseline or sid in completed:
            continue
        completed.append(sid)
        append_status_log(ctx.project_root, "4", sid, "SLICE_COMPLETE", f"Completed {sid}")
    state["completed_slices_in_session"] = completed
    state["target_id"] = resolve_stage4_next(ctx.project_root)
    if len(completed) >= 3 and state["status"] != "HANDOFF_REQUIRED":
        reason = f"3 Stage 4 slices completed in session ({', '.join(completed)})"
        state["status"], state["last_error"] = "HANDOFF_REQUIRED", reason
        append_status_log(ctx.project_root, "4", completed[-1], "HANDOFF_REQUIRED", reason)
    save_state(ctx.project_root, state)


def _record_batch_handoff(ctx: ProjectContext, stage: str, state: dict) -> None:
    approved = list(state.get("approved_ids") or [])
    remaining = remaining_approved_ids(ctx, stage, state)
    state["target_id"] = remaining[0] if remaining else None
    changed_paths, _ = list_changed_paths(ctx)
    log_dirty = "docs/ENGINEERING_LOG.md" in changed_paths
    if approved and not remaining and not log_dirty and state["status"] != "HANDOFF_REQUIRED":
        reason = f"Stage {stage} batch complete"
        state["status"], state["last_error"] = "HANDOFF_REQUIRED", reason
        append_status_log(ctx.project_root, stage, "-", "HANDOFF_REQUIRED", reason)
    save_state(ctx.project_root, state)


def _update_stage_progress(ctx: ProjectContext, stage: str, state: dict) -> None:
    if state["status"] == "IDLE":
        return
    if stage == "4":
        _record_stage4_progress(ctx, state)
        return
    if stage in ("5b", "6b"):
        _record_batch_handoff(ctx, stage, state)


def _cmd_check(ctx: ProjectContext, args: argparse.Namespace) -> int:
    state = load_state(ctx.project_root)
    stage = getattr(args, "stage", None) or state.get("active_stage")
    if not stage:
        print("IDLE: no active stage")
        return 0
    if stage not in VALID_STAGES:
        raise HarnessError(f"Invalid stage: {stage}")
    close_out = bool(state.get("close_out"))
    violations = check_write_boundary(ctx, stage, close_out)
    log_errors, log_linted = check_engineering_log(ctx)
    b12_errors, b12_warnings, b12_ratio = check_b12_ratio(ctx, stage)
    violations.extend(log_errors)
    violations.extend(b12_errors)
    for warning in b12_warnings:
        print(warning, file=sys.stderr)
    if not violations:
        test_cmd = args.test_cmd if args.test_cmd is not None else (state.get("test_cmd") or "")
        test_err = run_test_command(ctx, stage, close_out, test_cmd)
        if test_err:
            violations.append(test_err)
    if violations:
        for item in violations:
            print(item, file=sys.stderr)
        return 1
    _update_stage_progress(ctx, stage, state)
    details = [f"B12: {b12_ratio}"]
    if log_linted:
        details.append("R-002 rule 10: na")
    if b12_warnings:
        details.extend(b12_warnings)
    print(f"PASS: stage {stage} checks clean ({'; '.join(details)})")
    return 0


HANDLERS = {
    "install": _cmd_install,
    "start": _cmd_start,
    "next": _cmd_next,
    "block": _cmd_block,
    "new-session": _cmd_new_session,
    "check": _cmd_check,
}


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        ctx = resolve_project(getattr(args, "project", None), getattr(args, "prompt_dir", None))
        return HANDLERS[args.command](ctx, args)
    except HarnessError as exc:
        print(str(exc), file=sys.stderr)
        return 1
