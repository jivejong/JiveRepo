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

## L-006 Add google-cloud-bigquery for BigQuery access from Python

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added `google-cloud-bigquery` 3.47.0 (Apache-2.0), installed in the git-ignored `TNG_Subspace_Ledger/.venv`. Its dependency tree includes `certifi` (MPL-2.0).
Why: Service-account sign-in is not possible with the Python standard library alone, and the client covers batch load, job polling, and cache-hit reporting.
Basis: ACTUAL
Evidence: User chose "google-cloud-bigquery (Recommended)" when asked on 2026-12-05; pinned in `spike/requirements.txt`.
Traces: SP-001, R-011, D-002
Status: active

## L-007 Move the local Python from 3.10 to a supported release

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Upgrade the local interpreter from Python 3.10.6 to 3.11 or later before `S-01` builds the Ferengi service.
Why: The installed Google client libraries warn that they will publish no further updates for Python 3.10.
Basis: SPECULATIVE
Evidence: `.venv\Scripts\python.exe spike\preflight.py` on 2026-12-05 printed `FutureWarning: You are using a non-supported Python version (3.10.6)` from `google.api_core`.
Traces: SP-001, S-01
Status: accepted

## L-008 SP-00 pre-flight verified toolchains, Gemini REST, and BigQuery load plus MERGE

Date: 2026-12-05
Stage: build
Type: SPIKE
What: Python 3.10.6, .NET SDK 11.0.100, Java 25.0.5.1, Go 1.27.4, Node 24.19.0, Cargo 1.100.1 and Docker 29.7.2 are installed, and `gemini-3.1-flash-lite` accepts `generationConfig` keys `maxOutputTokens`, `thinkingConfig.thinkingLevel: "minimal"`, `responseMimeType` and `responseJsonSchema`, returning `candidates[0].finishReason` and `usageMetadata.{promptTokenCount, candidatesTokenCount, totalTokenCount}`. A BigQuery NDJSON `WRITE_TRUNCATE` load plus `MERGE` showed 1 row then 0 after the tombstone, and the repeated view query was a cache hit.
Why: Settles the DESIGN open question on the Gemini wire contract and SDK availability before `S-00`. Sign-in uses the operator's `gcloud` application-default credentials file through `GOOGLE_APPLICATION_CREDENTIALS`, because the user reported on 2026-12-05 that they cannot create a service-account key.
Basis: ACTUAL
Evidence: In `TNG_Subspace_Ledger/` with `.env` loaded, `.venv\Scripts\python.exe -W ignore::FutureWarning spike\preflight.py` exited 0 on 2026-12-05. A Service Usage `consumerQuotaMetrics` read the same day showed per-project `bigquery.googleapis.com/quota/query/usage` effective limit 10240 (MiB/day).
Traces: SP-001, D-002, D-005, R-007, R-010, R-011
Status: active

## L-009 Accept certifi (MPL-2.0) as an exception to the permissive-license constraint

Date: 2026-12-05
Stage: build
Type: DECISION
What: Accepted `certifi` (MPL-2.0), a transitive dependency of `google-cloud-bigquery`, as an exception to the constraint "Use only dependencies distributed under permissive open-source licenses". `SPEC.md` v0.1 has not been edited to record the exception.
Why: It is a root certificate bundle used unmodified, and it comes with the approved BigQuery client.
Basis: ACTUAL
Evidence: User instruction on 2026-12-05, "Accept as exception".
Traces: L-006, SP-001, R-011
Status: active

## L-010 Upgrade the project interpreter to Python 3.14

Date: 2026-12-05
Stage: build
Type: DECISION
What: Installed Python 3.14.10 per user without changing `PATH` (accepting L-007) and rebuilt `TNG_Subspace_Ledger/.venv` on it from `spike/requirements.txt`.
Why: The Google client libraries stop updating for Python 3.10, and the separate install leaves the machine's default `python` for other projects at 3.10.6.
Basis: ACTUAL
Evidence: User instruction on 2026-12-05, "accept python upgrade". With the venv activated and `.env` loaded, `python spike\preflight.py` printed `Python 3.14.10` and exited 0 the same day.
Traces: L-007, SP-001, S-01
Status: active

## L-011 Define the per-faction canonical severity mapping

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Specify how each faction's fields map to `LOW`, `MEDIUM`, `HIGH` and `CRITICAL` before `S-07a` writes the `MERGE`.
Why: `D-004` requires the mapping to be computed deterministically in BigQuery SQL, but none of the sources of truth gives the rules.
Basis: SPECULATIVE
Evidence: `docs/KICKOFF/DESIGN.md` D-004 and `docs/KICKOFF/PLAN.md` S-07a name `canonical_severity`, and neither they nor `SPEC.md` DC-04 maps any field value to a level.
Traces: D-004, R-011, DC-04, S-07a
Status: open

## L-012 Accept the psycopg v3 packages (LGPL-3.0) as a license exception

Date: 2026-12-05
Stage: build
Type: DECISION
What: Accepted `psycopg`, `psycopg-binary` and `psycopg-pool` (LGPL-3.0-only), used unmodified, as an exception to the permissive-license constraint.
Why: `SPEC.md` requires psycopg v3 async for the Ferengi service while allowing only permissive licenses.
Basis: ACTUAL
Evidence: User instruction on 2026-12-05, "Accept as exception, but record it in SPEC along with Certifi". PyPI metadata read the same day lists LGPL-3.0-only for psycopg 3.3.9, psycopg-binary 3.3.9 and psycopg-pool 3.3.3.
Traces: S-01, L-009
Status: active

## L-013 SPEC 0.2 records the certifi and psycopg license exceptions

Date: 2026-12-05
Stage: build
Type: PLAN_CHANGE
What: Bumped `SPEC.md` to version 0.2, amending the permissive-license constraint and its verbatim copy in `AGENTS.md` to name the `certifi` and psycopg exceptions. The `DESIGN.md` and `PLAN.md` headers still cite SPEC 0.1; no requirement changed.
Why: The accepted exceptions have to be visible in the highest source of truth.
Basis: ACTUAL
Evidence: User instruction on 2026-12-05, "record it in SPEC along with Certifi"; the 0.2 entry in the `SPEC.md` change_log.
Traces: L-009, L-012
Status: active

## L-014 Define the assimilation_overview Gold view as one row per faction

Date: 2026-12-05
Stage: build
Type: DECISION
What: `subspace_gold.assimilation_overview` returns `source_faction`, `record_count` and `latest_unified_timestamp` for each faction that has rows in `unified_logs`.
Why: `DESIGN.md` and `PLAN.md` name the view without defining its contents.
Basis: ACTUAL
Evidence: User chose "Per faction (Recommended)" when asked on 2026-12-05; `warehouse/create_bigquery_objects.py` defines the view.
Traces: D-002, R-012, DC-04, S-00
Status: active

## L-015 S-00 Bronze Postgres, BigQuery Silver and Gold objects, and harness scaffold

Date: 2026-12-05
Stage: build
Type: SLICE
What: Postgres 17 runs from `docker-compose.yml` with the patched Bronze DDL, `warehouse/create_bigquery_objects.py` creates the Silver tables and Gold views repeatably, and `harness/verify.py --check-infra` verifies both.
Why: Every later slice builds on these stores and extends this harness.
Basis: ACTUAL
Evidence: In `TNG_Subspace_Ledger/` with the venv activated and environment variables loaded, `docker compose up -d postgres; python harness/verify.py --check-infra` exited 0 on 2026-12-05 with 11 `ok` lines on a newly created volume. `python warehouse\create_bigquery_objects.py` exited 0 twice in a row before it.
Traces: S-00, R-001, R-005, R-006, R-011, R-012, R-014
Status: active
