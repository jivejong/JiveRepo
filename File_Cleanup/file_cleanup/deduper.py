from collections import Counter
from pathlib import Path

from file_cleanup.scanner import FileRecord
from file_cleanup.validator import FileDecision

Duplicate = tuple[FileRecord, FileDecision]


def find_size_collisions(records: tuple[FileRecord, ...]) -> tuple[FileRecord, ...]:
    sizes = Counter(record.size_bytes for record in records)
    return tuple(record for record in records if sizes[record.size_bytes] > 1)


def partition_duplicates(
    records: tuple[FileRecord, ...],
) -> tuple[tuple[FileRecord, ...], tuple[Duplicate, ...]]:
    primaries: dict[str, FileRecord] = {}
    for record in sorted(records, key=primary_order):
        if record.sha256 is not None:
            primaries.setdefault(record.sha256, record)
    kept, duplicates = [], []
    for record in records:
        primary = primaries.get(record.sha256, record)
        if primary == record:
            kept.append(record)
        else:
            duplicates.append((record, duplicate_decision(primary)))
    return tuple(kept), tuple(duplicates)


def primary_order(record: FileRecord) -> tuple[str, str]:
    return record.modified_at, Path(record.src_path).as_posix()


def duplicate_decision(primary: FileRecord) -> FileDecision:
    return FileDecision(
        action="move",
        target_folder="_Duplicates",
        confidence=1.0,
        reason=f"exact duplicate of {primary.src_path}",
    )
