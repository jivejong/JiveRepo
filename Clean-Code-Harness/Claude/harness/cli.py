import argparse
import sys

from harness import gates, git, hook, machine, state

STAGES = ("4", "5a", "5b", "6a", "6b")
PREFLIGHT_STAGES = ("4", "5b", "6b")


def report(lines):
    for line in lines:
        print(line, file=sys.stderr)


def cmd_install(args):
    project = git.open_project(args.repo)
    state.register_exclude(git.exclude_file(project))
    state.save(project, {**state.load(project), "test_cmd": args.test_cmd})
    return 0


def cmd_start(args):
    project = git.open_project(args.repo)
    if args.stage in PREFLIGHT_STAGES:
        dirty = [path for path in git.changed_paths(project) if not path.startswith(".harness/")]
        report(f"PREFLIGHT {path}: working tree not clean" for path in dirty)
        if dirty:
            return 1
    state.save(project, machine.arm(state.load(project), args.stage))
    return 0


def run_check(project):
    current = state.load(project)
    if current["status"] == "IDLE":
        print("IDLE")
        return 0
    violations = gates.check(current["active_stage"], git.changed_paths(project))
    new_state, exit_code = machine.after_check(current, violations)
    state.save(project, new_state)
    report(violations)
    return exit_code


def cmd_check(args):
    return run_check(git.open_project(args.repo))


def run_pre_edit(project, target):
    if target is None:
        return 0
    violations = gates.check(state.load(project)["active_stage"], [target])
    report(violations)
    return 2 if violations else 0


def cmd_hook(args):
    try:
        event = hook.read_event()
        project = git.open_project(hook.project_dir(event))
        target = hook.edited_path(event, project.root) if args.event == "pre-edit" else None
    except (ValueError, KeyError) as error:
        print(f"hook {args.event}: unreadable input: {error!r}", file=sys.stderr)
        return 1
    if args.event == "stop":
        exit_code = run_check(project)
        return 2 if exit_code == 1 else exit_code
    return run_pre_edit(project, target)


def build_parser():
    parser = argparse.ArgumentParser(prog="harness")
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("install")
    install.add_argument("--test-cmd", default="")
    start = commands.add_parser("start")
    start.add_argument("stage", choices=STAGES)
    check = commands.add_parser("check")
    for command, handler in ((install, cmd_install), (start, cmd_start), (check, cmd_check)):
        command.add_argument("--repo", default=".")
        command.set_defaults(handler=handler)
    hook_command = commands.add_parser("hook")
    hook_command.add_argument("event", choices=("pre-edit", "stop"))
    hook_command.set_defaults(handler=cmd_hook)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.handler(args)
