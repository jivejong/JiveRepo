import argparse
import sys
from pathlib import Path

from harness import checks, git, hook, machine, resolver, state

STAGES = ("4", "5a", "5b", "6a", "6b")
HOOK_MARKER = "# clean-code-harness pre-commit"


def precommit_command():
    harness_dir = Path(__file__).resolve().parent
    return f'"{Path(sys.executable).as_posix()}" "{harness_dir.as_posix()}" check --pre-commit'


def install_precommit_hook(hook_path):
    """Write the pre-commit hook unless one exists; a hook the harness did not write is never changed (D-006)."""
    if not hook_path.exists():
        hook_path.parent.mkdir(parents=True, exist_ok=True)
        with open(hook_path, "w", encoding="utf-8", newline="\n") as hook_file:
            hook_file.write(f"#!/bin/sh\n{HOOK_MARKER}\nexec {precommit_command()}\n")
        hook_path.chmod(0o755)
        return 0
    if HOOK_MARKER in hook_path.read_text(encoding="utf-8").splitlines():
        return 0
    checks.report([f"PREREQ {hook_path}: existing hook left unchanged"])
    print(f"{precommit_command()} || exit 1")
    return 1


def cmd_install(args):
    project = git.open_project(args.repo)
    state.register_exclude(git.git_path(project, "info/exclude"))
    state.save(project, {**state.load(project), "test_cmd": args.test_cmd})
    return install_precommit_hook(git.git_path(project, "hooks/pre-commit"))


def paused(current):
    """Print the pause message and return True when start and next are blocked (R-004)."""
    if current["status"] not in machine.PAUSE_ADVICE:
        return False
    checks.report([machine.pause_message(current)])
    return True


def cmd_start(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    if paused(current):
        return 2
    locked = machine.cross_stage_lock(current, args.stage)
    if locked:
        state.save(project, locked)
        state.log_status(project, locked, locked["target_id"], "HANDOFF", f"cross-stage {current['active_stage']} to {args.stage}")
        paused(locked)
        return 2
    if args.stage in ("5b", "6b") and not current["approved_ids"]:
        checks.report(["PREREQ approved_ids: none approved"])
        return 1
    if args.stage in checks.PREFLIGHT_EXEMPT:
        dirty = checks.dirty_paths(project, args.stage)
        checks.report(f"PREFLIGHT {path}: working tree not clean" for path in dirty)
        if dirty:
            return 1
    armed = machine.arm(current, args.stage, None)
    state.save(project, {**armed, "target_id": checks.next_unit(project, armed)})
    return 0


def cmd_next(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    if paused(current):
        return 2
    if current["status"] == "IDLE":
        print("IDLE")
        return 0
    unit = checks.next_unit(project, current)
    prompt = checks.prompts_dir(project, args.prompts) / resolver.PROMPT_FILES[current["active_stage"]]
    print(f"{unit} {prompt.as_posix()}" if unit else "DONE")
    return 0


def cmd_new_session(args):
    project = git.open_project(args.repo)
    state.save(project, machine.new_session(state.load(project)))
    return 0


def cmd_check(args):
    if args.pre_commit:
        return checks.run_pre_commit()
    project = git.open_project(args.repo)
    result = checks.run_check(project, checks.prompts_dir(project, args.prompts))
    for note in result.notes:
        print(note)
    checks.report(result.findings)
    return result.exit_code


def cmd_commit(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    if current["status"] == "ESCALATED":
        checks.report([machine.pause_message(current)])
        return 2
    armed = current["status"] != "IDLE"
    if armed:
        violations, warnings = checks.commit_findings(project, current, checks.prompts_dir(project, args.prompts))
        checks.report(violations + warnings)
        if violations:
            return 1
    if not args.auto:
        print(f"PROPOSED COMMIT: {args.message}")
        return 0
    code, output = git.commit_all(project, args.message)
    if code:
        checks.report([output])
    elif armed:
        state.log_status(project, current, current["target_id"], "COMMIT", git.short_head(project))
    return code


def cmd_approve(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    if bool(args.ids) == args.close_out:
        checks.report(["PREREQ approve: give finding IDs or --close-out, not both"])
        return 1
    if args.close_out:
        approved, errors = machine.approve_close_out(current)
    else:
        report_name = resolver.REPORT_PATHS.get(current["active_stage"])
        report_text = checks.read_optional(project.root / report_name) if report_name else None
        approved, errors = machine.approve(current, args.ids, report_name, resolver.report_ids(report_text))
    checks.report(errors)
    if errors:
        return 1
    state.save(project, approved)
    return 0


def cmd_block(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    stage = current["active_stage"]
    dirty = checks.dirty_paths(project, stage) if stage in checks.PREFLIGHT_EXEMPT else []
    blocked, errors = machine.block(current, args.id, args.message, dirty)
    checks.report(errors)
    if errors:
        return 1
    state.save(project, blocked)
    state.log_status(project, blocked, args.id, "BLOCKED", f"{args.id}: {args.message}")
    return 0


def cmd_reset(args):
    project = git.open_project(args.repo)
    state.save(project, machine.reset(state.load(project)))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="harness")
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("install")
    install.add_argument("--test-cmd", default="")
    start = commands.add_parser("start")
    start.add_argument("stage", choices=STAGES)
    check = commands.add_parser("check")
    check.add_argument("--prompts")
    check.add_argument("--pre-commit", action="store_true")
    next_command = commands.add_parser("next")
    next_command.add_argument("--prompts")
    new_session = commands.add_parser("new-session")
    block = commands.add_parser("block")
    block.add_argument("id")
    block.add_argument("-m", "--message", required=True)
    approve = commands.add_parser("approve")
    approve.add_argument("ids", nargs="*")
    approve.add_argument("--close-out", action="store_true")
    reset = commands.add_parser("reset")
    commit = commands.add_parser("commit")
    commit.add_argument("-m", "--message", required=True)
    commit.add_argument("--auto", action="store_true")
    commit.add_argument("--prompts")
    for command, handler in (
        (install, cmd_install), (start, cmd_start), (check, cmd_check),
        (next_command, cmd_next), (new_session, cmd_new_session), (block, cmd_block), (approve, cmd_approve),
        (reset, cmd_reset), (commit, cmd_commit),
    ):
        command.add_argument("--repo", default=".")
        command.set_defaults(handler=handler)
    hook_command = commands.add_parser("hook")
    hook_command.add_argument("event", choices=("pre-edit", "pre-bash", "stop", "session-start"))
    hook_command.add_argument("--prompts")
    hook_command.set_defaults(handler=hook.handle)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.handler(args)
