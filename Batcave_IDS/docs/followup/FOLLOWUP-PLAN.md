# Follow-up Plan: Batcave_IDS

Repo HEAD: 92da9fa78498adfaaa900f439b0b762bbbe18f20
Tier: T2
SPEC version: 1.0
Open items: 19
Dispositions: hygiene 2, spec 4, doc 2, cleanup 1, small_fix 9, route_to_2a 1

## Summary

- Counts by Type: `PROPOSAL` 13, `PROMOTE` 2, `DOC_DRIFT` 3, `QUESTION` 1 (19 total).
- Counts by Disposition: `hygiene` 2, `spec` 4, `doc` 2, `cleanup` 1, `small_fix` 9, `route_to_2a` 1.
- Estimated total lines changed: ~470 lines across Stage 6b-eligible items (`hygiene` 0, `spec` ~17, `doc` ~5, `cleanup` ~35, `small_fix` ~413 + 2 PNG binaries), plus ~350 lines deferred to Stage 2a (`FU-019`).
- SPEC version bump: expected `1.0` -> `1.1` if any `PROMOTE` (`FU-005`, `FU-006`) or behavioral `SPEC` amendment (`FU-013`, `FU-015`, `FU-016`) is approved; metadata/evidence-only edits (`FU-003`, `FU-004`) alone keep `1.0` (precedent: `L-050`).
- Note: the reconciled SPEC lives at `docs/KICKOFF/SPEC.md`. Adding test lines (`FU-010`, `FU-011`, `FU-014`, `FU-015`, `FU-017`) slightly increases the test-to-implementation ratio already over the B12 35% cap (accepted deviation `L-054`, currently 48.1%).

## Follow-up items

### FU-001 Keep README Track C and Airflow non-goal mentions as written

Source: docs/CLOSE-OUT.md:235-236
Type: DOC_DRIFT
Disposition: hygiene
What: `README.md` mentions Track C and Airflow, which `SPEC.md` lists as non-goals.
Current state: `README.md:69-70,480-488` explicitly label Track C and Airflow as optional and "planned, not built"; `docs/KICKOFF/SPEC.md:756` lists Track C as a non-goal whose spec is `k8s-data-platform/HANDOFF.md`. No factual contradiction exists.
Recommended action: close
Proposed SPEC change: none
Target files: none
Risk: Low: no files change; closes a non-contradictory doc-drift note unless the user asks to strip Track C mentions.
Lines: 0

### FU-002 Record live-stack verification status after trim merge

Source: docs/CLOSE-OUT.md:239-241
Type: QUESTION
Disposition: hygiene
What: Close-out noted the live Docker stack, honeypot image build, and a console finale had not been run before merging.
Current state: `git log` shows `trim/2026-12-14` already merged into `main` at `e8ad1b8`; `L-067` and `L-068` ran `make -n console dagster dev-up` and `make fmt` under PowerShell, and `services/honeypot/Dockerfile:11` copies `services/common/` (including `producer.py` from `L-047`). On 2026-12-15 the user confirmed both `make dev-up` (rebuilding the honeypot image) and a live console finale ran successfully post-merge.
Recommended action: answer (record user confirmation of 2026-12-15 and close)
Proposed SPEC change: none
Target files: none
Risk: Low: operational verification check only; no code changes.
Lines: 0

### FU-003 Remove deleted trim components from SPEC.md

Source: docs/CLOSE-OUT.md:222 (L-061)
Type: PROPOSAL
Disposition: spec
What: Remove three `<component>` entries from `docs/KICKOFF/SPEC.md` for code deleted during trimming.
Current state: `docs/ENGINEERING_LOG.md:3025-3035` (`L-061`, `Status: open`); `docs/KICKOFF/SPEC.md:804` (`services/simulator/session.py:re-exports`), `811` (`services/simulator/traffic.py:drive_honeypot`), and `813` (`services/simulator/pathologies.py:PathologyInjector.schema_drift_active`) still exist, while `git grep` confirms none exist in `services/` or `tests/` (deleted in `L-010`, `L-011`, `L-016`).
Recommended action: fix doc
Proposed SPEC change: Delete `<component>` lines `804`, `811`, and `813` from `<components>` in `docs/KICKOFF/SPEC.md`.
Target files: docs/KICKOFF/SPEC.md
Risk: Low: removes 3 stale XML lines referencing deleted code.
Lines: 3

### FU-004 Add unit-test evidence to R-068 in SPEC.md

Source: docs/CLOSE-OUT.md:223 (L-062)
Type: PROPOSAL
Disposition: spec
What: Record the existing pathology-check and separability unit tests in `R-068`'s `<evidence>` list.
Current state: `docs/ENGINEERING_LOG.md:3037-3047` (`L-062`, `Status: open`); `docs/KICKOFF/SPEC.md:607-614` (`R-068`) lists only three `kind="code"` evidence entries, while `tests/test_simulator_pathology_check.py` (added in `L-039`) and `tests/test_simulator_separability.py` exist at HEAD.
Recommended action: fix doc
Proposed SPEC change: Under `R-068` (`docs/KICKOFF/SPEC.md:607-614`), add `<evidence kind="test" ref="tests/test_simulator_pathology_check.py"/>` and `<evidence kind="test" ref="tests/test_simulator_separability.py"/>`, and update `<verification>` to: "Given synthetic raw topic/run fixtures, `test_simulator_pathology_check.py` and `test_simulator_separability.py` verify pathology counting and separability scoping; each make target runs against the live stack."
Target files: docs/KICKOFF/SPEC.md
Risk: Low: documentation/traceability update only (aligns with `L-053` / `U-004`).
Lines: 4

### FU-005 Promote `fct_stage_progression` mart into SPEC.md (R-037)

Source: docs/CLOSE-OUT.md:228 (Promotion candidates)
Type: PROMOTE
Disposition: spec
What: Promote the existing `fct_stage_progression` dbt mart model into `SPEC.md`.
Current state: `transform/models/marts/fct_stage_progression.sql:1-22` (tagged `ground_truth`, joins `int_stage_progression` and `dim_stages`) exists at HEAD, is documented at `docs/02-data-model.md:421`, and is already mapped to `R-037` in `docs/KICKOFF/SPEC.md:850`, but neither `R-037` (`SPEC.md:336-342`) nor `R-044` (`SPEC.md:394-402`) names it.
Recommended action: promote to SPEC
Proposed SPEC change: Amend `R-037` (`docs/KICKOFF/SPEC.md:336-342`) `<statement>` to append: "`fct_stage_progression` (tagged `ground_truth`) MUST publish `int_stage_progression` joined to `dim_stages` (`stage_name`, `attack_tactic_id`, `attack_tactic_name`) at session-stage grain." Amend `<verification>` to: "Given built ground-truth attempts, when `dbt build` runs, then no stage is entered without the previous one cleared (`assert_stage_monotonic`), `fct_stage_progression` is materialized with one row per session-stage enriched with stage dimension columns, and no `triage_input` model descends from it (`test_no_ground_truth_leakage`)." Add `<evidence kind="code" ref="transform/models/marts/fct_stage_progression.sql"/>`. (Alternative: add under `R-044` if preferred.)
Target files: docs/KICKOFF/SPEC.md
Risk: Low: documents already-built dbt model; no code or SQL changes.
Lines: 5

### FU-006 Promote consumer skip of Kafka error messages into SPEC.md (R-024)

Source: docs/CLOSE-OUT.md:228-229 (Promotion candidates)
Type: PROMOTE
Disposition: spec
What: Promote the consumer's skip-and-warn handling of Kafka broker error messages into `SPEC.md`.
Current state: `services/consumer/consumer.py:145-147` (`LandingConsumer.handle`) logs a warning and returns without buffering or committing when `message.error() is not None`; verified by `tests/test_consumer_loop.py:253-259` (`test_a_kafka_error_message_is_skipped_without_buffering`). Absent from `docs/KICKOFF/SPEC.md` (`R-022`, `R-024`).
Recommended action: promote to SPEC
Proposed SPEC change: Amend `R-024` (`docs/KICKOFF/SPEC.md:227-235`) `<statement>` to append: "(c) Any polled Kafka message carrying a non-null `message.error()` MUST be logged as a warning and skipped without buffering, quarantining, or advancing offsets." Amend `<verification>` to append: "Given a polled Kafka message with a non-null `error()`, when `LandingConsumer.handle` processes it, then nothing is buffered, nothing is quarantined, and no offset commit occurs." Add `<evidence kind="test" ref="tests/test_consumer_loop.py:test_a_kafka_error_message_is_skipped_without_buffering"/>`.
Target files: docs/KICKOFF/SPEC.md
Risk: Low: documents already-implemented and tested behavior; no code changes.
Lines: 5

### FU-007 Update stale pytest count in local `CLAUDE.md`

Source: docs/CLOSE-OUT.md:237 (Doc drift left)
Type: DOC_DRIFT
Disposition: doc
What: Update `CLAUDE.md` `CURRENT POSITION`, which still reports pre-trim `pytest 403`.
Current state: `CLAUDE.md:17-19` says `ending at 6ea65c0. pytest 403, dbt build 98/98.` (`CLAUDE.md` is gitignored per `.gitignore`). Close-out (`L-066`) ended at 394 pytest, and `L-068` (`tests/test_consumer_dev_reset.py`) brought pytest to 396 (`dbt build` 98/98).
Recommended action: fix doc
Proposed SPEC change: none
Target files: CLAUDE.md (gitignored, local-only)
Risk: Low: local working-context file only; cannot affect tracked files or CI.
Lines: 5

### FU-008 Resolve broken README embeds for missing screenshots

Source: docs/CLOSE-OUT.md:233-234 (Doc drift left)
Type: DOC_DRIFT
Disposition: doc
What: `README.md` embeds `docs/images/dagster-lineage.png` and `docs/images/redpanda-lag.png`, neither of which exists.
Current state: `README.md:332,343` embed both paths; `docs/images/` contains only `detection-coverage.svg` and `generate_coverage_chart.py`. Directly coupled to `FU-018` (`L-006` / `R-078`).
Recommended action: fix doc
Proposed SPEC change: none (governed by `R-078` in `FU-018`)
Target files: none (resolved when `FU-018` commits the captured PNGs; on 2026-12-15 the user confirmed they will capture both PNGs rather than removing the README embeds)
Risk: Low: doc-only note resolved once `FU-018` adds the two screenshots.
Lines: 0

### FU-009 Split repair-retry helper out of `triage_session`

Source: docs/CLOSE-OUT.md:221 (L-060)
Type: PROPOSAL
Disposition: cleanup
What: Extract the repair-retry block from `services/triage/llm.py:triage_session` into a private helper to satisfy CL3 (~40 lines) without changing behavior.
Current state: `docs/ENGINEERING_LOG.md:3013-3023` (`L-060`, `Status: open`; note log cites `R-050`, while `triage_session` implements `R-052` per `SPEC.md:470,861`); `services/triage/llm.py:215-293` is 79 lines with inline repair retry at lines `248-262`. Fully covered by observable tests in `tests/test_triage_llm.py:142-224`. Passes B2 (CL2/CL3 split is not a wrapper) and CL1–CL6.
Recommended action: cleanup
Proposed SPEC change: none
Target files: services/triage/llm.py
Risk: Low: pure internal refactor preserving signature, return fields, token summation, and error messages under existing tests.
Lines: 35

### FU-010 Exercise both clamp bounds in probability test (R-011)

Source: docs/CLOSE-OUT.md:218 (L-057)
Type: PROPOSAL
Disposition: small_fix
What: Update `test_probability_clamped_to_bounds` to pass inputs that actually exceed `0.95` and fall below `0.02`.
Current state: `docs/ENGINEERING_LOG.md:2977-2987` (`L-057`, `Status: open`); `tests/test_simulator_probability.py:43-45` calls `compute_probability(brute_force, bane, stage2, technique_attempt_seq=1)` (an interior value) and only checks `0.02 <= p <= 0.95`, so removing either clamp only trips the pinned sequence hash. Satisfies all four `small_fix_boundary` checks and B10/B11 (table-driven over observable `compute_probability`).
Recommended action: implement small_fix
Proposed SPEC change: Amend `R-011` (`docs/KICKOFF/SPEC.md:113-120`) `<verification>` to: "Given inputs whose unclamped formula value is below 0.02 (e.g., high `technique_attempt_seq` with `retry_penalty < 1`) and inputs whose unclamped value exceeds 0.95 (e.g., high `base_success_rate`, max stats, stage 1), when `compute_probability` is called, then it returns exactly `0.02` and `0.95` respectively; observed success rates fall within the calibration band of `assert_probability_calibration.sql`."
Target files: tests/test_simulator_probability.py, docs/KICKOFF/SPEC.md
Risk: Low: test-only strengthening; no production code changes.
Lines: 18

### FU-011 Add tests for the three untested baseline hard rules (R-049)

Source: docs/CLOSE-OUT.md:217 (L-056)
Type: PROPOSAL
Disposition: small_fix
What: Add positive and negative test cases for the Poison Ivy, Scarecrow, and Ra's al Ghul hard discriminators.
Current state: `docs/ENGINEERING_LOG.md:2965-2975` (`L-056`, `Status: open`); `services/triage/baseline.py:120-129` defines 6 `HARD_DISCRIMINATORS`, while `tests/test_triage_baseline.py:163-177` tests only Riddler, Penguin, and Killer Croc. Satisfies all four `small_fix_boundary` checks and B11 (extend existing table-driven parametrize table; optionally verify through `classify_villain` for B10 observable behavior).
Recommended action: implement small_fix
Proposed SPEC change: Amend `R-049` (`docs/KICKOFF/SPEC.md:441-448`) `<verification>` to: "Given feature dicts meeting or failing each of the six hard rules (Riddler, Penguin, Poison Ivy, Scarecrow, Ra's al Ghul, Killer Croc), when classified, then each rule fires only on its declared thresholds and overrides the nearest centroid with confidence 0.9; the reference and evaluated sessions are disjoint." Add `<evidence kind="test" ref="tests/test_triage_baseline.py:test_a_hard_discriminator_fires_only_on_its_own_evidence"/>`.
Target files: tests/test_triage_baseline.py, docs/KICKOFF/SPEC.md
Risk: Low: test-only addition extending an existing parametrized table.
Lines: 22

### FU-012 Reword counterstrike line 9 to describe a system shutdown (R-061)

Source: docs/CLOSE-OUT.md:215 (L-008)
Type: PROPOSAL
Disposition: small_fix
What: Reword readout line 9 in `counterstrike.py` so the `T1529` line describes a system shutdown rather than media capture.
Current state: `docs/ENGINEERING_LOG.md:2389-2399` (`L-008`, `Status: open`); `services/console/counterstrike.py:139-143` still renders `"CAPTURE: MIC / CAM / DISPLAY — ARCHIVED"` with `attack_id="T1529"`, `docs/08-interactive-experience.md:274` shows the same old line, and `tests/test_console_counterstrike.py:36-53` does not assert line 9's shutdown wording or specific `T1561.002`/`T1529` placement. Satisfies all four `small_fix_boundary` checks.
Recommended action: implement small_fix
Proposed SPEC change: Amend `R-061` (`docs/KICKOFF/SPEC.md:549-555`) `<verification>` to: "Given a valid prediction, when `build_script` renders the readout, then it returns 11 `[BATCOMPUTER → LUTHOR-RELAY-07]`-prefixed lines, only line 2 carries `attributed_villain_slug`/`attributed_confidence`, `attack_id` is `T1561.002` on line 8 (wiper) and `T1529` on line 9 (`"SYSTEM SHUTDOWN IN 00:00:05 ..."`) and null on all other lines, and an empty `attack_ids` list renders `NONE`." Remove `<ref id="R-061"/>` from `<execution_directives><to_build>` (`docs/KICKOFF/SPEC.md:925`).
Target files: services/console/counterstrike.py, tests/test_console_counterstrike.py, docs/08-interactive-experience.md, docs/KICKOFF/SPEC.md
Risk: Low: single string update plus test and doc alignment.
Lines: 18

### FU-013 Initialize all 12 pathology counts in `pathology_check` so absent ones fail (R-068)

Source: docs/CLOSE-OUT.md:216 (L-055)
Type: PROPOSAL
Disposition: small_fix
What: Pre-populate all 12 pathology labels at `0` in `pathology_check._Tally.counts` so any missing pathology fails `report()`.
Current state: `docs/ENGINEERING_LOG.md:2953-2963` (`L-055`, `Status: open`); `services/simulator/pathology_check.py:96-105` initializes only 4 keys (plus `burst` and `duplicate_delivery` set at lines `186-189`), leaving 6 (`missing_source_ip`, `missing_path`, `schema_drift`, `clock_skew_negative_response`, `clock_skew_future_received_at`, `undeserializable`) omitted when absent, causing `_print_counts` (`193-203`) to miss them and `report()` (`259-270`) to return `True`. Satisfies all four `small_fix_boundary` checks.
Recommended action: implement small_fix
Proposed SPEC change: Amend `R-068` (`docs/KICKOFF/SPEC.md:607-614`) `<statement>` to clarify: "`make pathology-check` SHOULD run a seeded corpus, list all twelve pathology counts (even when zero), and fail (exit nonzero) if any pathology count is zero or any session spans multiple runs." Amend `<verification>` to add: "Given a synthetic topic missing any one of the twelve pathologies, when `pathology_check.report` runs, then it prints that label with count `0` (`<-- ABSENT`) and returns `False`."
Target files: services/simulator/pathology_check.py, tests/test_simulator_pathology_check.py, docs/KICKOFF/SPEC.md
Risk: Low: adds 6 zero-initialized keys to `_Tally.counts` and a table-driven missing-pathology regression test.
Lines: 30

### FU-014 Add observable tests for `run_triage` batch orchestration (R-047)

Source: docs/CLOSE-OUT.md:219 (L-058)
Type: PROPOSAL
Disposition: small_fix
What: Add tests verifying `run_triage` writes baseline orders (and LLM orders when `GEMINI_API_KEY` is set) into a new snapshot while skipping reference sessions.
Current state: `docs/ENGINEERING_LOG.md:2989-2999` (`L-058`, `Status: open`); `git grep run_triage -- tests` matches only a docstring at `tests/test_triage_console_triage.py:9`; `services/triage/__main__.py:100-175` has no unit test. Satisfies all four `small_fix_boundary` checks and B10 (synthetic in-memory DuckDB + mocked external `genai.Client` only).
Recommended action: implement small_fix
Proposed SPEC change: Amend `R-047` (`docs/KICKOFF/SPEC.md:423-430`) `<verification>` to: "Given a warehouse with above-threshold and reference sessions, when `run_triage` runs without `GEMINI_API_KEY`, then it creates a new snapshot, writes one `baseline` row (and zero `llm` rows) per eligible non-reference session; when `GEMINI_API_KEY` is set with a scripted Gemini client, then it writes both `baseline` and `llm` rows into that same snapshot." Add `<evidence kind="test" ref="tests/test_triage_store.py"/>` (or `tests/test_triage_cli.py` if created).
Target files: tests/test_triage_store.py (or tests/test_triage_cli.py), docs/KICKOFF/SPEC.md
Risk: Low: test-only addition; no production code changes.
Lines: 65

### FU-015 Specify and test visible LLM failure reasons in `make triage` and finale (R-047, R-059)

Source: docs/CLOSE-OUT.md:220 (L-059)
Type: PROPOSAL
Disposition: small_fix
What: Add SPEC criteria and observable tests for the U-003 behavior that surfaces LLM failure reasons in `make triage` output and in `FinaleResult.reason`.
Current state: `docs/ENGINEERING_LOG.md:3001-3011` (`L-059`, `Status: open`; note `L-059` cites `R-050`, which is baseline technique reconstruction — the matching SPEC requirements are `R-047` and `R-059`). Commit `43fabb6` (`L-052`) implemented printing `error={result.error}` at `services/triage/__main__.py:168-169` and setting `FinaleResult.reason = f"LLM triage failed, baseline used: {prediction.llm_error}"` at `services/console/finale.py:269-271` (via `services/triage/console_triage.py:54,225`), but neither `SPEC.md` nor any test covers it. Satisfies all four `small_fix_boundary` checks.
Recommended action: implement small_fix
Proposed SPEC change: (1) Amend `R-047` (`docs/KICKOFF/SPEC.md:423-430`) `<statement>` to append: "When an LLM call fails (transport or parse failure), `run_triage` MUST print `error=<reason>` on that session's status line." Append to `<verification>`: "Given a failing Gemini client, when `run_triage` runs, then stdout includes `llm=parse_failed` and `error=` with the failure cause." (2) Amend `R-059` (`docs/KICKOFF/SPEC.md:531-538`) `<statement>` to append: "When an LLM call fails during console triage and the baseline stands in, the finale MUST still finish `ready` with `reason` naming the LLM failure." Append to `<verification>`: "Given a console session whose LLM call fails, when `run_finale_pipeline` runs, then the terminal `FinaleResult` has `state='ready'`, `prediction.source='baseline'`, and `reason` containing the LLM error." Add the new test refs to `R-047` and `R-059` `<evidence>`.
Target files: docs/KICKOFF/SPEC.md, tests/test_triage_console_triage.py, tests/test_console_finale.py, tests/test_triage_store.py (or tests/test_triage_cli.py)
Risk: Low: documents and tests already-shipped U-003 behavior; no production edits.
Lines: 55

### FU-016 Finish evicted unfinished console sessions as stalled (R-076)

Source: docs/CLOSE-OUT.md:211 (L-004)
Type: PROPOSAL
Disposition: small_fix
What: When the 20-session console cap evicts an unfinished idle session, finish it as `stalled`, publish its `attack_run` (no finale), log the eviction, and retain a `ReleasedSession` record.
Current state: `docs/ENGINEERING_LOG.md:2341-2351` (`L-004`, `Status: open`); `services/console/state.py:157-175` (`_enforce_cap`) pops the oldest unfinished session, closes its HTTP client, and logs a warning without finishing it, publishing `attack_run`, or calling `release()`; `tests/test_console_api.py:578-579` still asserts `404` on the evicted unfinished session; `README.md:457-458` still says "drops the oldest and does not record its run". Pitfall found: `services/simulator/machine.py:547` sets `run_outcome="cleared" if self.max_stage_reached >= 4 else "stalled"`, so an evicted unfinished session with `batbot_pending=True` (`max_stage_reached == 4`) requires an optional `run_outcome` override on `StageMachine.finish()` to publish `"stalled"`. Satisfies all four `small_fix_boundary` checks.
Recommended action: implement small_fix
Proposed SPEC change: Amend `R-076` (`docs/KICKOFF/SPEC.md:672-677`) `<verification>` to: "Given `MAX_LIVE_SESSIONS` unfinished sessions (including an idle `batbot_pending` session), when one more session is created, then the longest-idle unfinished session is marked `finished=True` and `run_outcome='stalled'`, one `attack_run` event with `run_outcome='stalled'` is published to Kafka without starting a finale, a warning is logged, its HTTP client is closed, and `GET /api/session/{id}/state` returns 200 with the final `stalled` payload (precedence over `R-019`'s `max_stage_reached >= 4` rule for evicted unfinished sessions)." Add `<evidence kind="test" ref="tests/test_console_api.py:test_live_sessions_are_capped_finished_ones_going_first"/>` and remove `<ref id="R-076"/>` from `<execution_directives><to_build>` (`docs/KICKOFF/SPEC.md:927`).
Target files: services/console/state.py, services/simulator/machine.py, tests/test_console_api.py, README.md, docs/KICKOFF/SPEC.md
Risk: Medium: alters live-session eviction semantics, updates an existing test asserting 404, and touches `StageMachine.finish()` to handle evicted `batbot_pending` runs cleanly without breaking `R-019`.
Lines: 50

### FU-017 Build missing T2 acceptance tests for R-005, R-043, R-044, and R-063

Source: docs/CLOSE-OUT.md:214 (L-007)
Type: PROPOSAL
Disposition: small_fix
What: Write the four T2 acceptance test gaps listed in `SPEC.md` `to_build` under `DEC-4`.
Current state: `docs/ENGINEERING_LOG.md:2377-2387` (`L-007`, `Status: open`). Verified at HEAD: (a) `R-005`: `tests/test_honeypot_routing.py` does not test `HONEYPOT_TRUST_FORWARDED_FOR` on vs off (`services/honeypot/app.py:99-104`); (b) `R-043`: no pytest checks `mart_reconciliation`'s 19 rows against the committed sample; (c) `R-044`: `transform/models/marts/schema.yml:1-57` only tests `fct_tactic_evaluations` and `fct_triage_evaluations` (no tests on `mart_killchain_funnel`, `mart_technique_efficacy`, `mart_remediation`; `transform/dbt_packages/` is empty so no `dbt_utils` is available — use built-in schema tests + a singular SQL test under `transform/tests/` to stay compliant with B8); (d) `R-063`: `tests/test_scaffolding.py:1-48` does not check `Makefile:60-65` console target overrides (`SESSION_GAP_SECONDS = 900`, `CONSUMER_FLUSH_INTERVAL_S = 3`). Confirmed approach for `R-043` (2026-12-15): `tests/test_dbt_reconciliation.py` copies/links only the committed `data/raw/*/dt=*/hour=*/sample-0.parquet` files into `tmp_path/data/raw`, writes a temporary `profiles.yml` pointing DuckDB at `tmp_path/sample.duckdb`, runs `dbt build --select +mart_reconciliation --profiles-dir <tmp_path> --vars "{data_root: <tmp_path>/data}"`, and asserts all 19 ordered rows (identical in CI and locally regardless of local corpus state, without modifying `.github/workflows/batcave-ids.yml` or `data/warehouse.duckdb`). Satisfies all four `small_fix_boundary` checks (~140 lines total, no new deps).
Recommended action: implement small_fix
Proposed SPEC change: In `docs/KICKOFF/SPEC.md`: (1) `R-005` (`60-66`): replace `(to build)` in `<verification>` with "Given `HONEYPOT_TRUST_FORWARDED_FOR` enabled with `X-Forwarded-For: 192.0.2.10, 198.51.100.1`, when a request hits the honeypot, then the published event's `source_ip` is `192.0.2.10`; given the flag disabled, then `source_ip` is the TCP peer address; `docker-compose.yml` binds port 8000 to `127.0.0.1`." and add `<evidence kind="test" ref="tests/test_honeypot_routing.py"/>`. (2) `R-043` (`386-392`): replace `(to build)` with "Given an isolated `tmp_path` `dbt build --select +mart_reconciliation` over the committed `sample-0.parquet` files, when `mart_reconciliation` is queried, then it returns exactly 19 ordered rows matching the sample's known counts." and add `<evidence kind="test" ref="tests/test_dbt_reconciliation.py"/>`. (3) `R-044` (`394-402`): replace `(to build)` with "Given `dbt build`, schema and singular tests verify key uniqueness and rate bounds (`0 <= clear_rate <= 1`, `0 <= observed_success_rate <= 1`, `0 <= scoreable_success_rate <= 1`) on `mart_killchain_funnel`, `mart_technique_efficacy`, and `mart_remediation`." and add `<evidence kind="test" ref="transform/models/marts/schema.yml"/>` and `<evidence kind="test" ref="transform/tests/assert_analytic_mart_bounds.sql"/>`. (4) `R-063` (`565-571`): replace `(to build)` with "Given `Makefile`, a scaffolding pytest asserts the `console` target exports `SESSION_GAP_SECONDS = 900` and `CONSUMER_FLUSH_INTERVAL_S = 3` and recreates both `honeypot` and `consumer`." and add `<evidence kind="test" ref="tests/test_scaffolding.py"/>`. Remove `<ref id="R-005"/>`, `<ref id="R-043"/>`, `<ref id="R-044"/>`, and `<ref id="R-063"/>` from `<execution_directives><to_build>` (`922-926`).
Target files: tests/test_honeypot_routing.py, tests/test_dbt_reconciliation.py, transform/models/marts/schema.yml, transform/tests/assert_analytic_mart_bounds.sql, tests/test_scaffolding.py, docs/KICKOFF/SPEC.md
Risk: Medium: spans 4 requirements across Python and dbt SQL; `R-043` test design depends on CI warehouse availability; adds ~140 test lines over the accepted `L-054` B12 deviation.
Lines: 140

### FU-018 Capture missing README screenshots and add image-existence test (R-078)

Source: docs/CLOSE-OUT.md:213 (L-006)
Type: PROPOSAL
Disposition: small_fix
What: Capture `docs/images/dagster-lineage.png` and `docs/images/redpanda-lag.png` from a live run and add a pytest verifying all embedded `README.md` images exist.
Current state: `docs/ENGINEERING_LOG.md:2365-2375` (`L-006`, `Status: open`); `README.md:332,343` embed both PNGs, `docs/images/` contains only `detection-coverage.svg` and `generate_coverage_chart.py`, and no test checks README image paths. Satisfies all four `small_fix_boundary` checks, but executing requires a live Docker stack + Dagster/Redpanda UI capture.
Recommended action: implement small_fix
Proposed SPEC change: Amend `R-078` (`docs/KICKOFF/SPEC.md:687-692`) `<verification>` to: "Given `README.md`, when the image-existence pytest scans all markdown image links, then every referenced relative path (including `docs/images/detection-coverage.svg`, `docs/images/dagster-lineage.png`, and `docs/images/redpanda-lag.png`) exists as a non-empty committed file." Add `<evidence kind="test" ref="tests/test_scaffolding.py"/>` and remove `<ref id="R-078"/>` from `<execution_directives><to_build>` (`929`).
Target files: docs/images/dagster-lineage.png, docs/images/redpanda-lag.png, tests/test_scaffolding.py, docs/KICKOFF/SPEC.md
Risk: Medium: requires live Docker stack (`make dev-up`, `make dagster`, `make attack-all TIME_SCALE=0.02`) and manual/browser UI capture; cannot be completed purely offline.
Lines: 15

### FU-019 Build end-to-end `make e2e` smoke target and manual browser checklist (R-077)

Source: docs/CLOSE-OUT.md:212 (L-005)
Type: PROPOSAL
Disposition: route_to_2a
What: Implement `make e2e` driving the full Docker stack, headless pipeline, console backend/SPA servers, and console API playthrough, plus the manual browser checklist in `docs/exercises.md`.
Current state: `docs/ENGINEERING_LOG.md:2353-2363` (`L-005`, `Status: open`); `Makefile:1-199` has no `e2e` target and `docs/exercises.md:1-207` has no manual browser checklist. Fails `small_fix_boundary` condition 2 (introduces a new multi-process e2e smoke-runner architectural component not in `SPEC.md` `<components>`) and likely condition 3 (~350 lines across runner, `Makefile`, checklist, and tests) with unresolved design choices (cross-platform Windows `cmd.exe` vs Linux background-server spawn/teardown, local `data/` and `warehouse.duckdb` isolation vs mutation, villain choice, timeout budgets).
Recommended action: route to 2a
Proposed SPEC change: none (route to `02a-requirements-interview.md` change mode to lock down component shape, data/state isolation, server lifecycle/teardown on Windows and Linux, and `R-062`/`R-077` acceptance boundaries).
Target files: Makefile, new e2e runner module, docs/exercises.md, tests/, docs/KICKOFF/SPEC.md
Risk: High: new cross-process orchestration component touching Docker, host servers (`:8090`, `:8091`), Kafka, and DuckDB across Windows `cmd.exe` and Linux.
Lines: 350

## Out-of-scope note

Trim findings (`T-xxx`, `TT-xxx`, `TC-xxx`) and trim `UNKNOWN` items are excluded from Stage 6 (run `05a`/`05b` for trimming).

## Questions for the user

None

### Resolved decisions (2026-12-15)

1. **FU-001**: Track C / Airflow remain planned, not built; keep `README.md` as written and close the drift note.
2. **FU-002**: User confirmed `make dev-up` (honeypot image rebuilt) and a live console finale both ran successfully post-merge; record and close.
3. **FU-005**: Promote `fct_stage_progression` under `R-037` (matching `SPEC.md:850`).
4. **FU-008 & FU-018**: User will capture `docs/images/dagster-lineage.png` and `docs/images/redpanda-lag.png` from a live run; `FU-018` adds the `R-078` pytest once committed, and `FU-008` resolves with no `README.md` edits.
5. **FU-012**: Use `"SYSTEM SHUTDOWN IN 00:00:05 ..."` for counterstrike readout line 9 (`T1529`).
6. **FU-016**: Confirmed `R-076` (`run_outcome="stalled"`) overrides `R-019` for an evicted idle `batbot_pending` session via an explicit outcome parameter on `StageMachine.finish()`.
7. **FU-017**: Confirmed isolated `tmp_path` `dbt build --select +mart_reconciliation` over the committed `sample-0.parquet` files for the `R-043` pytest.

## Gate report

<gate_report stage="followup_review" date="2026-12-15">
  <check n="1" result="pass">All 19 open items in docs/CLOSE-OUT.md mapped to FU-001..FU-019; 0 trim findings pulled in.</check>
  <check n="2" result="pass">Every FU-xxx entry has all 10 required fields and cites Current state verified at HEAD 92da9fa.</check>
  <check n="3" result="pass">Both PROMOTE items (FU-005, FU-006) and all 9 small_fix items (FU-010..FU-018) include exact SPEC.md edits with observable verification criteria at T2.</check>
  <check n="4" result="pass">FU-010..FU-018 satisfy all four small_fix_boundary rules; FU-019 (make e2e + checklist) is routed to 2a.</check>
  <check n="5" result="pass">All 7 blocking/clarifying questions were answered by the user on 2026-12-15 and recorded under Resolved decisions; 0 open questions remain.</check>
  <check n="6" result="pass">Inside batcave_ids/, git status shows only docs/followup/FOLLOWUP-PLAN.md untracked (pre-existing edits outside batcave_ids/ in ../Docs/ untouched).</check>
  <summary>Triaged 19 open items from docs/CLOSE-OUT.md at HEAD 92da9fa (T2, SPEC 1.0): 2 hygiene, 4 spec (including 2 promotions: fct_stage_progression and Kafka error skip), 2 doc, 1 cleanup (triage_session helper split), 9 small_fix (probability bounds, 3 baseline rules, counterstrike line 9, pathology-check zero init, run_triage tests, U-003 SPEC/tests, R-076 eviction stall, 4 missing T2 test gaps, README screenshots), and 1 route_to_2a (R-077 make e2e). All 7 user decisions recorded on 2026-12-15; ready for Stage 6b execution or CLOSE OUT.</summary>
</gate_report>
