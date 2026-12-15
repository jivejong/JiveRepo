"""What `make dev-reset` deletes from data/ once the stack is down.

Python rather than `find` and `rm`: with no sh on PATH, make runs recipes in cmd.exe, where
`find` is a different program and `rm` does not exist.
"""

import shutil
from pathlib import Path


def reset(data_root: Path) -> None:
    """Delete every file under raw/ except the sample-* partition, the directories that leaves
    empty, the quarantine and the warehouse."""
    raw = data_root / "raw"
    # Reverse order visits what a directory holds before the directory itself.
    for path in sorted(raw.rglob("*"), reverse=True):
        if path.is_file():
            if not path.name.startswith("sample-"):
                path.unlink()
        elif not any(path.iterdir()):
            path.rmdir()
    if raw.is_dir() and not any(raw.iterdir()):
        raw.rmdir()
    if (data_root / "quarantine").exists():
        shutil.rmtree(data_root / "quarantine")
    (data_root / "warehouse.duckdb").unlink(missing_ok=True)


if __name__ == "__main__":
    reset(Path("data"))
