//! Idempotency-Key handling: a successful mutation and its saved outcome commit together.

use axum::Json;
use axum::http::StatusCode;
use axum::response::{IntoResponse, Response};
use serde::Serialize;
use serde_json::Value;
use sqlx::{PgConnection, PgPool};

use crate::incoming::Incoming;
use crate::models::Problem;
use crate::store::{self, SavedOutcome};

fn outcome_response(status_code: i32, body: Value) -> Response {
    let status = u16::try_from(status_code)
        .ok()
        .and_then(|code| StatusCode::from_u16(code).ok());
    (
        status.expect("only status codes this service sent are saved"),
        Json(body),
    )
        .into_response()
}

pub async fn find_replay(
    connection: &mut PgConnection,
    incoming: &Incoming,
) -> Result<Option<Response>, Problem> {
    let Some(key) = incoming.idempotency_key() else {
        return Ok(None);
    };
    let Some(saved) = store::find_saved_outcome(connection, &key).await? else {
        return Ok(None);
    };
    if saved.request_hash != incoming.hash()? {
        return Err(Problem::invalid(format!(
            "Idempotency-Key {key:?} was already used for a different request"
        )));
    }
    Ok(Some(outcome_response(
        saved.status_code,
        saved.response_body,
    )))
}

/// Runs one mutation and its idempotency record in a single transaction.
pub async fn commit_once<T: Serialize>(
    pool: &PgPool,
    incoming: &Incoming,
    status: StatusCode,
    mutate: impl AsyncFnOnce(&mut PgConnection) -> Result<T, Problem>,
) -> Result<Response, Problem> {
    // Dropping the transaction on any early return rolls it back.
    let mut transaction = pool.begin().await?;
    let key = incoming.idempotency_key();
    if let Some(key) = &key {
        store::lock_idempotency_key(&mut transaction, key).await?;
    }
    if let Some(replay) = find_replay(&mut transaction, incoming).await? {
        return Ok(replay);
    }
    let result = mutate(&mut transaction).await?;
    let response_body = serde_json::to_value(result).expect("records and traces always serialize");
    let status_code = i32::from(status.as_u16());
    if let Some(key) = &key {
        let outcome = SavedOutcome {
            request_hash: incoming.hash()?,
            status_code,
            response_body: response_body.clone(),
        };
        store::save_outcome(&mut transaction, key, &outcome).await?;
    }
    transaction.commit().await?;
    Ok(outcome_response(status_code, response_body))
}
