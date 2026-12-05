// Explicit SQL for bronze.romulan_logs, its audit trail and its idempotency keys.
// Every function runs on the caller's connection, so the caller owns the transaction.

import type pg from "pg";

import { Problem, type LogChanges, type LogRecord, type NewLog } from "./models.js";

export const FACTION = "ROMULAN";

type Connection = Pick<pg.ClientBase, "query">;

interface Statement {
  text: string;
  values: unknown[];
}

export interface SavedOutcome {
  request_hash: string;
  status_code: number;
  response_body: object;
}

export function insertStatement(log: NewLog): Statement {
  return {
    text:
      "INSERT INTO bronze.romulan_logs (sector, cloak_state, subspace_drift, telemetry) " +
      "VALUES ($1, $2, $3, $4) RETURNING *",
    values: [log.sector, log.cloak_state, log.subspace_drift, JSON.stringify(log.telemetry)],
  };
}

export function updateStatement(id: string, expectedVersion: number, changes: LogChanges): Statement {
  return {
    // An absent field arrives as NULL and keeps its value; callers cannot send null themselves.
    text:
      "UPDATE bronze.romulan_logs SET cloak_state = COALESCE($1, cloak_state), " +
      "subspace_drift = COALESCE($2, subspace_drift), telemetry = COALESCE($3, telemetry), version = version + 1 " +
      "WHERE id = $4 AND version = $5 RETURNING *",
    values: [changes.cloak_state, changes.subspace_drift, JSON.stringify(changes.telemetry), id, expectedVersion],
  };
}

export async function explain(connection: Connection, statement: Statement): Promise<unknown> {
  // Without ANALYZE the statement is only planned, never executed.
  const { rows } = await connection.query(`EXPLAIN (FORMAT JSON) ${statement.text}`, statement.values);
  return rows[0]["QUERY PLAN"];
}

export async function fetchLogs(connection: Connection): Promise<LogRecord[]> {
  const { rows } = await connection.query<LogRecord>("SELECT * FROM bronze.romulan_logs ORDER BY id");
  return rows;
}

export async function fetchLog(connection: Connection, id: string): Promise<LogRecord> {
  const { rows } = await connection.query<LogRecord>("SELECT * FROM bronze.romulan_logs WHERE id = $1", [id]);
  if (rows.length === 0) {
    throw new Problem(404, `Romulan log ${id} does not exist`);
  }
  return rows[0];
}

export function staleVersion(record: LogRecord, expectedVersion: number): Problem {
  return new Problem(409, `Romulan log ${record.id} is at version ${record.version}, not ${expectedVersion}`);
}

async function rejectUnmatchedWrite(connection: Connection, id: string, expectedVersion: number): Promise<never> {
  throw staleVersion(await fetchLog(connection, id), expectedVersion);
}

async function appendAudit(
  connection: Connection,
  record: LogRecord,
  action: string,
  traceId: string,
  diff: object,
): Promise<void> {
  await connection.query(
    "INSERT INTO bronze.audit_events (faction, entity_id, action, record_version, trace_id, diff_jsonb) " +
      "VALUES ($1, $2, $3, $4, $5, $6)",
    [FACTION, record.id, action, record.version, traceId, JSON.stringify(diff)],
  );
}

export async function createLog(connection: Connection, log: NewLog, traceId: string): Promise<LogRecord> {
  const { rows } = await connection.query<LogRecord>(insertStatement(log));
  await appendAudit(connection, rows[0], "CREATE", traceId, log);
  return rows[0];
}

export async function changeLog(
  connection: Connection,
  id: string,
  expectedVersion: number,
  changes: LogChanges,
  action: "PATCH" | "ESCALATE",
  traceId: string,
): Promise<LogRecord> {
  const { rows } = await connection.query<LogRecord>(updateStatement(id, expectedVersion, changes));
  if (rows.length === 0) {
    return rejectUnmatchedWrite(connection, id, expectedVersion);
  }
  await appendAudit(connection, rows[0], action, traceId, changes);
  return rows[0];
}

export async function deleteLog(
  connection: Connection,
  id: string,
  expectedVersion: number,
  traceId: string,
): Promise<LogRecord> {
  const { rows } = await connection.query<LogRecord>(
    "DELETE FROM bronze.romulan_logs WHERE id = $1 AND version = $2 RETURNING *",
    [id, expectedVersion],
  );
  if (rows.length === 0) {
    return rejectUnmatchedWrite(connection, id, expectedVersion);
  }
  await appendAudit(connection, rows[0], "DELETE", traceId, rows[0]);
  return rows[0];
}

export async function lockIdempotencyKey(connection: Connection, key: string): Promise<void> {
  // Held to commit, so a concurrent request with the same key waits and then replays.
  await connection.query("SELECT pg_advisory_xact_lock(hashtextextended($1, 0))", [`${FACTION}:${key}`]);
}

export async function findSavedOutcome(connection: Connection, key: string): Promise<SavedOutcome | undefined> {
  const { rows } = await connection.query<SavedOutcome>(
    "SELECT request_hash, status_code, response_body FROM bronze.idempotency_keys " +
      "WHERE faction = $1 AND idempotency_key = $2",
    [FACTION, key],
  );
  return rows[0];
}

export async function saveOutcome(connection: Connection, key: string, outcome: SavedOutcome): Promise<void> {
  await connection.query(
    "INSERT INTO bronze.idempotency_keys (faction, idempotency_key, request_hash, status_code, response_body) " +
      "VALUES ($1, $2, $3, $4, $5)",
    [FACTION, key, outcome.request_hash, outcome.status_code, JSON.stringify(outcome.response_body)],
  );
}
