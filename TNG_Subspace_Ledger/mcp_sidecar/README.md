# Quadrant Subspace Ledger — MCP Sidecar

An optional, thin Model Context Protocol (MCP) sidecar for `Quadrant Subspace Ledger`. It wraps the existing six polyglot faction services (`8081`–`8086`) and the Borg assimilation/dashboard routes (`8081/borg/*`) without modifying any existing service, DDL, or warehouse code.

- **Runtime:** Python 3.14 + official `mcp` SDK (`2.4.0`, `MCPServer`) + `httpx` (no third-party LLM SDKs)
- **Auth policy:** None (Tier T1 loopback-only policy)
- **Credentials:** None required by the sidecar; Gemini and BigQuery credentials stay inside the faction services

## Tools

| Tool | HTTP Route | Notes |
| --- | --- | --- |
| `list_logs(faction, trace_id?)` | `GET /logs` | Read-only |
| `get_log(faction, id, trace_id?)` | `GET /logs/{id}` | Read-only; URL-encodes IDs (`SERIAL`, `BIGINT`, `UUID`, `KLG-{uuid}`) |
| `get_borg_dashboard(trace_id?)` | `GET /borg/dashboard` | Read-only |
| `create_log(faction, payload, idempotency_key?, trace_id?)` | `POST /logs` | Stable `Idempotency-Key` reused across transient transport retries |
| `update_log(faction, id, version, patch, idempotency_key?, trace_id?)` | `PATCH /logs/{id}` | Requires `version >= 1` and non-empty `patch`; stable `Idempotency-Key` on retries |
| `delete_log(faction, id, version, idempotency_key?, trace_id?)` | `DELETE /logs/{id}?version={n}` | Destructive hard delete; writes `DELETE` audit tombstone |
| `simulate_create_log(faction, explain=false, idempotency_key?, trace_id?)` | `POST /simulate/create` | **Metered Gemini 3.1 Flash-Lite call** (`maxOutputTokens: 512`); no auto-retry on `502`/`503` |
| `simulate_escalate_log(faction, id, version, explain=false, idempotency_key?, trace_id?)` | `POST /simulate/escalate/{id}` | **Metered Gemini 3.1 Flash-Lite call**; pre-checks `404`/`409` server-side; no auto-retry on `502`/`503` |
| `assimilate_borg(confirm=false, trace_id?)` | `POST /borg/assimilate` | **Gated:** refuses locally unless `confirm=true` (takes `SHARE` locks on all six faction tables and `bronze.audit_events`, runs BigQuery load + `MERGE`, advances watermarks) |

## Resources

- `ledger://spec/summary` (`text/markdown`) — concise summary of `SPEC.md` (8-route contract, six faction schemas, and `DC-01` through `DC-06`)
- `ledger://borg/dashboard` (`application/json`) — live snapshot from `GET /borg/dashboard`

## Error Mapping (RFC 9457 Problem Details)

Non-2xx responses return `CallToolResult(is_error=True)` with structured JSON preserving `type`, `title`, `status`, `detail`, and `trace_id` plus `error_category`:
- `404` → `NOT_FOUND`
- `409` → `VERSION_CONFLICT`
- `422` → `VALIDATION_OR_IDEMPOTENCY_ERROR`
- `502` / `503` → `UPSTREAM_FAILURE`
- Transport drop / timeout → `TRANSPORT_ERROR` (`status: 503`)
- `assimilate_borg(confirm=false)` → `CONFIRMATION_REQUIRED` (`status: 400`, zero HTTP calls)

## Configuration (Environment Variables)

| Variable | Default | Description |
| --- | --- | --- |
| `FACTION_BASE_URLS` | `http://127.0.0.1:8081`–`8086` | Optional JSON object or comma-separated `faction=url` overrides |
| `BORG_BASE_URL` | resolved `ferengi` URL | Optional base URL override for `/borg/*` |
| `MCP_TRANSPORT` | `stdio` | `stdio` or `streamable-http` |
| `MCP_HOST` | `127.0.0.1` | Bind host for `streamable-http` |
| `MCP_PORT` | `8090` | Bind port for `streamable-http` |
| `MCP_HTTP_TIMEOUT_SECONDS` | `10` | Timeout for CRUD/read calls |
| `MCP_SIMULATE_TIMEOUT_SECONDS` | `35` | Timeout for `/simulate/*` (exceeds 30 s Gemini timeout) |
| `MCP_BORG_TIMEOUT_SECONDS` | `60` | Timeout for `/borg/*` |
| `MCP_WRITE_RETRY_ATTEMPTS` | `2` | Total attempts on transient `httpx.TransportError` for CRUD writes |

## Running

From `TNG_Subspace_Ledger/`:

```powershell
# Local stdio mode (default)
.\mcp_sidecar\.venv\Scripts\python.exe -m mcp_sidecar.server

# Loopback HTTP mode (127.0.0.1:8090/mcp)
$env:MCP_TRANSPORT = "streamable-http"
.\mcp_sidecar\.venv\Scripts\python.exe -m mcp_sidecar.server

# Optional Compose overlay (bound to 127.0.0.1:8090 only)
docker compose -f docker-compose.yml -f mcp_sidecar/docker-compose.mcp.yml up -d --build mcp-sidecar
```

## Offline Tests

No live Postgres, Gemini, or BigQuery calls are required:

```powershell
.\mcp_sidecar\.venv\Scripts\python.exe -m pytest -v mcp_sidecar\tests\test_sidecar.py
```
