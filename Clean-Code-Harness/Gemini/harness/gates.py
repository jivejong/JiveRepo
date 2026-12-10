from dataclasses import dataclass
from datetime import date
import fnmatch
import os
from pathlib import Path
import re
import subprocess

from harness.state import ProjectContext, run_git

ALWAYS_PROTECTED_FILES = ("docs/KICKOFF/BRAINSTORM.md", "docs/KICKOFF/HANDOFF.md")
STAGE4_LOG_GUARDED = ("docs/KICKOFF/PLAN.md", "docs/KICKOFF/DESIGN.md")
STAGE4_LOG_TYPES = frozenset({"PLAN_CHANGE", "DEVIATION", "SPIKE"})
STAGE5A_CLOSEOUT_FILES = frozenset({"docs/ENGINEERING_LOG.md", "docs/CLOSE-OUT.md", "README.md"})
STAGE5B_FORBIDDEN = frozenset({"SPEC.md", "docs/KICKOFF/DESIGN.md", "docs/KICKOFF/PLAN.md"})
STAGE6A_CLOSEOUT_FILES = frozenset({"docs/ENGINEERING_LOG.md", "docs/CLOSE-OUT.md"})
B12_SOURCE_EXTENSIONS = frozenset({
    ".py", ".js", ".jsx", ".ts", ".tsx", ".cs", ".razor", ".java",
    ".go", ".rs", ".sh", ".c", ".cc", ".cpp", ".h", ".hpp", ".rb", ".kt", ".swift",
})
B12_EXCLUDED_DIRS = frozenset({
    "node_modules", "vendor", "bin", "obj", "dist", "build", "target",
    ".git", ".harness", "docs", "__pycache__", ".venv", "venv", ".pytest_cache",
})
B12_TEST_DIR_NAMES = frozenset({"tests", "test", "__tests__"})
B12_TEST_DIR_SUFFIXES = (".Tests", ".Test")
B12_TEST_FILE_GLOBS = ("test_*", "*_test.*", "*Tests.*", "*Test.*", "*.spec.*", "*.test.*")
B12_WARN_ONLY_STAGES = frozenset({"5a", "5b", "6a"})
B12_DEVIATION_RE = re.compile(r"\bB12\b")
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


def _flush_entry(entries: list[LogEntry], lid: str, heading: str, fields: dict[str, str], imm: list[str]) -> None:
    if lid:
        entries.append(LogEntry(lid, heading, fields, tuple(imm)))


def _parse_log_entries(text: str) -> tuple[list[str], list[LogEntry]]:
    header_lines: list[str] = []
    entries: list[LogEntry] = []
    cur_lid, cur_heading, cur_fields, cur_imm = "", "", {}, []
    for raw in text.splitlines():
        line = raw.strip()
        head_match = re.match(r"^##\s+(L-\d+)\b", line)
        if head_match:
            _flush_entry(entries, cur_lid, cur_heading, cur_fields, cur_imm)
            cur_lid, cur_heading, cur_fields, cur_imm = head_match.group(1), line, {}, [line]
            continue
        if not line:
            continue
        if not cur_lid:
            header_lines.append(line)
            continue
        field_match = re.match(r"^([A-Za-z]+):(.*)$", line)
        if field_match:
            cur_fields[field_match.group(1)] = field_match.group(2).strip()
        if not line.startswith("Status:"):
            cur_imm.append(line)
    _flush_entry(entries, cur_lid, cur_heading, cur_fields, cur_imm)
    return header_lines, entries


def _has_stage4_design_log_entry(ctx: ProjectContext) -> bool:
    log_file = ctx.project_root / "docs" / "ENGINEERING_LOG.md"
    if not log_file.is_file():
        return False
    _, curr_entries = _parse_log_entries(log_file.read_text(encoding="utf-8", errors="replace"))
    head_proc = run_git(ctx.repo_root, "show", f"HEAD:{ctx.project_rel_prefix}docs/ENGINEERING_LOG.md", check=False)
    head_ids = {e.lid for e in _parse_log_entries(head_proc.stdout)[1]} if head_proc.returncode == 0 else set()
    return any(e.lid not in head_ids and e.fields.get("Type") in STAGE4_LOG_TYPES for e in curr_entries)


def _parse_schema_values(block: str, field: str, standard_path: Path) -> tuple[frozenset[str] | None, str | None]:
    line = next((ln.strip() for ln in block.splitlines() if ln.strip().startswith(f"{field}:")), "")
    if not line:
        return None, f"R-002: missing {field} line in <entry_schema> of {standard_path}"
    match = re.match(rf"^{field}:\s*\{{([^}}]+)\}}\s*$", line)
    if not match:
        return None, f"R-002: unparseable entry_schema line: {line}"
    tokens = re.split(r"\s*,\s*or\s+|\s*,\s*|\s+or\s+", match.group(1).strip())
    if not tokens or any(not SCHEMA_TOKEN_RE.match(tok) for tok in tokens):
        return None, f"R-002: unparseable entry_schema line: {line}"
    return frozenset(tokens), None


def _load_log_schema(prompt_dir: Path) -> tuple[LogSchema | None, list[str]]:
    standard_path = prompt_dir / "engineering-log-standard.md"
    if not standard_path.is_file():
        return None, [f"R-002: missing {standard_path}"]
    text = standard_path.read_text(encoding="utf-8", errors="replace")
    block_match = re.search(r"<entry_schema>(.*?)</entry_schema>", text, re.S)
    if not block_match:
        return None, [f"R-002: missing <entry_schema> in {standard_path}"]
    parsed: dict[str, frozenset[str]] = {}
    for field in ("Stage", "Type", "Basis"):
        values, err = _parse_schema_values(block_match.group(1), field, standard_path)
        if err or values is None:
            return None, [err or f"R-002: failed to parse {field} in {standard_path}"]
        parsed[field] = values
    return LogSchema(parsed["Stage"], parsed["Type"], parsed["Basis"]), []


def _parse_iso_date(value: str) -> date | None:
    if not ISO_DATE_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _count_sentences(value: str) -> int:
    cleaned = re.sub(r"`[^`]*`", "``", value).strip()
    if not cleaned:
        return 0
    ends = list(re.finditer(r'[.!?](?:\s+(?=[A-Z0-9"\'(`])|$)', cleaned))
    if not ends:
        return 1
    return len(ends) + (1 if ends[-1].end() < len(cleaned) else 0)


def _check_log_header(header_lines: list[str]) -> list[str]:
    if len(header_lines) < len(LOG_HEADER_PATTERNS):
        return ["R-002 rule 1: missing header lines in docs/ENGINEERING_LOG.md"]
    errors: list[str] = []
    for (name, pattern), line in zip(LOG_HEADER_PATTERNS, header_lines):
        match = pattern.match(line)
        if not match:
            errors.append(f"R-002 rule 1: invalid or missing {name} header line: {line}")
            continue
        if name == "Opened" and _parse_iso_date(match.group(1)) is None:
            errors.append(f"R-002 rule 1: invalid Opened date: {line}")
    return errors


def _check_entry_sequence_and_dates(entries: list[LogEntry]) -> list[str]:
    errors: list[str] = []
    prev_date: date | None = None
    for idx, entry in enumerate(entries, start=1):
        expected = f"L-{idx:03d}"
        if entry.lid != expected:
            errors.append(f"R-002 rule 2: {entry.lid}: expected sequential {expected}")
        date_str = entry.fields.get("Date", "")
        if not date_str:
            continue
        parsed = _parse_iso_date(date_str)
        if parsed is None:
            errors.append(f"R-002 rule 4: {entry.lid}: invalid ISO date '{date_str}'")
            continue
        if prev_date is not None and parsed < prev_date:
            errors.append(f"R-002 rule 4: {entry.lid}: date {parsed} precedes previous {prev_date}")
        prev_date = parsed
    return errors


def _is_valid_status(entry_type: str, status: str) -> bool:
    if entry_type == "PROPOSAL":
        return status in PROPOSAL_STATUSES
    return status == "active" or bool(SUPERSEDED_RE.match(status))


def _check_entry_fields(entry: LogEntry, schema: LogSchema) -> list[str]:
    errors: list[str] = []
    fields = entry.fields
    for name in LOG_REQUIRED_FIELDS:
        if name not in fields:
            errors.append(f"R-002 rule 3: {entry.lid}: missing field {name}")
            continue
        if name != "Evidence" and not fields[name]:
            errors.append(f"R-002 rule 3: {entry.lid}: empty field {name}")
    stage, etype, basis, status = (fields.get(k, "") for k in ("Stage", "Type", "Basis", "Status"))
    if stage and stage not in schema.stages:
        errors.append(f"R-002 rule 3: {entry.lid}: invalid Stage '{stage}'")
    if etype and etype not in schema.types:
        errors.append(f"R-002 rule 3: {entry.lid}: invalid Type '{etype}'")
    if basis and basis not in schema.bases:
        errors.append(f"R-002 rule 3: {entry.lid}: invalid Basis '{basis}'")
    if status and not _is_valid_status(etype, status):
        errors.append(f"R-002 rule 3: {entry.lid}: invalid Status '{status}' for Type '{etype}'")
    if basis == "SPECULATIVE" and etype != "PROPOSAL":
        errors.append(f"R-002 rule 5: {entry.lid}: SPECULATIVE basis only allowed on PROPOSAL")
    if "Evidence" in fields and (not fields["Evidence"] or PLACEHOLDER_RE.match(fields["Evidence"])):
        errors.append(f"R-002 rule 6: {entry.lid}: empty or placeholder Evidence")
    for name, value in fields.items():
        if _count_sentences(value) > 2:
            errors.append(f"R-002 rule 7: {entry.lid}: {name} exceeds 2 sentences")
    return errors


def _read_if_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _collect_known_trace_ids(project_root: Path, log_ids: set[str]) -> set[str]:
    known = set(log_ids)
    spec_path = project_root / "SPEC.md"
    if spec_path.is_file():
        known.update(re.findall(r'id=["\'](R-\d{3})["\']', _read_if_file(spec_path)))
    else:
        rd_text = _read_if_file(project_root / "docs" / "trim" / "REQUIREMENTS-DERIVED.md")
        known.update(re.findall(r"^\|\s*(RD-\d{3})\s*\|", rd_text, re.M))
    design_text = _read_if_file(project_root / "docs" / "KICKOFF" / "DESIGN.md")
    known.update(re.findall(r"^###\s+((?:D|SP)-\d{3})\b", design_text, re.M))
    plan_text = _read_if_file(project_root / "docs" / "KICKOFF" / "PLAN.md")
    known.update(re.findall(r"^\|\s*(S-\d{3})\s*\|", plan_text, re.M))
    known.update(re.findall(r"^##\s+(S-\d{3})\b", plan_text, re.M))
    return known


def _check_entry_traces(entry: LogEntry, index: int, known_ids: set[str]) -> list[str]:
    traces = entry.fields.get("Traces", "")
    if not traces:
        return []
    if traces.lower() == "none":
        if index == 0 and entry.fields.get("Type") == "CLOSE":
            return []
        return [f"R-002 rule 9: {entry.lid}: 'Traces: none' only allowed when first entry is CLOSE"]
    trace_ids = TRACE_ID_RE.findall(traces)
    if not trace_ids:
        return [f"R-002 rule 9: {entry.lid}: no valid trace IDs in '{traces}'"]
    return [f"R-002 rule 9: {entry.lid}: unresolved trace ID {tid}" for tid in trace_ids if tid not in known_ids]


def _check_head_immutability(curr_entries: list[LogEntry], head_entries: list[LogEntry]) -> list[str]:
    curr_by_id = {entry.lid: entry for entry in curr_entries}
    errors: list[str] = []
    for head_entry in head_entries:
        curr_entry = curr_by_id.get(head_entry.lid)
        if curr_entry is None:
            errors.append(f"R-002 rule 8: {head_entry.lid}: past entry missing compared to HEAD")
            continue
        if curr_entry.immutable_lines != head_entry.immutable_lines:
            errors.append(f"R-002 rule 8: {head_entry.lid}: past entry modified compared to HEAD")
    return errors


def check_engineering_log(ctx: ProjectContext) -> tuple[list[str], bool]:
    log_path = ctx.project_root / "docs" / "ENGINEERING_LOG.md"
    head_proc = run_git(ctx.repo_root, "show", f"HEAD:{ctx.project_rel_prefix}docs/ENGINEERING_LOG.md", check=False)
    head_text = head_proc.stdout if head_proc.returncode == 0 else None
    if not log_path.is_file() and head_text is None:
        return [], False
    schema, schema_errors = _load_log_schema(ctx.prompt_dir)
    if schema is None:
        return schema_errors, True
    if not log_path.is_file():
        _, head_entries = _parse_log_entries(head_text or "")
        errors = ["R-002 rule 1: missing docs/ENGINEERING_LOG.md"]
        errors.extend(f"R-002 rule 8: {e.lid}: past entry missing compared to HEAD" for e in head_entries)
        return errors, True
    header_lines, entries = _parse_log_entries(log_path.read_text(encoding="utf-8", errors="replace"))
    errors = _check_log_header(header_lines)
    errors.extend(_check_entry_sequence_and_dates(entries))
    known_ids = _collect_known_trace_ids(ctx.project_root, {e.lid for e in entries})
    for idx, entry in enumerate(entries):
        errors.extend(_check_entry_fields(entry, schema))
        errors.extend(_check_entry_traces(entry, idx, known_ids))
    if head_text is not None:
        _, head_entries = _parse_log_entries(head_text)
        errors.extend(_check_head_immutability(entries, head_entries))
    return errors, True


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


def check_path_write_boundary(ctx: ProjectContext, stage: str, close_out: bool, rel_path: str) -> str | None:
    if _is_harness_path(rel_path):
        return None
    prompt_rel = _prompt_rel_in_project(ctx)
    has_log = _has_stage4_design_log_entry(ctx) if stage == "4" and rel_path in STAGE4_LOG_GUARDED else False
    return _check_single_path(rel_path, stage, close_out, prompt_rel, has_log)


def _is_test_file(rel_path: Path) -> bool:
    for part in rel_path.parts[:-1]:
        if part in B12_TEST_DIR_NAMES or part.endswith(B12_TEST_DIR_SUFFIXES):
            return True
    return any(fnmatch.fnmatchcase(rel_path.name, pat) for pat in B12_TEST_FILE_GLOBS)


def _is_excluded_dir(dir_path: Path, name: str, harness_pkg: Path, harness_repo: Path, project_root: Path) -> bool:
    if name in B12_EXCLUDED_DIRS:
        return True
    if project_root == harness_repo:
        return False
    resolved = dir_path.resolve()
    return resolved == harness_repo or resolved == harness_pkg


def _collect_b12_files(root: Path) -> list[Path]:
    harness_pkg = Path(__file__).resolve().parent
    harness_repo = harness_pkg.parent
    files: list[Path] = []
    for current, dirnames, filenames in os.walk(root):
        cur_path = Path(current)
        dirnames[:] = [d for d in dirnames if not _is_excluded_dir(cur_path / d, d, harness_pkg, harness_repo, root)]
        files.extend(cur_path / f for f in filenames if Path(f).suffix.lower() in B12_SOURCE_EXTENSIONS)
    return files


def count_b12_lines(project_root: Path) -> tuple[int, int]:
    root = project_root.resolve()
    impl_lines, test_lines = 0, 0
    for fpath in _collect_b12_files(root):
        lines = sum(1 for ln in fpath.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip())
        if _is_test_file(fpath.relative_to(root)):
            test_lines += lines
        else:
            impl_lines += lines
    return impl_lines, test_lines


def _has_active_b12_deviation(ctx: ProjectContext) -> bool:
    log_path = ctx.project_root / "docs" / "ENGINEERING_LOG.md"
    if not log_path.is_file():
        return False
    _, entries = _parse_log_entries(log_path.read_text(encoding="utf-8", errors="replace"))
    return any(
        e.fields.get("Type") == "DEVIATION"
        and e.fields.get("Status") == "active"
        and B12_DEVIATION_RE.search(f"{e.fields.get('What', '')} {e.fields.get('Why', '')}")
        for e in entries
    )


def check_b12_ratio(ctx: ProjectContext, stage: str) -> tuple[list[str], list[str], str]:
    impl_lines, test_lines = count_b12_lines(ctx.project_root)
    if impl_lines == 0:
        over_cap = test_lines > 0
        ratio_text = "0.0% (0/0 lines)" if not over_cap else f"inf% ({test_lines}/0 lines)"
    else:
        over_cap = (test_lines * 100) > (impl_lines * 35)
        ratio_text = f"{(test_lines / impl_lines) * 100.0:.1f}% ({test_lines}/{impl_lines} lines)"
    if not over_cap:
        return [], [], ratio_text
    if stage in B12_WARN_ONLY_STAGES:
        return [], [f"WARNING: R-003 B12 test ratio {ratio_text} exceeds 35% (warn-only in stage {stage})"], ratio_text
    if _has_active_b12_deviation(ctx):
        return [], [f"WARNING: R-003 B12 test ratio {ratio_text} exceeds 35% (active B12 DEVIATION logged)"], ratio_text
    return [f"R-003 B12: test ratio {ratio_text} exceeds 35% cap"], [], ratio_text


def run_test_command(ctx: ProjectContext, stage: str, close_out: bool, test_cmd: str) -> str | None:
    if not test_cmd.strip():
        return None
    if stage in ("5a", "6a") and not close_out:
        return None
    proc = subprocess.run(
        test_cmd,
        shell=True,
        cwd=ctx.project_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode == 0:
        return None
    detail = (proc.stderr or proc.stdout).strip()
    suffix = f": {detail.splitlines()[-1]}" if detail else ""
    return f"R-012: test command failed (exit {proc.returncode}) `{test_cmd}`{suffix}"


def run_read_only_gates(
    ctx: ProjectContext, stage: str, state: dict, test_cmd_override: str | None = None
) -> tuple[list[str], list[str], str, bool]:
    close_out = bool(state.get("close_out"))
    violations = check_write_boundary(ctx, stage, close_out)
    log_errors, log_linted = check_engineering_log(ctx)
    b12_errors, b12_warnings, b12_ratio = check_b12_ratio(ctx, stage)
    violations.extend(log_errors)
    violations.extend(b12_errors)
    if not violations:
        test_cmd = test_cmd_override if test_cmd_override is not None else (state.get("test_cmd") or "")
        test_err = run_test_command(ctx, stage, close_out, test_cmd)
        if test_err:
            violations.append(test_err)
    return violations, b12_warnings, b12_ratio, log_linted
