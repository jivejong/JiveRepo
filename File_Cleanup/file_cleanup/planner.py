import csv
from collections.abc import Mapping
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from file_cleanup.scanner import FileRecord
from file_cleanup.validator import FileDecision

UNCLASSIFIED = FileDecision(
    action="keep", target_folder="", confidence=0.0, reason="not classified yet"
)


@dataclass(frozen=True)
class PlanRow:
    src_path: str
    action: str
    target_folder: str
    confidence: float
    reason: str
    extraction_tier: str


def build_plan(
    records: tuple[FileRecord, ...], decisions: Mapping[str, FileDecision]
) -> tuple[PlanRow, ...]:
    return tuple(
        PlanRow(
            src_path=record.src_path,
            extraction_tier=record.extraction_tier,
            **decisions.get(record.src_path, UNCLASSIFIED).model_dump(),
        )
        for record in records
    )


def write_plan(rows: tuple[PlanRow, ...], destination: Path, run_id: str) -> Path:
    plan_path = destination / "_logs" / f"plan_{run_id}.csv"
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    # The BOM makes Excel read non-ASCII file names correctly.
    with plan_path.open("w", newline="", encoding="utf-8-sig") as plan_file:
        writer = csv.DictWriter(plan_file, fieldnames=[field.name for field in fields(PlanRow)])
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)
    return plan_path


def planned_moves(rows: tuple[PlanRow, ...], destination: Path) -> tuple[PlanRow, ...]:
    return tuple(
        row
        for row in rows
        if row.action != "keep" and Path(row.src_path).parent != destination / row.target_folder
    )
