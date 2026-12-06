# DESIGN: Quadrant Subspace Ledger (SPEC version: 0.1)

## Shape

- **Operations Console & Analytics Dashboard (Browser):** Single-file zero-build `index.html` served statically from port `8081`; sends direct CORS calls to `8081–8086` for faction operations and to `8081/borg/*` for assimilation and analytics.
- **Six Faction Services (localhost `8081–8086`, Dockerized after host verification):** Ferengi (`8081` Python/FastAPI/psycopg3), Federation (`8082` C#/.NET 11/Dapper), Cardassian (`8083` Java 25/Spring Boot/JdbcClient), Klingon (`8084` Go/net/http/pgx/sqlc), Romulan (`8085` Node 24/TS/Fastify/pg), and Vulcan (`8086` Rust/axum/sqlx) — all implementing the identical 8-route HTTP contract.
- **Borg Assimilation & Analytics Router (inside `8081`):** Isolated FastAPI router (`POST /borg/assimilate`, `GET /borg/dashboard`) using env-var GCP credentials to extract incremental Bronze rows/tombstones, submit free BigQuery Batch Load + `MERGE` jobs, and query cached Gold views.
- **Operational Bronze Store (Docker Compose PostgreSQL 16+):** Single Postgres instance hosting schema `bronze` (6 faction tables + `idempotency_keys`, `audit_events`, `borg_watermarks`); each service caps its pool at 5–10 connections with explicit SQL transactions.
- **External Payload Synthesis (Gemini 3.1 Flash-Lite REST):** Invoked directly over HTTPS (no third-party SDK) by each faction service on `/simulate/*` with `thinking_level=minimal`, `responseJsonSchema`, and `maxOutputTokens=512`.
- **Analytical Silver/Gold Store (Google BigQuery Always Free):** `subspace_silver.staging_batch` (ephemeral `WRITE_TRUNCATE` NDJSON load table), `subspace_silver.unified_logs` (merged canonical table), and Gold SQL Views (`subspace_gold.faction_severity_summary`, `subspace_gold.assimilation_overview`) backed by 24h query caching.
- **Black-Box Verification Harness (Windows Host):** Shared test suite validating CRUD, optimistic locking, idempotency, audit events, synthesis, token accounting, diagnostics, readiness, and assimilation across all six ports.

## Decisions

### D-001 Co-locate Borg Assimilation, Analytics API, and Static Console on Port 8081

Decision: Host `POST /borg/assimilate`, `GET /borg/dashboard`, and static `index.html` delivery in an isolated FastAPI router inside the Ferengi Python service (`8081`), with permissive CORS enabled across ports `8081–8086`.
Options: Dedicated 7th Python/FastAPI service on port `8080` (adds an extra runtime process, port, Dockerfile, and Compose entry without satisfying any additional requirement).
Why: Satisfies `R-011`, `R-012`, `R-013`, and the server-side env-var GCP credentials constraint with the fewest components, keeping code succinct and within the 2-weekend appetite.
Basis: ACTUAL
Traces: R-011, R-012, R-013 | constraint: single-file HTML/JS client, env-var GCP credentials, 2-weekend appetite
Revisit when: Assimilation or dashboard availability must be isolated from Ferengi service restarts.
Status: active

### D-002 Incremental Tombstone Staging and GoogleSQL MERGE for BigQuery Assimilation

Decision: Load incremental Bronze upserts (`updated_at > watermark`) and `bronze.audit_events` `'DELETE'` tombstones (`occurred_at > watermark`, after adding `'DELETE'` to `chk_audit_action` and indexing `(faction, occurred_at)`) as one free NDJSON `WRITE_TRUNCATE` Batch Load into `subspace_silver.staging_batch`, execute one GoogleSQL `MERGE` into `subspace_silver.unified_logs` (`WHEN MATCHED AND s.is_deleted THEN DELETE`, `WHEN MATCHED THEN UPDATE`, `WHEN NOT MATCHED AND NOT s.is_deleted THEN INSERT`), advance `bronze.borg_watermarks`, and expose aggregates via Gold SQL Views (`subspace_gold.faction_severity_summary`, `subspace_gold.assimilation_overview`).
Options: Full active-key snapshot Batch Load with anti-join `DELETE` in BigQuery (re-extracts and reloads every active row across all 6 tables on every trigger, losing incremental watermark efficiency).
Why: Satisfies `R-006`, `R-011`, `R-012`, `DC-03`, and `DC-04` using only free Batch Load jobs, minimal bytes processed under the 10 GiB/day custom quota cap, and automatic 24h BigQuery query caching on Gold Views.
Basis: ACTUAL
Traces: R-006, R-011, R-012, DC-03, DC-04 | constraint: BigQuery Always Free / no streaming inserts, $0 spend / 10 GiB/day quota cap
Revisit when: Batch row volume exceeds single-job NDJSON memory/time bounds or per-faction Silver partitioning is required.
Status: active

### D-003 Uniform Eight-Route HTTP, Optimistic Locking, Idempotency, and RFC 9457 Error Contract

Decision: Expose the same 8 routes on every faction port (`8081–8086`) — `GET /health` (`200`/`503` via `SELECT 1`), `GET /logs` (`200`), `GET /logs/{id}` (`200`/`404`), `POST /logs` (`201`), `PATCH /logs/{id}` (`200`, `version` in JSON body), `DELETE /logs/{id}?version={n}` (`200` JSON `{status, record_id, version, trace_id}`), `POST /simulate/create` (`201`, `DC-05`), `POST /simulate/escalate/{id}` (`200`, `DC-05`, `version` in JSON body) — using atomic `WHERE id = $1 AND version = $2` checks (`404` if absent, `409` if stale), optional `Idempotency-Key` (SHA-256 of canonical `METHOD|PATH|QUERY|CANONICAL_JSON_BODY` persisted atomically in `bronze.idempotency_keys`; mismatch returns `422`), optional `X-Trace-Id` (UUIDv4 generated if omitted and echoed everywhere), and RFC 9457 Problem Details (`DC-06`).
Options: HTTP `If-Match` ETag header for optimistic locking with `204 No Content` deletes (adds ETag parsing boilerplate across 6 runtimes and special-cases empty bodies against `bronze.idempotency_keys.response_body JSONB NOT NULL`).
Why: Gives all six language implementations, the operations console, and the shared Windows black-box harness a single uniform wire contract covering `R-001`–`R-010`, `R-014`, `DC-02`, `DC-05`, and `DC-06`.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, DC-02, DC-05, DC-06 | constraint: six independent faction services, shared black-box verification harness
Revisit when: External HTTP caching proxies require RFC 9110 ETag conditional headers.
Status: active

### D-004 Verbatim Starter DDL Mutability Boundaries and SQL-Side Canonical Normalization

Decision: Adopt `assets/postgres_ddl.sql` columns verbatim (adding `'DELETE'` to `chk_audit_action` and `(faction, occurred_at)` index on `bronze.audit_events`), keep `id`, `sector`, and `created_at` immutable across all factions (with `klingon_logs.id` service-generated as `KLG-{uuid}` when omitted on create), restrict `PATCH`/`ESCALATE` to faction mutable fields — Ferengi (`latinum_net`, `contract_state`, `cargo_manifest`, `summary`), Federation (`directive_code`, `alert_condition`, `hail_payload`; `logged_at` immutable), Cardassian (`clearance_level`, `audit_hash`, `interrogation_notes`; `operative_badge` immutable), Klingon (`threat_rating`, `honor_status`, `battle_epoch`; `house_name` immutable), Romulan (`cloak_state`, `subspace_drift`, `telemetry`), Vulcan (`logic_state`, `sensor_variance`, `observation_notes`; `observed_at` immutable) — and compute `canonical_severity` (`LOW`/`MEDIUM`/`HIGH`/`CRITICAL`) and `unified_timestamp` (`logged_at`, `to_timestamp(battle_epoch)`, `observed_at`, or `updated_at`) deterministically in BigQuery SQL during `MERGE`.
Options: Strip starter DDL tables to 3 domain columns each or allow every non-`sector` column to mutate (reduces native language/driver type diversity or corrupts immutable event timestamps and badge/house identifiers).
Why: Preserves every native PostgreSQL type idiom across the 6 runtimes while satisfying `R-001`, `R-003`, `R-008`, `R-011`, `DC-01`, and `DC-04` with zero LLM tokens spent on analytical normalization.
Basis: ACTUAL
Traces: R-001, R-003, R-008, R-011, DC-01, DC-04 | constraint: no heavy ORMs, native language type coercions
Revisit when: A faction schema changes or new severity levels are introduced in `SPEC.md`.
Status: active

### D-005 Token-Minimal Fail-Fast Gemini REST Synthesis and Non-Mutating EXPLAIN Diagnostics

Decision: Call Gemini 3.1 Flash-Lite directly via HTTPS `POST` with a terse 2-line prompt, strict `responseJsonSchema` (bounded short strings), `thinking_level: "minimal"`, and `maxOutputTokens: 512`; on `/simulate/escalate/{id}`, pre-check record existence (`404`) and `version` (`409`) before calling Gemini while retaining atomic `WHERE id = $1 AND version = $2` in the write transaction; fail fast with `502`/`503` Problem Details and zero DB writes on HTTP error, `finishReason == "MAX_TOKENS"`, or parse/validation failure; populate `1_LLM_SYNTHESIS` token counts from `usageMetadata` and `4_BORG_ASSIMILATION` as `QUEUED_FOR_MANUAL_BATCH`; and implement opt-in `R-015` via `?explain=true` running non-mutating `EXPLAIN (FORMAT JSON)` attached to `3_DB_TRANSACTION.query_plan`.
Options: Run `SAVEPOINT` + `EXPLAIN (ANALYZE, FORMAT JSON)` + `ROLLBACK TO SAVEPOINT` for `R-015` (doubles write execution, adds savepoint boilerplate across 6 DB drivers, and advances `SERIAL`/`IDENTITY` sequences).
Why: Minimizes LLM token spend on both normal and stale-version escalation requests, enforces `R-007`–`R-010`, `R-015`, `DC-05`, and `DC-06` without third-party LLM SDKs, and guarantees `R-015` never persists extra rows or audit entries.
Basis: ACTUAL
Traces: R-007, R-008, R-009, R-010, R-015, DC-05, DC-06 | constraint: Gemini 3.1 Flash-Lite direct HTTPS REST, no LLM SDKs, 512 max output tokens
Revisit when: Actual execution buffer/timing metrics (`EXPLAIN ANALYZE`) are explicitly required over planner estimates.
Status: active

### D-006 Approved Wire Contract Established by the Ferengi Reference Service

Decision: Every faction service reproduces the following, which fills in `D-003` and `D-005`.

- **Request validation:** Required text fields are non-empty, enumerated fields accept only the database values, extra decimal places are rejected rather than rounded, and an optional JSON object field defaults to `{}`. Unknown or immutable fields give `422`. `PATCH` needs `version` plus at least one mutable field, none of them `null`.
- **Ferengi fields:** `sector`, `latinum_net`, `contract_state` and `summary` are required on create. `latinum_net` allows 14 digits with 2 decimals, is returned as a string, and is accepted as a string or a number.
- **Reads and delete:** `GET /logs` is an unpaged array ordered by `id`, record fields are named like the database columns, and a missing or malformed id gives `404`. `DELETE` returns `{status: "DELETED", record_id, version, trace_id}` with `record_id` as a string and `version` as the deleted version, which its audit entry also records.
- **Execution trace:** `{trace_id, faction, runtime, total_duration_ms, outcome, plan_nodes}`, where `outcome` is `{status: "CREATED" | "ESCALATED", record_id (string), version, record}` and `plan_nodes` are `{node, duration_ms}` in `DC-05` order. `1_LLM_SYNTHESIS` adds `prompt_tokens`, `completion_tokens` and `max_output_tokens`; `3_DB_TRANSACTION` adds `query_plan` when `explain=true`; `4_BORG_ASSIMILATION` adds `status: "QUEUED_FOR_MANUAL_BATCH"`. `faction` is upper case; Ferengi's `runtime` is `python/fastapi`.
- **Errors and health:** Problem Details use `type: "about:blank"`, the standard HTTP title, a specific `detail` and `trace_id`, as `application/problem+json`. Validation failures, malformed JSON and idempotency mismatches are `422`. A healthy `/health` returns `{"status": "healthy"}`; an unreachable database returns a `503` problem.
- **Synthesis:** `POST /simulate/create` takes no body and Gemini generates every field, including `sector`; Ferengi's synthesized `cargo_manifest` is `{commodity, quantity}`. An unreachable Gemini, a 30 s timeout (no retries), or a `429` or `503` reply gives `503`; any other unusable reply, including `MAX_TOKENS` or an invalid payload, gives `502`.
- **Idempotency and tracing:** Only successful mutations are saved against an `Idempotency-Key`, so a failed request can be retried. A replay returns the saved status and body without calling Gemini. `X-Trace-Id` accepts any caller string, and the response header carries the current request's value.
- **Harness:** It serves a fake Gemini on `127.0.0.1:8099`, which the service under test is started against through `GEMINI_API_BASE_URL`, and it tests the unreachable-database case by stopping the Compose Postgres.

Options: Send `latinum_net` as a JSON number (risks precision loss across runtimes); have the harness stub forward success cases to real Gemini (non-repeatable and spends tokens).
Why: `SPEC.md` and `D-003` leave these shapes open, and one shared harness and console require all six services to answer identically.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004, R-005, R-007, R-008, R-009, R-010, R-014, R-015, DC-05, DC-06 | constraint: six independent faction services, shared black-box verification harness
Revisit when: A faction field needs a validation or wire-format rule that this decision does not cover.
Status: active

### D-007 Federation Field Rules and Shared Timestamp and Duration Formats

Decision: The following extends `D-006`.

- **Timestamps (all six services):** Every timestamp is returned in UTC ending in `Z`.
- **Trace durations (all six services):** `duration_ms` and `total_duration_ms` are any JSON number, so a whole value may be written without a decimal point.
- **Federation fields:** `logged_at` is required on create and needs `Z` or a `±hh:mm` offset; it is converted to UTC. Gemini synthesizes `hail_payload` as `{vessel, message}`. Federation's `runtime` is `csharp/aspnetcore`.

Options: Fill an omitted `logged_at` with the current time (invents when the event happened, which only the caller knows); read a `logged_at` without an offset as UTC (guesses the caller's zone); synthesize `hail_payload` as `{vessel, message, priority}` (costs more tokens).
Why: `SPEC.md` and `D-006` leave these open, and one shared harness and console require all six services to answer identically.
Basis: ACTUAL
Traces: R-001, R-002, R-007, R-009, DC-05 | constraint: six independent faction services, shared black-box verification harness
Revisit when: Another faction accepts a caller-supplied timestamp, or a faction field needs a rule that neither `D-006` nor this decision covers.
Status: active

### D-008 Cardassian Field Rules and Service-Computed Audit Hash

Decision: The following extends `D-006`, and makes one exception to its rule that Gemini generates every field.

- **Create and patch:** `sector`, `clearance_level`, `operative_badge`, `audit_hash` and `interrogation_notes` are required on create. The caller supplies `audit_hash` as exactly 64 lowercase hex characters, otherwise `422`; the service does not check what it is a hash of.
- **Synthesis:** On `/simulate/create` and `/simulate/escalate/{id}`, Gemini is never asked for `audit_hash`. The service sets it to the lowercase hex SHA-256 of the new `interrogation_notes`.
- **Runtime:** Cardassian's `runtime` is `java/spring-boot`.

Options: Compute `audit_hash` for callers too and reject it on input (removes a field `D-004` lists as mutable); ask Gemini for `audit_hash` (costs more tokens, and a reply of the wrong length gives `502`).
Why: `SPEC.md` and `DESIGN.md` leave the hash's origin open, and a language model cannot compute one.
Basis: ACTUAL
Traces: R-001, R-003, R-007, R-008, R-009, D-004, D-006 | constraint: Gemini 3.1 Flash-Lite direct HTTPS REST, 512 max output tokens
Revisit when: `audit_hash` must prove the integrity of a specific document.
Status: active

### D-009 Klingon Field Rules for Identifiers and Battle Epoch

Decision: The following extends `D-006`.

- **Create:** `sector`, `threat_rating`, `house_name`, `honor_status` and `battle_epoch` are required.
- **Identifier:** `id` is optional on create. A supplied `id` must be `KLG-` followed by a lowercase UUID, otherwise `422`; when omitted the service generates that shape. An `id` already in use gives `409` and writes nothing.
- **Battle epoch:** `battle_epoch` is a Unix time in seconds from `-62135596800` to `253402300799` (years 1 to 9999); anything else is `422` from a caller and `502` from Gemini.
- **Synthesis:** Gemini is never asked for `id`; the service generates it.
- **Runtime:** Klingon's `runtime` is `go/net-http`.

Options: Accept `KLG-` followed by free text, or any non-empty `id` (some would need escaping in URLs); answer a duplicate `id` with `422`; store any 64-bit `battle_epoch` (an extreme one could fail assimilation) or default it to the current time.
Why: `SPEC.md` and `D-004` leave the caller-supplied identifier and the epoch range open, and BigQuery timestamps cannot hold dates outside years 1 to 9999.
Basis: ACTUAL
Traces: R-001, R-002, R-007, R-011, D-003, D-004, D-006, DC-06 | constraint: Google BigQuery Silver and Gold analytical layers
Revisit when: Callers need identifiers of their own design.
Status: active

### D-010 Romulan Field Rules for Subspace Drift, Telemetry and Large Numbers

Decision: The following extends `D-006`.

- **Create:** `sector`, `cloak_state` and `subspace_drift` are required; `telemetry` is an optional JSON object.
- **Subspace drift:** `subspace_drift` allows 6 whole digits and 4 decimals, negatives included, is accepted as a string or a number, and is returned as a string with 4 decimals. Anything else is `422` from a caller and `502` from Gemini.
- **Large numbers:** An integer beyond ±`9007199254740991`, or a number too large for a double, anywhere in a request body is `422`, and in a Gemini payload is `502`.
- **Synthesis:** Gemini synthesizes `telemetry` as `{sensor, reading}`, a text and a number.
- **Runtime:** Romulan's `runtime` is `typescript/fastify`.

Options: Refuse negative drift (the database accepts it); return drift as a JSON number (differs from `latinum_net`); store large numbers digit for digit (needs custom JSON handling for requests, database reads and replays) or accept JavaScript's rounding (silently alters stored telemetry); leave `telemetry` out of synthesis.
Why: `SPEC.md` and `D-004` leave these open, and JavaScript would otherwise alter large numbers without an error.
Basis: ACTUAL
Traces: R-001, R-003, R-007, R-008, R-009, D-004, D-006 | constraint: six independent faction services, shared black-box verification harness
Revisit when: `telemetry` must carry numbers that a double cannot hold.
Status: active

## D-011 Vulcan Field Rules for Observation Time, Sensor Variance and NUL Text

Decision: The following extends `D-006`.

- **Create:** `sector`, `logic_state`, `sensor_variance`, `observation_notes` and `observed_at` are required.
- **Observation time:** `observed_at` follows the rule for Federation's `logged_at`: it must end in `Z` or `±hh:mm`, is returned in UTC, and its UTC time must fall in years 1 to 9999. Anything else is `422` from a caller and `502` from Gemini.
- **Sensor variance:** `sensor_variance` is any finite number, negatives included, is accepted as a number or a numeric string, and is returned as a JSON number. Anything else is `422` from a caller and `502` from Gemini.
- **NUL text:** As in Romulan, text containing a NUL character is `422` from a caller and `502` from Gemini.
- **Runtime:** Vulcan's `runtime` is `rust/axum`.

Options: Accept every RFC 3339 spelling of `observed_at` (differs from `logged_at`); require `sensor_variance` to be non-negative (the database accepts negatives); let NUL text reach Postgres (the request fails with `500`).
Why: `SPEC.md` and `D-004` leave these open, and Postgres cannot store a NUL character in text.
Basis: ACTUAL
Traces: R-001, R-003, R-007, R-008, D-004, D-006 | constraint: six independent faction services, shared black-box verification harness
Revisit when: an observation must carry a time outside years 1 to 9999.
Status: active

## D-012 Assimilation, Dashboard and Console Rules

Decision: The following extends `D-001`, `D-002` and `D-004`.

- **Canonical severity:** One field per faction decides it.

| Faction | Field | LOW | MEDIUM | HIGH | CRITICAL |
|---|---|---|---|---|---|
| Ferengi | `contract_state` | `EXECUTED` | `NEGOTIATING` | `DISPUTED` | `LIQUIDATED` |
| Federation | `alert_condition` | `GREEN` | `YELLOW` | none | `RED` |
| Cardassian | `clearance_level` | 1-3 | 4-6 | 7-8 | 9-10 |
| Klingon | `threat_rating` | 1-3 | 4-6 | 7-8 | 9-10 |
| Romulan | `cloak_state` | `ENGAGED` | none | `FLUCTUATING` | `DISENGAGED` |
| Vulcan | `logic_state` | `OPTIMAL` | `ANOMALOUS` | `PARADOXICAL` | `ILLOGICAL` |

- **Extraction:** One transaction locks the six faction tables and `bronze.audit_events` in `SHARE` mode, reads the changes and takes the new watermark while the lock is held. An id that was deleted and exists again is assimilated as the live row.
- **Batches:** Concurrent triggers run one at a time, and an empty batch starts no BigQuery job but still advances the watermarks. A BigQuery failure is a `502` problem and leaves the watermarks unchanged.
- **Dashboard:** `GET /borg/dashboard` returns `{unified_logs, counts_by_faction_severity, assimilation_overview, watermarks}`, with `unified_logs` unpaged and newest first.
- **Startup:** Ferengi refuses to start without `GCP_PROJECT_ID`, `GOOGLE_APPLICATION_CREDENTIALS`, `BQ_DATASET_SILVER` and `BQ_DATASET_GOLD`.
- **Console:** `console/index.html`, served at `GET /` on port `8081`.
- **Verification:** `harness/verify.py --borg` needs all six services, and each run empties `unified_logs` in `BQ_DATASET_SILVER` and resets the watermarks.

Options: Top Federation and Romulan out at `HIGH`; verify against separate test datasets; let Ferengi start without the BigQuery settings and answer `503` on the Borg routes; keep the dashboard to three keys and leave `assimilation_overview` unqueried; move a watermark to the newest row read without locking (a write that commits later with an earlier timestamp would be missed).
Why: `SPEC.md`, `D-002` and `D-004` leave these open, and `PLAN.md` names a view that its listed response had no place for.
Basis: ACTUAL
Traces: R-011, R-012, R-013, DC-04, D-001, D-002, D-004 | constraint: BigQuery Always Free / no streaming inserts, single-file HTML/JS client
Revisit when: The unified log is too large to send in one response, or a faction gains a state or field that should affect severity.
Status: active

## D-013 Containerized Delivery Rules

Decision: The following extends `D-001` and `D-003`.

- **Images:** Each service has a multi-stage Dockerfile on official base images and runs as a non-root user. Ferengi's builds from the project root, because it also serves the console, under a `.dockerignore` that admits only its own inputs.
- **Listen address:** Every service listens on `LISTEN_HOST`, by default `127.0.0.1`. Compose sets `0.0.0.0` and publishes every port on the host's loopback only.
- **Settings:** Compose points every service at its own Postgres and passes `GEMINI_API_KEY` and `GEMINI_API_BASE_URL` from the shell or `.env`; Ferengi also gets `GCP_PROJECT_ID` and the two `BQ_DATASET_*` names.
- **Credentials:** The host file named by `GOOGLE_APPLICATION_CREDENTIALS` is mounted read-only into the Ferengi container and copied into no image.
- **Health:** Each service's healthcheck requests its own `/health` using bash alone.
- **Verification:** A harness run against the containers sets `GEMINI_API_BASE_URL=http://host.docker.internal:8099` and a placeholder `GEMINI_API_KEY` before `docker compose up`.

Options: Publish the ports on every host interface (the unauthenticated endpoints would be reachable from the network); copy the credentials file into the Ferengi image; install an HTTP client for healthchecks in the images that lack one.
Why: `SPEC.md` requires Dockerfiles and Compose definitions and environment-supplied secrets, and leaves these open.
Basis: ACTUAL
Traces: R-013, R-014, D-001, D-003 | constraint: Dockerfiles after host verification, API keys and GCP credentials via environment variables
Revisit when: The services must be reachable from another machine, or run where there is no credentials file.
Status: active

## Spikes

### SP-001 (SPEC SP-00) Verify local Windows toolchains, Gemini 3.1 Flash-Lite REST contract, and BigQuery free-tier Batch Load + MERGE

Blocks: D-002 / D-005 / R-007 / R-010 / R-011
Timebox: one session
Exit: (1) Recorded versions of `python`, `dotnet`, `java`, `go`, `node`, `cargo`, and `docker` on Windows (surfacing any `.NET 11` or `Java 25` SDK gap before build); (2) one live no-SDK HTTPS `POST` to Gemini 3.1 Flash-Lite confirming exact model slug, `thinkingConfig` JSON key, `responseJsonSchema`, `maxOutputTokens: 512`, `finishReason`, and `usageMetadata` token paths; (3) one live free BigQuery NDJSON `WRITE_TRUNCATE` Batch Load + GoogleSQL `MERGE` (upsert + tombstone `DELETE`) + 24h cached Gold view query succeeding within the 10 GiB/day custom quota cap.
Result: Passed 2026-12-05. Toolchains: Python 3.10.6, .NET SDK 11.0.100, Java 25.0.5.1, Go 1.27.4, Node 24.19.0, Cargo/rustc 1.100.1, Docker 29.7.2. Gemini: model `gemini-3.1-flash-lite` on `v1beta` `generateContent` accepts `generationConfig.maxOutputTokens: 512`, `generationConfig.thinkingConfig.thinkingLevel: "minimal"`, `generationConfig.responseMimeType: "application/json"` and `generationConfig.responseJsonSchema`; replies carry `candidates[0].finishReason`, `candidates[0].content.parts[0].text`, and `usageMetadata.promptTokenCount` / `candidatesTokenCount` / `totalTokenCount` (no `thoughtsTokenCount` returned; `MAX_TOKENS` not triggered live). BigQuery (`US`): NDJSON `WRITE_TRUNCATE` load plus `MERGE` showed 1 row, then 0 after the tombstone; the repeated view query was a cache hit; project query quota is 10240 MiB/day. Credentials: `GOOGLE_APPLICATION_CREDENTIALS` pointing at the operator's `gcloud` application-default credentials file.

## Assumptions

- Starter DDL (`assets/postgres_ddl.sql`) is authoritative for Bronze table definitions once `chk_audit_action` includes `'DELETE'` and `(faction, occurred_at)` is indexed on `bronze.audit_events`: required to reconcile `assets/postgres_ddl.sql` with `R-006` and `DC-03`.
- Permissive CORS (`*`) across `8081–8086` is acceptable: `SPEC.md` sets Tier T1 public visibility with authentication explicitly in `non_goals`.
- `bronze.audit_events.diff_jsonb` records the created payload on `CREATE`, changed fields on `PATCH`/`ESCALATE`, and the deleted snapshot on `DELETE`: satisfies `DC-03` auditability without adding schema columns.

## Open questions

- Exact Gemini 3.1 Flash-Lite REST model slug and `thinkingConfig` field casing, plus local Windows `.NET 11` / `Java 25` SDK availability (blocks: `D-005`, `R-007`, `R-010`, toolchain constraints — resolved by `SP-001`).

## Rejected (do not revisit without new evidence)

- Dedicated 7th Borg/Console backend service (port `8080`): adds an extra runtime, Dockerfile, and Compose entry without fulfilling any additional requirement.
- Full active-key BigQuery anti-join delete propagation: re-extracts and reloads all active rows on every assimilation trigger instead of using incremental watermarks.
- HTTP `If-Match` ETag locking and `204 No Content` delete responses: adds ETag parsing boilerplate across 6 runtimes and requires special-casing empty bodies in `bronze.idempotency_keys` (`JSONB NOT NULL`).
- Dropping starter DDL columns or allowing immutable badges/event timestamps to mutate: weakens polyglot type variety and audit integrity.
- `SAVEPOINT` + `EXPLAIN (ANALYZE)` for `R-015`: doubles write execution, increases cross-driver complexity, and consumes `SERIAL`/`IDENTITY` sequence values.
