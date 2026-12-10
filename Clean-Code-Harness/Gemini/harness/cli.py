import argparse
import sys

from harness.adapters import install_pre_commit_hook
from harness.gates import check_preflight, check_write_boundary
from harness.state import (
    HarnessError,
    ProjectContext,
    VALID_STAGES,
    compute_tree_fingerprint,
    ensure_harness_exclude,
    load_state,
    resolve_project,
    save_state,
)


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
    sub.add_parser("check", parents=[common])
    return parser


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
    dirty = check_preflight(ctx, stage)
    if dirty:
        print(f"R-010: dirty working tree blocks start {stage}: {', '.join(dirty)}", file=sys.stderr)
        return 1
    ensure_harness_exclude(ctx.git_dir)
    state = load_state(ctx.project_root)
    state["active_stage"] = stage
    state["status"] = "READY"
    state["close_out"] = False
    state["last_error"] = ""
    if hasattr(args, "session_id"):
        state["session_id"] = args.session_id
    state["tree_fingerprint"] = compute_tree_fingerprint(ctx)
    save_state(ctx.project_root, state)
    print(f"Armed stage {stage} (READY) for {ctx.project_root}")
    return 0


def _cmd_check(ctx: ProjectContext, args: argparse.Namespace) -> int:
    state = load_state(ctx.project_root)
    stage = getattr(args, "stage", None) or state.get("active_stage")
    if not stage:
        print("IDLE: no active stage")
        return 0
    if stage not in VALID_STAGES:
        raise HarnessError(f"Invalid stage: {stage}")
    violations = check_write_boundary(ctx, stage, bool(state.get("close_out")))
    if violations:
        for item in violations:
            print(item, file=sys.stderr)
        return 1
    print(f"PASS: stage {stage} write boundary clean")
    return 0


HANDLERS = {"install": _cmd_install, "start": _cmd_start, "check": _cmd_check}


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        ctx = resolve_project(getattr(args, "project", None), getattr(args, "prompt_dir", None))
        return HANDLERS[args.command](ctx, args)
    except HarnessError as exc:
        print(str(exc), file=sys.stderr)
        return 1
