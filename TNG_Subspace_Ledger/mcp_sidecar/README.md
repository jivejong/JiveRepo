# Quadrant Subspace Ledger: MCP Sidecar

A thin, optional Model Context Protocol (MCP) server that lets an MCP client work the ledger without learning six ports first.

## Description

The sidecar wraps the [six faction services](../README.md) (`8081`–`8086`) and the Borg assimilation and dashboard routes (`8081/borg/*`). It does not change any service, DDL or warehouse code.

- **Runtime:** Python 3.14, the official `mcp` SDK (`2.4.0`, `MCPServer`) and `httpx`, with no third-party LLM SDKs
- **Authentication:** none; keep it on loopback
- **Credentials:** none; Gemini and BigQuery credentials stay with the faction services

## Quick start

Start the faction services first ([root Quick start](../README.md#quick-start)). Then, from `TNG_Subspace_Ledger/`:

```powershell
python -m venv mcp_sidecar\.venv
.\mcp_sidecar\.venv\Scripts\pip.exe install -r mcp_sidecar\requirements.txt

# stdio mode (default)
.\mcp_sidecar\.venv\Scripts\python.exe -m mcp_sidecar.server
```

For HTTP on `127.0.0.1:8090/mcp` instead:

```powershell
$env:MCP_TRANSPORT = "streamable-http"
.\mcp_sidecar\.venv\Scripts\python.exe -m mcp_sidecar.server
```

Or run it in Docker, published on `127.0.0.1:8090` only:

```powershell
docker compose -f docker-compose.yml -f mcp_sidecar/docker-compose.mcp.yml up -d --build mcp-sidecar
```

## Requirements

- Python 3.14
- The faction services running
- Docker and Docker Compose, for the container option

## Configuration

All variables are optional.

| Variable | Default | Description |
| --- | --- | --- |
| `FACTION_BASE_URLS` | `http://127.0.0.1:8081`–`8086` | JSON object or comma-separated `faction=url` overrides |
| `BORG_BASE_URL` | resolved `ferengi` URL | Base URL for `/borg/*` |
| `MCP_TRANSPORT` | `stdio` | `stdio` or `streamable-http` |
| `MCP_HOST` | `127.0.0.1` | Bind host for `streamable-http` |
| `MCP_PORT` | `8090` | Bind port for `streamable-http` |
| `MCP_HTTP_TIMEOUT_SECONDS` | `10` | Timeout for CRUD and read calls |
| `MCP_SIMULATE_TIMEOUT_SECONDS` | `35` | Timeout for `/simulate/*` (longer than the 30 s Gemini timeout) |
| `MCP_BORG_TIMEOUT_SECONDS` | `60` | Timeout for `/borg/*` |
| `MCP_WRITE_RETRY_ATTEMPTS` | `2` | Total attempts for CRUD writes after a transient `httpx.TransportError` |

## Usage

### Tools

| Tool | HTTP route | Notes |
| --- | --- | --- |
| `list_logs(faction, trace_id?)` | `GET /logs` | Read-only |
| `get_log(faction, id, trace_id?)` | `GET /logs/{id}` | Read-only; URL-encodes the ID |
| `get_borg_dashboard(trace_id?)` | `GET /borg/dashboard` | Read-only |
| `create_log(faction, payload, idempotency_key?, trace_id?)` | `POST /logs` | Retries reuse one `Idempotency-Key` |
| `update_log(faction, id, version, patch, idempotency_key?, trace_id?)` | `PATCH /logs/{id}` | Needs `version >= 1` and a non-empty `patch`; retries reuse the key |
| `delete_log(faction, id, version, idempotency_key?, trace_id?)` | `DELETE /logs/{id}?version={n}` | Permanent delete; recorded in the audit table |
| `simulate_create_log(faction, explain=false, idempotency_key?, trace_id?)` | `POST /simulate/create` | **Metered Gemini call** (`maxOutputTokens: 512`); no retry on `502`/`503` |
| `simulate_escalate_log(faction, id, version, explain=false, idempotency_key?, trace_id?)` | `POST /simulate/escalate/{id}` | **Metered Gemini call**; the service checks `404`/`409` first; no retry on `502`/`503` |
| `assimilate_borg(confirm=false, trace_id?)` | `POST /borg/assimilate` | **Refused unless `confirm=true`.** Locks the faction and audit tables in `SHARE` mode, loads and merges into BigQuery, and advances the watermarks |

### Resources

- `ledger://spec/summary` (`text/markdown`): summary of `SPEC.md` covering the 8-route contract, the six faction schemas and `DC-01` through `DC-06`
- `ledger://borg/dashboard` (`application/json`): live result of `GET /borg/dashboard`

### Errors

Failures return `CallToolResult(is_error=True)` with structured JSON that keeps the RFC 9457 fields (`type`, `title`, `status`, `detail`, `trace_id`) and adds `error_category`:

| Cause | `error_category` |
| --- | --- |
| `404` | `NOT_FOUND` |
| `409` | `VERSION_CONFLICT` |
| `422` | `VALIDATION_OR_IDEMPOTENCY_ERROR` |
| `502` or `503` | `UPSTREAM_FAILURE` |
| Dropped connection or timeout | `TRANSPORT_ERROR` (`status: 503`) |
| `assimilate_borg(confirm=false)` | `CONFIRMATION_REQUIRED` (`status: 400`, no HTTP call) |

## Tests

The tests are offline: no PostgreSQL, Gemini or BigQuery. After installing the dependencies:

```powershell
.\mcp_sidecar\.venv\Scripts\python.exe -m pytest -v mcp_sidecar\tests\test_sidecar.py
```
