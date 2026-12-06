//! The synthesized create and escalate routes and their execution trace.

use std::time::Instant;

use axum::extract::{Path, State};
use axum::http::StatusCode;
use axum::response::Response;
use serde_json::{Value, json};
use sqlx::PgConnection;
use uuid::Uuid;

use crate::AppState;
use crate::idempotency::{commit_once, find_replay};
use crate::incoming::Incoming;
use crate::models::{
    LogChanges, LogRecord, NewLog, Problem, parse_escalation, parse_log_id, parse_new_log,
    parse_versioned, read_request,
};
use crate::store;
use crate::synthesis::{
    CREATE_PROMPT, MAX_OUTPUT_TOKENS, Metrics, create_properties, escalation_prompt,
    escalation_properties, milliseconds_since,
};

const RUNTIME: &str = "rust/axum";

/// What one simulated request knows before it writes.
struct Run<'a> {
    trace_id: String,
    started_at: Instant,
    explaining: bool,
    metrics: &'a Metrics,
}

fn execution_trace(
    status: &str,
    record: &LogRecord,
    run: &Run<'_>,
    persisting_since: Instant,
    query_plan: Option<Value>,
) -> Value {
    let mut persistence = json!({
        "node": "3_DB_TRANSACTION",
        "duration_ms": milliseconds_since(persisting_since),
    });
    if let Some(query_plan) = query_plan {
        persistence["query_plan"] = query_plan;
    }
    json!({
        "trace_id": run.trace_id,
        "faction": store::FACTION,
        "runtime": RUNTIME,
        "total_duration_ms": milliseconds_since(run.started_at),
        "outcome": {
            "status": status,
            "record_id": record.id.to_string(),
            "version": record.version,
            "record": record,
        },
        "plan_nodes": [
            {
                "node": "1_LLM_SYNTHESIS",
                "duration_ms": run.metrics.call_ms,
                "prompt_tokens": run.metrics.prompt_tokens,
                "completion_tokens": run.metrics.completion_tokens,
                "max_output_tokens": MAX_OUTPUT_TOKENS,
            },
            { "node": "2_TYPE_BOUNDARY", "duration_ms": run.metrics.validation_ms },
            persistence,
            // Assimilation is operator-triggered, so queuing does no work here.
            { "node": "4_BORG_ASSIMILATION", "duration_ms": 0, "status": "QUEUED_FOR_MANUAL_BATCH" },
        ],
    })
}

async fn persist_creation(
    connection: &mut PgConnection,
    run: &Run<'_>,
    new_log: &NewLog,
) -> Result<Value, Problem> {
    let persisting_since = Instant::now();
    let mut query_plan = None;
    if run.explaining {
        let explain = store::insert_query(store::explained(store::INSERT_LOG), new_log);
        query_plan = Some(store::query_plan(connection, explain).await?);
    }
    let record = store::create_log(connection, new_log, &run.trace_id).await?;
    Ok(execution_trace(
        "CREATED",
        &record,
        run,
        persisting_since,
        query_plan,
    ))
}

async fn persist_escalation(
    connection: &mut PgConnection,
    run: &Run<'_>,
    id: Uuid,
    expected_version: i32,
    changes: &LogChanges,
) -> Result<Value, Problem> {
    let persisting_since = Instant::now();
    let mut query_plan = None;
    if run.explaining {
        let statement = store::explained(store::UPDATE_LOG);
        let explain = store::update_query(statement, id, expected_version, changes);
        query_plan = Some(store::query_plan(connection, explain).await?);
    }
    let record = store::change_log(
        connection,
        id,
        expected_version,
        changes,
        "ESCALATE",
        &run.trace_id,
    )
    .await?;
    Ok(execution_trace(
        "ESCALATED",
        &record,
        run,
        persisting_since,
        query_plan,
    ))
}

pub async fn simulate_create(
    State(state): State<AppState>,
    incoming: Incoming,
) -> Result<Response, Problem> {
    let started_at = Instant::now();
    let explaining = incoming.explain()?;
    if let Some(replay) = find_replay(&mut *state.pool.acquire().await?, &incoming).await? {
        return Ok(replay);
    }
    let synthesis = state
        .gemini
        .synthesize(CREATE_PROMPT, create_properties(), parse_new_log)
        .await?;
    let run = Run {
        trace_id: incoming.trace_id(),
        started_at,
        explaining,
        metrics: &synthesis.metrics,
    };
    commit_once(
        &state.pool,
        &incoming,
        StatusCode::CREATED,
        async |connection| persist_creation(connection, &run, &synthesis.log).await,
    )
    .await
}

/// Checked before synthesis, so a doomed request spends no tokens.
async fn fetch_current_log(
    state: &AppState,
    id: Uuid,
    expected_version: i32,
) -> Result<LogRecord, Problem> {
    let current = store::fetch_log(&mut *state.pool.acquire().await?, id).await?;
    if current.version != expected_version {
        return Err(store::stale_version(&current, expected_version));
    }
    Ok(current)
}

pub async fn simulate_escalation(
    State(state): State<AppState>,
    Path(raw_id): Path<String>,
    incoming: Incoming,
) -> Result<Response, Problem> {
    let started_at = Instant::now();
    let explaining = incoming.explain()?;
    let version = read_request(&incoming.body, parse_versioned)?;
    let id = parse_log_id(&raw_id)?;
    if let Some(replay) = find_replay(&mut *state.pool.acquire().await?, &incoming).await? {
        return Ok(replay);
    }
    let prompt = escalation_prompt(&fetch_current_log(&state, id, version).await?);
    let synthesis = state
        .gemini
        .synthesize(&prompt, escalation_properties(), parse_escalation)
        .await?;
    let run = Run {
        trace_id: incoming.trace_id(),
        started_at,
        explaining,
        metrics: &synthesis.metrics,
    };
    commit_once(&state.pool, &incoming, StatusCode::OK, async |connection| {
        persist_escalation(connection, &run, id, version, &synthesis.log).await
    })
    .await
}
