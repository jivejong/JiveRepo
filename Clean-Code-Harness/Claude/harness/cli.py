import argparse
import sys
from pathlib import Path

from harness import gates, git, hook, machine, resolver, state

STAGES = ("4", "5a", "5b", "6a", "6b")
PREFLIGHT_STAGES = ("4", "5b", "6b")
LOG_RULE_10_NOTE = "LOG-10 na: PLAN.md carries no completion state (DC-06)"
PAUSE_ADVICE = {
    "HANDOFF_REQUIRED": "run /clear or start a new session",
    "APPROVAL_REQUIRED": "the developer must run approve",
    "ESCALATED": "the developer must run reset",
}


def report(lines):
    for line in lines:
        print(line, file=sys.stderr)


def cmd_install(args):
    project = git.open_project(args.repo)
    state.register_exclude(git.exclude_file(project))
    state.save(project, {**state.load(project), "test_cmd": args.test_cmd})
    return 0


def paused(current):
    """Print the pause message and return True when start and next are blocked (R-004)."""
    if current["status"] not in PAUSE_ADVICE:
        return False
    report([f"PAUSED {current['status']}: {PAUSE_ADVICE[current['status']]}"])
    return True


def next_stage_4_slice(project):
    return resolver.next_slice(read_optional(project.root / resolver.PLAN_PATH), read_log(project))


def cmd_start(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    if paused(current):
        return 2
    if args.stage in PREFLIGHT_STAGES:
        dirty = [path for path in git.changed_paths(project) if not path.startswith(".harness/")]
        report(f"PREFLIGHT {path}: working tree not clean" for path in dirty)
        if dirty:
            return 1
    target_id = next_stage_4_slice(project) if args.stage == "4" else None
    state.save(project, machine.arm(current, args.stage, target_id))
    return 0


def cmd_next(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    if paused(current):
        return 2
    if current["status"] == "IDLE":
        print("IDLE")
        return 0
    if current["active_stage"] != "4":
        report([f"next: Stage {current['active_stage']} has no work-unit resolver yet"])
        return 1
    slice_id = next_stage_4_slice(project)
    prompt = prompts_dir(project, args.prompts) / "04-build.md"
    print(f"{slice_id} {prompt.as_posix()}" if slice_id else "DONE")
    return 0


def cmd_new_session(args):
    project = git.open_project(args.repo)
    state.save(project, machine.new_session(state.load(project)))
    return 0


def read_optional(path):
    return path.read_text(encoding="utf-8") if path.exists() else None


def prompts_dir(project, option):
    return Path(option) if option else project.root / "prompts"


def read_log(project):
    return read_optional(project.root / gates.LOG_PATH)


def lint_log_file(project, prompts):
    log_text = read_log(project)
    if log_text is None:
        return [f"LOG-1 {gates.LOG_PATH}: file not found"]
    standard = read_optional(prompts / "engineering-log-standard.md")
    if standard is None:
        raise SystemExit(f"LOG-SCHEMA {prompts}: engineering-log-standard.md not found")
    spec, derived, design, plan = (
        read_optional(project.root / name)
        for name in ("SPEC.md", "docs/trim/REQUIREMENTS-DERIVED.md", "docs/KICKOFF/DESIGN.md", resolver.PLAN_PATH)
    )
    return gates.lint_log(
        gates.parse_schema(standard), log_text, git.show_head(project, gates.LOG_PATH),
        gates.trace_ids(spec, derived, design, plan),
    )


def inside_project(project, directory):
    """The directory relative to the project, or None when it lies outside it (DC-05, DC-07)."""
    try:
        return directory.resolve().relative_to(project.root).as_posix()
    except ValueError:
        return None


def boundary_violations(project, current, paths, prompts):
    log_gained_entry = gates.gained_entry(read_log(project), git.show_head(project, gates.LOG_PATH))
    return gates.boundary(
        current["active_stage"], current["close_out"], paths, log_gained_entry, inside_project(project, prompts)
    )


def count_lines(path):
    if not path.is_file():  # a tracked file deleted in the working tree
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip())


def ratio_findings(project, stage):
    harness_rel = inside_project(project, Path(__file__).parent)
    lines = {"test": 0, "impl": 0}
    for path in git.project_files(project):
        kind = gates.classify(path, harness_rel)
        if kind:
            lines[kind] += count_lines(project.root / path)
    return gates.ratio_findings(stage, lines["test"], lines["impl"], read_log(project))


def run_check(project, prompts):
    current = state.load(project)
    if current["status"] == "IDLE":
        print("IDLE")
        return 0
    violations = boundary_violations(project, current, git.changed_paths(project), prompts)
    violations += lint_log_file(project, prompts)
    ratio_violations, warnings = ratio_findings(project, current["active_stage"])
    violations += ratio_violations
    print(LOG_RULE_10_NOTE)
    unit_done = current["target_id"] in resolver.completed_slices(read_log(project))
    new_state, exit_code, events = machine.after_check(
        current, violations, unit_done, next_stage_4_slice(project), git.short_head(project)
    )
    state.save(project, new_state)
    for target, result, detail in events:
        state.log_status(project, new_state, target, result, detail)
    report(violations + warnings)
    return exit_code


def cmd_check(args):
    project = git.open_project(args.repo)
    return run_check(project, prompts_dir(project, args.prompts))


def run_pre_edit(project, target, prompts):
    current = state.load(project)
    if target is None or current["status"] == "IDLE":
        return 0
    violations = boundary_violations(project, current, [target], prompts)
    report(violations)
    return 2 if violations else 0


def run_session_start(project, session_id, source):
    """Record the runtime's session ID, and clear the handoff lock on a fresh start (D-010)."""
    current = {**state.load(project), "session_id": session_id}
    if source in hook.FRESH_START_SOURCES:
        current = machine.new_session(current)
    state.save(project, current)
    return 0


def cmd_hook(args):
    try:
        event = hook.read_event()
        project = git.open_project(hook.project_dir(event))
        target = hook.edited_path(event, project.root) if args.event == "pre-edit" else None
        session = (event["session_id"], event["source"]) if args.event == "session-start" else None
    except (ValueError, KeyError) as error:
        print(f"hook {args.event}: unreadable input: {error!r}", file=sys.stderr)
        return 1
    if args.event == "stop":
        exit_code = run_check(project, prompts_dir(project, args.prompts))
        return 2 if exit_code == 1 else exit_code
    if args.event == "session-start":
        return run_session_start(project, *session)
    return run_pre_edit(project, target, prompts_dir(project, args.prompts))


def build_parser():
    parser = argparse.ArgumentParser(prog="harness")
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("install")
    install.add_argument("--test-cmd", default="")
    start = commands.add_parser("start")
    start.add_argument("stage", choices=STAGES)
    check = commands.add_parser("check")
    check.add_argument("--prompts")
    next_command = commands.add_parser("next")
    next_command.add_argument("--prompts")
    new_session = commands.add_parser("new-session")
    for command, handler in (
        (install, cmd_install), (start, cmd_start), (check, cmd_check),
        (next_command, cmd_next), (new_session, cmd_new_session),
    ):
        command.add_argument("--repo", default=".")
        command.set_defaults(handler=handler)
    hook_command = commands.add_parser("hook")
    hook_command.add_argument("event", choices=("pre-edit", "stop", "session-start"))
    hook_command.add_argument("--prompts")
    hook_command.set_defaults(handler=cmd_hook)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.handler(args)
