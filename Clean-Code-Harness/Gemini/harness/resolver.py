from pathlib import Path
import re

from harness.gates import _parse_log_entries
from harness.state import ProjectContext, run_git

STAGE_PROMPTS = {
    "4": "04-build.md",
    "5a": "05a-trim-review.md",
    "5b": "05b-trim-execute.md",
    "6a": "06a-followup-review.md",
    "6b": "06b-followup-execute.md",
}
SLICE_ID_RE = re.compile(r"\bS-\d{3}\b")
FINDING_HEADING_RE = re.compile(r"^###\s+((?:T|TT|TC|FU)-\d{3})\b")
FINDING_ID_RE = re.compile(r"\b(?:T|TT|TC|FU)-\d{3}\b")
TIED_TO_RE = re.compile(r"^Tied to:\s*(.*)$")
T_ID_RE = re.compile(r"\b(T-\d{3})\b")
GATE_REPORT_RE = re.compile(r"^#{1,6}\s+Gate report\b", re.I | re.M)
CLOSE_OUT_SUBJECTS = {
    "5a": "trim: close-out",
    "5b": "trim: close-out",
    "6a": "followup: close-out",
    "6b": "followup: close-out",
}


def completed_stage4_slices_ordered(project_root: Path) -> list[str]:
    log_path = project_root / "docs" / "ENGINEERING_LOG.md"
    if not log_path.is_file():
        return []
    _, entries = _parse_log_entries(log_path.read_text(encoding="utf-8", errors="replace"))
    sids = [
        sid
        for entry in entries
        if entry.fields.get("Status") == "active" and entry.fields.get("Type") in ("SLICE", "SPIKE")
        for sid in SLICE_ID_RE.findall(entry.fields.get("Traces", ""))
    ]
    return list(dict.fromkeys(sids))


def parse_plan_slices(project_root: Path) -> list[tuple[str, list[str]]]:
    plan_path = project_root / "docs" / "KICKOFF" / "PLAN.md"
    if not plan_path.is_file():
        return []
    slices: list[tuple[str, list[str]]] = []
    for raw in plan_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 2 and re.fullmatch(r"S-\d{3}", cells[0]):
            slices.append((cells[0], SLICE_ID_RE.findall(cells[-1])))
    return slices


def resolve_stage4_next(project_root: Path) -> str | None:
    done = set(completed_stage4_slices_ordered(project_root))
    for sid, deps in parse_plan_slices(project_root):
        if sid not in done and all(dep in done for dep in deps):
            return sid
    return None


def _report_path(project_root: Path, stage: str) -> Path:
    if stage in ("5a", "5b"):
        return project_root / "docs" / "trim" / "TRIM-REPORT.md"
    return project_root / "docs" / "followup" / "FOLLOWUP-PLAN.md"


def parse_report_findings(project_root: Path, stage: str) -> tuple[list[str], dict[str, str]]:
    path = _report_path(project_root, stage)
    if not path.is_file():
        return [], {}
    findings: list[str] = []
    tied_to: dict[str, str] = {}
    current = ""
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        head = FINDING_HEADING_RE.match(line)
        if head:
            current = head.group(1)
            findings.append(current)
            continue
        tied = TIED_TO_RE.match(line) if current.startswith("TT-") else None
        t_match = T_ID_RE.search(tied.group(1)) if tied else None
        if t_match:
            tied_to[current] = t_match.group(1)
    return findings, tied_to


def applied_finding_ids(ctx: ProjectContext, stage: str, tied_to: dict[str, str]) -> set[str]:
    prefix = "trim:" if stage == "5b" else "followup:"
    scope = ["--", ctx.project_rel] if ctx.project_rel else []
    proc = run_git(ctx.repo_root, "log", "--format=%s", *scope, check=False)
    if proc.returncode != 0:
        return set()
    applied = {
        fid
        for subj in proc.stdout.splitlines()
        if subj.strip().startswith(prefix)
        for fid in FINDING_ID_RE.findall(subj)
    }
    applied.update(tt_id for tt_id, t_id in tied_to.items() if t_id in applied)
    return applied


def remaining_approved_ids(ctx: ProjectContext, stage: str, state: dict) -> list[str]:
    approved = list(state.get("approved_ids") or [])
    if not approved:
        return []
    report_order, tied_to = parse_report_findings(ctx.project_root, stage)
    applied = applied_finding_ids(ctx, stage, tied_to)
    blocked = set((state.get("blocked_ids") or {}).keys())
    approved_set = set(approved)
    ordered = [fid for fid in report_order if fid in approved_set]
    ordered.extend(fid for fid in approved if fid not in ordered)
    return [fid for fid in ordered if fid not in applied and fid not in blocked]


def resolve_next_work_unit(ctx: ProjectContext, stage: str, state: dict) -> tuple[str | None, Path]:
    prompt_path = ctx.prompt_dir / STAGE_PROMPTS[stage]
    if stage == "4":
        return resolve_stage4_next(ctx.project_root), prompt_path
    if stage == "5a":
        return "trim-review", prompt_path
    if stage == "6a":
        return "followup-review", prompt_path
    remaining = remaining_approved_ids(ctx, stage, state)
    return (remaining[0] if remaining else None), prompt_path


def report_has_gate_report(project_root: Path, stage: str) -> bool:
    path = _report_path(project_root, stage)
    if not path.is_file():
        return False
    return bool(GATE_REPORT_RE.search(path.read_text(encoding="utf-8", errors="replace")))


def is_close_out_committed(ctx: ProjectContext, stage: str) -> bool:
    expected = CLOSE_OUT_SUBJECTS.get(stage)
    if not expected:
        return False
    scope = ["--", ctx.project_rel] if ctx.project_rel else []
    proc = run_git(ctx.repo_root, "log", "-n", "1", "--format=%s", *scope, check=False)
    return proc.returncode == 0 and proc.stdout.strip() == expected
