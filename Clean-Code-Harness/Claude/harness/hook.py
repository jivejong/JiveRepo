import json
import os
import sys
from pathlib import Path

from harness import checks, gates, git, machine, state


def read_event():
    return json.load(sys.stdin)


FRESH_START_SOURCES = ("startup", "clear")


def project_dir(event):
    return os.environ.get("CLAUDE_PROJECT_DIR") or event["cwd"]


def edited_path(event, project_root):
    """Project-relative path the edit tool targets, or None when it lies outside the project."""
    tool_input = event["tool_input"]
    target = tool_input.get("file_path") or tool_input["notebook_path"]
    try:
        return Path(target).resolve().relative_to(project_root).as_posix()
    except ValueError:
        return None


def run_pre_edit(project, target, prompts):
    current = state.load(project)
    if target is None or current["status"] == "IDLE":
        return 0
    violations = checks.boundary_violations(project, current, [target], prompts)
    checks.report(violations)
    return 2 if violations else 0


def run_pre_bash(command):
    violations = gates.shell_guard(command)
    checks.report(violations)
    return 2 if violations else 0


def run_session_start(project, session_id, source):
    """Record the runtime's session ID, and clear the handoff lock on a fresh start (D-010)."""
    current = {**state.load(project), "session_id": session_id}
    if source in FRESH_START_SOURCES:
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
    result = checks.run_check(project, prompts, reuse_tests=True)
    current = state.load(project)
    if current["status"] in machine.PAUSE_ADVICE:
        reason = machine.PAUSE_ADVICE[current["status"]]
        return stop_agent(current, current["last_error"] if current["status"] == "ESCALATED" else reason)
    if result.exit_code == 0:
        return 0
    if result.struck:
        checks.report(result.findings)
        return 2
    return stop_agent(current, "; ".join(result.findings))


def handle(args):
    try:
        event = read_event()
        project = git.open_project(project_dir(event))
        target = edited_path(event, project.root) if args.event == "pre-edit" else None
        session = (event["session_id"], event["source"]) if args.event == "session-start" else None
        command = event["tool_input"]["command"] if args.event == "pre-bash" else None
    except (ValueError, KeyError) as error:
        print(f"hook {args.event}: unreadable input: {error!r}", file=sys.stderr)
        return 1
    if args.event == "stop":
        return run_stop_hook(project, checks.prompts_dir(project, args.prompts))
    if args.event == "session-start":
        return run_session_start(project, *session)
    if args.event == "pre-bash":
        return run_pre_bash(command)
    return run_pre_edit(project, target, checks.prompts_dir(project, args.prompts))
