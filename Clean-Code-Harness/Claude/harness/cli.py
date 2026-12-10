import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

from harness import gates, git, hook, machine, resolver, state

STAGES = ("4", "5a", "5b", "6a", "6b")
PREFLIGHT_STAGES = ("4", "5b", "6b")
REVIEW_STAGES = ("5a", "6a")
HOOK_MARKER = "# clean-code-harness pre-commit"
LOG_RULE_10_NOTE = "LOG-10 na: PLAN.md carries no completion state (DC-06)"
PAUSE_ADVICE = {
    "HANDOFF_REQUIRED": "run /clear or start a new session",
    "APPROVAL_REQUIRED": "the developer must run approve",
    "ESCALATED": "run reset",
}


class CheckResult(NamedTuple):
    exit_code: int
    notes: list  # stdout lines
    findings: list  # stderr lines: violations, then warnings
    struck: bool  # the check added a strike (R-005)


def report(lines):
    for line in lines:
        print(line, file=sys.stderr)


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
    report([f"PREREQ {hook_path}: existing hook left unchanged"])
    print(f"{precommit_command()} || exit 1")
    return 1


def cmd_install(args):
    project = git.open_project(args.repo)
    state.register_exclude(git.git_path(project, "info/exclude"))
    state.save(project, {**state.load(project), "test_cmd": args.test_cmd})
    return install_precommit_hook(git.git_path(project, "hooks/pre-commit"))


def pause_message(current):
    status, advice = current["status"], PAUSE_ADVICE[current["status"]]
    if status != "ESCALATED":
        return f"PAUSED {status}: {advice}"
    return f"ESCALATED {current['active_stage']} {current['target_id']}: {current['last_error']}; {advice}"


def paused(current):
    """Print the pause message and return True when start and next are blocked (R-004)."""
    if current["status"] not in PAUSE_ADVICE:
        return False
    report([pause_message(current)])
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


def gate_findings(project, current, prompts):
    """(violations, warnings) of the write boundary, log lint, and B12 ratio for the armed stage."""
    violations = boundary_violations(project, current, git.changed_paths(project), prompts)
    violations += lint_log_file(project, prompts)
    ratio_violations, warnings = ratio_findings(project, current["active_stage"])
    return violations + ratio_violations, warnings


def test_findings(project, current, fingerprint, reuse):
    """(TEST violations, last_test) for the recorded test command (R-006).

    Review passes skip it unless close_out is set (R-012). A routine Stop check reuses the last result
    while the fingerprint is unchanged (D-014); every other caller runs the command fresh.
    """
    last = current["last_test"]
    if not current["test_cmd"] or (current["active_stage"] in REVIEW_STAGES and not current["close_out"]):
        return [], last
    reusable = reuse and not current["close_out"] and last and last["fingerprint"] == fingerprint
    if not reusable:
        code = subprocess.run(current["test_cmd"], shell=True, cwd=project.root, stdout=sys.stderr).returncode
        last = {"fingerprint": fingerprint, "exit": code}
    return ([f"TEST {current['test_cmd']}: exit {last['exit']}"] if last["exit"] else []), last


def commit_findings(project, current, prompts):
    """(violations, warnings) that gate a commit: the gates, then a fresh test run (R-006)."""
    violations, warnings = gate_findings(project, current, prompts)
    if not violations:
        violations += test_findings(project, current, None, False)[0]
    return violations, warnings


def run_check(project, prompts, reuse_tests=False):
    current = state.load(project)
    if current["status"] == "IDLE":
        return CheckResult(0, ["IDLE"], [], False)
    if current["status"] == "ESCALATED":
        return CheckResult(2, [], [pause_message(current)], False)
    violations, warnings = gate_findings(project, current, prompts)
    fingerprint = git.fingerprint(project)
    if not violations:
        test_violations, last_test = test_findings(project, current, fingerprint, reuse_tests)
        violations += test_violations
        current = {**current, "last_test": last_test}
    unit_done = current["target_id"] in resolver.completed_slices(read_log(project))
    new_state, exit_code, events, struck = machine.after_check(
        current, violations, unit_done, next_stage_4_slice(project), git.short_head(project), fingerprint
    )
    state.save(project, new_state)
    for target, result, detail in events:
        state.log_status(project, new_state, target, result, detail)
    return CheckResult(exit_code, [LOG_RULE_10_NOTE], violations + warnings, struck)


def nearest_armed_project(top, path):
    """The project folder nearest above a staged path whose state is not IDLE, or None (D-006)."""
    for folder in (top / path).parents:
        if (folder / state.STATE_DIR / "state.json").exists():
            project = git.open_project(folder)
            if state.load(project)["status"] != "IDLE":
                return project
        if folder == top:
            return None


def run_pre_commit():
    """Read-only gates and tests of every armed project the staged paths reach; writes no state (D-006)."""
    here = git.open_project(".")
    armed = [nearest_armed_project(here.top, path) for path in git.staged_paths(here)]
    projects = {project.root: project for project in armed if project}
    violations = []
    for project in projects.values():
        found, warnings = commit_findings(project, state.load(project), prompts_dir(project, None))
        report(found + warnings)
        violations += found
    return 1 if violations else 0


def cmd_check(args):
    if args.pre_commit:
        return run_pre_commit()
    project = git.open_project(args.repo)
    result = run_check(project, prompts_dir(project, args.prompts))
    for note in result.notes:
        print(note)
    report(result.findings)
    return result.exit_code


def cmd_commit(args):
    project = git.open_project(args.repo)
    current = state.load(project)
    if current["status"] == "ESCALATED":
        report([pause_message(current)])
        return 2
    armed = current["status"] != "IDLE"
    if armed:
        violations, warnings = commit_findings(project, current, prompts_dir(project, args.prompts))
        report(violations + warnings)
        if violations:
            return 1
    if not args.auto:
        print(f"PROPOSED COMMIT: {args.message}")
        return 0
    code, output = git.commit_all(project, args.message)
    if code:
        report([output])
    elif armed:
        state.log_status(project, current, current["target_id"], "COMMIT", git.short_head(project))
    return code


def cmd_reset(args):
    project = git.open_project(args.repo)
    state.save(project, machine.reset(state.load(project)))
    return 0


def run_pre_edit(project, target, prompts):
    current = state.load(project)
    if target is None or current["status"] == "IDLE":
        return 0
    violations = boundary_violations(project, current, [target], prompts)
    report(violations)
    return 2 if violations else 0


def run_pre_bash(command):
    violations = gates.shell_guard(command)
    report(violations)
    return 2 if violations else 0


def run_session_start(project, session_id, source):
    """Record the runtime's session ID, and clear the handoff lock on a fresh start (D-010)."""
    current = {**state.load(project), "session_id": session_id}
    if source in hook.FRESH_START_SOURCES:
        current = machine.new_session(current)
    state.save(project, current)
    return 0


def stop_agent(current, reason):
    """Exit 0 with continue false: the agent gets no further turn and the developer sees the reason (R-007)."""
    stop_reason = f"{current['status']} {current['active_stage']} {current['target_id']}: {reason}"
    print(json.dumps({"continue": False, "stopReason": stop_reason}))
    return 0


def run_stop_hook(project, prompts):
    """Translate a check into the Stop reply: feedback on a strike, a stop on a pause or an unchanged failure (D-011)."""
    result = run_check(project, prompts, reuse_tests=True)
    current = state.load(project)
    if current["status"] in PAUSE_ADVICE:
        reason = PAUSE_ADVICE[current["status"]]
        return stop_agent(current, current["last_error"] if current["status"] == "ESCALATED" else reason)
    if result.exit_code == 0:
        return 0
    if result.struck:
        report(result.findings)
        return 2
    return stop_agent(current, "; ".join(result.findings))


def cmd_hook(args):
    try:
        event = hook.read_event()
        project = git.open_project(hook.project_dir(event))
        target = hook.edited_path(event, project.root) if args.event == "pre-edit" else None
        session = (event["session_id"], event["source"]) if args.event == "session-start" else None
        command = event["tool_input"]["command"] if args.event == "pre-bash" else None
    except (ValueError, KeyError) as error:
        print(f"hook {args.event}: unreadable input: {error!r}", file=sys.stderr)
        return 1
    if args.event == "stop":
        return run_stop_hook(project, prompts_dir(project, args.prompts))
    if args.event == "session-start":
        return run_session_start(project, *session)
    if args.event == "pre-bash":
        return run_pre_bash(command)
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
    check.add_argument("--pre-commit", action="store_true")
    next_command = commands.add_parser("next")
    next_command.add_argument("--prompts")
    new_session = commands.add_parser("new-session")
    reset = commands.add_parser("reset")
    commit = commands.add_parser("commit")
    commit.add_argument("-m", "--message", required=True)
    commit.add_argument("--auto", action="store_true")
    commit.add_argument("--prompts")
    for command, handler in (
        (install, cmd_install), (start, cmd_start), (check, cmd_check),
        (next_command, cmd_next), (new_session, cmd_new_session), (reset, cmd_reset), (commit, cmd_commit),
    ):
        command.add_argument("--repo", default=".")
        command.set_defaults(handler=handler)
    hook_command = commands.add_parser("hook")
    hook_command.add_argument("event", choices=("pre-edit", "pre-bash", "stop", "session-start"))
    hook_command.add_argument("--prompts")
    hook_command.set_defaults(handler=cmd_hook)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.handler(args)
