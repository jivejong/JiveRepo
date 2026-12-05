# Engineering log: Quadrant Subspace Ledger

Opened: 2026-12-05
SPEC version: 0.1
Lock: tier T1; situation greenfield; style idiomatic_pragmatist
Standard: engineering-log-standard 2

## L-001 Co-locate Borg assimilation, analytics API, and static console on port 8081

Date: 2026-12-05
Stage: design
Type: DECISION
What: Hosted `POST /borg/assimilate`, `GET /borg/dashboard`, and static single-file `index.html` delivery inside an isolated FastAPI router on port `8081`, with permissive CORS across `8081–8086`.
Why: Keeps GCP credentials server-side with the fewest moving parts and no 7th runtime/Dockerfile, fitting the 2-weekend appetite.
Basis: ACTUAL
Evidence: User selected Option 1A on 2026-12-05; satisfies `R-011`, `R-012`, `R-013`, single-file client, env-var credentials, and 2-weekend appetite constraints in `SPEC.md` v0.1.
Traces: D-001, R-011, R-012, R-013
Status: active

## L-002 Incremental tombstone staging and GoogleSQL MERGE for BigQuery assimilation

Date: 2026-12-05
Stage: design
Type: DECISION
What: Adopted incremental NDJSON `WRITE_TRUNCATE` Batch Load staging of Bronze upserts and `bronze.audit_events` `'DELETE'` tombstones followed by a single GoogleSQL `MERGE` into `subspace_silver.unified_logs` and Gold SQL Views.
Why: Synchronizes creates, updates, and deletes incrementally using free Batch Load jobs and 24h query caching while staying inside the $0 / 10 GiB/day BigQuery quota cap.
Basis: ACTUAL
Evidence: User selected Option 2A on 2026-12-05; satisfies `R-006`, `R-011`, `R-012`, `DC-03`, `DC-04`, and BigQuery Always Free constraints in `SPEC.md` v0.1.
Traces: D-002, R-006, R-011, R-012, DC-03, DC-04
Status: active

## L-003 Uniform eight-route HTTP, optimistic locking, idempotency, and RFC 9457 error contract

Date: 2026-12-05
Stage: design
Type: DECISION
What: Standardized all six faction services (`8081–8086`) on the same 8 routes, body `version` / `?version={n}` optimistic locking with `200` JSON delete payloads, atomic SHA-256 `Idempotency-Key` storage, `X-Trace-Id` echoing, and RFC 9457 Problem Details.
Why: Enables a single Windows black-box verification harness and single-file console to interact identically across all six language runtimes without empty-body JSONB or ETag boilerplate.
Basis: ACTUAL
Evidence: User selected Option 3A on 2026-12-05; satisfies `R-001`–`R-010`, `R-014`, `DC-02`, `DC-05`, `DC-06`, and shared harness constraint in `SPEC.md` v0.1.
Traces: D-003, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, DC-02, DC-05, DC-06
Status: active

## L-004 Verbatim starter DDL mutability boundaries and SQL-side canonical normalization

Date: 2026-12-05
Stage: design
Type: DECISION
What: Kept all `assets/postgres_ddl.sql` faction columns verbatim (patching `chk_audit_action` to allow `'DELETE'` and indexing `(faction, occurred_at)`), locked per-faction immutable vs mutable fields, and mapped `canonical_severity` and `unified_timestamp` deterministically in BigQuery SQL.
Why: Preserves native PostgreSQL type idioms across all six runtimes while spending zero LLM tokens on analytical severity normalization.
Basis: ACTUAL
Evidence: User selected Option 4A on 2026-12-05; reconciles `assets/postgres_ddl.sql` with `R-001`, `R-003`, `R-006`, `R-008`, `R-011`, `DC-01`, `DC-03`, and `DC-04` in `SPEC.md` v0.1.
Traces: D-004, R-001, R-003, R-008, R-011, DC-01, DC-04
Status: active

## L-005 Token-minimal fail-fast Gemini REST synthesis and non-mutating EXPLAIN diagnostics

Date: 2026-12-05
Stage: design
Type: DECISION
What: Standardized direct HTTPS Gemini 3.1 Flash-Lite calls with terse prompts, strict `responseJsonSchema`, `thinking_level: "minimal"`, `maxOutputTokens: 512`, pre-LLM `404`/`409` checks on escalation, fail-fast `502`/`503` on errors/`MAX_TOKENS`, and opt-in `?explain=true` via non-mutating `EXPLAIN (FORMAT JSON)`.
Why: Minimizes LLM token consumption, complies with the no-SDK and 512-token constraints, and ensures `R-015` query diagnostics cannot persist extra records or audit rows across any of the six DB drivers.
Basis: ACTUAL
Evidence: User selected Option 5A on 2026-12-05; satisfies `R-007`–`R-010`, `R-015`, `DC-05`, `DC-06`, and Gemini REST/512-token constraints in `SPEC.md` v0.1.
Traces: D-005, R-007, R-008, R-009, R-010, R-015, DC-05, DC-06
Status: active
