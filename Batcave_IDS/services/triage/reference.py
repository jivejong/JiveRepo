"""Builds the baseline's fixed villain reference profiles (`make baseline-reference`).

The baseline matches a session against per-villain centroids (services/triage/
baseline.py). Those must never be built from a session they will be scored on, so
three groups are left out:

- console sessions, which are human-paced (docs/08)
- every session that already has a triage prediction
- the committed sample partition, which is what a clean clone triages

The session ids used are written into the file, and `make triage` skips them, so
the reference and the evaluation stay disjoint afterwards too.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import duckdb

from services.triage.baseline import REFERENCE_PATH, build_reference_profiles


def sample_session_ids(data_root: Path) -> set[str]:
    files = [p.as_posix() for p in (data_root / "raw" / "attack_run").rglob("sample-*.parquet")]
    if not files:
        return set()
    rows = duckdb.execute(
        "select distinct session_id from read_parquet(?, union_by_name = true)", [files]
    ).fetchall()
    return {row[0] for row in rows}


def predicted_session_ids(con: duckdb.DuckDBPyConnection) -> set[str]:
    rows = con.execute("select distinct session_id from raw_triage_predictions").fetchall()
    return {row[0] for row in rows}


def build(con: duckdb.DuckDBPyConnection, data_root: Path) -> dict:
    excluded = predicted_session_ids(con) | sample_session_ids(data_root)
    profiles = build_reference_profiles(con, excluded)
    villains = dict(con.execute("select session_id, villain_slug from fct_attack_runs").fetchall())
    counts = Counter(villains[session_id] for session_id in profiles["session_ids"])
    roster = {row[0] for row in con.execute("select villain_slug from dim_villains").fetchall()}
    if missing := roster - counts.keys():
        raise SystemExit(f"no reference sessions left for {sorted(missing)} - run a larger corpus")
    return {
        "built_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "sessions_per_villain": dict(sorted(counts.items())),
        "stats": profiles["stats"],
        "centroids": dict(sorted(profiles["centroids"].items())),
        "session_ids": profiles["session_ids"],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--warehouse", type=Path, default=Path("data/warehouse.duckdb"))
    ap.add_argument("--data-root", type=Path, default=Path("data"))
    ap.add_argument("--out", type=Path, default=REFERENCE_PATH)
    args = ap.parse_args()
    if not args.warehouse.exists():
        raise SystemExit(f"no warehouse at {args.warehouse} - run `make transform` first")

    con = duckdb.connect(str(args.warehouse), read_only=True)
    try:
        profiles = build(con, args.data_root)
    finally:
        con.close()
    args.out.write_text(json.dumps(profiles, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {args.out}: {len(profiles['session_ids'])} sessions")
    print(profiles["sessions_per_villain"])


if __name__ == "__main__":
    main()
