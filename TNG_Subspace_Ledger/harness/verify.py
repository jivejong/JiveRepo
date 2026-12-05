"""Black-box verification harness for the Quadrant Subspace Ledger."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from google.api_core.exceptions import GoogleAPIError
from google.auth.exceptions import GoogleAuthError
from google.cloud import bigquery

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PSQL = ["exec", "-T", "postgres", "psql", "-U", "subspace", "-d", "subspace", "-v", "ON_ERROR_STOP=1", "-At", "-c"]
BRONZE_TABLES_BY_REQUIREMENT = {
    "R-001": {
        "ferengi_logs",
        "federation_logs",
        "cardassian_logs",
        "klingon_logs",
        "romulan_logs",
        "vulcan_logs",
    },
    "R-005": {"idempotency_keys"},
    "R-006": {"audit_events"},
    "R-011": {"borg_watermarks"},
}
# Rolled back, so the check proves the constraint without leaving an audit entry.
INSERT_DELETE_AUDIT_SQL = """
BEGIN;
INSERT INTO bronze.audit_events (faction, entity_id, action, record_version, trace_id, diff_jsonb)
VALUES ('FERENGI', 'infra-check', 'DELETE', 1, 'infra-check', '{}');
ROLLBACK;
"""
REQUIRED_VARIABLES = ("GCP_PROJECT_ID", "GOOGLE_APPLICATION_CREDENTIALS", "BQ_DATASET_SILVER", "BQ_DATASET_GOLD")


def expect(requirement: str, passed: bool, description: str) -> None:
    print(f"{requirement} {'ok  ' if passed else 'FAIL'} {description}")
    if not passed:
        sys.exit(1)


def run_compose(arguments: list[str]) -> str:
    completed = subprocess.run(["docker", "compose", *arguments], cwd=PROJECT_ROOT, capture_output=True, text=True)
    if completed.returncode != 0:
        sys.exit(f"docker compose {' '.join(arguments)}: {completed.stderr.strip()}")
    return completed.stdout


def query_postgres(sql: str) -> set[str]:
    return set(run_compose([*PSQL, sql]).split())


def check_postgres() -> None:
    run_compose(["up", "-d", "--wait", "postgres"])
    expect("R-014", query_postgres("SELECT 1") == {"1"}, "Postgres answers SELECT 1")
    tables = query_postgres("SELECT tablename FROM pg_tables WHERE schemaname = 'bronze'")
    for requirement, expected in BRONZE_TABLES_BY_REQUIREMENT.items():
        absent = sorted(expected - tables)
        expect(requirement, not absent, f"bronze tables {', '.join(absent or sorted(expected))}")
    inserted = "INSERT 0 1" in run_compose([*PSQL, INSERT_DELETE_AUDIT_SQL])
    expect("R-006", inserted, "bronze.audit_events accepts action DELETE")
    indexes = query_postgres("SELECT indexname FROM pg_indexes WHERE schemaname = 'bronze'")
    expect("R-006", "idx_audit_events_occurred" in indexes, "index idx_audit_events_occurred")


def check_bigquery() -> None:
    missing = [name for name in REQUIRED_VARIABLES if not os.environ.get(name)]
    if missing:
        sys.exit(f"environment variables not set: {', '.join(missing)}")
    project = os.environ["GCP_PROJECT_ID"]
    silver = os.environ["BQ_DATASET_SILVER"]
    gold = os.environ["BQ_DATASET_GOLD"]
    expected_objects = (
        ("R-011", f"{silver}.staging_batch", "TABLE"),
        ("R-011", f"{silver}.unified_logs", "TABLE"),
        ("R-012", f"{gold}.faction_severity_summary", "VIEW"),
        ("R-012", f"{gold}.assimilation_overview", "VIEW"),
    )
    try:
        client = bigquery.Client(project=project)
        for requirement, name, kind in expected_objects:
            found = client.get_table(f"{project}.{name}").table_type
            expect(requirement, found == kind, f"BigQuery {kind} {name}")
    except (GoogleAPIError, GoogleAuthError) as error:
        sys.exit(f"BigQuery project {project}: {error}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-infra", action="store_true", required=True, help="verify Postgres and BigQuery objects")
    parser.parse_args()
    check_postgres()
    check_bigquery()


if __name__ == "__main__":
    main()
