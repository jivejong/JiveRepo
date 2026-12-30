import os
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from file_cleanup.config import LOGS_DIR, RunConfig

# The tool's own folders; only reachable when source and destination are the same folder.
OWN_FOLDERS = (LOGS_DIR,"_Quarantine", "_Duplicates", "_Review")


@dataclass(frozen=True)
class FileRecord:
    src_path: str
    size_bytes: int
    extension: str
    modified_at: str
    sha256: str | None = None
    extraction_tier: str = "none"
    snippet: str = ""
    snippet_chars: int | None = None


def scan(config: RunConfig) -> tuple[FileRecord, ...]:
    return tuple(read_record(path) for path in find_files(config))


def find_files(config: RunConfig) -> Iterator[Path]:
    for folder, subfolders, names in os.walk(config.source, onerror=raise_walk_error):
        subfolders[:] = sorted(
            name for name in subfolders if is_scanned_folder(Path(folder, name), config)
        )
        for name in sorted(names):
            path = Path(folder, name)
            if not is_link(path):
                yield path


def is_scanned_folder(path: Path, config: RunConfig) -> bool:
    if path.name.startswith(".") or path.name in config.ignore_dirs:
        return False
    if path == config.destination or path in (config.destination / name for name in OWN_FOLDERS):
        return False
    return not is_link(path)


def is_link(path: Path) -> bool:
    # Resolving catches Windows junctions too, which is_symlink() misses.
    return path.resolve() != path


def raise_walk_error(error: OSError) -> None:
    # os.walk otherwise drops unreadable folders silently.
    raise error


def read_record(path: Path) -> FileRecord:
    status = path.stat()
    return FileRecord(
        src_path=str(path),
        size_bytes=status.st_size,
        extension=path.suffix.lower(),
        modified_at=datetime.fromtimestamp(status.st_mtime, tz=timezone.utc).isoformat(),
    )
