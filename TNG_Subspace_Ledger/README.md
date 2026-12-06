# Quadrant Subspace Ledger

A Star Trek: The Next Generation themed log system shared by six faction services—Ferengi (Python/FastAPI/psycopg3, port `8081`), Federation (C# .NET 11/Npgsql/Dapper, port `8082`), Cardassian (Java 25/Spring Boot/JdbcClient, port `8083`), Klingon (Go/`net/http`/pgx/sqlc, port `8084`), Romulan (Node.js 24/TypeScript/Fastify/Zod/pg, port `8085`), and Vulcan (Rust/axum/sqlx/serde, port `8086`)—all implementing the same eight-route transactional HTTP contract over PostgreSQL, direct HTTPS Gemini 3.1 Flash-Lite synthesis, on-demand BigQuery batch assimilation, and a zero-build single-file operations console and analytics dashboard served from port `8081`.

See [SPEC.md](SPEC.md) for the requirements.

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
