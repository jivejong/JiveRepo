//! Vulcan field constraints and record shapes, plus the problem every layer raises.

use axum::http::StatusCode;
use chrono::{DateTime, Datelike, Utc};
use serde::de::DeserializeOwned;
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use uuid::Uuid;

pub type Fields = Map<String, Value>;

/// A failure that is returned to the caller as RFC 9457 problem details.
#[derive(Clone, Debug)]
pub struct Problem {
    pub status: StatusCode,
    pub detail: String,
}

impl Problem {
    pub fn new(status: StatusCode, detail: impl Into<String>) -> Self {
        Self {
            status,
            detail: detail.into(),
        }
    }

    pub fn invalid(detail: impl Into<String>) -> Self {
        Self::new(StatusCode::UNPROCESSABLE_ENTITY, detail)
    }
}

impl From<sqlx::Error> for Problem {
    fn from(error: sqlx::Error) -> Self {
        // The driver's message stays in the service's own output.
        eprintln!("database: {error}");
        Self::new(
            StatusCode::INTERNAL_SERVER_ERROR,
            "the request could not be completed",
        )
    }
}

#[derive(Clone, Copy, Deserialize, Serialize, sqlx::Type)]
#[serde(rename_all = "UPPERCASE")]
#[sqlx(type_name = "bronze.logic_status", rename_all = "UPPERCASE")]
pub enum LogicState {
    Optimal,
    Anomalous,
    Paradoxical,
    Illogical,
}

/// Non-empty text that Postgres can store.
#[derive(Deserialize, Serialize, sqlx::Type)]
#[serde(try_from = "String")]
#[sqlx(transparent)]
pub struct Text(String);

impl TryFrom<String> for Text {
    type Error = &'static str;

    fn try_from(text: String) -> Result<Self, Self::Error> {
        if text.is_empty() || text.contains('\0') {
            return Err("needs non-empty text without NUL characters");
        }
        Ok(Self(text))
    }
}

#[derive(Clone, Copy, Deserialize, Serialize, sqlx::Type)]
#[serde(try_from = "Value")]
#[sqlx(transparent)]
pub struct Variance(f64);

impl TryFrom<Value> for Variance {
    type Error = &'static str;

    fn try_from(value: Value) -> Result<Self, Self::Error> {
        let number = match &value {
            Value::Number(number) => number.as_f64(),
            Value::String(text) => text.parse().ok(),
            _ => None,
        };
        number
            .filter(|variance: &f64| variance.is_finite())
            .map(Self)
            .ok_or("needs a finite number")
    }
}

/// Reads the spellings Federation's `logged_at` accepts, which differ slightly from the RFC 3339 parser's.
fn parse_timestamp(mut text: String) -> Option<DateTime<Utc>> {
    if text.contains([' ', 't', 'z']) {
        return None;
    }
    // A time may leave out its seconds.
    if matches!(text.as_bytes().get(16), Some(b'Z' | b'+' | b'-')) {
        text.insert_str(16, ":00");
    }
    Some(DateTime::parse_from_rfc3339(&text).ok()?.to_utc())
}

#[derive(Deserialize, Serialize, sqlx::Type)]
#[serde(try_from = "String")]
#[sqlx(transparent)]
pub struct ObservedAt(DateTime<Utc>);

impl TryFrom<String> for ObservedAt {
    type Error = &'static str;

    fn try_from(text: String) -> Result<Self, Self::Error> {
        let observed =
            parse_timestamp(text).ok_or("needs an ISO 8601 date and time ending in Z or +hh:mm")?;
        // BigQuery timestamps cannot hold other years.
        if !(1..=9999).contains(&observed.year()) {
            return Err("must fall in years 1 to 9999 in UTC");
        }
        Ok(Self(observed))
    }
}

/// A record version, accepted as 7 or "7" as the reference service does.
#[derive(Deserialize)]
#[serde(try_from = "Value")]
pub struct Version(pub i32);

impl TryFrom<Value> for Version {
    type Error = &'static str;

    fn try_from(value: Value) -> Result<Self, Self::Error> {
        let number = match &value {
            Value::Number(number) => number.as_i64(),
            Value::String(text) => text.parse().ok(),
            _ => None,
        };
        number
            .and_then(|version| i32::try_from(version).ok())
            .filter(|version| *version >= 1)
            .map(Self)
            .ok_or("needs a positive integer")
    }
}

#[derive(Serialize, sqlx::FromRow)]
pub struct LogRecord {
    pub id: Uuid,
    pub sector: String,
    pub logic_state: LogicState,
    pub sensor_variance: f64,
    pub observation_notes: String,
    pub observed_at: DateTime<Utc>,
    pub version: i32,
    pub created_at: DateTime<Utc>,
    pub updated_at: DateTime<Utc>,
}

#[derive(Serialize)]
pub struct NewLog {
    pub sector: Text,
    pub logic_state: LogicState,
    pub sensor_variance: Variance,
    pub observation_notes: Text,
    pub observed_at: ObservedAt,
}

/// The mutable fields; `None` leaves a field as it is.
#[derive(Serialize)]
pub struct LogChanges {
    #[serde(skip_serializing_if = "Option::is_none")]
    pub logic_state: Option<LogicState>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub sensor_variance: Option<Variance>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub observation_notes: Option<Text>,
}

// Fields are taken one at a time, so a rejection names the field and an explicit null is not read as absent.
fn take<T: DeserializeOwned>(fields: &mut Fields, name: &str) -> Result<Option<T>, String> {
    fields
        .remove(name)
        .map(|value| T::deserialize(value).map_err(|error| format!("{name}: {error}")))
        .transpose()
}

fn require<T: DeserializeOwned>(fields: &mut Fields, name: &str) -> Result<T, String> {
    take(fields, name)?.ok_or_else(|| format!("{name} is required"))
}

fn refuse_leftovers(fields: &Fields) -> Result<(), String> {
    match fields.keys().next() {
        Some(name) => Err(format!("{name:?} is not an accepted field")),
        None => Ok(()),
    }
}

pub fn parse_new_log(mut fields: Fields) -> Result<NewLog, String> {
    let new_log = NewLog {
        sector: require(&mut fields, "sector")?,
        logic_state: require(&mut fields, "logic_state")?,
        sensor_variance: require(&mut fields, "sensor_variance")?,
        observation_notes: require(&mut fields, "observation_notes")?,
        observed_at: require(&mut fields, "observed_at")?,
    };
    refuse_leftovers(&fields)?;
    Ok(new_log)
}

pub fn parse_patch(mut fields: Fields) -> Result<(i32, LogChanges), String> {
    let Version(version) = require(&mut fields, "version")?;
    let changes = LogChanges {
        logic_state: take(&mut fields, "logic_state")?,
        sensor_variance: take(&mut fields, "sensor_variance")?,
        observation_notes: take(&mut fields, "observation_notes")?,
    };
    refuse_leftovers(&fields)?;
    if changes.logic_state.is_none()
        && changes.sensor_variance.is_none()
        && changes.observation_notes.is_none()
    {
        return Err("an update needs version plus at least one mutable field".into());
    }
    Ok((version, changes))
}

/// A synthesized escalation must replace every mutable field.
pub fn parse_escalation(mut fields: Fields) -> Result<LogChanges, String> {
    let changes = LogChanges {
        logic_state: Some(require(&mut fields, "logic_state")?),
        sensor_variance: Some(require(&mut fields, "sensor_variance")?),
        observation_notes: Some(require(&mut fields, "observation_notes")?),
    };
    refuse_leftovers(&fields)?;
    Ok(changes)
}

pub fn parse_versioned(mut fields: Fields) -> Result<i32, String> {
    let Version(version) = require(&mut fields, "version")?;
    refuse_leftovers(&fields)?;
    Ok(version)
}

pub fn read_request<T>(
    body: &[u8],
    parse: impl FnOnce(Fields) -> Result<T, String>,
) -> Result<T, Problem> {
    let fields = serde_json::from_slice(body)
        .map_err(|error| Problem::invalid(format!("request body is not a JSON object: {error}")))?;
    parse(fields).map_err(Problem::invalid)
}

pub fn log_not_found(raw_id: &str) -> Problem {
    Problem::new(
        StatusCode::NOT_FOUND,
        format!("Vulcan log {raw_id:?} does not exist"),
    )
}

pub fn parse_log_id(raw_id: &str) -> Result<Uuid, Problem> {
    // Only the 36-character hyphenated form; the parser alone would also accept braces and URNs.
    Uuid::try_parse(raw_id)
        .ok()
        .filter(|_| raw_id.len() == 36)
        .ok_or_else(|| log_not_found(raw_id))
}
