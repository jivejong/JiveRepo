"""Black-box checks for assimilation, the analytics dashboard and the console page.

Needs all six faction services running. Empties unified_logs in BQ_DATASET_SILVER and resets the watermarks.
"""

import json
import os
import urllib.request
import uuid
from collections import Counter
from datetime import datetime, timedelta, timezone

from google.cloud import bigquery

from faction_suite import FACTION_PORTS, PROFILES
from probes import REQUEST_TIMEOUT_SECONDS, expect, query_postgres, send

BORG_PORT = FACTION_PORTS["ferengi"]
UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
RESET_WATERMARKS = (
    "UPDATE bronze.borg_watermarks SET last_extracted_at = '1970-01-01T00:00:00Z', "
    "last_batch_id = NULL, rows_assimilated = 0"
)
COUNT_BRONZE_ROWS = "SELECT " + " + ".join(
    f"(SELECT count(*) FROM {profile['table']})" for profile in PROFILES.values()
)


def by_value(field: str, severities: dict) -> list[tuple[dict, str]]:
    return [({field: value}, severity) for value, severity in severities.items()]


RATINGS = {1: "LOW", 3: "LOW", 4: "MEDIUM", 6: "MEDIUM", 7: "HIGH", 8: "HIGH", 9: "CRITICAL", 10: "CRITICAL"}
# The field values of D-012, with the severity each must be assimilated as.
SEVERITY_CASES = {
    "ferengi": by_value(
        "contract_state", {"EXECUTED": "LOW", "NEGOTIATING": "MEDIUM", "DISPUTED": "HIGH", "LIQUIDATED": "CRITICAL"}
    ),
    "federation": by_value("alert_condition", {"GREEN": "LOW", "YELLOW": "MEDIUM", "RED": "CRITICAL"}),
    "cardassian": by_value("clearance_level", RATINGS),
    "klingon": by_value("threat_rating", RATINGS),
    "romulan": by_value("cloak_state", {"ENGAGED": "LOW", "FLUCTUATING": "HIGH", "DISENGAGED": "CRITICAL"}),
    "vulcan": by_value(
        "logic_state", {"OPTIMAL": "LOW", "ANOMALOUS": "MEDIUM", "PARADOXICAL": "HIGH", "ILLOGICAL": "CRITICAL"}
    ),
}


def create(faction: str, values: dict) -> dict:
    reply = send(FACTION_PORTS[faction], "POST", "/logs", {**PROFILES[faction]["valid_log"], **values})
    expect("R-011", reply.status == 201, f"create a {faction} log with {str(values)[:60]}")
    return reply.body


def call_borg(requirement: str, method: str, path: str) -> dict:
    reply = send(BORG_PORT, method, path)
    # The body is shown only on failure, escaped because the Windows console cannot encode every character.
    got = "" if reply.status == 200 else f" (got {reply.status} {ascii(reply.body)})"
    expect(requirement, reply.status == 200, f"{method} {path} answers 200{got}")
    return reply.body


def read_dashboard() -> dict:
    return call_borg("R-012", "GET", "/borg/dashboard")


def assimilate() -> dict:
    return call_borg("R-011", "POST", "/borg/assimilate")


def unified_by_key(dashboard: dict) -> dict:
    return {(row["source_faction"], row["source_id"]): row for row in dashboard["unified_logs"]}


def key_of(faction: str, record: dict) -> tuple[str, str]:
    return PROFILES[faction]["faction"], str(record["id"])


def expected_timestamp(faction: str, record: dict) -> datetime:
    if faction == "klingon":
        return UNIX_EPOCH + timedelta(seconds=record["battle_epoch"])
    field = {"federation": "logged_at", "vulcan": "observed_at"}.get(faction, "updated_at")
    return datetime.fromisoformat(record[field])


def is_assimilated(row: dict | None, faction: str, record: dict, severity: str) -> bool:
    if row is None:
        return False
    drift = datetime.fromisoformat(row["unified_timestamp"]) - expected_timestamp(faction, record)
    return (
        row["canonical_severity"] == severity
        and row["sector"] == record["sector"]
        and row["raw_attributes"]["version"] == record["version"]
        # Bronze keeps microseconds; the Romulan service reports milliseconds.
        and abs(drift) < timedelta(milliseconds=1)
    )


def empty_the_warehouse() -> None:
    project, silver = os.environ["GCP_PROJECT_ID"], os.environ["BQ_DATASET_SILVER"]
    bigquery.Client(project=project).query(f"TRUNCATE TABLE `{project}.{silver}.unified_logs`").result()
    query_postgres(RESET_WATERMARKS)


def check_empty_dashboard() -> None:
    empty_the_warehouse()
    dashboard = read_dashboard()
    summaries = ("unified_logs", "counts_by_faction_severity", "assimilation_overview")
    expect("R-012", all(dashboard[name] == [] for name in summaries), "empty warehouse gives empty summaries")
    untouched = [row["last_batch_id"] for row in dashboard["watermarks"]] == [None] * len(PROFILES)
    expect("R-012", untouched, "six watermarks, none assimilated yet")


def check_first_assimilation() -> list[tuple[str, dict, str]]:
    created = [
        (faction, create(faction, values), severity)
        for faction, cases in SEVERITY_CASES.items()
        for values, severity in cases
    ]
    batch = assimilate()
    total = int(query_postgres(COUNT_BRONZE_ROWS)[0])
    expect("R-011", batch["rows_upserted"] == total, f"a full assimilation upserts all {total} Bronze rows")
    rows = unified_by_key(read_dashboard())
    for faction, record, severity in created:
        row = rows.get(key_of(faction, record))
        assimilated = is_assimilated(row, faction, record, severity)
        got = "" if assimilated else f" (got {ascii(row)})"
        expect("R-011", assimilated, f"{faction} {record['id']} assimilated as {severity} with its timestamp{got}")
    advanced = all(
        mark["last_batch_id"] == batch["batch_id"] and mark["last_extracted_at"] > "2000" and mark["rows_assimilated"]
        for mark in batch["watermarks"]
    )
    expect("R-011", advanced, "all six watermarks advanced to this batch")
    return created


def check_aggregates() -> None:
    dashboard = read_dashboard()
    logs = dashboard["unified_logs"]
    expected = Counter((row["source_faction"], row["canonical_severity"]) for row in logs)
    counted = {
        (row["source_faction"], row["canonical_severity"]): row["record_count"]
        for row in dashboard["counts_by_faction_severity"]
    }
    expect("R-012", counted == expected, "counts by faction and severity match the unified log")
    per_faction = Counter(row["source_faction"] for row in logs)
    overview = {row["source_faction"]: row["record_count"] for row in dashboard["assimilation_overview"]}
    expect("R-012", overview == per_faction, "the overview counts every faction's records")
    stamped = all(mark["last_extracted_at"] and mark["updated_at"] for mark in dashboard["watermarks"])
    expect("R-012", stamped, "the dashboard shows watermark timestamps")


def check_incremental_update() -> list[tuple[str, dict]]:
    updated = []
    for faction, profile in PROFILES.items():
        record = create(faction, {})
        updated.append((faction, record))
    assimilate()
    changed = []
    for faction, record in updated:
        patch = {"version": 1, **PROFILES[faction]["changes"]}
        reply = send(FACTION_PORTS[faction], "PATCH", f"/logs/{record['id']}", patch)
        changed.append((faction, reply.body))
    batch = assimilate()
    expect("R-011", batch["rows_upserted"] == len(changed), "only the updated rows are assimilated again")
    rows = unified_by_key(read_dashboard())
    current = all(rows[key_of(faction, record)]["raw_attributes"]["version"] == 2 for faction, record in changed)
    expect("R-011", current, "updated rows replace their earlier versions")
    return changed


def check_delete_propagation(records: list[tuple[str, dict]]) -> None:
    for faction, record in records:
        reply = send(FACTION_PORTS[faction], "DELETE", f"/logs/{record['id']}?version={record['version']}")
        expect("R-011", reply.status == 200, f"delete the {faction} log")
    batch = assimilate()
    expect("R-011", batch["rows_deleted"] == len(records), "each delete removes one unified row")
    rows = unified_by_key(read_dashboard())
    expect("R-011", not any(key_of(*entry) in rows for entry in records), "deleted records leave the unified log")
    idle = assimilate()
    expect("R-011", (idle["rows_upserted"], idle["rows_deleted"]) == (0, 0), "nothing changed, nothing assimilated")


def check_recreated_identifier() -> None:
    chosen = {"id": f"KLG-{uuid.uuid4()}"}
    create("klingon", chosen)
    assimilate()
    send(FACTION_PORTS["klingon"], "DELETE", f"/logs/{chosen['id']}?version=1")
    record = create("klingon", {**chosen, "threat_rating": 2})
    assimilate()
    row = unified_by_key(read_dashboard()).get(key_of("klingon", record))
    expect("R-011", is_assimilated(row, "klingon", record, "LOW"), "an id deleted and created again stays assimilated")


def check_deeply_nested_attributes() -> None:
    telemetry = json.loads('{"n":' * 150 + "1" + "}" * 150)
    record = create("romulan", {"telemetry": telemetry})
    assimilate()
    row = unified_by_key(read_dashboard()).get(key_of("romulan", record))
    shown = row is not None and row["raw_attributes"]["telemetry"] == telemetry
    expect("R-012", shown, "the dashboard shows attributes nested 150 deep")


def check_console() -> None:
    with urllib.request.urlopen(f"http://127.0.0.1:{BORG_PORT}/", timeout=REQUEST_TIMEOUT_SECONDS) as response:
        served = response.status == 200 and response.headers.get_content_type() == "text/html"
        page = response.read().decode()
    expect("R-013", served and "Operations console" in page, "GET / serves the console as 200 text/html")


def check_readable_problems() -> None:
    """A browser hides a response from the console unless it allows the console's origin."""
    origin = {"Origin": f"http://localhost:{BORG_PORT}"}
    for faction, port in FACTION_PORTS.items():
        reply = send(port, "POST", "/logs", {}, origin)
        readable = reply.status == 422 and reply.headers.get("Access-Control-Allow-Origin") == "*"
        expect("R-013", readable, f"the console can read a {faction} problem response")


def run_borg_suite() -> None:
    check_console()
    check_readable_problems()
    check_empty_dashboard()
    check_first_assimilation()
    check_aggregates()
    check_delete_propagation(check_incremental_update())
    check_recreated_identifier()
    check_deeply_nested_attributes()
    print("borg: assimilation, dashboard and console passed")
