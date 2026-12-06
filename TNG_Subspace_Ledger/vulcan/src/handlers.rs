//! The health, read and caller-driven write routes.

use axum::Json;
use axum::extract::{Path, State};
use axum::http::StatusCode;
use axum::response::Response;
use serde_json::{Value, json};

use crate::AppState;
use crate::idempotency::commit_once;
use crate::incoming::Incoming;
use crate::models::{LogRecord, Problem, parse_log_id, parse_new_log, parse_patch, read_request};
use crate::store;

pub async fn check_health(State(state): State<AppState>) -> Result<Json<Value>, Problem> {
    sqlx::query("SELECT 1")
        .execute(&state.pool)
        .await
        .map_err(|error| {
            eprintln!("health check: {error}");
            Problem::new(
                StatusCode::SERVICE_UNAVAILABLE,
                "operational data store is unreachable",
            )
        })?;
    Ok(Json(json!({ "status": "healthy" })))
}

pub async fn list_logs(State(state): State<AppState>) -> Result<Json<Vec<LogRecord>>, Problem> {
    let mut connection = state.pool.acquire().await?;
    Ok(Json(store::fetch_logs(&mut connection).await?))
}

pub async fn read_log(
    State(state): State<AppState>,
    Path(raw_id): Path<String>,
) -> Result<Json<LogRecord>, Problem> {
    let id = parse_log_id(&raw_id)?;
    let mut connection = state.pool.acquire().await?;
    Ok(Json(store::fetch_log(&mut connection, id).await?))
}

pub async fn create_log(
    State(state): State<AppState>,
    incoming: Incoming,
) -> Result<Response, Problem> {
    let new_log = read_request(&incoming.body, parse_new_log)?;
    let trace_id = incoming.trace_id();
    commit_once(
        &state.pool,
        &incoming,
        StatusCode::CREATED,
        async |connection| Ok(store::create_log(connection, &new_log, &trace_id).await?),
    )
    .await
}

pub async fn update_log(
    State(state): State<AppState>,
    Path(raw_id): Path<String>,
    incoming: Incoming,
) -> Result<Response, Problem> {
    let (version, changes) = read_request(&incoming.body, parse_patch)?;
    let id = parse_log_id(&raw_id)?;
    let trace_id = incoming.trace_id();
    commit_once(&state.pool, &incoming, StatusCode::OK, async |connection| {
        store::change_log(connection, id, version, &changes, "PATCH", &trace_id).await
    })
    .await
}

pub async fn delete_log(
    State(state): State<AppState>,
    Path(raw_id): Path<String>,
    incoming: Incoming,
) -> Result<Response, Problem> {
    let version = incoming.delete_version()?;
    let id = parse_log_id(&raw_id)?;
    let trace_id = incoming.trace_id();
    commit_once(&state.pool, &incoming, StatusCode::OK, async |connection| {
        let record = store::delete_log(connection, id, version, &trace_id).await?;
        Ok(json!({
            "status": "DELETED",
            "record_id": record.id.to_string(),
            "version": record.version,
            "trace_id": trace_id,
        }))
    })
    .await
}
