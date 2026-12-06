//! Direct HTTPS synthesis with Gemini. Any unusable outcome becomes an upstream problem.

use std::time::{Duration, Instant};

use axum::body::Bytes;
use axum::http::StatusCode;
use serde::Deserialize;
use serde_json::{Value, json};

use crate::models::{Fields, LogRecord, Problem};

const MODEL: &str = "gemini-3.1-flash-lite";
pub const MAX_OUTPUT_TOKENS: u32 = 512;
const TIMEOUT: Duration = Duration::from_secs(30);
pub const CREATE_PROMPT: &str = "Invent one Vulcan science observation log.\nBe brief; observed_at is a UTC time such as 2371-02-03T04:05:06Z.";
const ESCALATION_PROMPT: &str = "Escalate this Vulcan science observation log: raise the stakes with a new \
    logic_state, sensor_variance and observation_notes. Be brief.\n";

pub fn escalation_properties() -> Value {
    json!({
        "logic_state": { "type": "string", "enum": ["OPTIMAL", "ANOMALOUS", "PARADOXICAL", "ILLOGICAL"] },
        "sensor_variance": { "type": "number" },
        "observation_notes": { "type": "string", "maxLength": 160 },
    })
}

pub fn create_properties() -> Value {
    let mut properties = escalation_properties();
    properties["sector"] = json!({ "type": "string", "maxLength": 40 });
    properties["observed_at"] = json!({ "type": "string" });
    properties
}

pub fn escalation_prompt(current: &LogRecord) -> String {
    let shown_fields = json!({
        "sector": current.sector,
        "logic_state": current.logic_state,
        "sensor_variance": current.sensor_variance,
        "observation_notes": current.observation_notes,
        "observed_at": current.observed_at,
    });
    format!("{ESCALATION_PROMPT}{shown_fields}")
}

#[derive(Clone)]
pub struct Gemini {
    pub client: reqwest::Client,
    pub base_url: String,
    pub api_key: String,
}

pub struct Metrics {
    pub call_ms: f64,
    pub validation_ms: f64,
    pub prompt_tokens: u32,
    pub completion_tokens: u32,
}

pub struct Synthesis<T> {
    pub log: T,
    pub metrics: Metrics,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct Reply {
    candidates: Vec<Candidate>,
    usage_metadata: Usage,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct Candidate {
    finish_reason: String,
    content: Option<Content>,
}

#[derive(Deserialize)]
struct Content {
    parts: Vec<Part>,
}

#[derive(Deserialize)]
struct Part {
    text: String,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct Usage {
    prompt_token_count: u32,
    candidates_token_count: u32,
}

pub fn milliseconds_since(start: Instant) -> f64 {
    (start.elapsed().as_secs_f64() * 1_000_000.0).round() / 1_000.0
}

fn invalid_payload(cause: impl std::fmt::Display) -> Problem {
    Problem::new(
        StatusCode::BAD_GATEWAY,
        format!("Gemini {MODEL} returned an invalid payload: {cause}"),
    )
}

fn parse_reply<T>(
    reply: &[u8],
    accept: fn(Fields) -> Result<T, String>,
) -> Result<(T, Usage), Problem> {
    let reply: Reply = serde_json::from_slice(reply).map_err(invalid_payload)?;
    let candidate = reply
        .candidates
        .first()
        .ok_or_else(|| invalid_payload("no candidates"))?;
    if candidate.finish_reason != "STOP" {
        let detail = format!("Gemini {MODEL} did not finish: {}", candidate.finish_reason);
        return Err(Problem::new(StatusCode::BAD_GATEWAY, detail));
    }
    let part = candidate
        .content
        .as_ref()
        .and_then(|content| content.parts.first());
    let text = &part.ok_or_else(|| invalid_payload("no content"))?.text;
    let fields = serde_json::from_str(text).map_err(invalid_payload)?;
    let log = accept(fields).map_err(invalid_payload)?;
    Ok((log, reply.usage_metadata))
}

impl Gemini {
    pub async fn synthesize<T>(
        &self,
        prompt: &str,
        properties: Value,
        accept: fn(Fields) -> Result<T, String>,
    ) -> Result<Synthesis<T>, Problem> {
        let called_at = Instant::now();
        let reply = self.post(prompt, properties).await?;
        let call_ms = milliseconds_since(called_at);
        let received_at = Instant::now();
        let (log, usage) = parse_reply(&reply, accept)?;
        let metrics = Metrics {
            call_ms,
            validation_ms: milliseconds_since(received_at),
            prompt_tokens: usage.prompt_token_count,
            completion_tokens: usage.candidates_token_count,
        };
        Ok(Synthesis { log, metrics })
    }

    fn request(&self, prompt: &str, properties: Value) -> reqwest::RequestBuilder {
        let required: Vec<&String> = properties
            .as_object()
            .into_iter()
            .flat_map(|fields| fields.keys())
            .collect();
        let body = json!({
            "contents": [{ "parts": [{ "text": prompt }] }],
            "generationConfig": {
                "maxOutputTokens": MAX_OUTPUT_TOKENS,
                "thinkingConfig": { "thinkingLevel": "minimal" },
                "responseMimeType": "application/json",
                "responseJsonSchema": { "type": "object", "required": required, "properties": properties },
            },
        });
        self.client
            .post(format!(
                "{}/v1beta/models/{MODEL}:generateContent",
                self.base_url
            ))
            .header("Content-Type", "application/json")
            .header("x-goog-api-key", &self.api_key)
            .timeout(TIMEOUT)
            .body(body.to_string())
    }

    async fn post(&self, prompt: &str, properties: Value) -> Result<Bytes, Problem> {
        let response = self
            .request(prompt, properties)
            .send()
            .await
            .map_err(|error| {
                let detail = format!("Gemini {MODEL} is unreachable: {}", error.without_url());
                Problem::new(StatusCode::SERVICE_UNAVAILABLE, detail)
            })?;
        let status = response.status();
        if !status.is_success() {
            let unavailable = [
                StatusCode::TOO_MANY_REQUESTS,
                StatusCode::SERVICE_UNAVAILABLE,
            ]
            .contains(&status);
            let reported = if unavailable {
                StatusCode::SERVICE_UNAVAILABLE
            } else {
                StatusCode::BAD_GATEWAY
            };
            return Err(Problem::new(
                reported,
                format!("Gemini {MODEL} returned HTTP {}", status.as_u16()),
            ));
        }
        response.bytes().await.map_err(|error| {
            let reported = if error.is_timeout() {
                StatusCode::SERVICE_UNAVAILABLE
            } else {
                StatusCode::BAD_GATEWAY
            };
            Problem::new(
                reported,
                format!(
                    "Gemini {MODEL} sent a broken HTTP reply: {}",
                    error.without_url()
                ),
            )
        })
    }
}
