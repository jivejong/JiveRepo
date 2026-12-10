import argparse
import contextlib
import io
from pathlib import Path
import sys

from harness.adapters import install_pre_commit_hook, run_hook_event, run_pre_commit_dispatch
from harness.gates import check_preflight, list_changed_paths, run_read_only_gates
from harness.resolver import (
    completed_stage4_slices_ordered,
    is_close_out_committed,
    parse_report_findings,
    remaining_approved_ids,
    report_has_gate_report,
    resolve_next_work_unit,
    resolve_stage4_next,
)
from harness.state import (
    HarnessError,
    ProjectContext,
    VALID_STAGES,
    append_status_log,
    compute_tree_fingerprint,
    default_state,
    ensure_harness_exclude,
    load_state,
    resolve_project,
    run_git,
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
    p_check.add_argument("--no-state", action="store_true", dest="no_state")
    sub.add_parser("next", parents=[common])
    p_block = sub.add_parser("block", parents=[common])
    p_block.add_argument("finding_id")
    p_block.add_argument("-m", "--message", required=True)
    sub.add_parser("new-session", parents=[common])
    p_approve = sub.add_parser("approve", parents=[common])
    p_approve.add_argument("--close-out", action="store_true", dest="close_out")
    p_approve.add_argument("finding_ids", nargs="*")
    sub.add_parser("reset", parents=[common])
    p_commit = sub.add_parser("commit", parents=[common])
    p_commit.add_argument("-m", "--message", required=True)
    p_commit.add_argument("--auto", action="store_true")
    p_commit.add_argument("--test-cmd", default=None)
    sub.add_parser("pre-commit", parents=[common])
    p_hook = sub.add_parser("hook", parents=[common])
    p_hook.add_argument("--event", required=True, choices=("pre-tool", "pre-prompt", "stop", "session-start", "post-invocation"))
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
    # git runs pre-commit with no arguments, so it reads the prompt dir from here.
    state["prompt_dir"] = str(ctx.prompt_dir)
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
    state["consecutive_failures"] = 0
    if hasattr(args, "session_id"):
        state["session_id"] = args.session_id
    if state.get("session_baseline_slices") is None and not state.get("completed_slices_in_session"):
        state["session_baseline_slices"] = completed_stage4_slices_ordered(ctx.project_root)
    state["target_id"] = resolve_next_work_unit(ctx, stage, state)[0]
    state["strike_key"] = f"{stage}:{state['target_id'] or ''}"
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


def _approve_close_out(ctx: ProjectContext, state: dict) -> int:
    stage, status = state.get("active_stage"), state.get("status")
    valid_review = stage in ("5a", "6a") and status == "APPROVAL_REQUIRED"
    valid_exec = stage in ("5b", "6b") and status in ("HANDOFF_REQUIRED", "READY")
    if not (valid_review or valid_exec):
        print(f"R-011: approve --close-out is not valid in stage {stage or 'IDLE'} with status {status}", file=sys.stderr)
        return 1
    state["close_out"] = True
    state["status"] = "READY"
    state["last_error"] = ""
    save_state(ctx.project_root, state)
    append_status_log(ctx.project_root, stage, "-", "CLOSE_OUT_APPROVED", f"Close-out approved for stage {stage}")
    print(f"Approved close-out for stage {stage} (READY)")
    return 0


def _cmd_approve(ctx: ProjectContext, args: argparse.Namespace) -> int:
    if bool(args.close_out) == bool(args.finding_ids):
        print("R-011: specify finding IDs or --close-out (not both)", file=sys.stderr)
        return 1
    state = load_state(ctx.project_root)
    if args.close_out:
        return _approve_close_out(ctx, state)
    stage = getattr(args, "stage", None) or state.get("active_stage")
    if stage not in ("5a", "5b", "6a", "6b"):
        print(f"R-011: approve requires stage 5a, 5b, 6a, or 6b (got {stage or 'IDLE'})", file=sys.stderr)
        return 1
    if state.get("status") == "ESCALATED":
        print("R-011: cannot approve while ESCALATED; run reset first", file=sys.stderr)
        return 1
    known_ids, _ = parse_report_findings(ctx.project_root, stage)
    missing = [fid for fid in args.finding_ids if fid not in set(known_ids)]
    if missing:
        print(f"R-011: finding ID not found in report headings: {', '.join(missing)}", file=sys.stderr)
        return 1
    approved = list(dict.fromkeys(args.finding_ids))
    state["approved_ids"] = approved
    state["blocked_ids"] = {}
    state["close_out"] = False
    state["status"] = "READY"
    state["last_error"] = ""
    if stage in ("5b", "6b"):
        remaining = remaining_approved_ids(ctx, stage, state)
        state["target_id"] = remaining[0] if remaining else None
    save_state(ctx.project_root, state)
    append_status_log(ctx.project_root, stage, approved[0], "APPROVED", f"Approved {', '.join(approved)}")
    print(f"Approved {', '.join(approved)} for stage {stage}")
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


def _complete_close_out(ctx: ProjectContext, stage: str, state: dict) -> None:
    state["active_stage"] = None
    state["target_id"] = None
    state["close_out"] = False
    state["approved_ids"] = []
    state["blocked_ids"] = {}
    state["status"] = "IDLE"
    state["last_error"] = ""
    save_state(ctx.project_root, state)
    append_status_log(ctx.project_root, stage, "-", "IDLE", f"Stage {stage} close-out complete")


def _record_review_gate(ctx: ProjectContext, stage: str, state: dict) -> int:
    if not report_has_gate_report(ctx.project_root, stage):
        return 0
    reason = f"Stage {stage} review complete; approve finding IDs or run approve --close-out"
    if state["status"] != "APPROVAL_REQUIRED":
        state["status"] = "APPROVAL_REQUIRED"
        state["last_error"] = reason
        save_state(ctx.project_root, state)
        append_status_log(ctx.project_root, stage, state.get("target_id") or "-", "APPROVAL_REQUIRED", reason)
    return 2


def _update_stage_progress(ctx: ProjectContext, stage: str, state: dict) -> int:
    if state["status"] == "IDLE":
        return 0
    if bool(state.get("close_out")):
        if is_close_out_committed(ctx, stage):
            _complete_close_out(ctx, stage, state)
        return 0
    if stage == "4":
        _record_stage4_progress(ctx, state)
        return 0
    if stage in ("5b", "6b"):
        _record_batch_handoff(ctx, stage, state)
        return 0
    if stage in ("5a", "6a"):
        return _record_review_gate(ctx, stage, state)
    return 0


def _record_failure_strike(ctx: ProjectContext, stage: str, state: dict, violations: list[str]) -> int:
    resolved = resolve_next_work_unit(ctx, stage, state)[0]
    target = resolved if resolved is not None else state.get("target_id")
    key = f"{stage}:{target or ''}"
    prev_key = state.get("strike_key") or f"{state.get('active_stage') or ''}:{state.get('target_id') or ''}"
    if key != prev_key:
        state["consecutive_failures"] = 0
        state["strike_key"] = key
        state["target_id"] = target
    fp = compute_tree_fingerprint(ctx)
    if fp == state.get("tree_fingerprint", ""):
        if key != prev_key:
            save_state(ctx.project_root, state)
        return 1
    strikes = int(state.get("consecutive_failures") or 0) + 1
    state["consecutive_failures"] = strikes
    state["strike_key"] = key
    state["target_id"] = target
    state["tree_fingerprint"] = fp
    state["last_error"] = violations[0]
    if strikes >= 3:
        summary = f"ESCALATED (stage={stage}, target={target or '-'}): 3 consecutive failures; last failure: {violations[0]}"
        state["status"] = "ESCALATED"
        state["last_error"] = summary
        save_state(ctx.project_root, state)
        append_status_log(ctx.project_root, stage, target or "-", "ESCALATED", summary)
        print(summary, file=sys.stderr)
        return 2
    save_state(ctx.project_root, state)
    return 1


def _cmd_check(ctx: ProjectContext, args: argparse.Namespace) -> int:
    state = load_state(ctx.project_root)
    no_state = bool(getattr(args, "no_state", False))
    if not no_state and state["status"] == "ESCALATED":
        print(_pause_message(state), file=sys.stderr)
        return 2
    stage = getattr(args, "stage", None) or state.get("active_stage")
    if not stage:
        print("IDLE: no active stage")
        return 0
    if stage not in VALID_STAGES:
        raise HarnessError(f"Invalid stage: {stage}")
    violations, b12_warnings, b12_ratio, log_linted = run_read_only_gates(ctx, stage, state, args.test_cmd)
    for warning in b12_warnings:
        print(warning, file=sys.stderr)
    if violations:
        for item in violations:
            print(item, file=sys.stderr)
        if no_state or state["status"] == "IDLE":
            return 1
        return _record_failure_strike(ctx, stage, state, violations)
    if not no_state and state["status"] != "IDLE":
        state["consecutive_failures"] = 0
        state["tree_fingerprint"] = compute_tree_fingerprint(ctx)
        resolved = resolve_next_work_unit(ctx, stage, state)[0]
        target = resolved if resolved is not None else state.get("target_id")
        state["strike_key"] = f"{stage}:{target or ''}"
        if state["status"] == "READY":
            state["last_error"] = ""
        save_state(ctx.project_root, state)
        if _update_stage_progress(ctx, stage, state) == 2:
            print(_pause_message(state), file=sys.stderr)
            return 2
    details = [f"B12: {b12_ratio}"]
    if log_linted:
        details.append("R-002 rule 10: na")
    if b12_warnings:
        details.extend(b12_warnings)
    print(f"PASS: stage {stage} checks clean ({'; '.join(details)})")
    return 0


def _cmd_reset(ctx: ProjectContext, args: argparse.Namespace) -> int:
    old_state = load_state(ctx.project_root)
    fresh = default_state()
    fresh["test_cmd"] = old_state.get("test_cmd")
    fresh["prompt_dir"] = old_state.get("prompt_dir")
    save_state(ctx.project_root, fresh)
    append_status_log(ctx.project_root, old_state.get("active_stage") or "-", old_state.get("target_id") or "-", "RESET", "Cleared run state to IDLE")
    print(f"Reset state to IDLE for {ctx.project_root}")
    return 0


def _cmd_commit(ctx: ProjectContext, args: argparse.Namespace) -> int:
    message = args.message.strip()
    if not message:
        print("R-006: commit message must not be empty", file=sys.stderr)
        return 1
    staged = [p.strip() for p in run_git(ctx.repo_root, "-c", "core.quotepath=false", "diff", "--cached", "--name-only").stdout.splitlines() if p.strip()]
    if ctx.project_rel:
        foreign = [p for p in staged if not p.startswith(ctx.project_rel_prefix)]
        if foreign:
            print(f"R-006: staged files outside {ctx.project_rel}/ block commit: {', '.join(foreign)}", file=sys.stderr)
            return 1
    state = load_state(ctx.project_root)
    explicit_stage = getattr(args, "stage", None)
    stage = explicit_stage or state.get("active_stage")
    if stage and (explicit_stage or state["status"] != "IDLE"):
        violations, warnings, _, _ = run_read_only_gates(ctx, stage, state, args.test_cmd)
        for warning in warnings:
            print(warning, file=sys.stderr)
        if violations:
            for item in violations:
                print(item, file=sys.stderr)
            return 1
    if not args.auto:
        print(f"PROPOSED COMMIT: {message}")
        return 0
    run_git(ctx.repo_root, "add", "--", ctx.project_rel or ".")
    if not run_git(ctx.repo_root, "diff", "--cached", "--name-only").stdout.strip():
        print("R-006: no project changes staged to commit", file=sys.stderr)
        return 1
    proc = run_git(ctx.repo_root, "commit", "-m", message, check=False)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        print(detail or "R-006: git commit failed", file=sys.stderr)
        return 1
    sha = run_git(ctx.repo_root, "rev-parse", "--short", "HEAD").stdout.strip()
    append_status_log(ctx.project_root, stage or "-", state.get("target_id") or "-", "COMMITTED", f"{sha} {message}")
    print(f"Committed {sha}: {message}")
    return 0


def _run_check_captured(ctx: ProjectContext) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = _cmd_check(ctx, argparse.Namespace(test_cmd=None, no_state=False))
    return rc, buf.getvalue().strip()


def _run_new_session_quiet(ctx: ProjectContext, session_id: str | None) -> int:
    ns = argparse.Namespace(session_id=session_id) if session_id else argparse.Namespace()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return _cmd_new_session(ctx, ns)


def _run_human_cli_captured(ctx: ProjectContext, cmd_tokens: list[str]) -> tuple[int, str]:
    argv = ["--project", str(ctx.project_root), "--prompt-dir", str(ctx.prompt_dir), *cmd_tokens]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            rc = main(argv)
        except SystemExit as exc:
            rc = exc.code if isinstance(exc.code, int) else 1
    return rc, buf.getvalue().strip()


def _cmd_hook(ctx: ProjectContext, args: argparse.Namespace) -> int:
    return run_hook_event(ctx, args.event, _run_check_captured, _run_new_session_quiet, _run_human_cli_captured)


HANDLERS = {
    "install": _cmd_install,
    "start": _cmd_start,
    "next": _cmd_next,
    "block": _cmd_block,
    "approve": _cmd_approve,
    "new-session": _cmd_new_session,
    "check": _cmd_check,
    "reset": _cmd_reset,
    "commit": _cmd_commit,
    "hook": _cmd_hook,
}


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "pre-commit":
            return run_pre_commit_dispatch(Path(getattr(args, "project", None) or Path.cwd()))
        ctx = resolve_project(getattr(args, "project", None), getattr(args, "prompt_dir", None))
        return HANDLERS[args.command](ctx, args)
    except HarnessError as exc:
        print(str(exc), file=sys.stderr)
        return 1
