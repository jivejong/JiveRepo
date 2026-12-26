# DESIGN: Force_Balance_Pipeline (SPEC version: 1.0)

## Shape

- Edge: Raspberry Pi probe (`edge/probe`, `edge/forcesim`) scans 60 planets every 15m (1h STEALTH) through a SQLite write-ahead buffer to LAN Mosquitto (`infra/mosquitto`, `DC-01`).
- Intake: Local HTTP service (`intake/intake_server.py`, `127.0.0.1:8080`, `DC-07`) assesses sightings via Gemini and publishes `DC-01` report envelopes to Mosquitto.
- Bridge: Desktop task (`ingest/bridge`) validates envelope structure, batches events, uploads immutable NDJSON (`DC-02`) to Databricks Volumes, and dead-letters unrecoverable failures locally (`DC-08`).
- Warehouse: Databricks Job 1 (`:03` every 2h, paused by default) runs Auto Loader (`ingest/autoloader_bronze.py` -> `DC-03`) and dbt silver/gold (`warehouse/dbt`); Job 2 (`03:40` UTC daily, paused by default) rebuilds the 90-day probe-only baseline.
- Agent: Hourly desktop task (`agent/run.py`, `:11` except `03:xx` UTC) polls Job 1, enforces the 30m human-first window and `agent/constraints.py`, runs a bounded Gemini loop, and writes `force.gold.deployment` (`DC-04`).
- Serving: Hourly desktop publisher (`serving/publish.py`, `:12`) copies gold atomically to local Postgres `serving` (`DC-05`, 30-day retention).
- Dashboard: Local backend (`serving/server.py`, `127.0.0.1:8081`, `DC-06`) serves read-only JSON, React UI (`dashboard/src`), and manual deploys via shared `agent/constraints.py`.
- Showcase & ops: `scripts/demo.py` serves fixture data with deploy off; `scripts/enrich_common.py` generates frozen seeds (`DC-09`); `infra/desktop` registers desktop tasks; `.github/workflows` runs offline CI and publishes dbt docs.

## Decisions

### D-001 Local state store for permanent-error cycle counter

Decision: Persist per-incident permanent-error cycle counts in `agent/run.py`'s existing local seen store, leaving `force.gold.deployment` untouched.
Options: A (local seen store — chosen) | B (Databricks table/column, why not: mutates `DC-04` invariant or adds warehouse writes against Free Edition quota and risks blocking `R-060`)
Why: Satisfies `R-083` without altering `DC-04` or spending Databricks quota, and preserves the undecided state for `R-060` manual deploy on the desktop host already required for `R-040`.
Basis: ACTUAL
Traces: R-083, R-040, R-060, DC-04 | constraint: Databricks Free Edition with a daily compute quota; constraint: Bridge, agent and publisher need a logged-on Windows desktop
Revisit when: The agent moves off the desktop working tree or requires multi-host failover.
Status: active

### D-002 Structured service-error contract on POST /api/deploy

Decision: Return distinct structured error codes/phases from `POST /api/deploy` separating constraint rejections (`4xx`), pre-write failures (`5xx`, nothing written), and post-write / `merge_result_unknown` failures (`5xx`, outcome unknown), and render both `5xx` classes as service errors in `dashboard/src`.
Options: A (structured error codes/phases across `serving` and `dashboard` — chosen) | B (parse generic `5xx` error text in UI, why not: couples UI to exception wording and risks misreporting `R-081`)
Why: Directly satisfies `R-081` and `R-082` at the `DC-06` HTTP boundary while preserving `R-060` constraint rejections and `R-061` deploy-disabled behavior.
Basis: ACTUAL
Traces: R-081, R-082, R-060, R-061, DC-06
Revisit when: `DC-06` adds another write endpoint or client consumer.
Status: active

### D-003 Dedicated live start/stop runbook document

Decision: Document the ordered live start (`R-077`) and stop (`R-078`) procedures in a single new file (`docs/09-live-runbook.md`) linked from `README.md` and `docs/05-platform-setup.md`.
Options: A (dedicated `docs/09-live-runbook.md` — chosen) | B (sections inside `docs/05-platform-setup.md`, why not: buries operational start/stop inside a 1,650+ line setup reference)
Why: Gives one canonical ordered procedure for `R-077` and `R-078` without duplicating steps across existing docs (`R-080`).
Basis: ACTUAL
Traces: R-077, R-078, R-079, R-080 | constraint: The live system is off by default and runs only for a live demonstration
Revisit when: Live operation is automated or docs are consolidated.
Status: active

## Spikes

### SP-001 Agent permanent-error classification and seen-store format

Blocks: R-083 / D-001
Timebox: 0.5 session
Exit: Documented list of error conditions classified as permanent in `agent/gemini.py`/`agent/loop.py` and the exact file format/keys of `agent/run.py`'s local seen store.
Result: (filled when done)

### SP-002 Current POST /api/deploy error payloads and write boundary

Blocks: R-081, R-082 / D-002
Timebox: 0.5 session
Exit: Documented HTTP status codes, JSON error keys, write-send point in `serving/deploy.py`, and current error-rendering branches in `dashboard/src`.
Result: (filled when done)

### SP-003 Agent eval failing or flaky fixture root cause

Blocks: R-046
Timebox: 0.5 session
Exit: Named failing/flaky fixture(s) from `agent/eval_results.md`, confirmed prompt vs. fixture root cause, and verified live Gemini key execution of `agent/eval.py`.
Result: (filled when done)

## Assumptions

- Exhausted-retry incidents stay undecided: per `SPEC.md`, an incident that `R-083` stops retrying remains undecided so a user can still deploy manually (`R-060`).
- Lower-bound-only `--limit` check: per `SPEC.md`, `R-085` rejects values below 1 with no upper bound.
- Live Gemini API key available during `R-046` execution: confirmed by user in Phase 0 Intake.

## Open questions

- Has the Databricks token been rotated and is the bridge's OAuth secret still valid? (blocks: next live start / R-077)
- What caused Gemini's permanent `http_400` on 5 incidents on 2026-12-22 and 2026-12-23? (blocks: next live start)

## Rejected (do not revisit without new evidence)

- Storing `R-083` retry counts in Databricks: mutates `DC-04` or spends Free Edition quota and risks blocking manual deploy (`D-001`).
- UI exception-string parsing for deploy errors: brittle across message changes and risks violating `R-081` (`D-002`).
- Embedding start/stop runbooks inside `docs/05-platform-setup.md`: buries routine live procedures in a long setup doc (`D-003`).
- Start/stop automation scripts, dead-letter replay tool, and reconsidering fleet-full stand-downs: explicitly listed in `SPEC.md` `<non_goals>`.
