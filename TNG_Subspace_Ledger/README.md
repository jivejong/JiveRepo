# Quadrant Subspace Ledger

A Star Trek: The Next Generation themed polyglot backend and analytics system. Six independent faction services—written in Python, C#, Java, Go, TypeScript, and Rust—implement the exact same eight-route transactional HTTP contract over PostgreSQL, direct HTTPS AI payload synthesis with Gemini 3.1 Flash-Lite, on-demand medallion ELT into Google BigQuery, and a zero-build single-file operations console and cross-faction analytics dashboard.

See [SPEC.md](SPEC.md) for the locked requirements and data contracts.

## Architecture

```mermaid
flowchart LR
    Console["Operations Console & Dashboard<br/>(console/index.html on :8081)"]
    MCP["Optional MCP Sidecar<br/>(mcp_sidecar/ stdio or :8090)"]
    subgraph Factions["Six Polyglot Faction Services (localhost:8081-8086)"]
        F1["Ferengi :8081<br/>Python / FastAPI / psycopg3<br/>+ Borg Router & Console"]
        F2["Federation :8082<br/>C# .NET 11 / Dapper"]
        F3["Cardassian :8083<br/>Java 25 / Spring Boot / JdbcClient"]
        F4["Klingon :8084<br/>Go / net/http / pgx / sqlc"]
        F5["Romulan :8085<br/>Node 24 / TS / Fastify / pg"]
        F6["Vulcan :8086<br/>Rust / axum / sqlx"]
    end
    Gemini["Gemini 3.1 Flash-Lite<br/>Direct HTTPS REST (no SDK)"]
    PG[("PostgreSQL 17 (Bronze)<br/>6 faction tables + idempotency_keys<br/>+ audit_events + borg_watermarks")]
    BQ[("Google BigQuery (Silver & Gold)<br/>staging_batch -> MERGE -> unified_logs<br/>Gold Views (24h query cache)")]

    Console -->|CORS HTTP + X-Trace-Id| Factions
    MCP -.->|HTTP + X-Trace-Id / Idempotency-Key| Factions
    Factions -->|POST /simulate/*| Gemini
    Factions -->|Explicit SQL txns, pool 5-10| PG
    F1 -->|POST /borg/assimilate<br/>Batch Load + MERGE| BQ
    F1 -->|GET /borg/dashboard<br/>Cached Gold Views| BQ
```

## What the Pipeline Does

1. **Operational Bronze CRUD & Concurrency Control (`8081`–`8086` -> PostgreSQL `bronze`):**
   - Each faction service validates incoming payloads strictly at its language boundary, rejecting unknown fields, immutable-field edits, null patch fields, and precision overflows with RFC 9457 Problem Details (`application/problem+json`, `422`).
   - Updates (`PATCH /logs/{id}`) and hard deletes (`DELETE /logs/{id}?version={n}`) enforce optimistic locking atomically via `WHERE id = $1 AND version = $2`, returning `404` when absent and `409` on stale versions.
   - Optional `Idempotency-Key` headers acquire a transaction-scoped PostgreSQL advisory lock (`pg_advisory_xact_lock`), hash the canonical request (`METHOD|PATH|QUERY|CANONICAL_JSON_BODY`) with SHA-256, replay saved outcomes without repeating work or synthesis, and reject key reuse with a different payload (`422`).
   - Every committed `CREATE`, `PATCH`, `ESCALATE`, or `DELETE` atomically writes an immutable row to `bronze.audit_events` inside the same database transaction; rejected mutations write zero audit rows.

2. **AI Payload Synthesis & Uniform Execution Traces (`POST /simulate/*` -> Gemini REST):**
   - `/simulate/create` and `/simulate/escalate/{id}` call Gemini 3.1 Flash-Lite directly over HTTPS REST (no LLM SDK) with `thinkingLevel: "minimal"`, a strict `responseJsonSchema`, and a hard `maxOutputTokens: 512` ceiling.
   - Escalations pre-check record existence (`404`) and version (`409`) before calling Gemini so doomed requests spend zero tokens. Upstream outages, timeouts, `429`/`503`, `finishReason: "MAX_TOKENS"`, or schema violations fail fast (`502`/`503`) with zero database writes.
   - Every simulated response returns a standardized four-stage execution trace (`1_LLM_SYNTHESIS` with prompt/completion/max token counts, `2_TYPE_BOUNDARY`, `3_DB_TRANSACTION`, `4_BORG_ASSIMILATION`) echoing `X-Trace-Id`. Passing `?explain=true` attaches non-mutating `EXPLAIN (FORMAT JSON)` planner metrics to `3_DB_TRANSACTION.query_plan`.

3. **On-Demand Medallion Assimilation (`POST /borg/assimilate` -> BigQuery Silver):**
   - Triggered explicitly by an operator (serialized via an async lock), the Borg router on port `8081` opens one PostgreSQL transaction that locks all six faction tables and `bronze.audit_events` in `SHARE` mode to capture a consistent watermark timestamp without missing in-flight commits.
   - It extracts incremental upserts (`updated_at > last_extracted_at`) across all six faction tables plus `'DELETE'` tombstones (`occurred_at > last_extracted_at`) from `bronze.audit_events` (if an identifier was deleted and re-created, the live row wins).
   - Non-empty batches are uploaded via a single free BigQuery NDJSON `WRITE_TRUNCATE` Batch Load job into `subspace_silver.staging_batch` (no metered streaming inserts), followed by one GoogleSQL `MERGE` into `subspace_silver.unified_logs` that deletes matched tombstones, upserts active records, and computes `canonical_severity` (`LOW`/`MEDIUM`/`HIGH`/`CRITICAL`) and `unified_timestamp` deterministically in SQL.
   - `bronze.borg_watermarks` advances only after BigQuery succeeds; BigQuery errors return `502` and leave watermarks unchanged for safe retry.

4. **Analytics Dashboard & Operations Console (`GET /borg/dashboard`, `GET /` on `8081`):**
   - `GET /borg/dashboard` queries `subspace_silver.unified_logs` and two Gold SQL views (`subspace_gold.faction_severity_summary` and `subspace_gold.assimilation_overview`) with BigQuery 24-hour query caching enabled, combined with live `bronze.borg_watermarks`.
   - `console/index.html` is a zero-build single-file browser client that triggers CRUD, synthesis (with optional `?explain=true`), two-request concurrent version-conflict simulations sharing one `X-Trace-Id`, and assimilation while rendering live traces, RFC 9457 problems, and cross-faction analytics.

5. **Optional MCP Sidecar (`mcp_sidecar/` -> Faction & Borg HTTP Routes):**
   - Exposes 9 tools over `stdio` (default) or loopback-only `streamable-http` (`127.0.0.1:8090`): read tools (`list_logs`, `get_log`, `get_borg_dashboard`), CRUD write tools (`create_log`, `update_log`, `delete_log` reusing a stable `Idempotency-Key` across transient transport retries), opt-in metered Gemini synthesis tools (`simulate_create_log`, `simulate_escalate_log`, no auto-retry on `502`/`503`), and confirm-gated `assimilate_borg(confirm=true)`.
   - Publishes 2 resources (`ledger://spec/summary` and live `ledger://borg/dashboard`), preserves RFC 9457 `application/problem+json` fields (`type`, `title`, `status`, `detail`, `trace_id`) as structured MCP tool errors, and requires no credentials inside the sidecar.

## Tech Stack

| Faction | Port | Runtime & Framework | Database Layer | Validation | Native PostgreSQL Idioms Exercised |
| --- | --- | --- | --- | --- | --- |
| **Ferengi** (+ Borg & Console) | `8081` | Python 3.14, FastAPI, Uvicorn | `psycopg` v3 async + `psycopg-pool` | Pydantic v2 | `SERIAL` PK, exact `NUMERIC(14,2)` (`Decimal`), `JSONB` manifest |
| **Federation** | `8082` | C# .NET 11, Minimal APIs | `Npgsql` + `Dapper` | `System.Text.Json` + custom validators | `UUID` PK, `TIMESTAMPTZ` (`DateTimeOffset`), `JSONB` hail payload |
| **Cardassian** | `8083` | Java 25, Spring Boot 4.2 | HikariCP + `JdbcClient` | Jackson + Bean Validation | `BIGINT IDENTITY` PK & version, `INT` range `1–10`, `CHAR(64)` SHA-256 `audit_hash` |
| **Klingon** | `8084` | Go 1.27, stdlib `net/http` | `pgx/v5` pool + `sqlc` | `encoding/json/v2` strict decode | Caller/service `TEXT` PK (`KLG-{uuid}`), `BIGINT` Unix `battle_epoch`, `INT` `1–10` |
| **Romulan** | `8085` | Node.js 24, TypeScript 7, Fastify 5 | `pg.Pool` | Zod 4 + safe-integer JSON reviver | `UUID` PK, string-safe `NUMERIC(10,4)` drift, `JSONB` telemetry |
| **Vulcan** | `8086` | Rust (2024), `axum` 0.8 | `sqlx` 0.9 (runtime-checked, no build DB) | `serde` / `serde_json` (`float_roundtrip`) | Custom PG `ENUM` (`bronze.logic_status`), `DOUBLE PRECISION` (`f64`), `UUID` PK |

**Shared infrastructure:**
- **Bronze store:** PostgreSQL 17 (`assets/postgres_ddl.sql`), connection pools capped at `5–10` per service.
- **Silver/Gold warehouse:** Google BigQuery (`warehouse/create_bigquery_objects.py`), Always Free Batch Load + GoogleSQL `MERGE` + 24h cached Gold SQL views.
- **Synthesis:** Direct HTTPS REST to `gemini-3.1-flash-lite` (`v1beta` `generateContent`).
- **Delivery:** Six multi-stage Dockerfiles running as non-root users (`nobody`, `app`, `node`), orchestrated by `docker-compose.yml` with loopback-only port publishing and bash `/dev/tcp` healthchecks.
- **Verification:** Shared Python black-box contract harness (`harness/verify.py`) with a local HTTP Gemini stub (`harness/gemini_stub.py`).
- **Optional MCP sidecar:** Python 3.14, official `mcp` SDK (`2.4.0`, `MCPServer`), `httpx`, standalone `mcp_sidecar/Dockerfile` and `mcp_sidecar/docker-compose.mcp.yml` overlay (`127.0.0.1:8090`), and offline `pytest` suite (`httpx.MockTransport`).

## Engineering Skills & Patterns Represented

- **Polyglot API & wire-contract parity:** Six languages implementing one identical HTTP, timestamp (`UTC Z`), error (`RFC 9457`), and execution-trace contract verified by a single shared black-box suite.
- **Explicit SQL without heavy ORMs:** Hand-written parameterized SQL and explicit transaction boundaries across six distinct database drivers (`psycopg3`, `Dapper`, `JdbcClient`, `pgx`/`sqlc`, `pg`, `sqlx`).
- **Optimistic concurrency control:** Atomic compare-and-increment updates and version-checked hard deletes (`WHERE id = $1 AND version = $2`) tested under concurrent conflicting writes.
- **Transactional idempotency:** Request canonicalization, SHA-256 payload fingerprinting, and `pg_advisory_xact_lock` serialization committing the mutation and idempotency record atomically.
- **Immutable audit logging & CDC tombstones:** Atomic `bronze.audit_events` writes powering both auditability and downstream warehouse delete propagation.
- **Cost-bounded, fail-fast LLM integration:** Direct HTTPS REST calls without third-party SDKs, strict JSON schema output, `maxOutputTokens` enforcement, token-usage telemetry, and pre-LLM conflict short-circuiting.
- **Non-mutating query diagnostics:** Opt-in `?explain=true` executing `EXPLAIN (FORMAT JSON)` without altering persisted rows or sequences.
- **Free-tier medallion ELT:** Lock-consistent incremental watermarks, `WRITE_TRUNCATE` NDJSON batch staging, deterministic SQL-side canonical normalization inside `MERGE`, and 24-hour cached Gold views.
- **Observability & error hygiene:** Caller-propagated `X-Trace-Id` across success and error responses, uniform RFC 9457 Problem Details, and database-outage readiness recovery.
- **Container security & contract testing:** Multi-stage non-root images, runtime read-only credential mounts, loopback-only binding, and deterministic black-box testing via a local external-I/O stub.

## Prerequisites

- Docker and Docker Compose (runs PostgreSQL 17 and all six containerized services)
- Python 3.14 (to run `warehouse/create_bigquery_objects.py` and `harness/verify.py`)
- A Gemini API key (`GEMINI_API_KEY`)
- A Google Cloud project with BigQuery enabled and a local credentials JSON file (`GOOGLE_APPLICATION_CREDENTIALS`)

## Setup

1. Copy `.env.example` to `.env` and fill in `GEMINI_API_KEY`, `GCP_PROJECT_ID`, and `GOOGLE_APPLICATION_CREDENTIALS` (the BigQuery dataset names default in `.env.example` to `subspace_silver` and `subspace_gold`).
2. Create a Python virtual environment and install the warehouse/harness dependency:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\pip.exe install -r requirements.txt
   ```
3. Initialize the BigQuery Silver tables and Gold views (safe to run repeatedly):
   ```powershell
   .\.venv\Scripts\python.exe warehouse\create_bigquery_objects.py
   ```
4. Build and start PostgreSQL and all six faction services:
   ```powershell
   docker compose up --build -d --wait
   ```

## Usage

Open `http://127.0.0.1:8081/` in a browser to use the operations console and cross-faction analytics dashboard.

Every faction service (`127.0.0.1:8081`–`8086`) exposes:
- `GET /health`
- `GET /logs` and `GET /logs/{id}`
- `POST /logs`
- `PATCH /logs/{id}` (JSON body includes `version` and mutable fields)
- `DELETE /logs/{id}?version={n}`
- `POST /simulate/create` and `POST /simulate/escalate/{id}` (optional `?explain=true`)

State-changing routes accept `Idempotency-Key`, and all routes accept and echo `X-Trace-Id`. Port `8081` also exposes `POST /borg/assimilate` and `GET /borg/dashboard`.

Example (create and read a Ferengi log):
```powershell
curl -s -X POST http://127.0.0.1:8081/logs -H "Content-Type: application/json" -d '{"sector":"Ferenginar","latinum_net":"1250.50","contract_state":"NEGOTIATING","summary":"Opening bid."}'
curl -s http://127.0.0.1:8081/logs
```

Verify the stack with the black-box harness (start Compose with `GEMINI_API_BASE_URL=http://host.docker.internal:8099` so synthesis routes hit the local stub on port `8099`):
```powershell
.\.venv\Scripts\python.exe harness\verify.py --check-infra
.\.venv\Scripts\python.exe harness\verify.py --all-factions --borg
```

### Optional MCP Sidecar

See [mcp_sidecar/README.md](mcp_sidecar/README.md) for full tool, resource, and error-mapping documentation.

```powershell
# Local stdio mode (default)
.\mcp_sidecar\.venv\Scripts\python.exe -m mcp_sidecar.server

# Optional Compose overlay (loopback-only on 127.0.0.1:8090)
docker compose -f docker-compose.yml -f mcp_sidecar/docker-compose.mcp.yml up -d --build mcp-sidecar

# Offline test suite (no live Postgres, Gemini, or BigQuery)
.\mcp_sidecar\.venv\Scripts\python.exe -m pytest -v mcp_sidecar\tests\test_sidecar.py
```

## Configuration

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection URL (Compose sets `postgresql://subspace:subspace@postgres:5432/subspace`) |
| `LISTEN_HOST` | Bind address for each faction service (default `127.0.0.1`; Compose sets `0.0.0.0` with ports published on `127.0.0.1` only) |
| `GEMINI_API_KEY` | API key sent in `x-goog-api-key` for Gemini synthesis requests |
| `GEMINI_API_BASE_URL` | Gemini API base URL (default `https://generativelanguage.googleapis.com`; set `http://host.docker.internal:8099` for containerized harness runs) |
| `GCP_PROJECT_ID` | Google Cloud project hosting the BigQuery datasets |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to the GCP credentials JSON file (mounted read-only into the `ferengi` container by Compose) |
| `BQ_DATASET_SILVER` | BigQuery Silver dataset name (`subspace_silver`) |
| `BQ_DATASET_GOLD` | BigQuery Gold dataset name (`subspace_gold`) |
| `FACTION_BASE_URLS` | Optional `mcp_sidecar/` JSON object or CSV `faction=url` override (defaults to `http://127.0.0.1:8081`–`8086`) |
| `BORG_BASE_URL` | Optional `mcp_sidecar/` override for `/borg/*` routes (defaults to resolved `ferengi` URL) |
| `MCP_TRANSPORT` | Optional `mcp_sidecar/` transport: `stdio` (default) or `streamable-http` |
| `MCP_HOST` | Optional `mcp_sidecar/` bind address for `streamable-http` (default `127.0.0.1`) |
| `MCP_PORT` | Optional `mcp_sidecar/` listen port for `streamable-http` (default `8090`) |
