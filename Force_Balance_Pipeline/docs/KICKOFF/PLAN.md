# PLAN: Force_Balance_Pipeline (SPEC version: 1.0)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| S-001 | Spike `SP-001`: agent permanent-error classification and seen store | R-083 | `SP-001` result recorded in `DESIGN.md` and `docs/ENGINEERING-LOG.md` | `DESIGN.md` `SP-001` Result lists every permanent error class in `agent/gemini.py`/`agent/loop.py` and the exact path/format of `agent/run.py`'s seen store; `SPIKE` entry logged | S | none |
| S-002 | Spike `SP-002`: `POST /api/deploy` error payloads and write boundary | R-081, R-082 | `SP-002` result recorded in `DESIGN.md` and `docs/ENGINEERING-LOG.md` | `DESIGN.md` `SP-002` Result documents current status codes, JSON error keys, write-send boundary in `serving/deploy.py`, and UI error branches in `dashboard/src`; `SPIKE` entry logged | S | none |
| S-003 | Spike `SP-003`: `R-046` failing/flaky fixture root cause and live key check | R-046 | `SP-003` result recorded in `DESIGN.md` and `docs/ENGINEERING-LOG.md` | `DESIGN.md` `SP-003` Result names failing/flaky fixture(s) from `agent/eval_results.md`, states prompt vs. fixture root cause, and confirms live Gemini key runs `agent/eval.py`; `SPIKE` entry logged | S | none |
| S-004 | Pin all 76 invariants (`67` R-IDs, `9` DC-IDs) with runnable offline tests | INV:R-001 to INV:R-045, INV:R-047 to INV:R-067, INV:R-069, INV:DC-01 to INV:DC-09 | Complete offline invariant suite runs green, including explicit pinning tests for `R-020`, `R-026`, `R-027`, `R-038`, `R-065`, `R-069` | Run all six offline CI test jobs from `.github/workflows/ci.yml` (Python, serving, node, dbt, demo, Pester) plus new pinning tests for `R-020`, `R-026`, `R-027`, `R-038`, `R-065`, `R-069`: 0 failures | M | none |
| S-005 | Delete unused dbt Phase 0 models, seed, vars, and local target branches | DEL:warehouse/dbt/macros/epoch_seconds.sql:12, DEL:warehouse/dbt/dbt_project.yml:23, DEL:warehouse/dbt/dbt_project.yml:24, INV:DC-09, INV:R-069 | Phase 0 models/`phase0_seed`/`enable_streaming_check`/`anomaly_threshold` and non-Databricks macro branches removed; CI model-count check updated | Grep confirms 0 remaining refs to deleted items; updated dbt model-count test and full S-004 invariant suite pass | S | S-004 |
| S-006 | Delete dead scripts and unimplemented Make targets | DEL:scripts/check_platform.py, DEL:scripts/check_gate_parity.py, DEL:scripts/gemini_probe.py, DEL:Makefile:21 | Dead probe/parity scripts and `make seed`/`make inject` targets removed | Grep confirms 0 remaining refs (including `scripts/tests/test_http_path.py` exemption); `make seed` and `make inject` no longer exist in `Makefile`; full S-004 invariant suite passes | S | S-004 |
| S-007 | Delete unused agent, bridge, and dashboard code | DEL:agent/constraints.py:open_jedi_ids, DEL:agent/queries.py:create_deployment, DEL:agent/loop.py:MAX_MODEL_CALLS_PER_RUN, DEL:ingest/bridge/upload.py:upload_tree, DEL:dashboard/src/lib/health.js:17 | Five unused code paths and their orphan-only tests removed | Grep confirms 0 remaining refs to `open_jedi_ids`, `open_starship_ids`, `create_deployment`, `MAX_MODEL_CALLS_PER_RUN`, `upload_tree`, and buffer-depth `"n/a"` display; full S-004 invariant suite passes | S | S-004 |
| S-008 | Pause Jobs 1 & 2 by default and author live start/stop runbook | R-077, R-078, R-079 | `resources/*.job.yml` default to `PAUSED`; `docs/09-live-runbook.md` provides ordered start and stop procedures linked from `README.md` and `docs/05-platform-setup.md` | Inspect `resources/force_pipeline.job.yml` and `resources/rebuild_baseline.job.yml` (`PAUSED`); verify `docs/09-live-runbook.md` starts with token/OAuth/Gemini checks + corrective actions, ends with dashboard scan check, and stops probe/3 desktop tasks/2 jobs without buffer loss; full S-004 invariant suite passes | S | S-004 |
| S-009 | Align all documents and code comments with observed behavior (`X-01`–`X-27`) | R-080 | README, docs, and comments match code across all 27 audit discrepancies with no non-goals shown as live or planned | Re-check every `X-01`–`X-27` citation in `docs/KICKOFF/SPEC.audit.md` (0 remaining mismatches); verify verbatim README claim, `:03`/2h Job 1, `:11` agent, `arrival_ts`/`_gold_built_at` snippet, and desktop-as-final-host; doc-parity tests and full S-004 invariant suite pass | M | S-005, S-006, S-008 |
| S-010 | Untrack `sensitive-strings.txt` and read local copy in sensitive-value guard | R-068 | `sensitive-strings.txt` is ignored, untracked (by user git command), kept on disk, and checked by `test_no_sensitive_addresses.py` with visible skip when absent | User runs `git rm --cached sensitive-strings.txt`; `git ls-files sensitive-strings.txt` is empty, `git check-ignore sensitive-strings.txt` matches, file exists on disk; guard test fails on private address or listed string and skips visibly when file absent; full S-004 invariant suite passes | S | S-004 |
| S-011 | Dead-letter deeply nested bridge messages and keep running | R-084 | Bridge routes unparseably deep JSON to dead-letter (`DC-08`), acknowledges it, and processes the next message | Run `ingest/tests` including `R-084` deeply-nested payload test: message written to dead-letter, acknowledged, subsequent valid message landed; full S-004 invariant suite passes | S | S-004 |
| S-012 | Reject `--limit < 1` and cap permanent model-error retries at 3 cycles | R-083, R-085 | `agent/run.py` rejects `--limit < 1` before network I/O and stops retrying an incident after 3 permanent-error cycles using its local seen store | Run `agent/run.py --limit 0` and `--limit -1`: non-zero exit naming `--limit` with 0 network calls; run `agent/tests` `R-083` test: 3rd permanent-error cycle logs stop, 4th cycle makes 0 model calls and leaves `DC-04` undecided; full S-004 invariant suite passes | M | S-001, S-004, S-007 |
| S-013 | Report unknown vs. pre-write manual deploy failures and label `merge_result_unknown` as service error | R-081, R-082 | `POST /api/deploy` and dashboard separate pre-write failures ("nothing was written") from post-write / `merge_result_unknown` failures ("outcome unknown", labeled service error) | Run `serving/tests` and `dashboard/tests` for `R-081` (pre-write vs. post-write exception) and `R-082` (`merge_result_unknown` labeled service error, not constraint rejection); full S-004 invariant suite passes | M | S-002, S-004, S-007 |
| S-014 | Fix agent evaluation so 24 of 24 fixtures pass across 3 runs with 0 flaky | R-046 | `agent/eval_results.md` records `24 passed, 0 flaky, 0 failed` (including `report_with_injection_attempt`) | Run `agent/eval.py` (24 fixtures × 3 runs with live Gemini key) and `agent/tests/test_eval.py`: `24 passed, 0 flaky, 0 failed`, all 3 runs of `report_with_injection_attempt` pass; full S-004 invariant suite passes | M | S-003, S-004, S-007 |

Effort summary: 9.5 sessions total (`9 S` × 0.5 + `5 M` × 1.0; spikes 1.5, invariant pin 1.0, deletions 1.5, builds 5.5). No appetite constraint exists in `SPEC.md`.

Notes:
- `S-005`–`S-007` map the 12 `to_delete` items and align with the planned `/clean-code-trim-review` / `/clean-code-trim-execute` pass; re-confirm each item is unused before deleting and remove tests that exercise only deleted code.
- `PLAN_CHANGE` (`L-051`, approved 2026-12-26): `S-005`, `S-006`, and `S-007` (all 12 `<to_delete>` items) were completed by the prior trim pass (`L-004`–`L-007`, `L-009`–`L-010`, `L-012`–`L-013`, `L-015`, `L-021`–`L-022`, `L-036`) and verified green on `HEAD` `7a3e1e92` by `S-004` (`L-050`), so they are closed via `L-052`–`L-054`, satisfying dependencies for `S-009`, `S-012`, `S-013`, and `S-014`. Remaining stale comment references are tracked in `L-033` / `S-009`.
- `S-009` relies on audit citations `X-01`–`X-27` in `docs/KICKOFF/SPEC.audit.md`.
- `S-010` requires the user to run `git rm --cached sensitive-strings.txt` per the working constraint that the user runs every git command.
- `S-004` checks whether `R-020`, `R-026`, `R-027`, `R-038`, `R-065`, and `R-069` already have unreferenced tests or need new pinning tests before any deletion or build slice runs.

## S-001 Spike `SP-001`: agent permanent-error classification and seen store

Builds: Answers `SP-001` by inspecting `agent/gemini.py`, `agent/loop.py`, and `agent/run.py` to record exact permanent-error classes and seen-store persistence format without modifying code.
Touches: Agent (`agent/run.py`, `agent/gemini.py`, `agent/loop.py`), `docs/KICKOFF/DESIGN.md`, `docs/ENGINEERING-LOG.md`.
Interfaces: Local seen-store schema (`D-001`, `R-040`, `R-083`) and model error classification boundary (`R-083`).
Not in this slice: Changing agent retry behavior or CLI validation (`S-012`), or touching `DC-04` (`non_goals`/invariant).

## S-002 Spike `SP-002`: `POST /api/deploy` error payloads and write boundary

Builds: Answers `SP-002` by inspecting `serving/deploy.py`, `serving/server.py`, and `dashboard/src` to document exact HTTP statuses, JSON error keys, the write-send boundary, and UI error branches without modifying code.
Touches: Dashboard (`serving/server.py`, `serving/deploy.py`, `dashboard/src`), `docs/KICKOFF/DESIGN.md`, `docs/ENGINEERING-LOG.md`.
Interfaces: `POST /api/deploy` error response contract (`DC-06`, `D-002`, `R-081`, `R-082`, `R-060`, `R-061`).
Not in this slice: Modifying backend error payloads or dashboard UI (`S-013`).

## S-003 Spike `SP-003`: `R-046` failing/flaky fixture root cause and live key check

Builds: Answers `SP-003` by reading `agent/eval_results.md`, `agent/eval.py`, and the failing/flaky fixture(s) (including `report_with_injection_attempt`) to establish prompt vs. fixture root cause and confirm live Gemini key execution without modifying code.
Touches: Agent (`agent/eval.py`, `agent/eval_results.md`), `docs/KICKOFF/DESIGN.md`, `docs/ENGINEERING-LOG.md`.
Interfaces: Agent evaluation CLI and `agent/eval_results.md` summary format (`R-046`).
Not in this slice: Editing prompts, fixtures, or regenerating `agent/eval_results.md` (`S-014`).

## S-004 Pin all 76 invariants (`67` R-IDs, `9` DC-IDs) with runnable offline tests

Builds: Establishes a green offline baseline covering all 67 invariant R-IDs (`R-001`–`R-045`, `R-047`–`R-067`, `R-069`) and 9 data contracts (`DC-01`–`DC-09`), adding behavior-level pinning tests for any of the six invariants currently lacking test evidence in `SPEC.md` (`R-020`, `R-026`, `R-027`, `R-038`, `R-065`, `R-069`).
Touches: Edge (`edge/tests`), Bridge (`ingest/tests`), Warehouse (`warehouse/dbt`), Agent (`agent/tests`), Intake (`intake/tests`, `intake/web/tests`), Serving & Dashboard (`serving/tests`, `dashboard/tests`), Showcase & ops (`scripts/tests`, `infra/desktop`, `.github/workflows`).
Interfaces: Offline CI test suites (`R-069`) verifying `R-001`–`R-045`, `R-047`–`R-067`, `R-069` and contracts `DC-01`–`DC-09`.
Not in this slice: Deleting `to_delete` items (`S-005`–`S-007`), modifying `R-046`/`R-068`/`R-077`–`R-085` behavior (`S-008`–`S-014`), or running live cloud jobs (`R-077`).

## S-005 Delete unused dbt Phase 0 models, seed, vars, and local target branches

Builds: Re-confirms unused status and removes `warehouse/dbt/macros/epoch_seconds.sql:12` (local target branches), `warehouse/dbt/dbt_project.yml:23` (`enable_streaming_check`, Phase 0 models, `phase0_seed`, streaming check), `warehouse/dbt/dbt_project.yml:24` (`anomaly_threshold` var), orphan tests covering only those items, and updates CI's 12-model count check.
Touches: Warehouse (`warehouse/dbt`), Showcase & ops (`.github/workflows/ci.yml` model count test if affected).
Interfaces: dbt seed inventory (`DC-09`), dbt silver/gold models (`R-028`–`R-038`), and CI dbt job (`R-069`).
Not in this slice: Deleting dead Python scripts or Make targets (`S-006`), or modifying dbt business logic (`D6`).

## S-006 Delete dead scripts and unimplemented Make targets

Builds: Re-confirms unused status and removes `scripts/check_platform.py` (and its exemption in `scripts/tests/test_http_path.py`), `scripts/check_gate_parity.py`, `scripts/gemini_probe.py`, and the `seed`/`inject` targets in `Makefile`.
Touches: Showcase & ops (`scripts/`, `scripts/tests/`, `Makefile`).
Interfaces: `Makefile` demo target (`R-064`), frozen enrichment scripts (`R-065`), CI offline jobs (`R-069`), and doc parity for removed Make targets (`R-080`).
Not in this slice: Updating docs that mention `make seed`/`make inject` (`S-009`), or refactoring active enrichment scripts (`D6`).

## S-007 Delete unused agent, bridge, and dashboard code

Builds: Re-confirms unused status and removes `agent/constraints.py:open_jedi_ids` (and `open_starship_ids`), `agent/queries.py:create_deployment`, `agent/loop.py:MAX_MODEL_CALLS_PER_RUN`, `ingest/bridge/upload.py:upload_tree`, `dashboard/src/lib/health.js:17` (buffer-depth `"n/a"` display), and tests that cover only those deleted items.
Touches: Agent (`agent/`), Bridge (`ingest/bridge/`), Dashboard (`dashboard/src/`).
Interfaces: Backfill uploader (`R-013`), source health view (`R-038`), agent DDL/loop/constraints (`R-041`–`R-044`, `DC-04`), and shared manual deploy constraints (`R-060`).
Not in this slice: Deduplicating incidental utilities listed in `SPEC.md` `<components>` (not in `to_delete`; evaluate only in `/clean-code-trim-review`), or implementing `R-081`–`R-085` (`S-011`–`S-013`).

## S-008 Pause Jobs 1 & 2 by default and author live start/stop runbook

Builds: Sets Jobs 1 and 2 committed definitions to paused by default (`R-079`) and writes `docs/09-live-runbook.md` (`D-003`) with one ordered live start procedure (`R-077`: check Databricks token, bridge OAuth secret, and Gemini key first with corrective actions per failed check; start components; unpause Jobs 1 & 2; confirm a new probe scan on the dashboard) and one ordered stop procedure (`R-078`: stop probe, three desktop tasks, and both jobs without losing buffered events or self-restarting), linked from `README.md` and `docs/05-platform-setup.md`.
Touches: Warehouse (`resources/force_pipeline.job.yml`, `resources/rebuild_baseline.job.yml`), docs (`docs/09-live-runbook.md`, `README.md`, `docs/05-platform-setup.md`).
Interfaces: Databricks job schedule definitions (`R-026`, `R-027`, `R-079`) and operator live start/stop runbook (`D-003`, `R-077`, `R-078`).
Not in this slice: Start/stop automation scripts (`non_goals`), rotating live credentials (open question at next live start), or fixing `X-01`–`X-27` doc drift (`S-009`).

## S-009 Align all documents and code comments with observed behavior (`X-01`–`X-27`)

Builds: Updates current-state documents and code comments to eliminate all 27 audit discrepancies (`X-01`–`X-27` in `docs/KICKOFF/SPEC.audit.md`): verbatim README no-loss/dead-letter claim, consistent `:03`/2h Job 1 and `:11` agent schedules, `docs/05-platform-setup.md` recompute snippet using `arrival_ts` and `_gold_built_at`, desktop stated as final host, and removal of all `<non_goals>` items presented as existing or planned (`R-080`).
Touches: Docs (`README.md`, `docs/01-architecture.md`–`docs/08-ai-enrichment.md`) and code comments cited by `X-01`–`X-27`.
Interfaces: Public README, architecture/model/setup/agent docs (`R-080`, `D-003`), and documented claims for `R-020`, `R-026`, `R-037`, `R-039`.
Not in this slice: Changing runtime behavior (`S-010`–`S-014`) or editing historical entries in `docs/ENGINEERING-LOG.md` (Rule L1).

## S-010 Untrack `sensitive-strings.txt` and read local copy in sensitive-value guard

Builds: Ignores `sensitive-strings.txt` in `.gitignore`, updates `edge/tests/test_no_sensitive_addresses.py` to read the local `sensitive-strings.txt` when present (failing if any listed string or private address appears in a tracked file) and skip the string check with a visible reason when absent (`R-068`), and hands the user `git rm --cached sensitive-strings.txt` to run per the git working constraint.
Touches: Edge (`edge/tests/test_no_sensitive_addresses.py`), `.gitignore`.
Interfaces: Sensitive-value guard test (`R-068`) and git tracking/ignore state for `sensitive-strings.txt`.
Not in this slice: Rewriting git history (`non_goals`) or running git commands on the user's behalf (working constraint).

## S-011 Dead-letter deeply nested bridge messages and keep running

Builds: Updates bridge structural parsing (`ingest/bridge/bridge.py:check_structure` and message dispatch) so a payload too deeply nested to parse is written to the dead-letter file (`DC-08`), acknowledged (`R-019`), and does not crash or stall subsequent messages (`R-084`), verified by an `R-084` acceptance test.
Touches: Bridge (`ingest/bridge/bridge.py`, `ingest/tests/`).
Interfaces: MQTT envelope parsing (`DC-01`, `R-016`, `R-019`, `R-084`) and dead-letter NDJSON file (`DC-08`).
Not in this slice: A dead-letter replay tool (`non_goals`) or changing batch flush thresholds (`R-017` invariant).

## S-012 Reject `--limit < 1` and cap permanent model-error retries at 3 cycles

Builds: Validates `--limit` in `agent/run.py` to exit non-zero with a message naming `--limit` before any network call when `< 1` (`R-085`); tracks per-incident permanent-error cycle counts in `agent/run.py`'s existing local seen store (`D-001`, using `SP-001`'s error classification), logging retry cessation at the end of the 3rd permanent-error cycle and making zero model calls on cycle 4+ while keeping the incident undecided in `DC-04` (`R-083`).
Touches: Agent (`agent/run.py`, `agent/loop.py` if needed per `SP-001`, `agent/tests/`).
Interfaces: Agent CLI `--limit` argument (`R-085`), local seen store (`D-001`, `R-040`, `R-083`), and `force.gold.deployment` (`DC-04`, `R-060`).
Not in this slice: Upper bound on `--limit` (not requested, per `SPEC.md`), modifying `DC-04` schema (`D-001`), or reconsidering fleet-full stand-downs (`non_goals`).

## S-013 Report unknown vs. pre-write manual deploy failures and label `merge_result_unknown` as service error

Builds: Implements `D-002` (using `SP-002` findings) across `serving/deploy.py`, `serving/server.py`, and `dashboard/src` so pre-write exceptions return a structured `5xx` ("nothing was written"), post-write-sent exceptions and `merge_result_unknown` return a structured `5xx` ("outcome is unknown", without claiming nothing was written), and the dashboard displays both as service errors rather than constraint rejections (`R-081`, `R-082`).
Touches: Dashboard (`serving/deploy.py`, `serving/server.py`, `serving/tests/`, `dashboard/src/`, `dashboard/tests/`).
Interfaces: `POST /api/deploy` HTTP status and JSON error contract (`DC-06`, `D-002`, `R-081`, `R-082`, `R-060`, `R-061`).
Not in this slice: Changing `POST /api/deploy` request fields or `X-Deploy-Token` auth (`DC-06` invariant), or changing constraint rules (`R-042`/`R-060`).

## S-014 Fix agent evaluation to pass 24 of 24 fixtures across 3 runs with 0 flaky

Builds: Applies the prompt or fixture fix identified in `SP-003` (`DEC-5`), runs all 24 fixtures × 3 times via `agent/eval.py` against the live Gemini API, and updates `agent/eval_results.md` to record `24 passed, 0 flaky, 0 failed` including all 3 runs of `report_with_injection_attempt` (`R-046`).
Touches: Agent (`agent/eval.py`, prompt/fixtures per `SP-003`, `agent/eval_results.md`, `agent/tests/test_eval.py`).
Interfaces: Agent evaluation suite and `agent/eval_results.md` contract (`R-046`).
Not in this slice: Changing agent constraint rules (`R-042`) or model call budgets (`R-044`).

## Gate report (2026-12-26)

1. pass: All 78 active R-IDs (`R-001`–`R-069`, `R-077`–`R-085`) appear in `S-001`–`S-014`.
2. pass: Every slice traces to `R-xxx`, `DEL:{ref}`, or `INV:{id}`.
3. pass: `D-001`, `D-002`, and `D-003` all have `Basis: ACTUAL` and explicit R-ID/DC-ID/constraint traces.
4. pass: All three design-blocking unknowns are spikes (`SP-001`–`SP-003`); remaining open questions block only the next live start.
5. pass: All 12 `SPEC.md` constraints appear verbatim with basis in `AGENTS.md`.
6. pass: No slice is size `L` (`9 S`, `5 M`; 9.5 sessions total).
7. pass: All 12 `to_delete` items map to `S-005`–`S-007`; all 76 `invariants_to_preserve` IDs are verified by `S-004` and re-verified in `S-005`–`S-014`.
8. pass: Continues existing `docs/ENGINEERING-LOG.md` (per SPEC constraint) with the `log_standard` header and `DECISION` entries `L-001`–`L-003` (no spike results yet; `SP-001`–`SP-003` run in `S-001`–`S-003`).
9. pass: All 14 slices have detail blocks, and every `Interfaces` line names a `D-ID`, `R-ID`, or `DC-ID`.
Summary: Design preserves the existing 8-component pipeline, 67 invariant R-IDs, and 9 data contracts without redesign (D6). Decided `D-001` (local seen store for `R-083` retry counts), `D-002` (structured pre-write vs. post-write/`merge_result_unknown` `5xx` error contract on `POST /api/deploy`), and `D-003` (dedicated `docs/09-live-runbook.md`). Converted three code-fact gaps into spikes (`SP-001`–`SP-003`). Sliced work into 14 slices (9.5 sessions): 3 spikes, 1 invariant pin, 3 deletion slices for all 12 `to_delete` items, and 7 build slices for all 11 `to_build` items. Deferred live credential verification and prior Gemini `http_400` diagnosis to the next live start (`R-077`); no SPEC edits made under D5.
