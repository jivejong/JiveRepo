import errno
import os
import shutil
import sys
import unicodedata
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, ConfigDict, ValidationError

from file_cleanup.config import LOGS_DIR
from file_cleanup.planner import PlanRow


class UndoLogEntry(BaseModel):
    model_config = ConfigDict(frozen=True)

    run_id: str
    timestamp: str
    src_path: str
    dst_path: str
    action: str
    reason: str


def resolve_collision_path(target_path: Path, existing_paths: Iterable[Path]) -> Path:
    taken = {fold_name(path.name) for path in existing_paths}
    candidate, number = target_path, 0
    while fold_name(candidate.name) in taken:
        number += 1
        candidate = target_path.with_name(f"{target_path.stem}_{number}{target_path.suffix}")
    return candidate


def fold_name(name: str) -> str:
    # Windows and macOS treat names that differ only in case or accent encoding as one file.
    return unicodedata.normalize("NFC", name).casefold()


def move_file(source: Path, target: Path) -> None:
    """Move to a path the caller has checked is free."""
    try:
        # Not shutil.move: it answers any failed rename, such as a locked file, with a copy.
        os.rename(source, target)
    except OSError as error:
        if error.errno != errno.EXDEV:
            raise
        shutil.move(source, target)


def apply_plan(
    moves: tuple[PlanRow, ...], destination: Path, run_id: str
) -> tuple[UndoLogEntry, ...]:
    entries = []
    # Opened before the first move, so an unwritable log stops the run with nothing moved.
    with undo_log_path(destination).open("a", encoding="utf-8") as log:
        for row in moves:
            source, folder = Path(row.src_path), destination / row.target_folder
            try:
                folder.mkdir(parents=True, exist_ok=True)
                target = resolve_collision_path(folder / source.name, folder.iterdir())
                move_file(source, target)
            except OSError as error:
                print(f"warning: not moved: {source}: {error}", file=sys.stderr)
                continue
            entry = UndoLogEntry(
                run_id=run_id,
                timestamp=datetime.now(timezone.utc).isoformat(),
                src_path=str(source),
                dst_path=str(target),
                action=row.action,
                reason=row.reason,
            )
            log.write(entry.model_dump_json() + "\n")
            log.flush()
            entries.append(entry)
    return tuple(entries)


def undo_log_path(destination: Path) -> Path:
    return destination / LOGS_DIR / "undo.jsonl"


def load_run(log_path: Path, run_id: str | None) -> tuple[UndoLogEntry, ...]:
    """Return one run's entries: the named run, or else the last one in the log."""
    entries = []
    # Not splitlines(): file names may hold characters it treats as line breaks.
    for number, line in enumerate(log_path.read_text(encoding="utf-8").split("\n"), start=1):
        if not line:
            continue
        try:
            entries.append(UndoLogEntry.model_validate_json(line))
        except ValidationError:
            raise ValueError(f"{log_path} line {number} is not an undo log entry") from None
    wanted = run_id or (entries[-1].run_id if entries else None)
    selected = tuple(entry for entry in entries if entry.run_id == wanted)
    if not selected:
        raise ValueError(f"{log_path} has no moves for run {wanted}")
    return selected


def undo_moves(entries: tuple[UndoLogEntry, ...]) -> tuple[Path, ...]:
    restored = []
    for entry in reversed(entries):
        source, target = Path(entry.src_path), Path(entry.dst_path)
        try:
            if os.path.lexists(source):
                raise FileExistsError(f"a file is already at {source}")
            source.parent.mkdir(parents=True, exist_ok=True)
            move_file(target, source)
        except OSError as error:
            print(f"warning: not restored: {target}: {error}", file=sys.stderr)
            continue
        restored.append(source)
    return tuple(restored)
