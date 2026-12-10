from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re

from harness.state import ProjectContext, run_git

ALWAYS_PROTECTED_FILES = ("docs/KICKOFF/BRAINSTORM.md", "docs/KICKOFF/HANDOFF.md")
STAGE4_LOG_GUARDED = ("docs/KICKOFF/PLAN.md", "docs/KICKOFF/DESIGN.md")
STAGE4_LOG_TYPES = frozenset({"PLAN_CHANGE", "DEVIATION", "SPIKE"})
STAGE5A_CLOSEOUT_FILES = frozenset({"docs/ENGINEERING_LOG.md", "docs/CLOSE-OUT.md", "README.md"})
STAGE5B_FORBIDDEN = frozenset({"SPEC.md", "docs/KICKOFF/DESIGN.md", "docs/KICKOFF/PLAN.md"})
STAGE6A_CLOSEOUT_FILES = frozenset({"docs/ENGINEERING_LOG.md", "docs/CLOSE-OUT.md"})
LOG_REQUIRED_FIELDS = ("Date", "Stage", "Type", "What", "Why", "Basis", "Evidence", "Traces", "Status")
LOG_HEADER_PATTERNS = (
    ("title", re.compile(r"^# Engineering log:\s+\S+.*$")),
    ("Opened", re.compile(r"^Opened:\s+(\d{4}-\d{2}-\d{2})\s*$")),
    ("SPEC version", re.compile(r"^SPEC version:\s+\S+.*$")),
    ("Lock", re.compile(r"^Lock:\s+\S+.*$")),
    ("Standard", re.compile(r"^Standard:\s+\S+.*$")),
)
PROPOSAL_STATUSES = frozenset({"open", "accepted", "rejected"})
SUPERSEDED_RE = re.compile(r"^superseded by L-\d{3,}$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PLACEHOLDER_RE = re.compile(r"^(?:tbd|todo|n/a|none|-|–|—|\.{3}|…|\{.*\})$", re.I)
TRACE_ID_RE = re.compile(r"\b(?:R|RD|D|SP|S|L)-\d{3}\b")
SCHEMA_TOKEN_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")


@dataclass(frozen=True)
class LogSchema:
    stages: frozenset[str]
    types: frozenset[str]
    bases: frozenset[str]


@dataclass(frozen=True)
class LogEntry:
    lid: str
    heading: str
    fields: dict[str, str]
    immutable_lines: tuple[str, ...]


def _parse_porcelain_paths(output: str) -> list[str]:
    raw_items = [
        part.strip().strip('"').replace("\\", "/").rstrip("/")
        for line in output.splitlines()
        if len(line) >= 4
        for part in (line[3:].split(" -> ") if " -> " in line[3:] else [line[3:]])
    ]
    return [item for item in raw_items if item]


def _is_harness_path(rel_path: str) -> bool:
    return rel_path == ".harness" or rel_path.startswith(".harness/")


def _strip_prefix(path: str, prefix: str) -> str | None:
    if not prefix:
        return path
    return path[len(prefix):] if path.startswith(prefix) else None


def _prompt_rel_in_project(ctx: ProjectContext) -> str | None:
    try:
        rel = ctx.prompt_dir.relative_to(ctx.project_root).as_posix()
    except ValueError:
        return None
    return rel if rel and rel != "." else None


def _external_prompt_paths(ctx: ProjectContext) -> list[str]:
    if _prompt_rel_in_project(ctx) is not None:
        return []
    try:
        prompt_repo_rel = ctx.prompt_dir.relative_to(ctx.repo_root).as_posix()
    except ValueError:
        return []
    if not prompt_repo_rel or prompt_repo_rel == ".":
        return []
    out = run_git(ctx.repo_root, "-c", "core.quotepath=false", "status", "--porcelain", "-uall", "--", prompt_repo_rel).stdout
    return _parse_porcelain_paths(out)


def list_changed_paths(ctx: ProjectContext) -> tuple[list[str], list[str]]:
    scope = ["--", ctx.project_rel] if ctx.project_rel else []
    status_out = run_git(ctx.repo_root, "-c", "core.quotepath=false", "status", "--porcelain", "-uall", *scope).stdout
    project_paths: list[str] = []
    for raw_path in _parse_porcelain_paths(status_out):
        rel = _strip_prefix(raw_path, ctx.project_rel_prefix)
        if rel and not _is_harness_path(rel) and rel not in project_paths:
            project_paths.append(rel)
    return project_paths, _external_prompt_paths(ctx)


def _is_preflight_exempt(rel_path: str, stage: str) -> bool:
    if _is_harness_path(rel_path):
        return True
    if stage == "5b":
        return rel_path.startswith("docs/trim/") or rel_path == "docs/ENGINEERING_LOG.md"
    if stage == "6b":
        return rel_path.startswith("docs/followup/") or rel_path == "docs/ENGINEERING_LOG.md"
    return False


def check_preflight(ctx: ProjectContext, stage: str) -> list[str]:
    if stage not in ("4", "5b", "6b"):
        return []
    project_paths, _ = list_changed_paths(ctx)
    return [path for path in project_paths if not _is_preflight_exempt(path, stage)]


def _parse_log_entry_types(text: str) -> dict[str, str]:
    entries: dict[str, str] = {}
    current = ""
    for line in text.splitlines():
        head_match = re.match(r"^##\s+(L-\d+)\b", line)
        if head_match:
            current = head_match.group(1)
            entries[current] = ""
            continue
        if current and line.startswith("Type:"):
            entries[current] = line.split(":", 1)[1].strip()
    return entries


def _has_stage4_design_log_entry(ctx: ProjectContext) -> bool:
    log_file = ctx.project_root / "docs" / "ENGINEERING_LOG.md"
    if not log_file.is_file():
        return False
    curr_types = _parse_log_entry_types(log_file.read_text(encoding="utf-8", errors="replace"))
    head_proc = run_git(ctx.repo_root, "show", f"HEAD:{ctx.project_rel_prefix}docs/ENGINEERING_LOG.md", check=False)
    head_types = _parse_log_entry_types(head_proc.stdout) if head_proc.returncode == 0 else {}
    return any(lid not in head_types and etype in STAGE4_LOG_TYPES for lid, etype in curr_types.items())


def _is_protected_prompt_or_kickoff(path: str, prompt_rel: str | None) -> str | None:
    if path == "prompts" or path.startswith("prompts/"):
        return f"R-001: protected prompt directory path: {path}"
    if prompt_rel and (path == prompt_rel or path.startswith(f"{prompt_rel}/")):
        return f"R-001: protected prompt directory path: {path}"
    if path in ALWAYS_PROTECTED_FILES:
        return f"R-001: protected file: {path}"
    return None


def _check_single_path(path: str, stage: str, close_out: bool, prompt_rel: str | None, has_log_entry: bool) -> str | None:
    protected = _is_protected_prompt_or_kickoff(path, prompt_rel)
    if protected:
        return protected
    if stage == "4":
        if path == "SPEC.md":
            return f"R-001: protected file in Stage 4: {path}"
        if path in STAGE4_LOG_GUARDED and not has_log_entry:
            return f"R-001: {path} modified without a new PLAN_CHANGE, DEVIATION, or SPIKE entry in docs/ENGINEERING_LOG.md since HEAD"
        return None
    if stage == "5a":
        if path.startswith("docs/trim/") or (close_out and path in STAGE5A_CLOSEOUT_FILES):
            return None
        return f"TR1: path outside Stage 5a write boundary: {path}"
    if stage == "5b":
        return f"R-001: protected file in Stage 5b: {path}" if path in STAGE5B_FORBIDDEN else None
    if stage == "6a":
        if path.startswith("docs/followup/") or (close_out and path in STAGE6A_CLOSEOUT_FILES):
            return None
        return f"FR1: path outside Stage 6a write boundary: {path}"
    return None


def check_write_boundary(ctx: ProjectContext, stage: str, close_out: bool) -> list[str]:
    project_paths, external_prompt_paths = list_changed_paths(ctx)
    violations = [f"R-001: protected prompt directory path: {path}" for path in external_prompt_paths]
    prompt_rel = _prompt_rel_in_project(ctx)
    needs_log = stage == "4" and any(path in STAGE4_LOG_GUARDED for path in project_paths)
    has_log_entry = _has_stage4_design_log_entry(ctx) if needs_log else False
    for path in project_paths:
        err = _check_single_path(path, stage, close_out, prompt_rel, has_log_entry)
        if err:
            violations.append(err)
    return violations
