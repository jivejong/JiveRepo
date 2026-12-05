"""Explicit SQL for bronze.ferengi_logs, its audit trail and its idempotency keys.

Every function runs on the caller's connection, so the caller owns the transaction.
"""

from typing import Any, NoReturn

from psycopg import AsyncConnection, sql
from psycopg.types.json import Jsonb
from pydantic import BaseModel

from models import LogRecord, NewLog, Problem, SynthesizedLog

FACTION = "FERENGI"
Statement = tuple[sql.Composable, dict[str, Any]]


def as_record(row: dict) -> dict:
    return LogRecord.model_validate(row).model_dump(mode="json")


def as_parameters(values: dict) -> dict:
    if "cargo_manifest" not in values:
        return values
    return {**values, "cargo_manifest": Jsonb(values["cargo_manifest"])}


def insert_statement(new_log: NewLog | SynthesizedLog) -> Statement:
    query = sql.SQL(
        "INSERT INTO bronze.ferengi_logs (sector, latinum_net, contract_state, cargo_manifest, summary) "
        "VALUES (%(sector)s, %(latinum_net)s, %(contract_state)s, %(cargo_manifest)s, %(summary)s) "
        "RETURNING *"
    )
    return query, as_parameters(new_log.model_dump())


def update_statement(log_id: int, expected_version: int, changes: BaseModel) -> Statement:
    values = changes.model_dump(exclude={"version"}, exclude_unset=True)
    assignments = sql.SQL(", ").join(
        sql.SQL("{} = {}").format(sql.Identifier(column), sql.Placeholder(column)) for column in values
    )
    query = sql.SQL(
        "UPDATE bronze.ferengi_logs SET {}, version = version + 1 "
        "WHERE id = %(id)s AND version = %(expected_version)s RETURNING *"
    ).format(assignments)
    return query, {**as_parameters(values), "id": log_id, "expected_version": expected_version}


async def explain(connection: AsyncConnection, statement: Statement) -> list:
    query, parameters = statement
    # Without ANALYZE the statement is only planned, never executed.
    cursor = await connection.execute(sql.SQL("EXPLAIN (FORMAT JSON) ") + query, parameters)
    return (await cursor.fetchone())["QUERY PLAN"]


async def fetch_logs(connection: AsyncConnection) -> list[dict]:
    cursor = await connection.execute("SELECT * FROM bronze.ferengi_logs ORDER BY id")
    return [as_record(row) for row in await cursor.fetchall()]


async def fetch_log(connection: AsyncConnection, log_id: int) -> dict:
    cursor = await connection.execute("SELECT * FROM bronze.ferengi_logs WHERE id = %s", (log_id,))
    row = await cursor.fetchone()
    if row is None:
        raise Problem(404, f"Ferengi log {log_id} does not exist")
    return as_record(row)


def stale_version(record: dict, expected_version: int) -> Problem:
    return Problem(409, f"Ferengi log {record['id']} is at version {record['version']}, not {expected_version}")


async def reject_unmatched_write(connection: AsyncConnection, log_id: int, expected_version: int) -> NoReturn:
    raise stale_version(await fetch_log(connection, log_id), expected_version)


async def append_audit(connection: AsyncConnection, record: dict, action: str, trace_id: str, diff: dict) -> None:
    await connection.execute(
        "INSERT INTO bronze.audit_events (faction, entity_id, action, record_version, trace_id, diff_jsonb) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (FACTION, str(record["id"]), action, record["version"], trace_id, Jsonb(diff)),
    )


async def create_log(connection: AsyncConnection, new_log: NewLog | SynthesizedLog, trace_id: str) -> dict:
    cursor = await connection.execute(*insert_statement(new_log))
    record = as_record(await cursor.fetchone())
    await append_audit(connection, record, "CREATE", trace_id, new_log.model_dump(mode="json"))
    return record


async def change_log(
    connection: AsyncConnection, log_id: int, expected_version: int, changes: BaseModel, action: str, trace_id: str
) -> dict:
    cursor = await connection.execute(*update_statement(log_id, expected_version, changes))
    row = await cursor.fetchone()
    if row is None:
        await reject_unmatched_write(connection, log_id, expected_version)
    record = as_record(row)
    diff = changes.model_dump(mode="json", exclude={"version"}, exclude_unset=True)
    await append_audit(connection, record, action, trace_id, diff)
    return record


async def delete_log(connection: AsyncConnection, log_id: int, expected_version: int, trace_id: str) -> dict:
    cursor = await connection.execute(
        "DELETE FROM bronze.ferengi_logs WHERE id = %s AND version = %s RETURNING *", (log_id, expected_version)
    )
    row = await cursor.fetchone()
    if row is None:
        await reject_unmatched_write(connection, log_id, expected_version)
    record = as_record(row)
    await append_audit(connection, record, "DELETE", trace_id, record)
    return record


async def lock_idempotency_key(connection: AsyncConnection, key: str) -> None:
    # Held to commit, so a concurrent request with the same key waits and then replays.
    await connection.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"{FACTION}:{key}",))


async def find_saved_outcome(connection: AsyncConnection, key: str) -> dict | None:
    cursor = await connection.execute(
        "SELECT request_hash, status_code, response_body FROM bronze.idempotency_keys "
        "WHERE faction = %s AND idempotency_key = %s",
        (FACTION, key),
    )
    return await cursor.fetchone()


async def save_outcome(
    connection: AsyncConnection, key: str, request_hash: str, status_code: int, response_body: dict
) -> None:
    await connection.execute(
        "INSERT INTO bronze.idempotency_keys (faction, idempotency_key, request_hash, status_code, response_body) "
        "VALUES (%s, %s, %s, %s, %s)",
        (FACTION, key, request_hash, status_code, Jsonb(response_body)),
    )
