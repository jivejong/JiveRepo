Repo HEAD: 7a271c8892f57d42586f4abbf3763734905b4996
Scope: full
Tier: T2 (SPEC.md & AGENTS.md)
SPEC version: 1.0
Log: present (docs/ENGINEERING-LOG.md)
Lines: source 21775, tests 30137, ratio 138.4%

# Trim Review Report: Force_Balance_Pipeline

## 1. Summary

**Inputs used:** `SPEC.md` (v1.0), `AGENTS.md`, `README.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/KICKOFF/SPEC.audit.md`, `docs/ENGINEERING-LOG.md`, `Makefile`, `.gitignore`, `databricks.yml`, `.github/workflows/ci.yml`, `.github/workflows/docs.yml`, `warehouse/dbt/dbt_project.yml`, `warehouse/dbt/profiles.yml.example`, `dashboard/package.json`, `intake/web/package.json`, `edge/requirements.txt`, `serving/requirements.txt`, `warehouse/dbt/requirements.txt`, git log, and tracked source/test files.
**Skipped:** `.venv/`, `node_modules/`, `dashboard/dist/`, `warehouse/dbt/target/`, `.databricks/`, `__pycache__/`, `logs/`, `probe-desktop-state/`, `dashboard/package-lock.json`, `.env*`, `sensitive-strings.txt`.
**Missing tools (TR2):** `vulture`, `knip`, `ts-prune`, `depcheck`, and `ruff` are not installed (not installed per TR2). Evidence comes from Python `ast` reference/import scans and regex/grep searches over `git ls-files`.
**Tier:** T2 (shared/public showcase per `SPEC.md` and `AGENTS.md`).

### Classification counts

| Classification | Source files / units                                                                                                                                           | Test files / units                                                                 | Estimated removable lines                                                               |
| -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| REQUIRED       | 135 source files (core pipeline, dbt silver/gold, agent, intake, serving, dashboard, demo, enrichment, desktop/Pi infra)                                       | 129 test files (acceptance + coupled/orphan subsets)                               | 0 (11 clarity refactors `TC-001`–`TC-011`)                                              |
| EVIDENCED      | 14 source files (`1,844` lines: 3 README-linked checkpoint SQL + 11 user-kept tools/SQL from `U-001`–`U-005`) + `scripts/tests/test_http_path.py` (`81` lines) | 6 test files (`1,277` lines covering user-kept tools)                              | 0 (see Section 3)                                                                       |
| SUSPECT        | 25 code findings (`T-001`–`T-025`, incl. all 12 `SPEC.md` `to_delete` items + 8 new findings + 5 user-resolved deletions from `U-001`, `U-002`, `U-004`)       | 18 test findings (`TT-001`–`TT-018`: 14 `ORPHAN`, 3 `COUPLED`, 1 `UNCLEAR`/budget) | `2,754` source lines + `1,625` direct test lines (`TT-001`–`TT-013`, `TT-015`–`TT-018`) |
| UNKNOWN        | 0 (all 5 groups `U-001`–`U-005` resolved by user on 2026-12-26)                                                                                                | 0                                                                                  | 0                                                                                       |

**Test budget (B12):** `30,137` test lines / `21,775` source lines = `138.4%` (exceeds the `35%` B12 cap by `22,516` lines; `0/140` test files name an `R-xxx` ID because tests predate `SPEC.md` v1.0). Per B12 and `test_budget`, `ACCEPTANCE` tests are not flagged on the ratio alone.

## 2. Code findings

Ordered by `lines removed / risk` (Low = 1, Medium = 2, High = 3).

### T-001 Delete Phase 0 platform probe (`scripts/check_platform.py`)

Location: `scripts/check_platform.py:1-700`, `.gitignore:38`
What: One-off Phase 0 Databricks Q1/Q2/Q3 platform check script and its gitignore rule `.phase0_state.json`.
Rule: B1, B7
Why suspect: Listed in `SPEC.md` `<to_delete>`; grep over `git ls-files` (excluding `docs/`) finds 0 runtime callers — only `.gitignore:38`, a comment in `scripts/gemini_client.py:20`, a comment in `warehouse/dbt/models/phase0/streaming/phase0_streaming_check.sql:4`, and an explicit exemption in `scripts/tests/test_http_path.py:21`.
Created by: `dd6122f2`
Blast radius: `scripts/tests/test_http_path.py:21` (`KNOWN_EXCEPTIONS` must drop `"scripts/check_platform.py"` so `test_the_exceptions_are_still_needed` passes); `.gitignore:38`.
Risk: Low: No runtime, Make, or CI caller exists.
Action: delete
If wrongly removed: none (Phase 0 completed 2026-09-23; no active R-ID depends on it).
Orphan tests: `scripts/tests/test_http_path.py:21` (`TT-008`)
Lines: 701

### T-002 Delete one-off Gemini 400 bisect probe (`scripts/gemini_probe.py`)

Location: `scripts/gemini_probe.py:1-212`
What: Standalone Phase 1 debugging ladder that bisects Gemini `400 INVALID_ARGUMENT` responses.
Rule: B1, B7
Why suspect: Listed in `SPEC.md` `<to_delete>`; grep over `git ls-files` finds 0 callers — only its own usage string (`scripts/gemini_probe.py:19-20`) and a comment (`scripts/gemini_client.py:54`).
Created by: `6616b2fa`
Blast radius: Comment in `scripts/gemini_client.py:54`.
Risk: Low: Standalone script with zero callers and zero tests.
Action: delete
If wrongly removed: none (no active R-ID references it).
Orphan tests: none
Lines: 212

### T-003 Delete unrun enrichment/SQL gate parity script (`scripts/check_gate_parity.py`)

Location: `scripts/check_gate_parity.py:1-83`
What: Offline script comparing enrichment review-gate constants against dbt analysis SQL text.
Rule: B1, B7
Why suspect: Listed in `SPEC.md` `<to_delete>`; grep over `git ls-files` finds 0 callers in Make, CI, or tests — only comments in `scripts/enrich_planets.py:99` and `warehouse/dbt/analyses/phase1_check_{1,2}_*.sql:16`.
Created by: `6616b2fa`
Blast radius: Comments only.
Risk: Low: Executed by no test, Make target, or CI job.
Action: delete
If wrongly removed: none (`R-065` enrichment seeds are frozen and committed).
Orphan tests: none
Lines: 83

### T-004 Delete unused dbt `local` (Postgres) target branches, seed conditionals, and profile

Location: `warehouse/dbt/macros/epoch_seconds.sql:9-13`, `warehouse/dbt/macros/extract_payload.sql:29-33`, `warehouse/dbt/seeds/_seeds.yml:1,8-17,96-97,167-170`, `warehouse/dbt/profiles.yml.example:22-30`
What: Non-Databricks/Postgres dbt macro branches that always raise a compiler error, conditional Postgres column types in `_seeds.yml`, and the unused `local` Postgres target in `profiles.yml.example`.
Rule: B1 (SPEC `non_goals`: "Whole pipeline on local Postgres"), B7
Why suspect: `epoch_seconds.sql:12` is listed in `SPEC.md` `<to_delete>`; `SPEC.md` `<non_goals>` explicitly rejects running the dbt pipeline on local Postgres; grep for `target.type` across `warehouse/dbt/` finds only these Databricks-vs-Postgres branches, and both macros unconditionally fail on non-Databricks targets.
Created by: `dfd32bf9`
Blast radius: `warehouse/dbt/macros/`, `warehouse/dbt/seeds/_seeds.yml`, `warehouse/dbt/profiles.yml.example`, plus optional cleanup of dummy `POSTGRES_PASSWORD` exports in `Makefile:70,81`, `.github/workflows/ci.yml:112`, `.github/workflows/docs.yml:41`.
Risk: Low: Non-Databricks branches never succeeded; simplifying to Databricks-only keeps compiled Databricks SQL identical.
Action: simplify
If wrongly removed: none (`R-064` demo uses fixtures in Postgres without dbt; local dbt is a non-goal).
Orphan tests: none
Lines: 35

### T-005 Delete Phase 0 dbt models, seed, and `enable_streaming_check` flag

Location: `warehouse/dbt/models/phase0/phase0_model_a.sql:1-5`, `warehouse/dbt/models/phase0/phase0_model_b.sql:1-8`, `warehouse/dbt/models/phase0/schema.yml:1-23`, `warehouse/dbt/models/phase0/streaming/phase0_streaming_check.sql:1-17`, `warehouse/dbt/seeds/phase0_seed.csv:1-6`, `warehouse/dbt/dbt_project.yml:13-16,23,60-63`
What: Phase 0 toolchain-proof dbt models, seed, schema tests, and the `enable_streaming_check` toggle.
Rule: B1, B5, B7
Why suspect: Listed in `SPEC.md` `<to_delete>` (`warehouse/dbt/dbt_project.yml:23`); grep finds `enable_streaming_check` referenced only by `phase0_streaming_check.sql` and dead `scripts/check_platform.py`; `phase0_model_a`, `phase0_model_b`, and `phase0_seed` are referenced only within `models/phase0/` and a comment in `resources/force_pipeline.job.yml:89`.
Created by: `0bbb0b77`, `dfd32bf9`
Blast radius: `scripts/check_dbt_manifest.py:16` (`EXPECTED` counts must drop from 12 models / 5 seeds / 121 tests to 10 models / 4 seeds / 115 tests); `README.md:155` dbt resource counts; comment at `resources/force_pipeline.job.yml:89`.
Risk: Medium: Breaks CI `check-dbt` job unless `scripts/check_dbt_manifest.py:16` is updated in the same commit.
Action: delete
If wrongly removed: `R-069` CI dbt manifest check (if `EXPECTED` is not updated together).
Orphan tests: none (dbt schema tests inside `warehouse/dbt/models/phase0/schema.yml` are deleted with the folder)
Lines: 68

### T-006 Delete unused serial `upload_tree` in `ingest/bridge/upload.py`

Location: `ingest/bridge/upload.py:154-174`
What: Serial directory uploader superseded by `upload_tree_parallel`.
Rule: B7
Why suspect: Listed in `SPEC.md` `<to_delete>`; AST reference scan finds 0 production callers (`edge/backfill.py` calls `upload_tree_parallel`); only `ingest/tests/test_backfill_upload.py` calls it.
Created by: `67c4b4d6`
Blast radius: `ingest/tests/test_backfill_upload.py` (`RestartedBackfillTests` and two `FixedPrefixTests` methods); docstring mention at `ingest/bridge/upload.py:179`.
Risk: Low: `upload_tree_parallel` shares `upload_file` and is the sole production caller.
Action: delete
If wrongly removed: `R-013` (only if `edge/backfill.py` called it; grep confirms it does not).
Orphan tests: `ingest/tests/test_backfill_upload.py:RestartedBackfillTests` and `upload_tree` calls in `FixedPrefixTests` (`TT-001`)
Lines: 21

### T-007 Delete unused `open_jedi_ids` and `open_starship_ids` fields on `FleetState`

Location: `agent/constraints.py:68-69,102,105`, `agent/context.py:76,90`
What: Redundant availability ID sets on `FleetState` that are always empty `frozenset()` in production.
Rule: B4, B5
Why suspect: Listed in `SPEC.md` `<to_delete>`; grep for `FleetState` finds only one production construction (`agent/context.py:90`), which passes `frozenset(), frozenset()` because SQL availability queries (`agent/queries.py:available_jedi`, `available_starships`) already exclude deployed units.
Created by: `8303d505`
Blast radius: `agent/constraints.py`, `agent/context.py`, `agent/tests/test_constraints.py` (12 constructor calls), `agent/tests/test_context.py:140`.
Risk: Low: Unknown/unavailable IDs are already rejected by `j not in jedi_by_id` and `starship_id not in ships_by_id`.
Action: simplify
If wrongly removed: `R-042` / `R-060` (only if a caller passed full rosters instead of available-only rosters; `agent/context.py` and `serving/deploy.py` both query available units only).
Orphan tests: none (existing `test_constraints.py` cases pass absent IDs via `jedi_by_id`/`ships_by_id` and drop the two empty `frozenset()` args)
Lines: 10

### T-008 Remove test-only `self.trace` deque from production probe runtime

Location: `edge/probe/runtime.py:76,143,178,199,215,231,234`
What: In-memory `deque(maxlen=5000)` appended on every scan, drain, and control event in production on the Pi.
Rule: B1
Why suspect: Grep over `git ls-files` finds 0 production readers of `.trace` — only `edge/tests/_probe_support.py:137` and `edge/tests/outage_trace.py:64`; production logs already go to `stderr` and `probe_events.jsonl`.
Created by: `1550bd48`
Blast radius: `edge/tests/_probe_support.py:137`, `edge/tests/outage_trace.py`.
Risk: Low: No production code reads `self.trace`.
Action: delete
If wrongly removed: none (structured events remain in `probe_events.jsonl` and `stderr`).
Orphan tests: `edge/tests/outage_trace.py`, `edge/tests/_probe_support.py:137` (`TT-009`)
Lines: 8

### T-009 Remove 6 unused imports across 4 production Python modules

Location: `agent/run.py:18` (`urllib.request`), `edge/forcesim/backfill.py:22` (`timezone`), `scripts/enrich_planets.py:51,53` (`hashlib`, `math`), `serving/deploy.py:13,18` (`sys`, `JOB1_ID`)
What: Imported modules and symbols never referenced anywhere in their defining files (`intake/e2e_report.py:36` is removed with `T-021`).
Rule: B7
Why suspect: Python AST import/usage scan verified 0 references to these 6 bindings across all load and attribute nodes in their files.
Created by: `8619c052`, `a8681ffd`, `6616b2fa`, `3b6345e3`
Blast radius: Local to each import line.
Risk: Low: Pure dead imports with zero side effects.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 6

### T-010 Delete unimplemented `seed` and `inject` Make targets

Location: `Makefile:1,3,21-22,91-93`
What: Stub targets that only print `"not implemented"` and exit 1.
Rule: B1 (SPEC `non_goals`: "`make seed` and `make inject`"), B7
Why suspect: Listed in `SPEC.md` `<to_delete>` and `<non_goals>`; neither target performs work (`probe_ctl.py` already handles injection).
Created by: `93a6ed71`
Blast radius: `Makefile` only (stale doc mentions are covered under `R-080` / `S-009`).
Risk: Low: Both targets always fail with exit code 1.
Action: delete
If wrongly removed: none (explicit non-goal).
Orphan tests: none
Lines: 6

### T-011 Remove constant `"n/a"` buffer depth display from dashboard source health

Location: `dashboard/src/lib/health.js:17`, `dashboard/src/SourceHealth.jsx:6,19`
What: Hardcoded `bufferDepth: "n/a"` field and UI row for a metric the probe never reports (`silver_source_health.buffer_depth` is always NULL).
Rule: B1, B5
Why suspect: Listed in `SPEC.md` `<to_delete>` (`dashboard/src/lib/health.js:17`); `R-038` states `buffer_depth` is always null, and `health.js:17` ignores input and returns literal `"n/a"`.
Created by: `9757c48e`
Blast radius: `dashboard/src/lib/health.js`, `dashboard/src/SourceHealth.jsx`, `dashboard/tests/lib.test.js:104-108`.
Risk: Low: Display-only placeholder with no real data behind it.
Action: delete
If wrongly removed: none (`R-038` explicitly notes `buffer_depth` is always null).
Orphan tests: `dashboard/tests/lib.test.js:104-108` (`TT-005`)
Lines: 6

### T-012 Inline `serving/jobs.py` pass-through re-export module

Location: `serving/jobs.py:1-5`
What: Five-line module that only re-exports `JobsApiError` and `latest_successful_run` from `agent.jobs`.
Rule: B2, B3
Why suspect: Read in full (`serving/jobs.py:1-5`): contains a single import line and zero logic; grep shows one production caller (`serving/publish.py:25`) and two test references (`serving/tests/test_jobs.py:6`, `agent/tests/test_jobs.py:62`).
Created by: `54a4508d`
Blast radius: Update `serving/publish.py:25` and `serving/tests/test_jobs.py:6` to import directly from `agent.jobs`; remove `SharedLookup` in `agent/tests/test_jobs.py:60-65`.
Risk: Low: Identical objects imported directly from `agent.jobs`.
Action: inline
If wrongly removed: `R-054` (only if `serving/publish.py` import is not updated to `agent.jobs`).
Orphan tests: `agent/tests/test_jobs.py:SharedLookup` (`TT-003`)
Lines: 5

### T-013 Remove no-op `isSelectable` helper in dashboard deploy form

Location: `dashboard/src/lib/deploy.js:83-87`, `dashboard/src/DeployForm.jsx:6,80,90`
What: Exported helper `isSelectable(item)` whose body is `return Boolean(item)` and therefore never disables any Jedi or starship.
Rule: B1, B3
Why suspect: Read in full (`dashboard/src/lib/deploy.js:85-87`); grep shows two call sites in `DeployForm.jsx:80,90` (`disabled={!isSelectable(j)}`), both on rendered list elements that are always truthy objects.
Created by: `34f37209`
Blast radius: `dashboard/src/DeployForm.jsx:6,80,90` (drop unused `disabled={!isSelectable(...)}`), `dashboard/tests/deploy.test.js:9,109-114`.
Risk: Low: Always evaluates to `false` for `disabled` on every rendered item.
Action: delete
If wrongly removed: none (`R-060` enforces availability in the constraint layer on submit).
Orphan tests: `dashboard/tests/deploy.test.js:109-114` (`TT-004`)
Lines: 5

### T-014 Delete unused `create_deployment` DDL builder in `agent/queries.py`

Location: `agent/queries.py:9,13,26-27`
What: Unused `CREATE_DEPLOYMENT_SQL` path constant, `Path` import, and `create_deployment(target)` builder duplicated by `agent/ddl.py`.
Rule: B7
Why suspect: Listed in `SPEC.md` `<to_delete>`; AST reference scan finds 0 production callers (`agent/ddl.py:create_deployment_table` is the live DDL path); referenced only in `agent/tests/test_queries.py` and `agent/tests/test_ddl.py:63`.
Created by: `67cd5bb5`
Blast radius: `agent/tests/test_queries.py:25,77,205-241` and `agent/tests/test_ddl.py:63`.
Risk: Low: Live DDL uses `agent/ddl.py`.
Action: delete
If wrongly removed: none (`DC-04` table creation lives in `agent/ddl.py`).
Orphan tests: `agent/tests/test_queries.py:DeploymentDdl` (lines 205–241) and `agent/tests/test_ddl.py:63` (`TT-002`)
Lines: 4

### T-015 Inline trivial pass-through wrappers `median` and `_float`

Location: `scripts/enrich_common.py:254-255`, `edge/forcesim/sectors.py:35-36`
What: Two one-line pass-through functions: `median(values)` forwarding to `statistics.median(values)` (also unreferenced) and `_float(text)` forwarding to `float(text)`.
Rule: B3, B7
Why suspect: Grep across `scripts/` finds 0 callers of `enrich_common.median` (`enrich_planets.py` calls `statistics.median` directly); `edge/forcesim/sectors.py:35-36` is a 1-line wrapper around builtin `float`.
Created by: `bbb63772`, `582c2f61`
Blast radius: Replace `_float(` with `float(` in `edge/forcesim/sectors.py:45-49`; delete `median` in `scripts/enrich_common.py:254-255`.
Risk: Low: Builtin/stdlib calls are identical.
Action: inline
If wrongly removed: none.
Orphan tests: none
Lines: 4

### T-016 Delete unused loop constants (`MAX_MODEL_CALLS_PER_RUN`, `MAX_MODEL_CALLS_PER_EVAL_RUN`, `TERMINAL_TOOLS`)

Location: `agent/loop.py:21-22,28`
What: Three module-level constants never imported or read by production code (`agent/run.py:429` uses literal `20`; `agent/eval.py:35` defines its own `DEFAULT_BUDGET = 300`; `decide()` matches tool names directly).
Rule: B7
Why suspect: `MAX_MODEL_CALLS_PER_RUN` is listed in `SPEC.md` `<to_delete>`; AST reference scan confirms 0 production references for all three — only test assertions in `agent/tests/test_loop.py:328` and `agent/tests/test_tools.py:16`.
Created by: `79fdac4d`
Blast radius: `agent/tests/test_loop.py:328`, `agent/tests/test_tools.py:16`. (Alternatively, `agent/run.py:429` and `agent/eval.py:35` could import the budget constants, but `SPEC.md` `<to_delete>` chose deletion.)
Risk: Low: No production code reads these constants.
Action: delete
If wrongly removed: none (`R-044` caps per-incident calls via `MAX_MODEL_CALLS_PER_INCIDENT`, which stays).
Orphan tests: `agent/tests/test_loop.py:328`, `agent/tests/test_tools.py:16` (`TT-006`)
Lines: 3

### T-017 Inline single-caller wrapper `make_report_envelope` in `intake/intake_core.py`

Location: `intake/intake_core.py:490-492`
What: Two-line wrapper returning `assess_report(body, **options)[0]`.
Rule: B2, B3
Why suspect: Read in full (`intake/intake_core.py:490-492`); grep shows 0 callers in the live intake server (`intake_server.py` calls `assess_report`), only 1 call in `intake/e2e_report.py:94` and 4 calls in `intake/tests/test_envelope_and_config.py`.
Created by: `aa57d53e`
Blast radius: Replace with `assess_report(...)[0]` in `intake/e2e_report.py:94` and `intake/tests/test_envelope_and_config.py:89,116,125,132`.
Risk: Low: One-line tuple-index wrapper.
Action: inline
If wrongly removed: none (`R-049`/`R-050` use `assess_report`).
Orphan tests: `intake/tests/test_envelope_and_config.py:85-135` wrapper calls (`TT-013`)
Lines: 3

### T-018 Delete unused `ROSTER_URLS` constants in Jedi and starship rosters

Location: `scripts/jedi_roster.py:43`, `scripts/starship_roster.py:39`
What: Module-level URL lists never read anywhere in source or tests.
Rule: B7
Why suspect: AST reference scan and grep over `git ls-files` find 0 references to `ROSTER_URLS` outside their definition lines.
Created by: `bbb63772`, `a471de4b`
Blast radius: None.
Risk: Low: Zero references in code or tests.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 2

### T-019 Delete unused `anomaly_threshold` dbt var

Location: `warehouse/dbt/dbt_project.yml:24`
What: dbt project variable `anomaly_threshold: 4.0` read by no dbt model, macro, or test.
Rule: B5, B7
Why suspect: Listed in `SPEC.md` `<to_delete>`; grep over `git ls-files` finds only `warehouse/dbt/dbt_project.yml:24` and a parity assertion in `edge/tests/test_dbt_doc_parity.py:108`.
Created by: `dfd32bf9`
Blast radius: `edge/tests/test_dbt_doc_parity.py:108` (`test_thresholds` must stop asserting `self.v["anomaly_threshold"]`).
Risk: Low: No dbt model uses it (the dashboard band uses `serving/sql/views.sql`).
Action: delete
If wrongly removed: none (`R-035`/`R-036` use `emergency_threshold: 5.75`; `serving/sql/views.sql` holds the 4.0 display band).
Orphan tests: `edge/tests/test_dbt_doc_parity.py:108` (`TT-007`)
Lines: 1

### T-020 Remove duplicate `logs/` entry in `.gitignore`

Location: `.gitignore:51`
What: Exact duplicate of `.gitignore:35` (`logs/`).
Rule: B7
Why suspect: `.gitignore` lists `logs/` on both line 35 and line 51.
Created by: `0bbb0b77`
Blast radius: None (line 35 already ignores `logs/`).
Risk: Low: Pure duplicate line.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 1

_(Findings `T-021`–`T-025` below were resolved from Section 8 `UNKNOWN` items `U-001`, `U-002`, and `U-004` by user decision on 2026-12-26; appended to preserve existing IDs and ordered by `lines removed / risk` within this group.)_

### T-021 Delete unreferenced Phase 5 intake E2E harness (`intake/e2e_report.py`)

Location: `intake/e2e_report.py:1-538`
What: Throwaway-broker Phase 5 end-to-end harness for the web intake path with zero doc references and no active R-ID.
Rule: B1, B7
Why suspect: User confirmed deletion (`U-002`, 2026-12-26); grep over `git ls-files` finds 0 doc references and 0 runtime callers — only `intake/tests/test_e2e_report.py`, a comment in `infra/mosquitto/acl:10`, and comments in `intake/manual_check.py`/`intake/stub_model.py` (deleted in `T-024`).
Created by: `8f1956ee`
Blast radius: Must be deleted before `T-022` (`ingest/e2e_local.py`, which it imports) and removes the last non-test caller of `intake/intake_core.py:make_report_envelope` (`T-017`). Comment at `infra/mosquitto/acl:10`.
Risk: Low: Standalone Phase 5 harness with no runtime or CI caller.
Action: delete
If wrongly removed: none (`R-048`–`R-053` are covered by `intake/tests/` and `intake/web/tests/`).
Orphan tests: `intake/tests/test_e2e_report.py` (`TT-015`)
Lines: 538

### T-022 Delete Phase 2 local throwaway-broker harness (`ingest/e2e_local.py`)

Location: `ingest/e2e_local.py:1-425`
What: Phase 2 local-dir probe-to-bridge smoke harness against a throwaway broker.
Rule: B1, B7
Why suspect: User confirmed deletion (`U-001`, 2026-12-26); grep over `git ls-files` finds 0 active R-IDs and 0 callers once `T-021` (`intake/e2e_report.py`) is deleted — only comments in `infra/mosquitto/mosquitto.conf:21` and `ingest/tests/test_broker_config.py:20`.
Created by: `67c4b4d6`
Blast radius: Apply after `T-021`; comments only remain.
Risk: Low: No runtime, Make, or CI caller exists after `T-021`.
Action: delete
If wrongly removed: none (`R-016`–`R-024` are covered by `ingest/tests/`).
Orphan tests: none
Lines: 425

### T-023 Delete Phase 2 landing and backfill verifier (`ingest/verify_landing.py`)

Location: `ingest/verify_landing.py:1-286`
What: Phase 2 read-only UC volume landing/backfill verifier with no active R-ID.
Rule: B1, B7
Why suspect: User confirmed deletion (`U-001`, 2026-12-26); grep over `git ls-files` finds 0 production callers — referenced only by `ingest/tests/test_verify_landing.py` and `ingest/tests/test_verify_backfill.py`.
Created by: `c6914888`
Blast radius: Delete orphan test files `ingest/tests/test_verify_landing.py` and `ingest/tests/test_verify_backfill.py`.
Risk: Low: Completed Phase 2 verification tool; no runtime or CI dependency.
Action: delete
If wrongly removed: none (`R-013`, `R-018` remain covered by `edge/tests/` and `ingest/tests/test_upload.py`, `test_parallel_upload.py`).
Orphan tests: `ingest/tests/test_verify_landing.py`, `ingest/tests/test_verify_backfill.py` (`TT-016`)
Lines: 286

### T-024 Delete unreferenced intake manual-check harness and stub model (`intake/manual_check.py`, `intake/stub_model.py`)

Location: `intake/manual_check.py:1-183`, `intake/stub_model.py:1-72`
What: Unreferenced Phase 5 manual browser-check launcher and its stub Gemini model.
Rule: B1, B7
Why suspect: User confirmed deletion (`U-002`, 2026-12-26); grep over `git ls-files` finds 0 doc references in `README.md`/`docs/` and 0 runtime callers — referenced only by `intake/tests/test_manual_check.py`, `intake/e2e_report.py` (`T-021`), and `intake/MANUAL-CHECKLIST.md`.
Created by: `249142a5`
Blast radius: Apply after `T-021`; delete orphan test file `intake/tests/test_manual_check.py` (stale checklist `intake/MANUAL-CHECKLIST.md` can also be removed in `R-080` / doc cleanup).
Risk: Low: Manual Phase 5 dev harness with no runtime or CI caller.
Action: delete
If wrongly removed: none (`R-048`–`R-053` remain covered by `intake/tests/` and `intake/web/tests/`).
Orphan tests: `intake/tests/test_manual_check.py` (`TT-017`)
Lines: 255

### T-025 Delete one-off Phase 4 fault-log-to-seed converter (`scripts/faultlog_to_seed.py`)

Location: `scripts/faultlog_to_seed.py:1-66`
What: One-off converter that generated the frozen `warehouse/dbt/seeds/fault_injection_20261007.csv` seed.
Rule: B1, B7
Why suspect: User confirmed deletion (`U-004`, 2026-12-26); grep over `git ls-files` finds 0 runtime callers — only `edge/tests/test_faultlog_to_seed.py`, one file-reading test in `ingest/tests/test_phase4_checkpoint.py:153-157`, and comments in `ingest/phase4_checkpoint.sql:15,183`. Also eliminates audit discrepancy `X-27`.
Created by: `8dc684a9`
Blast radius: Delete `edge/tests/test_faultlog_to_seed.py` and remove `test_the_fault_seed_columns_match_what_the_converter_actually_writes` in `ingest/tests/test_phase4_checkpoint.py:153-157`.
Risk: Low: The October fault seed CSV is committed and frozen.
Action: delete
If wrongly removed: none (`R-009` and `DC-09` keep the committed seed and probe fault injector).
Orphan tests: `edge/tests/test_faultlog_to_seed.py`, `ingest/tests/test_phase4_checkpoint.py:153-157` (`TT-018`)
Lines: 66

## 3. Promotion candidates

- **README-linked outage proof queries (`ingest/phase3_checkpoint.sql`, `ingest/phase4_checkpoint.sql`, `ingest/phase8_outage_check.sql` — 416 lines):** Linked directly from `README.md` as verifiable portfolio evidence for the outage-survival claims, with tests in `ingest/tests/test_phase{3,4}_checkpoint.py` and `test_phase8_outage_check.py`. No `SPEC.md` R-ID explicitly covers them. Recommend adding a showcase-evidence requirement to `SPEC.md` via `/clean-code-req-chat` rather than deleting them.
- **Single outbound HTTP/TLS path guard (`scripts/tests/test_http_path.py` — 81 lines):** Enforces that every runtime outbound request routes through `ingest/bridge/files_api.py` (enforcing both the project `User-Agent` and `VERIFY_X509_PARTIAL_CHAIN` TLS context; evidenced by commit `7352a89c` / Phase 8 Round 10). `R-067` currently states only the `User-Agent` half. Recommend promoting the single-HTTP/TLS-path invariant into `SPEC.md` `R-067`.
- **Live-start operator verification tools (`edge/mqtt_check.py`, `ingest/workspace_check.py`, `intake/acl_check.py` — `439` source + `429` test lines; kept per user decision 2026-12-26 on `U-001`/`U-002`):** Verify LAN broker ACLs and bridge OAuth Files API scope. Recommend referencing in `docs/09-live-runbook.md` and promoting under `R-077`.
- **Intake prompt fixture runner (`intake/run_fixtures.py` — `354` source + `601` test lines; kept per user decision 2026-12-26 on `U-002`):** Runs Gemini prompt fixtures for web intake. Recommend promoting to `SPEC.md` alongside `R-046`/`R-049`.
- **Threshold-tuning provenance (`edge/analyze_thresholds.py`, `edge/forcesim/thresholds.py` — `191` source + `154` test lines; kept per user decision 2026-12-26 on `U-003`):** Reproduces doc 03's `4.0` / `5.75` threshold derivation. Recommend noting under `SPEC.md` showcase provenance.
- **Historical checkpoint & quota-watch SQL (`ingest/phase2_checkpoint.sql`, `phase5_checkpoint.sql`, `phase6_checkpoint.sql`, `phase7_checkpoint.sql`, `job1_quota_watch.sql` — `444` source + `93` test lines; kept per user decision 2026-12-26 on `U-005`):** Cited by docs 03/05/07 and results logs. Recommend noting alongside the README-linked checkpoint SQL.

## 4. Doc drift

All 11 items in `SPEC.md` `<to_build>` are not yet built at HEAD `7a271c88` (planned in `docs/KICKOFF/PLAN.md` slices `S-008`–`S-014`):

- **`R-046` (Agent eval 24/24):** `agent/eval_results.md` records `23 passed, 1 flaky`, not `24 passed, 0 flaky, 0 failed`.
- **`R-068` (Sensitive value guard):** `sensitive-strings.txt` is still tracked in git and absent from `.gitignore`, and the guard reads an external path rather than the untracked local copy.
- **`R-077`, `R-078` (Live start/stop runbooks):** `docs/09-live-runbook.md` does not exist yet.
- **`R-079` (Jobs paused by default):** `resources/force_pipeline.job.yml` and `resources/rebuild_baseline.job.yml` are still `UNPAUSED`.
- **`R-080` (Docs match code, `X-01`–`X-27`):** All 27 audit discrepancies remain in `README.md` (e.g., line 9 no-loss claim; line 121 `agent` vs `yoda_agent`), `docs/00-session-handoff.md`–`docs/08-ai-enrichment.md` (stale schedules, wrong recompute snippet columns, `non_goals` items like `make seed`, Job 3/4, `dim_species`, bridge HTTP health endpoint, and GCP host presented as existing/planned), and code comments.
- **`R-081`, `R-082` (Manual deploy error reporting):** `serving/deploy.py` collapses post-write exceptions into `internal_error` ("before writing anything"); `dashboard/src/DeployForm.jsx:149` omits `merge_result_unknown` from service error codes.
- **`R-083` (Permanent Gemini error cap):** `agent/run.py` has no 3-cycle retry stop on permanent model errors.
- **`R-084` (Deeply nested bridge JSON):** `ingest/bridge/bridge.py` catches only `ValueError`, not `RecursionError`.
- **`R-085` (`--limit` validation):** `agent/run.py` does not reject `--limit < 1`.

## 5. Test findings

### TT-001 Orphan `upload_tree` tests in `ingest/tests/test_backfill_upload.py`

Location: `ingest/tests/test_backfill_upload.py:114-166,189-207`
Class: ORPHAN
Rule: B11
Tied to: T-006
Action: delete with its code
Lines: 72

### TT-002 Orphan `create_deployment` tests in `agent/tests/test_queries.py` and `agent/tests/test_ddl.py`

Location: `agent/tests/test_queries.py:25,77,205-241`, `agent/tests/test_ddl.py:63`
Class: ORPHAN
Rule: B11
Tied to: T-014
Action: delete with its code
Lines: 40

### TT-003 Orphan `SharedLookup` re-export test in `agent/tests/test_jobs.py`

Location: `agent/tests/test_jobs.py:60-65`
Class: ORPHAN
Rule: B11
Tied to: T-012
Action: delete with its code
Lines: 6

### TT-004 Orphan `isSelectable` test in `dashboard/tests/deploy.test.js`

Location: `dashboard/tests/deploy.test.js:9,109-114`
Class: ORPHAN
Rule: B11
Tied to: T-013
Action: delete with its code
Lines: 6

### TT-005 Orphan `bufferDepth` assertions in `dashboard/tests/lib.test.js`

Location: `dashboard/tests/lib.test.js:104-108`
Class: ORPHAN
Rule: B11
Tied to: T-011
Action: delete with its code
Lines: 5

### TT-006 Orphan constant assertions in `agent/tests/test_loop.py` and `agent/tests/test_tools.py`

Location: `agent/tests/test_loop.py:326-329`, `agent/tests/test_tools.py:16`
Class: ORPHAN
Rule: B10, B11
Tied to: T-016
Action: delete with its code
Lines: 5

### TT-007 Orphan `anomaly_threshold` parity check in `edge/tests/test_dbt_doc_parity.py`

Location: `edge/tests/test_dbt_doc_parity.py:108`
Class: ORPHAN
Rule: B11
Tied to: T-019
Action: delete with its code
Lines: 1

### TT-008 Orphan `check_platform.py` exemption in `scripts/tests/test_http_path.py`

Location: `scripts/tests/test_http_path.py:21`
Class: ORPHAN
Rule: B11
Tied to: T-001
Action: delete with its code
Lines: 1

### TT-009 Orphan `runtime.trace` harness and helper in `edge/tests/`

Location: `edge/tests/outage_trace.py:1-88`, `edge/tests/_probe_support.py:137`
Class: ORPHAN
Rule: B11
Tied to: T-008
Action: delete with its code
Lines: 89

### TT-010 Coupled private-callback tests in `edge/tests/test_probe_publisher.py`

Location: `edge/tests/test_probe_publisher.py:1-326`
Class: COUPLED
Rule: B10, B12
Tied to: none
Action: rewrite to test behavior
Lines: 155

### TT-011 Coupled private-callback tests in `intake/tests/test_mqtt_publisher.py`

Location: `intake/tests/test_mqtt_publisher.py:1-266`
Class: COUPLED
Rule: B10, B12
Tied to: none
Action: rewrite to test behavior
Lines: 90

### TT-012 Coupled internal-wiring mock tests in `scripts/tests/test_demo_backend.py`

Location: `scripts/tests/test_demo_backend.py:51-94`
Class: COUPLED
Rule: B10, B12
Tied to: none
Action: rewrite to test behavior
Lines: 44

### TT-013 Wrapper-coupled `make_report_envelope` test calls in `intake/tests/test_envelope_and_config.py`

Location: `intake/tests/test_envelope_and_config.py:85-135`
Class: ORPHAN
Rule: B11
Tied to: T-017
Action: rewrite to test behavior
Lines: 10

### TT-014 Missing R-ID test naming and B12 test-budget overrun (`138.4%` vs `35%`)

Location: `agent/tests/`, `edge/tests/`, `ingest/tests/`, `intake/tests/`, `intake/web/tests/`, `serving/tests/`, `dashboard/tests/`, `scripts/tests/`, `infra/desktop/*.Tests.ps1`, `warehouse/dbt/tests/` (`140` files, `30,137` lines)
Class: UNCLEAR
Rule: B11, B12
Tied to: none
Action: rewrite to test behavior
Lines: 0

_(Note on `TT-014`: `0` of `140` test files name an `R-xxx` ID because the suite predates `SPEC.md` v1.0. Total test-to-source ratio is `138.4%` (`30,137 / 21,775`), far above the `35%` B12 cap. Following the user's 2026-12-26 resolution of `U-001`–`U-005`, `1,101` orphan test lines moved to `TT-015`–`TT-018` and `1,277` lines cover user-kept `EVIDENCED` tools; remaining `ACCEPTANCE` tests are kept per `test_budget` and are not flagged for deletion on the ratio alone. Test depth matches T2: Should items and failure modes are permitted at T2.)_

### TT-015 Orphan `e2e_report.py` test suite

Location: `intake/tests/test_e2e_report.py:1-159`
Class: ORPHAN
Rule: B11
Tied to: T-021
Action: delete with its code
Lines: 159

### TT-016 Orphan `verify_landing.py` test suites

Location: `ingest/tests/test_verify_landing.py:1-212`, `ingest/tests/test_verify_backfill.py:1-270`
Class: ORPHAN
Rule: B11
Tied to: T-023
Action: delete with its code
Lines: 482

### TT-017 Orphan `manual_check.py` and `stub_model.py` test suite

Location: `intake/tests/test_manual_check.py:1-348`
Class: ORPHAN
Rule: B11
Tied to: T-024
Action: delete with its code
Lines: 348

### TT-018 Orphan `faultlog_to_seed.py` tests

Location: `edge/tests/test_faultlog_to_seed.py:1-107`, `ingest/tests/test_phase4_checkpoint.py:153-157`
Class: ORPHAN
Rule: B11
Tied to: T-025
Action: delete with its code
Lines: 112

## 6. Clarity findings

REQUIRED and EVIDENCED code only.

### TC-001 Split and flatten `agent/loop.py:decide()`

Location: `agent/loop.py:62-169`
Rule: CL3
What: `decide()` spans 108 lines and reaches nesting depth 9, mixing budget/turn control, usage accounting, tool dispatch, argument validation, and decision finalization in one loop.
Serves: R-044
Action: split
Risk: Medium: Core agent decision loop; must preserve exact Gemini history replay and tool-response ordering.
Lines: 70

### TC-002 Split and flatten `edge/probe/modes.py:update()`

Location: `edge/probe/modes.py:112-199`
Rule: CL3
What: `update()` spans 88 lines and reaches nesting depth 6, intertwining mode-state transitions, reason derivation, and deferred pre-clock-sync log suppression.
Serves: R-005
Action: split
Risk: Medium: Governs probe offline/burst/stealth state machine transitions.
Lines: 60

### TC-003 Split `ingest/bridge/bridge.py:run()` and flatten loop control

Location: `ingest/bridge/bridge.py:862-977`
Rule: CL3
What: `run()` is 116 lines at nesting depth 4 inside a 1,014-line module, handling startup lock, MQTT lifecycle, flush timer, and shutdown in a single function.
Serves: R-016, R-017, R-019
Action: split
Risk: Medium: Live bridge main loop; preserve late-ack and lock teardown order.
Lines: 75

### TC-004 Flatten `serving/pull.py:run_pulls()`

Location: `serving/pull.py:216-266`
Rule: CL3
What: `run_pulls()` reaches nesting depth 5 (nested `for`/`try`/`for`/`try`/`except`) across read planning, over-cap fallback, and atomic Postgres transaction writes.
Serves: R-054, R-055, R-057
Action: flatten
Risk: Medium: Preserve all-or-nothing transaction boundary and rollback on read/write error.
Lines: 35

### TC-005 Flatten `edge/forcesim/envelope.py:check_envelope()`

Location: `edge/forcesim/envelope.py:115-172`
Rule: CL3
What: `check_envelope()` is 58 lines at nesting depth 5 validating envelope keys, timestamp, mode, and payload branches in one function.
Serves: R-016, DC-01
Action: flatten
Risk: Low: Pure validation function with full unit coverage.
Lines: 35

### TC-006 Split oversized request handlers and entry-point orchestrators

Location: `serving/server.py:228-373` (`make_handler`, 146 lines), `intake/intake_server.py:334-444` (`make_handler`, 111 lines), `agent/run.py:189-289` (`run_cycle`, 101 lines), `serving/deploy.py:104-202` (`deploy`, 99 lines), `intake/web/app.js:14-151` (`startApp`, 138 lines), `dashboard/src/DeployForm.jsx:31-118` (`DeployForm`, 88 lines)
Rule: CL3
What: Six core handlers/orchestrators run 88–146 lines each (more than 2x the ~40-line CL3 ceiling), combining routing, validation, state updates, and error mapping inline.
Serves: R-039, R-048, R-059, R-060
Action: split
Risk: Medium: Touches HTTP and cycle entry points; extract pure helpers without changing wire contracts.
Lines: 240

### TC-007 Deduplicate Python ULID encoder (4 copies)

Location: `edge/forcesim/envelope.py:32`, `ingest/bridge/bridge.py`, `agent/ulid.py:1-26`, `intake/intake_core.py`
Rule: CL5
What: Crockford Base32 ULID encoding is implemented independently in four Python modules (plus a fifth JS copy in `intake/web/ulid.js`).
Serves: R-018, DC-01
Action: deduplicate
Risk: Medium: `edge/forcesim` deploys standalone on the Raspberry Pi; keep Pi deployment self-contained or share a single stdlib module across desktop packages (`agent`, `ingest`, `intake`).
Lines: 65

### TC-008 Deduplicate `.env` file parser (6 copies)

Location: `ingest/bridge/bridge.py` (`read_env_file`, `read_mqtt_env_file`), `agent/config.py`, `serving/config.py`, `intake/intake_core.py:495`, `intake/intake_mqtt.py`
Rule: CL5
What: Six near-identical KEY=VALUE allow-list `.env` parsers repeat line stripping, quote trimming, duplicate-key rejection, and secret-safe error formatting.
Serves: R-024, R-048, R-054
Action: deduplicate
Risk: Medium: Each service has distinct `ALLOWED_ENV_KEYS` (and `DATABRICKS_TOKEN` refusal on bridge/intake); parameterize allowed keys in one shared parser.
Lines: 110

### TC-009 Deduplicate Gemini HTTP client (3 copies)

Location: `scripts/gemini_client.py:1-134`, `agent/gemini.py:1-146`, `intake/intake_core.py`
Rule: CL5
What: Three modules independently build Gemini `generateContent` URLs, headers, timeout/retry loops, and error classification.
Serves: R-044, R-049, R-065
Action: deduplicate
Risk: Medium: `agent` uses `CallBudget` and function calling while `intake` uses structured JSON output; share only the low-level transport/retry call.
Lines: 90

### TC-010 Deduplicate `MAX_PARTY` and deployment constraint constants (4 copies)

Location: `agent/constraints.py:14`, `agent/tools.py`, `serving/deploy.py:37`, `dashboard/src/lib/deploy.js:4`
Rule: CL5
What: `MAX_PARTY = 4` (and `MAX_RATIONALE = 2000`) are redefined as literals across three Python modules (plus the JS frontend).
Serves: R-042, R-060
Action: deduplicate
Risk: Low: Import `MAX_PARTY` and `MAX_RATIONALE_CHARS` from `agent.constraints`/`agent.tools` in `serving/deploy.py` (JS frontend stays separate with its parity test).
Lines: 6

### TC-011 Split oversized enrichment `main()` and `promote()` functions

Location: `scripts/enrich_planets.py:751-841,844-981` (`promote` 91 lines, `main` 138 lines), `scripts/enrich_jedi.py:271-347,350-460` (`promote` 77 lines, `main` 111 lines)
Rule: CL3
What: Both offline enrichment CLIs pack argument dispatch, file loading, correction application, review-gate validation, and seed promotion into 77–138-line functions.
Serves: R-065
Action: split
Risk: Low: Offline build-time scripts for frozen seeds.
Lines: 120

## 7. Log entries that failed TR4 and SPECULATIVE decisions

- **Structured log (`docs/ENGINEERING-LOG.md`, `L-001`–`L-003`):** 0 entries failed TR4. All three (`L-001` -> `D-001`, `L-002` -> `D-002`, `L-003` -> `D-003`) have `Status: active`, `Basis: ACTUAL`, and verified citations in `SPEC.md` and `docs/KICKOFF/DESIGN.md`.
- **DESIGN decisions:** 0 SPECULATIVE decisions (`D-001`, `D-002`, `D-003` all trace to active R-IDs).
- **Pre-standard narrative log (`docs/ENGINEERING-LOG.md:1-2982`, Phases 0–8):** Predates `engineering-log-standard 2` (lacks `Basis`/`Status` fields) and was not counted as standalone TR4 justification without an active `SPEC.md` R-ID.

## 8. UNKNOWN items

None remaining. All five groups (`U-001`–`U-005`) were resolved by user instruction on 2026-12-26:

- `U-001` (split): kept `edge/mqtt_check.py`, `ingest/workspace_check.py` (Section 3); moved `ingest/e2e_local.py` -> `T-022`, `ingest/verify_landing.py` -> `T-023` (`TT-016`).
- `U-002` (split): kept `intake/acl_check.py`, `intake/run_fixtures.py` (Section 3); moved `intake/e2e_report.py` -> `T-021` (`TT-015`), `intake/manual_check.py` + `intake/stub_model.py` -> `T-024` (`TT-017`).
- `U-003` (keep): kept `edge/analyze_thresholds.py`, `edge/forcesim/thresholds.py` (Section 3).
- `U-004` (delete): moved `scripts/faultlog_to_seed.py` -> `T-025` (`TT-018`).
- `U-005` (keep): kept `ingest/phase{2,5,6,7}_checkpoint.sql`, `ingest/job1_quota_watch.sql` (Section 3).

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-26">
<check n="1" result="pass">Every T-001..T-025, TT-001..TT-018, and TC-001..TC-011 entry includes all required fields and names a baseline, tier, or readability rule.</check>
<check n="2" result="pass">Every SUSPECT finding cites the exact grep/AST scan output and SPEC to_delete, non_goals, or dated user resolution.</check>
<check n="3" result="pass">No unit was classified REQUIRED solely because it exists or has tests; U-001..U-005 were resolved explicitly by the user.</check>
<check n="4" result="pass">Every ORPHAN test finding (TT-001..TT-009, TT-013, TT-015..TT-018) is listed under the Orphan tests field of its tied T-xxx code finding.</check>
<check n="5" result="pass">Test ratio computed (30,137 / 21,775 = 138.4% vs 35% B12 cap), checked against T2 depth, and no ACCEPTANCE test is flagged for deletion on ratio alone.</check>
<check n="6" result="pass">git status confirms only Force_Balance_Pipeline/docs/trim/TRIM-REPORT.md was added/updated; no source, test, or build files were modified.</check>

  <summary>Full read-only trim review against SPEC v1.0 (T2) with all UNKNOWN items resolved by user decision on 2026-12-26. Found 25 SUSPECT code items (2,754 removable source lines: all 12 SPEC to_delete entries, 8 newly identified dead/wrapper/unused-import items, and 5 deleted historical harnesses), 18 test findings (1,625 direct orphan/coupled lines plus a 138.4% test-to-source ratio and missing R-ID naming across 140 pre-SPEC test files), 11 clarity findings (CL3/CL5), 6 promotion candidate groups, and 11 unbuilt SPEC to_build items under Doc drift. Zero UNKNOWN items remain; structured log entries L-001..L-003 all pass TR4.</summary>
</gate_report>
