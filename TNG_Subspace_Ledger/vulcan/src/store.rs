//! Explicit SQL for bronze.vulcan_logs, its audit trail and its idempotency keys.
//! Every function runs on the caller's connection, so the caller owns the transaction.

use axum::http::StatusCode;
use serde::Serialize;
use serde_json::Value;
use sqlx::postgres::{PgArguments, PgRow};
use sqlx::query::Query;
use sqlx::types::Json;
use sqlx::{AssertSqlSafe, FromRow, PgConnection, Postgres, Row, SqlSafeStr};
use uuid::Uuid;

use crate::models::{LogChanges, LogRecord, NewLog, Problem, log_not_found};

pub const FACTION: &str = "VULCAN";
pub const INSERT_LOG: &str = "INSERT INTO bronze.vulcan_logs \
    (sector, logic_state, sensor_variance, observation_notes, observed_at) \
    VALUES ($1, $2, $3, $4, $5) RETURNING *";
// An absent field arrives as NULL and keeps its value; callers cannot send null themselves.
pub const UPDATE_LOG: &str = "UPDATE bronze.vulcan_logs SET logic_state = COALESCE($1, logic_state), \
    sensor_variance = COALESCE($2, sensor_variance), observation_notes = COALESCE($3, observation_notes), \
    version = version + 1 WHERE id = $4 AND version = $5 RETURNING *";

type Statement<'q> = Query<'q, Postgres, PgArguments>;

#[derive(FromRow)]
pub struct SavedOutcome {
    pub request_hash: String,
    pub status_code: i32,
    pub response_body: Value,
}

pub fn explained(statement: &str) -> AssertSqlSafe<String> {
    // Without ANALYZE the statement is only planned, never executed.
    AssertSqlSafe(format!("EXPLAIN (FORMAT JSON) {statement}"))
}

pub fn insert_query<'q>(statement: impl SqlSafeStr, new_log: &'q NewLog) -> Statement<'q> {
    sqlx::query(statement)
        .bind(&new_log.sector)
        .bind(new_log.logic_state)
        .bind(new_log.sensor_variance)
        .bind(&new_log.observation_notes)
        .bind(&new_log.observed_at)
}

pub fn update_query<'q>(
    statement: impl SqlSafeStr,
    id: Uuid,
    expected_version: i32,
    changes: &'q LogChanges,
) -> Statement<'q> {
    sqlx::query(statement)
        .bind(changes.logic_state)
        .bind(changes.sensor_variance)
        .bind(&changes.observation_notes)
        .bind(id)
        .bind(expected_version)
}

pub async fn query_plan(
    connection: &mut PgConnection,
    explain: Statement<'_>,
) -> Result<Value, sqlx::Error> {
    explain.fetch_one(connection).await?.try_get(0)
}

pub async fn fetch_logs(connection: &mut PgConnection) -> Result<Vec<LogRecord>, sqlx::Error> {
    sqlx::query_as("SELECT * FROM bronze.vulcan_logs ORDER BY id")
        .fetch_all(connection)
        .await
}

pub async fn fetch_log(connection: &mut PgConnection, id: Uuid) -> Result<LogRecord, Problem> {
    sqlx::query_as("SELECT * FROM bronze.vulcan_logs WHERE id = $1")
        .bind(id)
        .fetch_optional(connection)
        .await?
        .ok_or_else(|| log_not_found(&id.to_string()))
}

pub fn stale_version(record: &LogRecord, expected_version: i32) -> Problem {
    let detail = format!(
        "Vulcan log {} is at version {}, not {expected_version}",
        record.id, record.version
    );
    Problem::new(StatusCode::CONFLICT, detail)
}

async fn explain_unmatched_write(
    connection: &mut PgConnection,
    id: Uuid,
    expected_version: i32,
) -> Problem {
    match fetch_log(connection, id).await {
        Ok(record) => stale_version(&record, expected_version),
        Err(problem) => problem,
    }
}

async fn append_audit(
    connection: &mut PgConnection,
    record: &LogRecord,
    action: &str,
    trace_id: &str,
    diff: &impl Serialize,
) -> Result<(), sqlx::Error> {
    sqlx::query(
        "INSERT INTO bronze.audit_events (faction, entity_id, action, record_version, trace_id, diff_jsonb) \
         VALUES ($1, $2, $3, $4, $5, $6)",
    )
    .bind(FACTION)
    .bind(record.id.to_string())
    .bind(action)
    .bind(i64::from(record.version))
    .bind(trace_id)
    .bind(Json(diff))
    .execute(connection)
    .await?;
    Ok(())
}

pub async fn create_log(
    connection: &mut PgConnection,
    new_log: &NewLog,
    trace_id: &str,
) -> Result<LogRecord, sqlx::Error> {
    let row: PgRow = insert_query(INSERT_LOG, new_log)
        .fetch_one(&mut *connection)
        .await?;
    let record = LogRecord::from_row(&row)?;
    append_audit(connection, &record, "CREATE", trace_id, new_log).await?;
    Ok(record)
}

pub async fn change_log(
    connection: &mut PgConnection,
    id: Uuid,
    expected_version: i32,
    changes: &LogChanges,
    action: &str,
    trace_id: &str,
) -> Result<LogRecord, Problem> {
    let query = update_query(UPDATE_LOG, id, expected_version, changes);
    let Some(row) = query.fetch_optional(&mut *connection).await? else {
        return Err(explain_unmatched_write(connection, id, expected_version).await);
    };
    let record = LogRecord::from_row(&row)?;
    append_audit(connection, &record, action, trace_id, changes).await?;
    Ok(record)
}

pub async fn delete_log(
    connection: &mut PgConnection,
    id: Uuid,
    expected_version: i32,
    trace_id: &str,
) -> Result<LogRecord, Problem> {
    let deleted: Option<LogRecord> =
        sqlx::query_as("DELETE FROM bronze.vulcan_logs WHERE id = $1 AND version = $2 RETURNING *")
            .bind(id)
            .bind(expected_version)
            .fetch_optional(&mut *connection)
            .await?;
    let Some(record) = deleted else {
        return Err(explain_unmatched_write(connection, id, expected_version).await);
    };
    append_audit(connection, &record, "DELETE", trace_id, &record).await?;
    Ok(record)
}

pub async fn lock_idempotency_key(
    connection: &mut PgConnection,
    key: &str,
) -> Result<(), sqlx::Error> {
    // Held to commit, so a concurrent request with the same key waits and then replays.
    sqlx::query("SELECT pg_advisory_xact_lock(hashtextextended($1, 0))")
        .bind(format!("{FACTION}:{key}"))
        .execute(connection)
        .await?;
    Ok(())
}

pub async fn find_saved_outcome(
    connection: &mut PgConnection,
    key: &str,
) -> Result<Option<SavedOutcome>, sqlx::Error> {
    sqlx::query_as(
        "SELECT request_hash, status_code, response_body FROM bronze.idempotency_keys \
         WHERE faction = $1 AND idempotency_key = $2",
    )
    .bind(FACTION)
    .bind(key)
    .fetch_optional(connection)
    .await
}

pub async fn save_outcome(
    connection: &mut PgConnection,
    key: &str,
    outcome: &SavedOutcome,
) -> Result<(), sqlx::Error> {
    sqlx::query(
        "INSERT INTO bronze.idempotency_keys (faction, idempotency_key, request_hash, status_code, response_body) \
         VALUES ($1, $2, $3, $4, $5)",
    )
    .bind(FACTION)
    .bind(key)
    .bind(&outcome.request_hash)
    .bind(outcome.status_code)
    .bind(&outcome.response_body)
    .execute(connection)
    .await?;
    Ok(())
}
