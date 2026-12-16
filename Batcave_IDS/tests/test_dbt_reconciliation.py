"""R-043: mart_reconciliation emits 19 ordered rows matching the committed sample."""

import json
import shutil
import subprocess
from pathlib import Path

import duckdb

REPO_ROOT = Path(__file__).resolve().parents[1]

EXPECTED_SAMPLE_RECONCILIATION = [
    (1, "requests sent by simulator (attack_runs)", 160),
    (2, "request events landed (distinct kafka offsets)", 170),
    (3, "request events after dedupe on event_id", 165),
    (4, "  of which duplicate copies removed", 5),
    (5, "request events quarantined", 5),
    (6, "  quarantined: null path", 0),
    (7, "  quarantined: future received_at", 5),
    (8, "request events analysed (clean)", 160),
    (9, "events with invalid JSON body", 0),
    (10, "events with null source_ip", 2),
    (11, "events with negative response_time_ms (raw)", 5),
    (12, "  ...after dedupe", 5),
    (13, "events with drifted schema_version", 57),
    (14, "late arrivals (raw)", 3),
    (15, "  ...after dedupe and quarantine", 3),
    (16, "attempt events landed", 166),
    (17, "attempts_made (sum over attack_runs)", 166),
    (18, "attack_run rows", 12),
    (19, "sessions with observed features", 12),
]


def _stage_sample_project(tmp_path: Path) -> Path:
    src_raw = REPO_ROOT / "data" / "raw"
    for sample_file in src_raw.rglob("sample-*.parquet"):
        dest = tmp_path / "data" / "raw" / sample_file.relative_to(src_raw)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sample_file, dest)

    db_path = tmp_path / "sample.duckdb"
    (tmp_path / "profiles.yml").write_text(
        "batcave_ids:\n"
        "  target: dev\n"
        "  outputs:\n"
        "    dev:\n"
        "      type: duckdb\n"
        f"      path: {db_path.as_posix()}\n"
        "      threads: 4\n"
        "      settings:\n"
        '        TimeZone: "UTC"\n',
        encoding="utf-8",
    )
    return db_path


def test_mart_reconciliation_matches_committed_sample(tmp_path):
    db_path = _stage_sample_project(tmp_path)
    dbt_exe = shutil.which("dbt")
    assert dbt_exe is not None, "dbt executable not found on PATH"

    vars_arg = json.dumps({"data_root": (tmp_path / "data").as_posix()})
    subprocess.run(
        [
            dbt_exe,
            "run",
            "--select",
            "+mart_reconciliation",
            "--profiles-dir",
            str(tmp_path),
            "--target-path",
            str(tmp_path / "target"),
            "--log-path",
            str(tmp_path / "logs"),
            "--vars",
            vars_arg,
        ],
        cwd=REPO_ROOT / "transform",
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )

    con = duckdb.connect(str(db_path), read_only=True)
    try:
        rows = con.execute(
            "select ord, metric, value from mart_reconciliation order by ord"
        ).fetchall()
    finally:
        con.close()
    assert rows == EXPECTED_SAMPLE_RECONCILIATION
