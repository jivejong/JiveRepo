import re

from harness import gates

PLAN_PATH = "docs/KICKOFF/PLAN.md"
SLICE_ID = re.compile(r"\bS-\d{3}\b")
COMPLETING_TYPES = ("SLICE", "SPIKE")
REVIEW_UNITS = {"5a": "TRIM-REVIEW", "6a": "FOLLOWUP-REVIEW"}
PROMPT_FILES = {
    "4": "04-build.md", "5a": "05a-trim-review.md", "5b": "05b-trim-execute.md",
    "6a": "06a-followup-review.md", "6b": "06b-followup-execute.md",
}
REPORT_PATHS = {
    "5a": "docs/trim/TRIM-REPORT.md", "5b": "docs/trim/TRIM-REPORT.md",
    "6a": "docs/followup/FOLLOWUP-PLAN.md", "6b": "docs/followup/FOLLOWUP-PLAN.md",
}
COMMIT_PREFIXES = {"5b": "trim:", "6b": "followup:"}
TIED_TO = re.compile(r"^Tied to:(.*)$", re.MULTILINE)
TRIM_ID = re.compile(r"\bT-\d{3}\b")
FINDING_HEADING = re.compile(r"^### ((?:T|TT|TC|FU)-\d{3})\b", re.MULTILINE)
GATE_REPORT_HEADING = re.compile(r"^## .*Gate report", re.MULTILINE)


def _cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _plan_rows(plan_text):
    """(slice ID, title, depends IDs) per row of the first table whose header has Slice and Depends."""
    rows, header = [], None
    for line in plan_text.splitlines():
        cells = _cells(line) if line.startswith("|") else None
        if header is None:
            if cells and "Slice" in cells and "Depends" in cells:
                header = cells
        elif cells is None:
            break
        elif SLICE_ID.fullmatch(cells[0]):
            rows.append((cells[0], cells[1], SLICE_ID.findall(cells[header.index("Depends")])))
    return rows


def completed_slices(log_text):
    """S-IDs traced by an active SLICE or SPIKE entry (DC-06)."""
    return {
        slice_id
        for entry in gates.parse_log(log_text or "")[1]
        if entry.fields.get("Type") in COMPLETING_TYPES and entry.fields.get("Status") == "active"
        for slice_id in SLICE_ID.findall(entry.fields.get("Traces", ""))
    }


def next_slice(plan_text, log_text):
    """The first incomplete slice in table order whose Depends are complete, or None (DC-06)."""
    rows = _plan_rows(plan_text or "")
    done = completed_slices(log_text) | {slice_id for slice_id, title, _ in rows if title.startswith("Withdrawn")}
    for slice_id, _, depends in rows:
        if slice_id not in done and all(dependency in done for dependency in depends):
            return slice_id
    return None


def report_ids(report_text):
    """Finding IDs from the report's ### headings, in file order (DC-06)."""
    return FINDING_HEADING.findall(report_text or "")


def has_gate_report(report_text):
    return bool(GATE_REPORT_HEADING.search(report_text or ""))


def _tied_trim_id(report_text, finding_id):
    """The T-ID on the first Tied to line of the finding's report section, or None."""
    heading = re.search(rf"^### {re.escape(finding_id)}\b.*$", report_text or "", re.MULTILINE)
    if not heading:
        return None
    section = re.split(r"^#{2,3} ", report_text[heading.end():], maxsplit=1, flags=re.MULTILINE)[0]
    tied = TIED_TO.search(section)
    found = TRIM_ID.search(tied.group(1)) if tied else None
    return found.group() if found else None


def applied_commit(finding_id, stage, commits, report_text):
    """Short hash of the newest commit that applies the ID, or None; commits are (hash, subject), newest first (DC-06)."""
    mention = re.compile(rf"\b{re.escape(finding_id)}\b")
    for commit_hash, subject in commits:
        if subject.startswith(COMMIT_PREFIXES[stage]) and mention.search(subject):
            return commit_hash
    tied = _tied_trim_id(report_text, finding_id) if finding_id.startswith("TT-") else None
    return applied_commit(tied, stage, commits, report_text) if tied else None


def pending_units(stage, approved_ids, blocked_ids, report_text, commits):
    """Approved IDs that are neither applied nor blocked, in report order (DC-06)."""
    return [
        finding_id for finding_id in report_ids(report_text)
        if finding_id in approved_ids and finding_id not in blocked_ids
        and not applied_commit(finding_id, stage, commits, report_text)
    ]
