# Quadrant Subspace Ledger

Six backend services, six languages, one HTTP contract they all agree on, which is more than most committees manage. The theme is Star Trek: The Next Generation; the plumbing is PostgreSQL, Google BigQuery and Gemini.

## Description

Each of six "faction" services keeps its own kind of log in PostgreSQL. They are written in Python, C#, Java, Go, TypeScript and Rust, and all implement the same eight-route transactional contract, so you can compare how each language handles the same problems.

Around them you get:

- AI-generated records and escalations from Gemini 3.1 Flash-Lite, called directly over HTTPS
- on-demand loading of all six factions into BigQuery
- a single-file operations console and cross-faction analytics dashboard, with no build step
- an optional [MCP sidecar](mcp_sidecar/README.md) for MCP clients

[SPEC.md](SPEC.md) holds the locked requirements and data contracts.

## Design/Architecture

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

The data moves through three layers: PostgreSQL holds the live records (Bronze), BigQuery holds the merged copy (Silver), and SQL views summarize it (Gold).

### The factions

| Faction | Port | Stack | Data access and validation | PostgreSQL types on show |
| --- | --- | --- | --- | --- |
| Ferengi (plus Borg and console) | `8081` | Python 3.14, FastAPI, Uvicorn | `psycopg` v3 async, Pydantic v2 | `SERIAL`, `NUMERIC(14,2)`, `JSONB` |
| Federation | `8082` | C# .NET 11 Minimal APIs | `Npgsql` + `Dapper`, `System.Text.Json` with custom validators | `UUID`, `TIMESTAMPTZ`, `JSONB` |
| Cardassian | `8083` | Java 25, Spring Boot 4.2 | HikariCP + `JdbcClient`, Jackson + Bean Validation | `BIGINT IDENTITY`, `INT` range `1–10`, `CHAR(64)` |
| Klingon | `8084` | Go 1.27, `net/http` | `pgx/v5` + `sqlc`, `encoding/json/v2` | `TEXT` key (`KLG-{uuid}`), `BIGINT` Unix time, `INT` `1–10` |
| Romulan | `8085` | Node.js 24, TypeScript 7, Fastify 5 | `pg`, Zod 4 | `UUID`, `NUMERIC(10,4)`, `JSONB` |
| Vulcan | `8086` | Rust 2024, `axum` 0.8 | `sqlx` 0.9 (runtime-checked), `serde` | custom `ENUM`, `DOUBLE PRECISION`, `UUID` |

### Writing records

- Each service validates payloads at its own boundary. Unknown fields, edits to immutable fields, null patch fields and excess precision get a `422` in RFC 9457 Problem Details form (`application/problem+json`). [Notes](#notes) lists the inputs that still slip through.
- `PATCH` and `DELETE` require the record's current `version`. A missing record gets `404`; a stale version gets `409`.
- With an `Idempotency-Key` header, a repeated request returns the saved outcome without writing or calling Gemini again. The same key with a different payload gets `422`.
- Every committed create, patch, escalation or delete writes an audit row in the same transaction. Rejected requests write none.

### Simulated records

- `/simulate/create` and `/simulate/escalate/{id}` call Gemini with `thinkingLevel: "minimal"`, a strict `responseJsonSchema` and `maxOutputTokens: 512`.
- Escalation checks `404` and `409` before calling Gemini, so a doomed request spends no tokens.
- Outages, timeouts, truncated replies and schema violations return `502` or `503` and write nothing.
- Each response carries a four-stage trace: `1_LLM_SYNTHESIS` (with token counts), `2_TYPE_BOUNDARY`, `3_DB_TRANSACTION` and `4_BORG_ASSIMILATION`.
- `?explain=true` adds the `EXPLAIN (FORMAT JSON)` query plan to the database stage without changing any rows.

### Assimilation and dashboard

Assimilation runs only when you ask for it, through `POST /borg/assimilate` on port `8081`. The Borg, at least, waits for permission here.

1. It locks the six faction tables and the audit table in `SHARE` mode to take a consistent timestamp.
2. It collects rows changed since the last run, plus deletions from the audit table. If an identifier was deleted and re-created, the live row wins.
3. It batch-loads them into `subspace_silver.staging_batch` and runs one `MERGE` into `subspace_silver.unified_logs`, which also assigns a common severity (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) and timestamp.
4. It advances the watermarks only after BigQuery succeeds. On a BigQuery error it returns `502`, and you can retry.

`GET /borg/dashboard` reads `unified_logs`, the two Gold views (`faction_severity_summary` and `assimilation_overview`, with 24-hour query caching) and the live watermarks.

## Quick start

Run these from `TNG_Subspace_Ledger/` in PowerShell.

1. Copy the example settings, then fill in `GEMINI_API_KEY`, `GCP_PROJECT_ID` and `GOOGLE_APPLICATION_CREDENTIALS`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Create a virtual environment and install the warehouse and test dependency:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\pip.exe install -r requirements.txt
   ```
3. Load `.env` into your shell. Docker Compose reads the file itself, but the Python scripts do not:
   ```powershell
   Get-Content .env | Where-Object { $_ -match '^\w+=.' } | ForEach-Object { $name, $value = $_ -split '=', 2; Set-Item "env:$name" $value }
   ```
4. Create the BigQuery tables and views (safe to run repeatedly):
   ```powershell
   .\.venv\Scripts\python.exe warehouse\create_bigquery_objects.py
   ```
5. Build and start PostgreSQL and the six services:
   ```powershell
   docker compose up --build -d --wait
   ```
6. Open `http://127.0.0.1:8081/`.

## Requirements

- Docker and Docker Compose
- Python 3.14
- A Gemini API key
- A Google Cloud project with BigQuery enabled, and a local credentials JSON file

## Configuration

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection URL (Compose sets `postgresql://subspace:subspace@postgres:5432/subspace`) |
| `LISTEN_HOST` | Bind address for each service (default `127.0.0.1`; Compose sets `0.0.0.0` and publishes ports on `127.0.0.1` only) |
| `GEMINI_API_KEY` | Sent to Gemini in the `x-goog-api-key` header |
| `GEMINI_API_BASE_URL` | Gemini base URL (default `https://generativelanguage.googleapis.com`) |
| `GCP_PROJECT_ID` | Google Cloud project that holds the BigQuery datasets |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to the GCP credentials JSON file (Compose mounts it read-only into the `ferengi` container) |
| `BQ_DATASET_SILVER` | Silver dataset name (`subspace_silver` in `.env.example`) |
| `BQ_DATASET_GOLD` | Gold dataset name (`subspace_gold` in `.env.example`) |

The sidecar has [its own variables](mcp_sidecar/README.md#configuration).

## Usage

The console at `http://127.0.0.1:8081/` creates, updates and deletes records, runs simulations and version conflicts, triggers assimilation, and shows the traces and dashboard.

Every service on `8081`–`8086` has these routes:

- `GET /health`
- `GET /logs` and `GET /logs/{id}`
- `POST /logs`
- `PATCH /logs/{id}` (the body includes `version` and the fields to change)
- `DELETE /logs/{id}?version={n}`
- `POST /simulate/create` and `POST /simulate/escalate/{id}` (optional `?explain=true`)

State-changing routes accept `Idempotency-Key`, and all routes accept and echo `X-Trace-Id`. Port `8081` also has `POST /borg/assimilate` and `GET /borg/dashboard`.

Create a Ferengi log and list the logs:

```powershell
$body = '{"sector":"Ferenginar","latinum_net":"1250.50","contract_state":"NEGOTIATING","summary":"Opening bid."}'
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8081/logs -ContentType "application/json" -Body $body
Invoke-RestMethod http://127.0.0.1:8081/logs
```

To reach the ledger from an MCP client, see the [sidecar README](mcp_sidecar/README.md).

## Tests

One black-box harness, `harness/verify.py`, holds all six services to the same contract.

> **Warning:** `--borg` empties the `unified_logs` table in your configured Silver dataset and resets the watermarks. Do not point it at data you want to keep.

The harness serves a fake Gemini on port `8099`. Load `.env` (Quick start step 3), restart the services against the fake, and run the checks:

```powershell
$env:GEMINI_API_BASE_URL = "http://host.docker.internal:8099"
docker compose up -d --wait
.\.venv\Scripts\python.exe harness\verify.py --check-infra
.\.venv\Scripts\python.exe harness\verify.py --all-factions --borg
```

Then switch back to the real Gemini API:

```powershell
Remove-Item Env:GEMINI_API_BASE_URL
docker compose up -d --wait
```

The sidecar has [its own offline tests](mcp_sidecar/README.md#tests).

## Layout

| Path | Contents |
| --- | --- |
| `ferengi/`, `federation/`, `cardassian/`, `klingon/`, `romulan/`, `vulcan/` | One faction service each (`ferengi/` also holds the Borg routes) |
| `console/` | Single-file operations console and dashboard |
| `assets/` | PostgreSQL DDL |
| `warehouse/` | BigQuery table and view setup |
| `harness/` | Black-box tests and the Gemini stub |
| `mcp_sidecar/` | Optional MCP server |
| `docs/` | Design, plan, engineering log and close-out |

## Skills and Technologies Demonstrated

- **One contract in six languages:** identical routes, UTC `Z` timestamps, RFC 9457 errors and execution traces, checked by one shared test suite.
- **Explicit SQL without heavy ORMs:** parameterized queries and visible transaction boundaries across `psycopg`, `Dapper`, `JdbcClient`, `pgx`/`sqlc`, `pg` and `sqlx`.
- **Concurrency and idempotency:** version-checked updates and deletes, and SHA-256 request fingerprints serialized with `pg_advisory_xact_lock`.
- **Audit and change capture:** atomic audit rows that also carry deletions to the warehouse.
- **Cost-bounded LLM calls:** no SDK, strict output schema, a token ceiling and conflict checks before the call.
- **Batch ELT:** lock-consistent watermarks, free batch loads, `MERGE` normalization and cached views.
- **Containers:** multi-stage images running as non-root users, loopback-only ports, health checks and credentials mounted at run time.

## Notes

**Security:** the services and console have no authentication. Compose publishes their ports on `127.0.0.1` only; keep it that way.

**Known limitations**, open in the [engineering log](docs/ENGINEERING_LOG.md):

- A NUL character in a text field returns `500` on ports `8081`–`8084` instead of `422` (L-046).
- Cardassian accepts an unpaired surrogate and stores it altered (L-046).
- Deeply nested JSON is not limited. A Romulan record nested too deeply for BigQuery blocks assimilation for every faction until you delete it, and Ferengi returns `500` for a moderately nested `cargo_manifest` (L-053).
- Romulan rounds telemetry fractions that a double cannot hold (L-042).

The [close-out report](docs/CLOSE-OUT.md) records verification results and other open items. It predates the MCP sidecar.

## Attribution

Released under the [MIT License](license). Third-party license exceptions are listed in [SPEC.md](SPEC.md).

This is an unofficial fan project. It is not affiliated with or endorsed by the owners of Star Trek.
