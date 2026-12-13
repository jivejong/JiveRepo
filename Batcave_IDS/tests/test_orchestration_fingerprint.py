"""The Dagster sensor's digest of the landing zone must mean the same thing in
every process, or a restart makes unchanged data look new."""

import os
import subprocess
import sys
from pathlib import Path

from orchestration.fingerprint import raw_dir_fingerprint

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_the_same_files_give_the_same_digest_in_another_process(tmp_path):
    part = tmp_path / "request" / "dt=2026-01-01" / "part-1.parquet"
    part.parent.mkdir(parents=True)
    part.write_bytes(b"rows")
    digest = raw_dir_fingerprint(tmp_path)
    assert raw_dir_fingerprint(tmp_path) == digest

    code = (
        "import sys; from pathlib import Path; "
        "from orchestration.fingerprint import raw_dir_fingerprint; "
        "print(raw_dir_fingerprint(Path(sys.argv[1])))"
    )
    # A different hash seed, which is what changed hash() between processes.
    out = subprocess.run(
        [sys.executable, "-c", code, str(tmp_path)],
        cwd=REPO_ROOT,
        env={**os.environ, "PYTHONHASHSEED": "12345"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert out.stdout.strip() == digest


def test_the_digest_changes_when_a_file_is_added(tmp_path):
    (tmp_path / "part-1.parquet").write_bytes(b"rows")
    before = raw_dir_fingerprint(tmp_path)
    (tmp_path / "part-2.parquet").write_bytes(b"rows")
    assert raw_dir_fingerprint(tmp_path) != before


def test_a_missing_landing_zone_has_a_fixed_digest(tmp_path):
    assert raw_dir_fingerprint(tmp_path / "nothing") == "empty"
