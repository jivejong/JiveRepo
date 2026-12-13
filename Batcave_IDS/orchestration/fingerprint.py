"""The digest of the landing zone that Dagster's source asset and sensor compare.

Its own module, with no Dagster or dbt imports, so it can be tested without a
compiled dbt project.
"""

import hashlib
import json
from pathlib import Path


def raw_dir_fingerprint(raw_dir: Path) -> str:
    """Digest over every landed Parquet file's (path, size, mtime). The same
    files give the same digest in any process, so a restart doesn't make
    unchanged data look new."""
    if not raw_dir.exists():
        return "empty"
    listing = sorted(
        (p.relative_to(raw_dir).as_posix(), p.stat().st_size, p.stat().st_mtime_ns)
        for p in raw_dir.rglob("*.parquet")
    )
    return hashlib.sha256(json.dumps(listing).encode("utf-8")).hexdigest()
