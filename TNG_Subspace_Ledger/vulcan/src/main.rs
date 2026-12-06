//! The Vulcan faction service on the shared eight-route contract.

mod handlers;
mod idempotency;
mod incoming;
mod models;
mod simulate;
mod store;
mod synthesis;

use std::env;
use std::time::Duration;

use axum::Router;
use axum::extract::Request;
use axum::http::header::{
    ACCESS_CONTROL_ALLOW_HEADERS, ACCESS_CONTROL_ALLOW_METHODS, ACCESS_CONTROL_ALLOW_ORIGIN,
    ACCESS_CONTROL_EXPOSE_HEADERS, ACCESS_CONTROL_REQUEST_HEADERS, ACCESS_CONTROL_REQUEST_METHOD,
    CONTENT_TYPE,
};
use axum::http::{HeaderValue, Method, StatusCode};
use axum::middleware::{self, Next};
use axum::response::{IntoResponse, Response};
use axum::routing::{get, post};
use serde_json::json;
use sqlx::PgPool;
use sqlx::postgres::PgPoolOptions;
use uuid::Uuid;

use crate::incoming::header_text;
use crate::models::Problem;
use crate::synthesis::Gemini;

const PORT: u16 = 8086;
// A connect to a stopped Postgres container can hang instead of being refused.
const ACQUIRE_TIMEOUT: Duration = Duration::from_secs(3);
const DEFAULT_GEMINI_BASE_URL: &str = "https://generativelanguage.googleapis.com";

#[derive(Clone)]
pub struct AppState {
    pub pool: PgPool,
    pub gemini: Gemini,
}

// A handler's problem travels on the response until the trace layer, which knows the trace id, writes it out.
impl IntoResponse for Problem {
    fn into_response(self) -> Response {
        let mut response = self.status.into_response();
        response.extensions_mut().insert(self);
        response
    }
}

fn problem_details(problem: Problem, trace_id: &str) -> Response {
    let title = match problem.status {
        // RFC 9110 renamed 422, and the http crate still reports the old phrase.
        StatusCode::UNPROCESSABLE_ENTITY => Some("Unprocessable Content"),
        status => status.canonical_reason(),
    };
    let body = json!({
        "type": "about:blank",
        "title": title,
        "status": problem.status.as_u16(),
        "detail": problem.detail,
        "trace_id": trace_id,
    });
    (
        problem.status,
        [(CONTENT_TYPE, "application/problem+json")],
        body.to_string(),
    )
        .into_response()
}

async fn trace_requests(mut request: Request, next: Next) -> Response {
    let supplied = request
        .headers()
        .get("x-trace-id")
        .filter(|value| !value.is_empty())
        .cloned();
    let trace_header = supplied.unwrap_or_else(|| {
        HeaderValue::from_str(&Uuid::new_v4().to_string()).expect("a UUID is a valid header value")
    });
    request
        .headers_mut()
        .insert("x-trace-id", trace_header.clone());
    let trace_id = header_text(request.headers(), "x-trace-id");
    let mut response = next.run(request).await;
    if let Some(problem) = response.extensions_mut().remove::<Problem>() {
        response = problem_details(problem, &trace_id);
    }
    response.headers_mut().insert("x-trace-id", trace_header);
    response
}

async fn allow_cross_origin(request: Request, next: Next) -> Response {
    let preflight = request.method() == Method::OPTIONS
        && request
            .headers()
            .contains_key(ACCESS_CONTROL_REQUEST_METHOD);
    let requested_headers = request
        .headers()
        .get(ACCESS_CONTROL_REQUEST_HEADERS)
        .cloned();
    let mut response = if preflight {
        StatusCode::NO_CONTENT.into_response()
    } else {
        next.run(request).await
    };
    let headers = response.headers_mut();
    headers.insert(ACCESS_CONTROL_ALLOW_ORIGIN, HeaderValue::from_static("*"));
    headers.insert(
        ACCESS_CONTROL_EXPOSE_HEADERS,
        HeaderValue::from_static("X-Trace-Id"),
    );
    if preflight {
        headers.insert(
            ACCESS_CONTROL_ALLOW_METHODS,
            HeaderValue::from_static("GET, POST, PATCH, DELETE"),
        );
        headers.insert(
            ACCESS_CONTROL_ALLOW_HEADERS,
            requested_headers.unwrap_or(HeaderValue::from_static("*")),
        );
    }
    response
}

fn router(state: AppState) -> Router {
    Router::new()
        .route("/health", get(handlers::check_health))
        .route("/logs", get(handlers::list_logs).post(handlers::create_log))
        .route(
            "/logs/{id}",
            get(handlers::read_log)
                .patch(handlers::update_log)
                .delete(handlers::delete_log),
        )
        .route("/simulate/create", post(simulate::simulate_create))
        .route(
            "/simulate/escalate/{id}",
            post(simulate::simulate_escalation),
        )
        .layer(middleware::from_fn(trace_requests))
        // Outermost, so its headers also reach the problem responses that tracing builds.
        .layer(middleware::from_fn(allow_cross_origin))
        .with_state(state)
}

fn non_empty_variable(name: &str) -> Option<String> {
    env::var(name).ok().filter(|value| !value.is_empty())
}

fn required_variable(name: &str) -> Result<String, String> {
    non_empty_variable(name).ok_or_else(|| format!("environment variable {name} is not set"))
}

#[tokio::main]
async fn main() -> Result<(), String> {
    let database_url = required_variable("DATABASE_URL")?;
    let api_key = required_variable("GEMINI_API_KEY")?;
    let pool = PgPoolOptions::new()
        .min_connections(5)
        .max_connections(10)
        .acquire_timeout(ACQUIRE_TIMEOUT)
        .connect_lazy(&database_url)
        // The driver's message can repeat parts of the URL, which holds the password.
        .map_err(|_| "DATABASE_URL is not a postgresql://user:password@host:port/database URL")?;
    let base_url = non_empty_variable("GEMINI_API_BASE_URL");
    let gemini = Gemini {
        client: reqwest::Client::new(),
        base_url: base_url.unwrap_or_else(|| DEFAULT_GEMINI_BASE_URL.into()),
        api_key,
    };
    // Only containers set LISTEN_HOST; run on the host, the service stays on loopback.
    let host = non_empty_variable("LISTEN_HOST").unwrap_or_else(|| "127.0.0.1".into());
    let address = format!("{host}:{PORT}");
    let listener = tokio::net::TcpListener::bind(&address)
        .await
        .map_err(|error| format!("cannot listen on {address}: {error}"))?;
    axum::serve(listener, router(AppState { pool, gemini }))
        .await
        .map_err(|error| format!("server on {address} stopped: {error}"))
}
