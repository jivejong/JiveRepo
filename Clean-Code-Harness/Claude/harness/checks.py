import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

from harness import gates, git, machine, resolver, state

REVIEW_STAGES = ("5a", "6a")
LOG_RULE_10_NOTE = "LOG-10 na: PLAN.md carries no completion state (DC-06)"
PREFLIGHT_EXEMPT = {  # path prefixes a dirty tree may hold at start and block (DC-05)
    "4": (".harness/",),
    "5b": (".harness/", "docs/trim/", gates.LOG_PATH),
    "6b": (".harness/", "docs/followup/", gates.LOG_PATH),
}
CLOSE_OUT_SUBJECTS = {"5a": "trim: close-out", "5b": "trim: close-out", "6a": "followup: close-out", "6b": "followup: close-out"}


class CheckResult(NamedTuple):
    exit_code: int
    notes: list  # stdout lines
    findings: list  # stderr lines: violations, then warnings
    struck: bool  # the check added a strike (R-005)


def report(lines):
    for line in lines:
        print(line, file=sys.stderr)


def read_optional(path):
    return path.read_text(encoding="utf-8") if path.exists() else None


def prompts_dir(project, option):
    return Path(option) if option else project.root / "prompts"


def read_log(project):
    return read_optional(project.root / gates.LOG_PATH)


def next_stage_4_slice(project):
    return resolver.next_slice(read_optional(project.root / resolver.PLAN_PATH), read_log(project))


def dirty_paths(project, stage):
    return [path for path in git.changed_paths(project) if not path.startswith(PREFLIGHT_EXEMPT[stage])]


def batch_state(project, current):
    """(pending units, commits, report text) of the running 5b or 6b batch (DC-06)."""
    stage = current["active_stage"]
    report_text = read_optional(project.root / resolver.REPORT_PATHS[stage])
    commits = git.commit_log(project)
    pending = resolver.pending_units(stage, current["approved_ids"], current["blocked_ids"], report_text, commits)
    return pending, commits, report_text


def next_unit(project, current):
    stage = current["active_stage"]
    if stage == "4":
        return next_stage_4_slice(project)
    if stage in resolver.REVIEW_UNITS:
        return resolver.REVIEW_UNITS[stage]
    return next(iter(batch_state(project, current)[0]), None)


def unit_progress(project, current):
    """(target finished, next unit, commit to report) for the armed stage (DC-06, R-008)."""
    stage = current["active_stage"]
    if stage not in ("5b", "6b"):
        return current["target_id"] in resolver.completed_slices(read_log(project)), next_unit(project, current), git.short_head(project)
    pending, commits, report_text = batch_state(project, current)
    target = current["target_id"]
    applied = resolver.applied_commit(target, stage, commits, report_text) if target else None
    return target not in pending, next(iter(pending), None), applied


def review_finding_count(project, stage):
    """The review report's finding count once it has a Gate report section, else None (R-011)."""
    if stage not in resolver.REVIEW_UNITS:
        return None
    report_text = read_optional(project.root / resolver.REPORT_PATHS[stage])
    return len(resolver.report_ids(report_text)) if resolver.has_gate_report(report_text) else None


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
        return CheckResult(2, [], [machine.pause_message(current)], False)
    close_out_subject = CLOSE_OUT_SUBJECTS.get(current["active_stage"])  # close_out can outlive its stage until the next start
    if current["close_out"] and close_out_subject and git.latest_subject(project).startswith(close_out_subject):
        state.save(project, machine.finish_close_out(current))
        return CheckResult(0, ["IDLE"], [], False)
    violations, warnings = gate_findings(project, current, prompts)
    fingerprint = git.fingerprint(project)
    if not violations:
        test_violations, last_test = test_findings(project, current, fingerprint, reuse_tests)
        violations += test_violations
        current = {**current, "last_test": last_test}
    unit_done, upcoming, head = unit_progress(project, current)
    new_state, exit_code, events, struck = machine.after_check(
        current, violations, unit_done, upcoming, head, fingerprint,
        review_finding_count(project, current["active_stage"]), gates.LOG_PATH in git.changed_paths(project),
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
