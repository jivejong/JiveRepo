//! What the service reads from a request besides its path: headers, query and raw body.

use std::collections::HashMap;

use axum::body::Bytes;
use axum::extract::{FromRequest, Query, Request};
use axum::http::{HeaderMap, Method, Uri};
use serde_json::Value;
use sha2::{Digest, Sha256};

use crate::models::{Problem, Version};

pub struct Incoming {
    method: Method,
    uri: Uri,
    headers: HeaderMap,
    pub body: Bytes,
}

impl<S: Send + Sync> FromRequest<S> for Incoming {
    type Rejection = Problem;

    async fn from_request(request: Request, state: &S) -> Result<Self, Self::Rejection> {
        let method = request.method().clone();
        let uri = request.uri().clone();
        let headers = request.headers().clone();
        let body = Bytes::from_request(request, state)
            .await
            .map_err(|rejection| Problem::new(rejection.status(), rejection.body_text()))?;
        Ok(Self {
            method,
            uri,
            headers,
            body,
        })
    }
}

/// Reads a header as Latin-1: its bytes need not be UTF-8, which JSON and Postgres require.
pub fn header_text(headers: &HeaderMap, name: &str) -> String {
    headers
        .get(name)
        .map(|value| value.as_bytes().iter().copied().map(char::from).collect())
        .unwrap_or_default()
}

impl Incoming {
    pub fn trace_id(&self) -> String {
        header_text(&self.headers, "x-trace-id")
    }

    pub fn idempotency_key(&self) -> Option<String> {
        Some(header_text(&self.headers, "idempotency-key")).filter(|key| !key.is_empty())
    }

    fn query_value(&self, name: &str) -> Result<Option<String>, Problem> {
        let Query(mut values) = Query::<HashMap<String, String>>::try_from_uri(&self.uri)
            .map_err(|rejection| Problem::invalid(rejection.body_text()))?;
        Ok(values.remove(name))
    }

    pub fn delete_version(&self) -> Result<i32, Problem> {
        let text = self
            .query_value("version")?
            .map(Value::String)
            .unwrap_or_default();
        let Version(version) = Version::try_from(text)
            .map_err(|_| Problem::invalid("delete needs ?version= as a positive integer"))?;
        Ok(version)
    }

    pub fn explain(&self) -> Result<bool, Problem> {
        match self
            .query_value("explain")?
            .map(|value| value.to_ascii_lowercase())
            .as_deref()
        {
            None | Some("false") => Ok(false),
            Some("true") => Ok(true),
            Some(_) => Err(Problem::invalid("explain must be true or false")),
        }
    }

    /// SHA-256 of `METHOD|PATH|QUERY|CANONICAL_JSON_BODY`.
    pub fn hash(&self) -> Result<String, Problem> {
        let mut canonical_body = String::new();
        if !self.body.is_empty() {
            // A parsed object keeps its keys sorted, so equal payloads print equally.
            let parsed: Value = serde_json::from_slice(&self.body).map_err(|error| {
                Problem::invalid(format!("request body is not valid JSON: {error}"))
            })?;
            canonical_body = parsed.to_string();
        }
        let query = self.uri.query().unwrap_or_default();
        let canonical_request = format!(
            "{}|{}|{query}|{canonical_body}",
            self.method,
            self.uri.path()
        );
        Ok(Sha256::digest(canonical_request)
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect())
    }
}
