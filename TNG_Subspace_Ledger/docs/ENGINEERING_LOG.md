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
Status: accepted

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

## L-016 Add the Ferengi service dependencies

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added `fastapi` 0.165.2, `pydantic` 2.14.4, `psycopg[binary]` 3.3.9, `psycopg-pool` 3.3.3 and `uvicorn` 0.55.0 in `ferengi/requirements.txt`. Their other transitive packages are MIT, BSD-3-Clause or Apache-2.0.
Why: All but `uvicorn` are named by `SPEC.md`, and FastAPI needs an ASGI server to run.
Basis: ACTUAL
Evidence: User replied "approve" on 2026-12-05 to the S-01 recommendations, item 1 being `uvicorn`; licenses read with `importlib.metadata` in the project venv the same day.
Traces: S-01, L-012
Status: active

## L-017 Wire contract for records, writes and reads

Date: 2026-12-05
Stage: build
Type: DECISION
What: Required text fields are non-empty, extra decimals are rejected, `latinum_net` is returned as a string and accepted as string or number, unknown or immutable fields give 422, and `PATCH` needs `version` plus a non-null mutable field. `GET /logs` is an unpaged array ordered by `id`, a missing or non-numeric id gives 404, and `DELETE` returns `status: "DELETED"`, a string `record_id` and the deleted version, which its audit entry also records.
Why: `SPEC.md` and `DESIGN.md` leave these open, and all six services must match the reference.
Basis: ACTUAL
Evidence: User replied "approve" on 2026-12-05 to recommendations 2 to 6; enforced by `r001_create` to `r004_delete` in `harness/faction_suite.py`.
Traces: D-003, D-004, R-001, R-002, R-003, R-004, S-01
Status: active

## L-018 Execution trace, error and synthesis contract

Date: 2026-12-05
Stage: build
Type: DECISION
What: The trace carries `outcome.record`, `outcome.status` `CREATED` or `ESCALATED`, a string `record_id` and `plan_nodes` of `{node, duration_ms}` plus node-specific fields, and errors use `type: "about:blank"` with the standard title, while healthy is `{"status": "healthy"}`. Gemini unreachable, timed out (30 s, no retries), 429 or 503 gives 503, every other unusable reply gives 502, and `/simulate/create` takes no body and synthesizes `cargo_manifest` as `{commodity, quantity}`.
Why: `DC-05` has no field for the record that `R-007` and `R-008` require, and the sources do not fix these shapes or the 502/503 split.
Basis: ACTUAL
Evidence: User replied "approve" on 2026-12-05 to recommendations 7 to 11; enforced by `r007_simulated_create` to `r010_tokens` and `r014_health`.
Traces: DC-05, DC-06, D-005, R-007, R-008, R-009, R-010, R-014, S-01
Status: active

## L-019 Idempotency replay and harness stub contract

Date: 2026-12-05
Stage: build
Type: DECISION
What: Only successful mutations are saved against an `Idempotency-Key`, a replay returns the saved status and body without new synthesis, and `X-Trace-Id` is any caller string. The harness serves a fake Gemini on `127.0.0.1:8099` that the service must be started against, and tests the unreachable-database case by stopping the Compose Postgres.
Why: Makes replay semantics uniform and makes synthesis failures repeatable without live tokens.
Basis: ACTUAL
Evidence: User replied "approve" on 2026-12-05 to recommendations 12 to 14; enforced by `r005_idempotency` and the `SETUP` check in `harness/faction_suite.py`.
Traces: D-003, R-005, R-009, R-014, S-01
Status: active

## L-020 Move the approved wire contract into DESIGN.md

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Add the contract in `L-017` to `L-019` to `DESIGN.md` as a decision before `S-02`.
Why: Five more services must reproduce it, and the log is not among the sources of truth in `AGENTS.md`.
Basis: SPECULATIVE
Evidence: `AGENTS.md` lists `SPEC.md`, `DESIGN.md` and `PLAN.md` as the sources of truth, and `DESIGN.md` D-003 does not state these shapes.
Traces: D-003, L-017, L-018, L-019, S-02
Status: accepted

## L-021 S-01 Ferengi reference service and 12-group black-box harness

Date: 2026-12-05
Stage: build
Type: SLICE
What: The Ferengi service on port 8081 implements the eight-route contract, and `harness/verify.py --faction ferengi` verifies it in 12 test groups. Recovery after a database outage needs a 2 s connect timeout, a 1 s pool reconnect limit and a pool check in `/health`, because a connect to the stopped container hangs on this host.
Why: This is the reference the other five services copy, and it now stops for the mandatory human review.
Basis: ACTUAL
Evidence: On 2026-12-05, with the service started against the stub, `python harness/verify.py --faction ferengi --port 8081` exited 0 with 87 `ok` lines, and `--check-infra` exited 0. A live `/simulate/escalate` call against Gemini the same day moved record 49 from version 2 to 3 with new values.
Traces: S-01, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, R-015
Status: active

## L-022 Record the approved wire contract as DESIGN.md D-006

Date: 2026-12-05
Stage: build
Type: DECISION
What: Accepted `L-020` and added `D-006` to `DESIGN.md`, restating the contract in `L-017` to `L-019` with the Ferengi-only field rules marked as such.
Why: Later slices read the contract from a source of truth instead of relying on the log.
Basis: ACTUAL
Evidence: User instruction on 2026-12-05, "accept L-020"; `docs/KICKOFF/DESIGN.md` D-006.
Traces: L-017, L-018, L-019, L-020, D-006, S-02
Status: active

## L-023 Federation wire rules for logged_at, hail_payload and runtime

Date: 2026-12-05
Stage: build
Type: DECISION
What: `logged_at` is required on create and needs `Z` or `+hh:mm`, and every timestamp is returned in UTC ending in `Z`. Gemini synthesizes `hail_payload` as `{vessel, message}`, and the trace `runtime` is `csharp/aspnetcore`.
Why: `SPEC.md` and `DESIGN.md` D-006 do not settle these for the Federation fields.
Basis: ACTUAL
Evidence: User chose the recommended option for all four questions on 2026-12-05; the `federation` profile in `harness/faction_suite.py` rejects a missing or offset-less `logged_at` and requires the runtime string.
Traces: D-006, R-001, R-007, R-009, S-02
Status: active

## L-024 Add the Federation service dependencies

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added `Npgsql` 11.0.0 (PostgreSQL license) and `Dapper` 2.1.100 (Apache-2.0) in `federation/Federation.csproj`; neither brings a further NuGet package.
Why: `SPEC.md` names both for the Federation service.
Basis: ACTUAL
Evidence: The `SPEC.md` technical constraint naming the six stacks; on 2026-12-05 `federation/obj/project.assets.json` listed only these two libraries and their nuspec files gave these licenses.
Traces: S-02
Status: active

## L-025 Make the shared harness independent of Ferengi

Date: 2026-12-05
Stage: build
Type: DEVIATION
What: Besides adding the Federation profile, S-02 replaced three uses of the Ferengi-only `summary` field in the suite with `sector`, and trace durations may now be any JSON number rather than only a decimal one.
Why: The suite could not judge another faction correctly, and .NET writes a whole number of milliseconds such as `0` without a decimal point.
Basis: ACTUAL
Evidence: `harness/faction_suite.py` (`is_number`, `r005_idempotency`, `r006_audit`, `r007_simulated_create`); both faction suites passed with these changes on 2026-12-05.
Traces: S-02, R-005, R-006, R-007, R-009
Status: active

## L-026 Record the Federation wire rules in DESIGN.md

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Add the contract in `L-023` to `DESIGN.md` before `S-03`, stating that the UTC `Z` timestamp format applies to all six services and that trace durations are any JSON number.
Why: The four remaining services must match, and the log is not among the sources of truth in `AGENTS.md`.
Basis: SPECULATIVE
Evidence: `docs/KICKOFF/DESIGN.md` D-006 states no timestamp format or number form.
Traces: D-006, L-023, L-025, S-03
Status: accepted

## L-027 Recover the first Federation request after a database restart

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Stop the first non-health request after a Postgres restart from failing on a dead pooled connection.
Why: Ferengi checks each connection on checkout and Npgsql does not, while `R-014` only requires `/health` to recover.
Basis: SPECULATIVE
Evidence: On 2026-12-05, after `docker compose restart postgres` with no `/health` call, `GET /logs` on port 8082 returned 500 once and then 200 twice.
Traces: R-014, S-02
Status: open

## L-028 S-02 Federation service

Date: 2026-12-05
Stage: build
Type: SLICE
What: The Federation service on port 8082 implements the eight-route contract in C# .NET 11 with Npgsql and Dapper and passes all 12 black-box groups. `/health` clears the pool before probing, so it recovers after a database restart.
Why: It is the second of the six faction services.
Basis: ACTUAL
Evidence: On 2026-12-05, with the service started against the stub, `python harness/verify.py --faction federation --port 8082` exited 0 with 89 `ok` lines; the Ferengi suite (87) and `--check-infra` (11) also exited 0. A live Gemini create and escalation the same day moved record `856504a5-ccf3-4016-8617-10ec3805b493` to version 2.
Traces: S-02, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, R-015
Status: active

## L-029 Record the Federation wire rules as DESIGN.md D-007

Date: 2026-12-05
Stage: build
Type: DECISION
What: Accepted `L-026` and added `D-007` to `DESIGN.md`, applying UTC `Z` timestamps and any-JSON-number trace durations to all six services and recording the Federation field rules from `L-023`.
Why: The four remaining services read the contract from a source of truth instead of relying on the log.
Basis: ACTUAL
Evidence: User instruction on 2026-12-05, "L-026. Add my answers to Design.md"; the same day all 298 `created_at` and `updated_at` values from Ferengi's `GET /logs` ended in `Z`.
Traces: L-023, L-025, L-026, D-007, S-03
Status: active

## L-030 Cardassian rules for audit_hash and runtime

Date: 2026-12-05
Stage: build
Type: DECISION
What: Callers supply `audit_hash` as 64 lowercase hex characters, synthesis computes it as the SHA-256 of the new `interrogation_notes`, and the trace `runtime` is `java/spring-boot`. Recorded as `DESIGN.md` D-008.
Why: `SPEC.md` and `DESIGN.md` did not say where the hash comes from, and a language model cannot compute one.
Basis: ACTUAL
Evidence: User chose the recommended option for all three questions on 2026-12-05, including recording the synthesis rule in `DESIGN.md`.
Traces: D-004, D-006, D-008, S-03, R-001, R-007, R-008
Status: active

## L-031 Add the Cardassian build and dependencies

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added a Gradle 9.7.1 wrapper, the Spring Boot 4.2.0 plugin with its webmvc, jdbc, validation and log4j2 starters, and the PostgreSQL JDBC driver 42.7.15. Logback and `jakarta.annotation-api` are excluded for their licenses.
Why: Neither Maven nor a standalone Gradle is installed, and `SPEC.md` allows only permissive licenses beyond its named exceptions.
Basis: ACTUAL
Evidence: User on 2026-12-05 approved the starters and driver, chose "Replace and exclude", and said Gradle should already be installed, which was the 9.7.1 distribution cached for another project; every POM in `cardassian/build.gradle`'s runtime classpath named Apache-2.0, MIT or BSD-2-Clause.
Traces: S-03
Status: active

## L-032 Provide jakarta.annotation from Apache Tomcat

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Add `org.apache.tomcat:tomcat-annotations-api` 11.0.27 (Apache-2.0, no dependencies) to supply the `jakarta.annotation` classes that the excluded library provided. Not added or run.
Why: With the exclusion the Cardassian service does not start, so `S-03` cannot pass its done check.
Basis: SPECULATIVE
Evidence: On 2026-12-05 `java -jar cardassian/build/libs/cardassian.jar` exited 1 with `NoClassDefFoundError: jakarta/annotation/PostConstruct`; the candidate jar from Maven Central matched its published SHA-1 and contains that class.
Traces: S-03, L-031
Status: accepted

## L-033 Add tomcat-annotations-api to the Cardassian service

Date: 2026-12-05
Stage: build
Type: DECISION
What: Accepted `L-032` and added `org.apache.tomcat:tomcat-annotations-api` 11.0.27 (Apache-2.0) as a runtime dependency.
Why: The embedded Tomcat needs the `jakarta.annotation` classes at startup.
Basis: ACTUAL
Evidence: User instruction on 2026-12-05, "A"; the rebuilt `cardassian.jar` started and `GET /health` on port 8083 returned 200.
Traces: L-031, L-032, S-03
Status: active

## L-034 Check synthesized values on simulated create

Date: 2026-12-05
Stage: build
Type: DEVIATION
What: Besides adding the Cardassian profile, S-03 added one R-007 check to the shared suite that the created record holds the synthesized values, with expected values for all three factions.
Why: The suite did not show that a synthesized create stores the service-computed `audit_hash` or any other generated value.
Basis: ACTUAL
Evidence: `harness/faction_suite.py` (`created_values`, `r007_simulated_create`); all three faction suites passed with it on 2026-12-05.
Traces: S-03, R-007, D-008
Status: active

## L-035 S-03 Cardassian service

Date: 2026-12-05
Stage: build
Type: SLICE
What: The Cardassian service on port 8083 implements the eight-route contract in Java 25 with Spring Boot, `JdbcClient` and Bean Validation, and passes all 12 black-box groups.
Why: It is the third of the six faction services.
Basis: ACTUAL
Evidence: On 2026-12-05, with the service started against the stub, `python harness/verify.py --faction cardassian --port 8083` exited 0 with 95 `ok` lines; the Ferengi suite (88), the Federation suite (90) and `--check-infra` (11) also exited 0. A live Gemini create and escalation the same day moved record 29 to version 2, and its `audit_hash` matched the SHA-256 of its notes both times.
Traces: S-03, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, R-015
Status: active

## L-036 Klingon rules for id, battle_epoch and runtime

Date: 2026-12-05
Stage: build
Type: DECISION
What: A caller-supplied `id` must be `KLG-` plus a lowercase UUID and a duplicate gives `409`, `battle_epoch` is required within years 1 to 9999, and the trace `runtime` is `go/net-http`. Recorded as `DESIGN.md` D-009.
Why: `SPEC.md` and `D-004` did not say what identifiers or epochs a caller may send.
Basis: ACTUAL
Evidence: User chose the recommended option for all four questions on 2026-12-05.
Traces: D-004, D-006, D-009, S-04, R-001, R-007
Status: active

## L-037 Add the Klingon module and tools

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added `github.com/jackc/pgx/v5` 5.13.0 to `klingon/go.mod`, and generate `klingon/db/` with `sqlc` 1.31.1 through `go run`, which adds nothing to the module.
Why: `SPEC.md` names both for the Klingon service, and `sqlc` was not installed.
Basis: ACTUAL
Evidence: User approved pgx and chose "go run, pinned" on 2026-12-05; the license files of every module compiled in from pgx were MIT or BSD-3-Clause that day.
Traces: S-04
Status: active

## L-038 Check caller-supplied identifiers in the shared suite

Date: 2026-12-05
Stage: build
Type: DEVIATION
What: Besides adding the Klingon profile, S-04 added R-001 checks, run for a faction whose profile names an `id_prefix`, that an id is generated, a supplied one is kept, and a duplicate gives `409` and persists nothing.
Why: Klingon is the one faction whose caller may choose the identifier.
Basis: ACTUAL
Evidence: `harness/faction_suite.py` (`expect_caller_ids`); the Klingon suite passed with it on 2026-12-05 and the three earlier faction suites, which skip it, also passed.
Traces: S-04, R-001, D-009
Status: active

## L-039 S-04 Klingon service

Date: 2026-12-05
Stage: build
Type: SLICE
What: The Klingon service on port 8084 implements the eight-route contract in Go with `net/http`, pgx and `sqlc`-generated queries, and passes all 12 black-box groups.
Why: It is the fourth of the six faction services.
Basis: ACTUAL
Evidence: On 2026-12-05, with the service started against the stub, `python harness/verify.py --faction klingon --port 8084` exited 0 with 100 `ok` lines; the Ferengi (88), Federation (90) and Cardassian (95) suites and `--check-infra` (11) also exited 0. A live Gemini create and escalation the same day moved record `KLG-94151d44-c33f-4f7c-a915-efd0e763ac87` to version 2.
Traces: S-04, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, R-015
Status: active

## L-040 Romulan rules for subspace_drift, telemetry, large numbers and runtime

Date: 2026-12-05
Stage: build
Type: DECISION
What: `subspace_drift` travels like `latinum_net` with 4 decimals, Gemini synthesizes `telemetry` as `{sensor, reading}`, numbers JavaScript cannot hold are refused, and the trace `runtime` is `typescript/fastify`. Recorded as `DESIGN.md` D-010.
Why: `SPEC.md` and `D-004` did not settle these, and Node turned `9007199254740993` into `...992` and `1e400` into `null` without an error.
Basis: ACTUAL
Evidence: User chose the recommended option for all four questions on 2026-12-05.
Traces: D-004, D-006, D-010, S-05, R-001, R-007
Status: active

## L-041 Add the Romulan service dependencies

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added `fastify` 5.12.8, `zod` 4.6.7 and `pg` 8.23.1, with `typescript` 7.0.2, `@types/node` 24.19.4 and `@types/pg` 8.23.1 for development, in `romulan/package.json`; `tsc` compiles into the git-ignored `romulan/dist/`.
Why: `SPEC.md` names TypeScript, Fastify, Zod and `pg` for the Romulan service.
Basis: ACTUAL
Evidence: User chose "Approve, compile with tsc (Recommended)" on 2026-12-05; the `package.json` of every package in `romulan/package-lock.json` named MIT, ISC, BSD-3-Clause or Apache-2.0 that day.
Traces: S-05
Status: active

## L-042 Decide what to do with high-precision fractions in Romulan telemetry

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Either refuse or store exactly a telemetry fraction that a double cannot hold, which the service now rounds. `D-010` covers only large integers and overflow.
Why: A caller's stored telemetry can still differ from what was sent.
Basis: SPECULATIVE
Evidence: On 2026-12-05 `node -e` printed `0.12345678901234568` for `JSON.parse('0.1234567890123456789')` and `0` for `JSON.parse('1e-400')` on Node 24.19.0.
Traces: D-010, R-001, S-05
Status: open

## L-043 S-05 Romulan service

Date: 2026-12-05
Stage: build
Type: SLICE
What: The Romulan service on port 8085 implements the eight-route contract in TypeScript on Node.js 24 with Fastify, Zod and `pg`, and passes all 12 black-box groups.
Why: It is the fifth of the six faction services.
Basis: ACTUAL
Evidence: On 2026-12-05, with the service started against the stub, `python harness/verify.py --faction romulan --port 8085` exited 0 with 95 `ok` lines; the Ferengi (88), Federation (90), Cardassian (95) and Klingon (100) suites exited 0, as did `--check-infra` (11) with the `BQ_DATASET_*` values from `.env.example`. A live Gemini create and escalation the same day moved record `333a14cf-256c-41eb-886a-2834a7410b42` to version 2.
Traces: S-05, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, R-015
Status: active

## L-044 Decide the Vulcan field rules

Date: 2026-12-05
Stage: build
Type: DECISION
What: `observed_at` follows Federation's `logged_at`, `sensor_variance` is any finite number, text with NUL is refused, and the trace `runtime` is `rust/axum`. Recorded as `DESIGN.md` D-011.
Why: `SPEC.md` and `D-004` did not settle these, and Postgres cannot store a NUL character in text.
Basis: ACTUAL
Evidence: User chose the recommended option for all four questions on 2026-12-05.
Traces: D-004, D-006, D-011, S-06, R-001, R-007
Status: active

## L-045 Add the Vulcan service dependencies

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added `axum` 0.8.9, `sqlx` 0.9.1 without its `macros` feature, `serde` 1.0.229, `serde_json` 1.0.154 with `float_roundtrip`, `tokio` 1.54.1, `reqwest` 0.13.5 with `native-tls`, `chrono` 0.4.45, `uuid` 1.29.3 and `sha2` 0.11.3 in `vulcan/Cargo.toml`, with `Cargo.lock` to be committed. Compiled output stays in the git-ignored `vulcan/target/`.
Why: `SPEC.md` names Rust, axum, sqlx and serde, and `float_roundtrip` keeps a caller's `sensor_variance` exact.
Basis: ACTUAL
Evidence: User chose "Approve all (Recommended)" on 2026-12-05; a license check of the resolved crates that day found a permissive license option for each (MIT, Apache-2.0, BSL-1.0, BSD-3-Clause, Zlib, Unlicense, Unicode-3.0).
Traces: S-06
Status: active

## L-046 Refuse unstorable text in the four older services

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Answer `422` for NUL text in Ferengi, Federation, Cardassian and Klingon, and for an unpaired surrogate in Cardassian.
Why: A caller's bad input is reported as a server failure or silently altered.
Basis: SPECULATIVE
Evidence: On 2026-12-05 `POST /logs` with NUL in `sector` returned 500 on ports 8081 to 8084. With an unpaired surrogate in `sector`, ports 8081, 8082 and 8084 returned 422 and Cardassian returned 201 and stored `a?b`.
Traces: R-001, D-011, S-01, S-02, S-03, S-04
Status: open

## L-047 Recover the first Ferengi and Federation request after a database restart

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Stop the first non-health request after a Postgres restart from returning 500 in Ferengi and Federation. L-027 covers only Federation and says Ferengi checks each connection on checkout, but Ferengi failed the same way.
Why: A caller sees a server failure, and a second `--all-factions` run against still-running services fails at setup.
Basis: SPECULATIVE
Evidence: On 2026-12-05, after one restart and again after five with no `/health` call in between, `GET /logs` returned 500, 200, 200 on ports 8081 and 8082 and 200 every time on 8083 to 8086. The second of two consecutive `--all-factions` runs against the same services failed at SETUP on Ferengi with a 500.
Traces: R-014, L-027, S-01, S-02, S-06
Status: accepted

## L-048 S-06 Vulcan service and all-faction verification

Date: 2026-12-05
Stage: build
Type: SLICE
What: The Vulcan service on port 8086 implements the eight-route contract in Rust with axum, sqlx and serde, and `harness/verify.py --all-factions` runs the 12 black-box groups against all six services.
Why: It is the last of the six faction services.
Basis: ACTUAL
Evidence: On 2026-12-05, with all six services freshly started against the stub, `--all-factions` exited 0 (`ok` lines: Ferengi 88, Federation 90, Cardassian 95, Klingon 100, Romulan 95, Vulcan 96) and `--check-infra` exited 0 (11) with the `BQ_DATASET_*` values from `.env.example`. A live Gemini create and escalation the same day, before a last readability refactor, moved record `117d3065-aa31-4ca3-9c9c-8b4fa1a7c3d5` to version 2.
Traces: S-06, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-014, R-015
Status: active

## L-049 Decide the assimilation, dashboard and verification rules

Date: 2026-12-05
Stage: build
Type: DECISION
What: The worst state of each faction is `CRITICAL`, `--borg` erases the configured Silver table, Ferengi refuses to start without the BigQuery settings, and the dashboard gains `assimilation_overview`. Recorded as `DESIGN.md` D-012.
Why: None of the sources of truth mapped any field to a severity, and they left the other three points open or inconsistent.
Basis: ACTUAL
Evidence: User chose the recommended option for all four questions on 2026-12-05.
Traces: D-012, L-011, S-07a, R-011, R-012
Status: active

## L-050 Add the BigQuery client to the Ferengi requirements

Date: 2026-12-05
Stage: build
Type: DECISION
What: Added `google-cloud-bigquery` 3.47.0 to `ferengi/requirements.txt`, the version the project already pins in `requirements.txt`.
Why: `D-001` puts the assimilation router inside the Ferengi service, which therefore needs the client.
Basis: ACTUAL
Evidence: `requirements.txt` and `ferengi/requirements.txt` both read `google-cloud-bigquery==3.47.0`.
Traces: D-001, D-002, S-07a
Status: active

## L-051 Return a fourth key from the dashboard

Date: 2026-12-05
Stage: build
Type: DEVIATION
What: `GET /borg/dashboard` returns `assimilation_overview` besides the three keys `PLAN.md` S-07a lists.
Why: `PLAN.md` also has the route query that view, and the listed response could not carry its result.
Basis: ACTUAL
Evidence: User chose "Add an overview key (Recommended)" on 2026-12-05.
Traces: D-012, S-07a, R-012
Status: active

## L-052 Send CORS headers on Vulcan error responses

Date: 2026-12-05
Stage: build
Type: CHANGE
What: Made the CORS layer in `vulcan/src/main.rs` the outermost one, so Vulcan's problem responses carry `Access-Control-Allow-Origin`. Added a harness check of that header on all six services to `--borg`.
Why: The trace layer rebuilt problem responses outside the CORS layer, so the console showed a failed fetch instead of the problem details `R-013` requires.
Basis: ACTUAL
Evidence: On 2026-12-05 a headless Chrome run against the console failed four Vulcan checks and the new header check failed on Vulcan only; after the change both passed.
Traces: R-013, D-001, S-06, S-07a
Status: active

## L-053 Limit how deeply faction JSON fields may nest

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Set one nesting limit for the JSON object fields of all factions and reject deeper input with `422`.
Why: One Romulan record nested too deeply for BigQuery stops assimilation for every faction until it is deleted, and Ferengi answers `500` to a moderately nested manifest.
Basis: SPECULATIVE
Evidence: On 2026-12-05 `telemetry` nested 600 deep was created with 201 and then `POST /borg/assimilate` returned 502 until the record was deleted, while 450 deep assimilated. `POST /logs` on port 8081 with `cargo_manifest` nested 100 deep returned 500.
Traces: R-001, R-011, D-012, S-01, S-05, S-07a
Status: open

## L-054 S-07a Borg assimilation, analytics API and operations console

Date: 2026-12-05
Stage: build
Type: SLICE
What: Port 8081 serves `POST /borg/assimilate`, `GET /borg/dashboard` and the single-file console, and `harness/verify.py --borg` checks assimilation, deletion, the dashboard and the console page.
Why: It delivers on-demand analytics across the six factions and the operator interface.
Basis: ACTUAL
Evidence: On 2026-12-05, with all six services running, `--borg` exited 0 (111 `ok` lines), `--all-factions` exited 0 (564) and `--check-infra` exited 0 (11), with the `BQ_DATASET_*` values from `.env.example`. A headless Chrome run of the console against live Gemini the same day passed 42 checks, covering all six factions' create, update, conflict, delete and problem details.
Traces: S-07a, R-011, R-012, R-013
Status: active

## L-055 Accept container base image components as a license exception

Date: 2026-12-05
Stage: build
Type: DECISION
What: Accepted the operating-system and Java runtime components of official container base images, GPL and LGPL ones included, used unmodified, as an exception to the permissive-license constraint.
Why: Dockerfiles are required, and official base images carry GPL and LGPL system components, while the Java runtime is GPL-2.0 with the Classpath Exception.
Basis: ACTUAL
Evidence: User chose "Add a SPEC exception (Recommended)" on 2026-12-05, with the added sentence shown in the preview.
Traces: S-07b, R-014
Status: active

## L-056 SPEC 0.3 records the base image license exception

Date: 2026-12-05
Stage: build
Type: PLAN_CHANGE
What: Bumped `SPEC.md` to version 0.3, amending the permissive-license constraint and its verbatim copy in `AGENTS.md`. The `DESIGN.md` and `PLAN.md` headers still cite SPEC 0.1; no requirement changed.
Why: The accepted exception has to be visible in the highest source of truth.
Basis: ACTUAL
Evidence: The user choice in `L-055`; the 0.3 entry in the `SPEC.md` change_log.
Traces: L-055, L-013
Status: active

## L-057 Recover the first Ferengi and Federation request after a database restart

Date: 2026-12-05
Stage: build
Type: CHANGE
What: Ferengi now drains its pool when a checkout check fails, Federation checks each connection it opens and clears the pool when the check fails, and the harness restarts Postgres and expects the next `GET /logs` to answer `200`. This changes shipped `S-01` and `S-02` code and covers the failure in `L-027` as well as `L-047`.
Why: The first request after a restart returned `500`, and in a combined `--all-factions` and `--borg` run Ferengi's dashboard waited out the 30 second pool timeout.
Basis: ACTUAL
Evidence: User chose "Fix both services (Recommended)" on 2026-12-05. The new `R-002` check failed on ports 8081 and 8082 before the fix, and afterwards their faction suites exited 0 with 89 and 91 `ok` lines.
Traces: R-002, R-014, L-027, L-047, S-01, S-02, S-07b
Status: active

## L-058 Containerize with loopback defaults and run-time credentials

Date: 2026-12-05
Stage: build
Type: DECISION
What: Adopted `D-013`: six multi-stage Dockerfiles, a `LISTEN_HOST` setting in every service that defaults to `127.0.0.1`, ports published on the host's loopback only, and GCP credentials mounted read-only at run time.
Why: A containerized service has to listen beyond its own loopback, while host runs and the unauthenticated endpoints should stay local.
Basis: ACTUAL
Evidence: On 2026-12-05 the containers ran as the non-root users `nobody`, `app` and `node`, and one synthesis call from each to live Gemini over HTTPS returned `201`.
Traces: S-07b, R-013, R-014, D-013
Status: active

## L-059 The containerized done check needs settings that PLAN does not show

Date: 2026-12-05
Stage: build
Type: DEVIATION
What: The `S-07b` done check ran with `GEMINI_API_BASE_URL=http://host.docker.internal:8099`, a placeholder `GEMINI_API_KEY` and the `BQ_DATASET_*` values from `.env.example` in the environment, and with `docker compose up -d --wait` before the harness. `PLAN.md` shows only `docker compose up --build -d` and the harness command.
Why: The faction suites need the fake Gemini, `.env` did not set the `BQ_DATASET_*` names, and `up -d` can return before the services are healthy.
Basis: ACTUAL
Evidence: On 2026-12-05 `.env` set `GCP_PROJECT_ID`, `GEMINI_API_KEY`, `GOOGLE_APPLICATION_CREDENTIALS` and `DATABASE_URL` only. A Ferengi container started with no settings exited 1 and named the unset variables.
Traces: S-07b, R-014, D-013
Status: active

## L-060 S-07b Dockerfiles and Compose definitions

Date: 2026-12-05
Stage: build
Type: SLICE
What: The six services and the console run in Docker Compose beside Postgres, each with a healthcheck, and `harness/verify.py --all-factions --borg` runs both suites in one command.
Why: It delivers the containerized form that `SPEC.md` asks for after host verification.
Basis: ACTUAL
Evidence: On 2026-12-05 against the containers, `--all-factions --borg` exited 0 (681 `ok` lines), the console and all six `/health` endpoints answered `200`, and a headless Chrome run of the console passed 42 checks. Against host services the same day, `--check-infra` exited 0 (11) and `--all-factions --borg` exited 0 (681).
Traces: S-07b, R-013, R-014
Status: active


## L-061 Disable JVM negative DNS caching in Cardassian container

Date: 2026-12-05
Stage: build
Type: CHANGE
What: Passed `-Dsun.net.inetaddr.negative.ttl=0` to the JVM in `cardassian/Dockerfile`.
Why: After `docker compose stop postgres`, Java's default 10-second negative DNS cache kept `postgres` unresolvable when Postgres came back in under 10 seconds, causing `R-014` health recovery to fail.
Basis: ACTUAL
Evidence: `python harness/verify.py --faction cardassian --port 8083` failed at `R-014` (`healthy as soon as Postgres is reachable again`) before the change and exited 0 twice consecutively (96 `ok` lines each) after rebuilding the container.
Traces: R-014, D-013, S-07b
Status: active


## L-062 Raise Cardassian Hikari connection-timeout above 10s refill backoff

Date: 2026-12-05
Stage: build
Type: CHANGE
What: Increased `spring.datasource.hikari.connection-timeout` from `3000` to `12000` ms in `cardassian/src/main/resources/application.properties`.
Why: During `--all-factions`, repeated Postgres stops left HikariCP's pool refill worker sleeping in backoff up to its 10-second cap, causing the first `GET /health` after Postgres recovered to time out at 3 seconds.
Basis: ACTUAL
Evidence: `python harness/verify.py --all-factions --borg` failed at Cardassian `R-014` (`healthy as soon as Postgres is reachable again`) before the change and exited 0 (681 `ok` lines; `--check-infra` 11 `ok` lines) after rebuilding `cardassian`.
Traces: R-014, D-013, S-07b, L-061
Status: active


## L-063 Trim T-001: remove completed SP-00 spike

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted `spike/preflight.py` and `spike/requirements.txt` (187 lines) per approved finding `T-001`.
Why: `SP-00` was already completed and recorded in `DESIGN.md` `SP-001` and `L-008`, no active requirement calls for a shipped pre-flight CLI, and `spike/requirements.txt` duplicated root `requirements.txt` (`B1`, `B7`).
Basis: ACTUAL
Evidence: Commit `f31ec69` removed 187 lines; `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (681 `ok`) exited 0 (`692` passed, `0` failed).
Traces: T-001, L-008, SP-001
Status: active


## L-064 Trim T-004: remove Latin-1 header transcoding in Klingon

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed `headerText` from `klingon/main.go` and replaced its call sites across `klingon/*.go` with `r.Header.Get` (10 lines removed) per approved finding `T-004`.
Why: No requirement, design decision, or test calls for transcoding non-UTF-8 `obs-text` header bytes as Latin-1 (`B1`, `T1`).
Basis: ACTUAL
Evidence: Commit `2516ade` removed 10 lines; after rebuilding `klingon`, `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (681 `ok`) exited 0 (`692` passed, `0` failed).
Traces: T-004, R-009, L-039
Status: active


## L-065 Trim T-005: remove Latin-1 Kestrel header encoding in Federation

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed the `ConfigureKestrel` Latin-1 header encoding override and unused `using System.Text;` from `federation/Program.cs` (7 lines removed) per approved finding `T-005`.
Why: No requirement, design decision, or test calls for non-UTF-8 `obs-text` header bytes (`B1`, `T1`).
Basis: ACTUAL
Evidence: Commit `8f8bca0` removed 7 lines; after rebuilding `federation`, `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (681 `ok`) exited 0 (`692` passed, `0` failed).
Traces: T-005, R-009, L-028
Status: active


## L-066 Trim T-006: remove string-to-number coercion in Federation

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed `JsonNumberHandling.AllowReadingFromString` and its comment from `Wire.Json` in `federation/Models.cs` (2 lines removed) per approved finding `T-006`.
Why: No requirement, design decision (`D-007`), or test expects string-encoded integers for Federation's `version` field (`B1`).
Basis: ACTUAL
Evidence: Commit `3232783` removed 2 lines; after rebuilding `federation`, `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (681 `ok`) exited 0 (`692` passed, `0` failed).
Traces: T-006, R-003, R-008, L-028
Status: active


## L-067 Trim T-002: simplify version parsing in Vulcan

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed the custom `Version` newtype and `TryFrom<Value>` string-to-integer JSON coercion in `vulcan/src/models.rs` and parsed `?version=` directly in `vulcan/src/incoming.rs` (18 net lines removed) per approved finding `T-002`.
Why: No requirement, design decision (`D-006`, `D-011`), or test expects string-encoded integers for JSON `version` (`B1`).
Basis: ACTUAL
Evidence: Commit `bd6984a` removed 18 net lines; after rebuilding `vulcan`, `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (681 `ok`) exited 0 (`692` passed, `0` failed).
Traces: T-002, R-003, R-004, R-008, L-048
Status: active


## L-068 Trim T-003: remove string-to-integer coercion in Klingon

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed the custom `wholeNumber` type, `UnmarshalJSON`, and unused `"strconv"` import in `klingon/wire.go`, using `*int64` directly (17 net lines removed) per approved finding `T-003`.
Why: No requirement, design decision (`D-009`), or test expects string-encoded integers for Klingon JSON fields (`B1`).
Basis: ACTUAL
Evidence: Commit `a509e1e` removed 17 net lines; after rebuilding `klingon`, `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (681 `ok`) exited 0 (`692` passed, `0` failed).
Traces: T-003, R-001, R-003, R-008, L-039
Status: active


## L-069 Trim TT-001: drop R-015 should-item test group at T1

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed `r015_diagnostics` and its `TEST_GROUPS` entry from `harness/faction_suite.py` (20 lines removed) per approved finding `TT-001`.
Why: Tier T1 limits automated tests to acceptance criteria of Must items, and `R-015` is priority `should` in `SPEC.md`.
Basis: ACTUAL
Evidence: Commit `0a0ec4d` removed 20 lines; `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (657 `ok`) exited 0 (`668` passed, `0` failed).
Traces: TT-001, R-015, L-021
Status: active


## L-070 Trim TT-002: drop 150-deep nesting failure-mode test at T1

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed `check_deeply_nested_attributes`, its call in `run_borg_suite`, and unused `import json` from `harness/borg_suite.py` (11 lines removed) per approved finding `TT-002`.
Why: Tested an unstated 150-level nesting failure mode outside `R-012` Must acceptance criteria with no active requirement or decision (`T1` tier rule, `B7`).
Basis: ACTUAL
Evidence: Commit `5007618` removed 11 lines; `python harness/verify.py --check-infra` (11 `ok`) and `--all-factions --borg` (653 `ok`) exited 0 (`664` passed, `0` failed).
Traces: TT-002, R-012, L-053, L-054
Status: active

## L-071 Update harness/faction_suite.py docstring count after TT-001

Date: 2026-12-05
Stage: trim
Type: PROPOSAL
What: Update line 1 of `harness/faction_suite.py` from "The 12 black-box test groups" to 11 after `TT-001` removed `r015_diagnostics`.
Why: The module docstring now disagrees with `TEST_GROUPS`, which holds 11 groups.
Basis: ACTUAL
Evidence: `harness/faction_suite.py:1` states 12 groups while `TEST_GROUPS` lists 11 functions after commit `0a0ec4d`.
Traces: TT-001, L-069
Status: open

## L-072 Remove unused loop variable profile in harness/borg_suite.py

Date: 2026-12-05
Stage: trim
Type: PROPOSAL
What: Change `for faction, profile in PROFILES.items():` to `for faction in PROFILES:` at `harness/borg_suite.py:155`.
Why: `profile` is never read inside `check_incremental_update` (`B7`).
Basis: ACTUAL
Evidence: Python AST inspection and `harness/borg_suite.py:155-157` show `profile` is unused in `check_incremental_update`.
Traces: L-054
Status: open


## L-073 Close out Quadrant Subspace Ledger (SPEC 0.3)

Date: 2026-12-05
Stage: close
Type: CLOSE
What: Closed out SPEC version 0.3 at Tier T1 with 8 of 8 findings from `docs/trim/TRIM-REPORT.md` applied (`T-001`–`T-006`, `TT-001`–`TT-002`) and updated `README.md`.
Why: All approved trim findings are applied, verified green, and documented with baseline-vs-final measures.
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`, `README.md`, and final suite at HEAD `83e3433` (`--check-infra` 11 `ok`, `--all-factions --borg` 653 `ok`, 0 failed, 189.33s).
Traces: L-072
Status: active

## L-074 SPEC 0.4 adds optional thin MCP sidecar requirement (R-016)

Date: 2026-12-20
Stage: build
Type: PLAN_CHANGE
What: Bumped `SPEC.md` to version 0.4, adding actor `MCP Sidecar Client`, `should` requirement `R-016` (Optional Thin MCP Sidecar Server), and a technical constraint keeping `mcp_sidecar/` isolated from the six faction services, `assets/postgres_ddl.sql`, warehouse code, and `harness/verify.py`.
Why: Records the user-requested optional MCP sidecar in the highest source of truth alongside the updated `README.md`.
Basis: ACTUAL
Evidence: User request on 2026-12-20 to add `mcp_sidecar/` and update `SPEC.md`, `README.md`, and `docs/ENGINEERING_LOG.md`; the 0.4 entry in the `SPEC.md` change_log.
Traces: R-016, L-073
Status: active

## L-075 Implement MCP sidecar with Python 3.14, mcp 2.4.0 MCPServer, and standalone Compose overlay

Date: 2026-12-20
Stage: build
Type: DECISION
What: Built `mcp_sidecar/` in an isolated Python 3.14.10 venv (`mcp_sidecar/.venv`) with pinned `mcp==2.4.0` (using the v2 `MCPServer` API, where `FastMCP` was renamed to `MCPServer`), `httpx==0.29.0`, and `pytest==9.2.0` (no third-party LLM SDKs and no credentials in code). Configured `TransportSecuritySettings` to keep DNS rebinding protection enabled while allowing `127.0.0.1` / `localhost` host headers when `MCP_HOST=0.0.0.0` in Docker, and shipped a standalone `mcp_sidecar/docker-compose.mcp.yml` overlay (`build: ./mcp_sidecar`, published on `127.0.0.1:8090` only) so root `docker-compose.yml` and `.dockerignore` stay unmodified.
Why: Keeps the sidecar thin, loopback-only, unauthenticated at Tier T1, and decoupled from all six faction services and the root container build filter.
Basis: ACTUAL
Evidence: `mcp_sidecar/requirements.txt`, `mcp_sidecar/server.py`, `mcp_sidecar/Dockerfile`, and `mcp_sidecar/docker-compose.mcp.yml`. `mcp==2.4.0` raises `ModuleNotFoundError` for `mcp.server.fastmcp` and exposes `mcp.server.mcpserver.MCPServer`.
Traces: R-016, L-074
Status: active

## L-076 Optional MCP sidecar (mcp_sidecar/) and offline verification suite

Date: 2026-12-20
Stage: build
Type: SLICE
What: Delivered `mcp_sidecar/` with 9 MCP tools (`list_logs`, `get_log`, `get_borg_dashboard`, `create_log`, `update_log`, `delete_log`, opt-in metered `simulate_create_log` and `simulate_escalate_log`, and `confirm=true`-gated `assimilate_borg`), 2 MCP resources (`ledger://spec/summary` covering `DC-01`–`DC-06` and live `ledger://borg/dashboard`), RFC 9457 `application/problem+json` preservation as structured `CallToolResult(is_error=True)` errors, stable `Idempotency-Key` reuse across transient CRUD transport retries, and an offline `pytest` suite (`httpx.MockTransport`) with no live Postgres, Gemini, or BigQuery calls.
Why: Lets MCP clients inspect and operate the six faction services and Borg endpoints safely over `stdio` or loopback `streamable-http` without modifying existing services or warehouse code.
Basis: ACTUAL
Evidence: In `TNG_Subspace_Ledger/`, `.\mcp_sidecar\.venv\Scripts\python.exe -m pytest -v mcp_sidecar\tests\test_sidecar.py` exited 0 (`16 passed in 3.44s`), `docker compose -f docker-compose.yml -f mcp_sidecar\docker-compose.mcp.yml config --quiet` exited 0, and `git status --short` showed no modifications to any faction service, `assets/postgres_ddl.sql`, `warehouse/`, `harness/verify.py`, or `docker-compose.yml`.
Traces: R-016, L-074, L-075
Status: active