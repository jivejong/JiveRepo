"""Black-box verification harness for the Quadrant Subspace Ledger."""

import argparse
import os
import sys

from google.api_core.exceptions import GoogleAPIError
from google.auth.exceptions import GoogleAuthError
from google.cloud import bigquery

from borg_suite import run_borg_suite
from faction_suite import FACTION_PORTS, PROFILES, run_suite
from probes import expect, query_postgres, run_compose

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


def check_postgres() -> None:
    run_compose(["up", "-d", "--wait", "postgres"])
    expect("R-014", query_postgres("SELECT 1") == ["1"], "Postgres answers SELECT 1")
    tables = set(query_postgres("SELECT tablename FROM pg_tables WHERE schemaname = 'bronze'"))
    for requirement, expected in BRONZE_TABLES_BY_REQUIREMENT.items():
        absent = sorted(expected - tables)
        expect(requirement, not absent, f"bronze tables {', '.join(absent or sorted(expected))}")
    inserted = "INSERT 0 1" in query_postgres(INSERT_DELETE_AUDIT_SQL)
    expect("R-006", inserted, "bronze.audit_events accepts action DELETE")
    indexes = query_postgres("SELECT indexname FROM pg_indexes WHERE schemaname = 'bronze'")
    expect("R-006", "idx_audit_events_occurred" in indexes, "index idx_audit_events_occurred")


def require_bigquery_variables() -> None:
    missing = [name for name in REQUIRED_VARIABLES if not os.environ.get(name)]
    if missing:
        sys.exit(f"environment variables not set: {', '.join(missing)}")


def check_bigquery() -> None:
    require_bigquery_variables()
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-infra", action="store_true", help="verify Postgres and BigQuery objects")
    mode.add_argument("--faction", choices=sorted(PROFILES), help="run the black-box suite against a faction service")
    mode.add_argument("--all-factions", action="store_true", help="run the suite against all six services on 8081-8086")
    parser.add_argument("--borg", action="store_true", help="verify assimilation, dashboard and console; empties Silver")
    parser.add_argument("--port", type=int, help="port of the faction service")
    arguments = parser.parse_args()
    if not (arguments.check_infra or arguments.faction or arguments.all_factions or arguments.borg):
        parser.error("choose --check-infra, --faction, --all-factions or --borg")
    if arguments.faction and arguments.port is None:
        parser.error("--faction requires --port")
    if arguments.borg:
        require_bigquery_variables()
    if arguments.check_infra:
        check_postgres()
        check_bigquery()
    if arguments.faction:
        run_suite(arguments.faction, arguments.port)
    if arguments.all_factions:
        for faction, port in FACTION_PORTS.items():
            run_suite(faction, port)
        print(f"all {len(FACTION_PORTS)} faction services passed")
    if arguments.borg:
        run_borg_suite()


if __name__ == "__main__":
    main()
