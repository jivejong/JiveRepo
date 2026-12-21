"""Concise SPEC.md summary exposed as the ledger://spec/summary MCP resource."""

from __future__ import annotations

_SPEC_SUMMARY = """# Quadrant Subspace Ledger — SPEC Summary (v0.3, Tier T1)

## Uniform Eight-Route HTTP Contract (ports 8081–8086)
- `GET /health` → `200 {"status": "healthy"}` or `503` Problem Details when Postgres is unreachable.
- `GET /logs` → `200` unpaged JSON array ordered by `id`.
- `GET /logs/{id}` → `200` record or `404` Problem Details.
- `POST /logs` → `201` created record (`version: 1`).
- `PATCH /logs/{id}` → `200` updated record (`version` incremented atomically; body must include current `version` plus ≥1 non-null mutable field).
- `DELETE /logs/{id}?version={n}` → `200 {"status": "DELETED", "record_id", "version", "trace_id"}` (hard delete; `409` on stale version, `404` if missing).
- `POST /simulate/create` (optional `?explain=true`, empty body) → `201` Execution Trace (`DC-05`). **Metered Gemini 3.1 Flash-Lite call** (`maxOutputTokens: 512`).
- `POST /simulate/escalate/{id}` (optional `?explain=true`, body `{"version": n}`) → `200` Execution Trace (`DC-05`). Pre-checks `404`/`409` before calling Gemini. **Metered Gemini 3.1 Flash-Lite call**.

### Borg Routes (Ferengi service, port 8081)
- `POST /borg/assimilate` → `200` batch result (`SHARE` locks across all 6 faction tables + `bronze.audit_events`, free BigQuery NDJSON `WRITE_TRUNCATE` load into `subspace_silver.staging_batch`, GoogleSQL `MERGE` into `subspace_silver.unified_logs`, then advances `bronze.borg_watermarks`).
- `GET /borg/dashboard` → `200 {unified_logs, counts_by_faction_severity, assimilation_overview, watermarks}` (24h cached Gold views + live watermarks).

### Cross-Cutting Headers
- `X-Trace-Id`: Optional caller trace identifier (UUIDv4 generated if omitted); echoed on every success and error response.
- `Idempotency-Key`: Optional on mutating routes; acquires `pg_advisory_xact_lock`, stores SHA-256 of canonical request on success only, replays identical requests without repeating work/synthesis, and returns `422` on payload mismatch.

## Faction Schemas (DC-01)

| Faction | Port | Runtime | ID Type | Immutable Fields | Mutable Fields & Constraints |
| --- | --- | --- | --- | --- | --- |
| `ferengi` | `8081` | `python/fastapi` | `SERIAL` int | `id`, `sector`, `created_at` | `latinum_net` (`NUMERIC(14,2)` string/num, returned as string), `contract_state` (`NEGOTIATING`/`EXECUTED`/`DISPUTED`/`LIQUIDATED`), `cargo_manifest` (JSON object, default `{}`), `summary` (non-empty text) |
| `federation` | `8082` | `csharp/aspnetcore` | `UUID` | `id`, `sector`, `logged_at` (required UTC/offset ISO-8601), `created_at` | `directive_code` (text), `alert_condition` (`GREEN`/`YELLOW`/`RED`), `hail_payload` (JSON object, default `{}`) |
| `cardassian` | `8083` | `java/spring-boot` | `BIGINT IDENTITY` | `id`, `sector`, `operative_badge`, `created_at` | `clearance_level` (int `1–10`), `audit_hash` (64 lowercase hex chars; service computes SHA-256 on simulate), `interrogation_notes` (text) |
| `klingon` | `8084` | `go/net-http` | `TEXT` (`KLG-{uuid}`, optional on create) | `id`, `sector`, `house_name`, `created_at` | `threat_rating` (int `1–10`), `honor_status` (`GLORIOUS`/`CONTESTED`/`DISHONORED`), `battle_epoch` (Unix seconds `-62135596800`..`253402300799`) |
| `romulan` | `8085` | `typescript/fastify` | `UUID` | `id`, `sector`, `created_at` | `cloak_state` (`ENGAGED`/`FLUCTUATING`/`DISENGAGED`), `subspace_drift` (`NUMERIC(10,4)` string/num, returned as 4-decimal string), `telemetry` (JSON object, default `{}`; safe double/integer bounds) |
| `vulcan` | `8086` | `rust/axum` | `UUID` | `id`, `sector`, `observed_at` (required UTC/offset ISO-8601, years 1–9999), `created_at` | `logic_state` (`OPTIMAL`/`ANOMALOUS`/`PARADOXICAL`/`ILLOGICAL`), `sensor_variance` (finite `f64` number/numeric string, returned as JSON number), `observation_notes` (text, no NUL bytes) |

## Data Contracts (DC-01 through DC-06)
- **DC-01 — Faction Log Records:** Six distinct faction schemas, each with a primary identifier, immutable `sector`, domain attributes, integer `version` initialized to `1`, `created_at`, and `updated_at`. Deleted records are hard-deleted from the operational store.
- **DC-02 — Idempotency Record:** Composite key `(faction, idempotency_key)`, SHA-256 `request_hash`, integer `status_code`, serialized `response_body` (`JSONB`), and `created_at`.
- **DC-03 — Audit Event Record:** Monotonic `id`, `faction`, `entity_id`, `action` (`CREATE`, `ESCALATE`, `PATCH`, `DELETE`), `record_version`, `trace_id`, `diff_jsonb`, and `occurred_at`. Written atomically inside the mutation transaction; rejected writes create zero audit rows.
- **DC-04 — Unified Analytical Record:** Normalized BigQuery Silver record containing `source_faction`, `source_id`, `sector`, `canonical_severity` (`LOW`/`MEDIUM`/`HIGH`/`CRITICAL`), `unified_timestamp`, and raw faction attributes; synchronized via batch load and GoogleSQL `MERGE`, including tombstone removal of deleted records.
- **DC-05 — Execution Trace Envelope:** Uniform response containing `trace_id`, `faction`, `runtime`, `total_duration_ms`, `outcome` (`status`, `record_id`, `version`, `record`), and ordered `plan_nodes`: `1_LLM_SYNTHESIS` (with `prompt_tokens`, `completion_tokens`, `max_output_tokens`), `2_TYPE_BOUNDARY`, `3_DB_TRANSACTION` (plus `query_plan` when `?explain=true`), and `4_BORG_ASSIMILATION` (`QUEUED_FOR_MANUAL_BATCH`).
- **DC-06 — Problem Details Envelope:** RFC 9457 error payload (`application/problem+json`) containing `type`, `title`, `status`, `detail`, and `trace_id` for validation/idempotency mismatch (`422`), not-found (`404`), version-conflict (`409`), and upstream synthesis/BigQuery (`502`/`503`) failures.

## Non-Goals (Tier T1)
- No authentication/authorization (loopback-only public Tier T1 policy).
- No third-party LLM SDKs, no metered BigQuery streaming inserts, no background assimilation polling, and no pre-seeded synthetic datasets.
"""


def build_spec_summary() -> str:
    """Return a concise Markdown summary of SPEC.md (DC-01 through DC-06)."""
    return _SPEC_SUMMARY.strip() + "\n"
