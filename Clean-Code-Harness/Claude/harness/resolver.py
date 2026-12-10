import re

from harness import gates

PLAN_PATH = "docs/KICKOFF/PLAN.md"
SLICE_ID = re.compile(r"\bS-\d{3}\b")
COMPLETING_TYPES = ("SLICE", "SPIKE")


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
