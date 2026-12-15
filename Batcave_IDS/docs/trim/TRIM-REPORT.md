# Trim review: Batcave_IDS

Repo HEAD: 320cc82 (last commit touching Batcave_IDS/: 5c78d2c)
Scope: full
Tier: T2 (docs/KICKOFF/SPEC.md)
SPEC version: 1.0 (docs/KICKOFF/SPEC.md, untracked, reconciled 2026-12-14 against 5c78d2c)
Log: absent (no docs/ENGINEERING_LOG.md; narrative logs docs/09-engineering-log.md and docs/Master_Engineering_Log.md are present but not in the log standard)
Lines: source 12520, tests 6362, ratio 50.8%

Inputs used: SPEC.md (authority), SPEC.audit.md, PLAN.audit-decisions.md, docs/01-08 (design and plan), docs/09, README.md, CLAUDE.md (gitignored), Makefile, pyproject.toml, git log. No DESIGN.md, PLAN.md, AGENTS.md, ADRs or CHANGELOG exist. Skipped: .venv, uv.lock, data/, .env.

Line counts: source = Python under services/, orchestration/, dashboard/, docs/images/ (8867) + console/ SPA (1093) + dbt models and macros (2560). Tests = tests/*.py (5755) + transform/tests/*.sql (607). schema.yml and sources.yml are counted in neither.

Tools: ruff 0.16.7 from .venv (`ruff check --no-cache --select F,ARG,ERA,PIE,SIM,B`). Not installed, not installed by this review: vulture, deptry. No coverage report exists.

## 1. Summary

| Class | Count |
|---|---|
| REQUIRED | all SPEC components not listed below (traced through SPEC `components` and requirement evidence) |
| EVIDENCED | 5: fct_stage_progression (docs/02:421), generate_coverage_chart.py (README.md:191), _NullProducer and HONEYPOT_DISABLE_KAFKA (DC-12), CONSUMER_DEBUG_PRE_COMMIT_DELAY_S (DC-12), the speculative injection patterns (DEC-5) |
| SUSPECT (code findings) | 11 |
| UNKNOWN | 5 |
| Test findings | 24 (ORPHAN 4, COUPLED 6, REDUNDANT 12, UNCLEAR 2) |
| Clarity findings | 9 |

Estimated lines removable: about 85 source lines, plus 6 placeholder files, and about 460 test lines. If every TT finding is applied the ratio goes to about 47%. The rest of the excess is ACCEPTANCE tests at T2 depth, so the ratio is reported here, not trimmed further.

## 2. Code findings

### T-001 TriageResult carries fields and checks nothing reads

Location: services/triage/llm.py:68-81, 122-142, 207-239
What: `REQUIRED_FIELDS` and the missing-field check feed only `validate`'s `warnings` list. That list, `TriageResult.warnings` and `TriageResult.raw_response` are never stored, printed or returned by any caller, and `validate` returns its own `parsed` argument unchanged as the first element of its tuple.
Rule: B7
Why suspect: grep for `\.warnings` and `raw_response` outside llm.py finds 0 hits. store.write_llm_order (store.py:111-157) persists neither field, and DC-06 has no column for either. REQUIRED_FIELDS is referenced only at llm.py:218 and tests/test_triage_llm.py:154.
Created by: unknown (triage Phase 6)
Blast radius: llm.validate callers (llm.triage_session), tests/test_triage_llm.py (4-tuple unpacking)
Risk: Low: nothing downstream reads these values. `error` is left out of scope; see U-003.
Action: delete
If wrongly removed: R-052, R-053 (only if a future consumer of warnings appears)
Orphan tests: test_validate_flags_missing_required_fields, test_required_fields_matches_docs04_output_contract
Lines: 30

### T-002 Re-exports in session.py for "older importers"

Location: services/simulator/session.py:17-21, 33-41
What: session.py re-exports HONEYPOT_BASE_URL, KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC, AttemptEvent and AttackRunEvent from machine.py so that importers don't have to change.
Rule: B3, B7
Why suspect: no importer reads HONEYPOT_BASE_URL through session.py (grep `from services.simulator.session import`: 7 hits, none for HONEYPOT_BASE_URL). The other names are a forwarding layer for 4 importers (landing_check.py:37, pathology_check.py:27, separability.py:31, tests/test_consumer_schemas.py:21). The SPEC component list classes this as "incidental", not required.
Created by: Phase 8 extraction (machine.py)
Blast radius: the 4 importers above, which would import from services.simulator.machine instead
Risk: Low: an import-path change only
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 14

### T-003 drive_honeypot is a test-only wrapper

Location: services/simulator/traffic.py:76-85
What: `drive_honeypot` only forwards to `send_requests(client, request_specs_for(technique_id), ...)`.
Rule: B2, B3
Why suspect: grep `drive_honeypot` finds only its definition and tests/test_simulator_traffic.py:18-32. The SPEC component list calls it "Convenience wrapper used only by tests".
Created by: Phase 2 (traffic.py)
Blast radius: tests/test_simulator_traffic.py
Risk: Low: no production caller
Action: delete
If wrongly removed: R-018 (only through its test, which TT-001 rewrites)
Orphan tests: test_drive_honeypot_tags_every_request_with_attempt_id (rewrite; see TT-001)
Lines: 11

### T-004 Unknown-kind fallback in the landed schema

Location: services/consumer/schemas.py:137-155
What: `landed_schema` and `known_field_names` use `KIND_FIELDS.get(event_kind, [])`, so an undeclared kind still gets a schema.
Rule: B4
Why suspect: the only production caller is writer.build_table (writer.py:91-92), and it is reached only after consumer.parse_event (consumer.py:58-62) has rejected any kind not in KIND_FIELDS. The function's own docstring says "The consumer never relies on that".
Created by: Phase 4/10 (schemas.py)
Blast radius: writer.build_table, tests/test_consumer_schemas.py
Risk: Low: internal callers can't produce the state
Action: simplify (index KIND_FIELDS directly; drop the fallback paragraph from the docstring)
If wrongly removed: R-024, R-026
Orphan tests: test_unknown_kind_still_gets_a_usable_schema
Lines: 8

### T-005 Four dbt vars with one value each, for data-test thresholds

Location: transform/dbt_project.yml:31-45; transform/tests/assert_probability_calibration.sql:42,56-57; transform/tests/assert_twoface_test_is_not_vacuous.sql:47
What: calibration_min_attempts, calibration_sigma, calibration_absolute_floor and twoface_min_qualifying_fraction are project vars, each read once by one singular test and never overridden.
Rule: B5
Why suspect: grep `var('<name>'` finds 1 use each. Neither the Makefile nor CI passes `--vars` for them. R-041 states the values but not that they are vars, unlike R-034 (streak minimums "are dbt vars") and R-038 (`var triage_threshold`), which do.
Created by: Phase 5/6 (dbt_project.yml)
Blast radius: the two singular tests
Risk: Low: same values, moved inline with their comments
Action: inline
If wrongly removed: R-041
Orphan tests: none
Lines: 6

### T-006 autopilot_choice is a one-call static method

Location: services/simulator/machine.py:340-344
What: `StageMachine.autopilot_choice` returns `candidates[0]` and has one caller.
Rule: B2
Why suspect: grep `autopilot_choice` finds 1 call site (session.py:98) plus docstring mentions.
Created by: Phase 8 extraction
Blast radius: session.run_scripted_session
Risk: Low: the seeded-sequence digest in test_simulator_machine.py pins behavior
Action: inline
If wrongly removed: R-013
Orphan tests: none
Lines: 5

### T-007 schema_drift_active is a test-only property

Location: services/simulator/pathologies.py:94-96
What: a read-only property that only a test reads.
Rule: B7
Why suspect: grep `schema_drift_active` finds only tests/test_simulator_pathologies.py:55,58. The SPEC component list calls it "Read-only property used only by tests".
Created by: Phase 3 Part 2
Blast radius: tests/test_simulator_pathologies.py
Risk: Low
Action: delete
If wrongly removed: R-020
Orphan tests: none (TT-002 removes the two asserts that use it)
Lines: 4

### T-008 SIMULATOR_TOKENS (SPEC to_delete)

Location: services/simulator/pathologies.py:41-42
What: an unused constant listing the simulator-side pathology tokens.
Rule: B7
Why suspect: SPEC execution_directives to_delete. grep `SIMULATOR_TOKENS` finds only the definition (plus a stale .pyc).
Created by: Phase 3 Part 2
Blast radius: none
Risk: Low
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 2

### T-009 SessionTracker.eviction_multiple has one production value

Location: services/honeypot/session.py:44-46
What: the parameter defaults to 4.0 and production never passes it; only tests/test_honeypot_session.py:55 passes 2.0.
Rule: B5
Why suspect: grep `eviction_multiple` finds the definition and one test. R-003 fixes eviction at "4x the gap".
Created by: Phase 3 (session.py)
Blast radius: tests/test_honeypot_session.py:54-62 (which would assert eviction at 4x)
Risk: Low
Action: simplify (a constant 4.0)
If wrongly removed: R-003
Orphan tests: none
Lines: 2

### T-010 landing_check._read takes a connection it never uses

Location: services/consumer/landing_check.py:46
What: the `con` parameter of `_read` is never used.
Rule: B7
Why suspect: ruff ARG001 `landing_check.py:46:11 Unused function argument: con`.
Created by: Phase 4 (landing_check.py)
Blast radius: 4 call sites in landing_check.report (lines 128, 135, 155, 226)
Risk: Low
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 1

### T-011 Six .gitkeep placeholders (SPEC to_delete)

Location: orchestration/.gitkeep, transform/macros/.gitkeep, transform/models/staging/.gitkeep, transform/models/intermediate/.gitkeep, transform/models/marts/.gitkeep, transform/tests/.gitkeep
What: placeholders in directories that already hold tracked files.
Rule: B7
Why suspect: SPEC to_delete (DEC-5). `ls` confirms all six exist beside real files.
Created by: Phase 0 scaffolding
Blast radius: none (data/villains/.gitkeep stays, per R-074)
Risk: Low
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 0 (6 files)

## 3. Promotion candidates

- **fct_stage_progression** (transform/models/marts/fct_stage_progression.sql): docs/02:421 lists it in the mart design, but no requirement names it, no model refs it, and no Python reads it. Add it to R-037 or R-044 if it is meant to be published.
- **Consumer skips Kafka error messages** (consumer.py:145-147, test_a_kafka_error_message_is_skipped_without_buffering): the consumer logs and skips a message whose `error()` is set. No R-ID states this.
- **Separability CLI options** `--villains` and `--consume-only` (separability.py:671-695): these are deliberate, but R-068 does not name them (see U-001).

## 4. Doc drift

These docs still say what R-079 forbids; the verification grep finds them:

| Location | Claim | Code |
|---|---|---|
| docs/05-local-environment.md:232; CLAUDE.md:356 | `make transform` = `dbt deps && dbt run && dbt test` | ensure_table + dbt deps + dbt build (R-070) |
| docs/07-attack-chain.md:315; CLAUDE.md:208 | an `X-Session-Id` response header | cookie only (R-003, R-079) |
| docs/02-data-model.md:451 | recall over "19 of 23" reachable techniques | 23 of 23 (R-079) |
| docs/02-data-model.md:574; docs/03-attack-simulation.md:192 | `parse_json_safe()` | is_valid_json macro (R-030) |
| docs/07-attack-chain.md:141 | wiper maps to T1561.001 / T1561.002 | T1561.002 only (counterstrike.py:48) |
| docs/07-attack-chain.md:116, 177 | deploy_batbot "never attempted"; "exclusion lifts in Track B" | the exclusion is permanent (R-079) |
| CLAUDE.md layout | `services/batbot/` directory; k8s-data-platform holds Terraform/Helm | bat bot is services/console/batbot.py (R-079) |
| services/simulator/traffic.py:1-18 | "a Phase 2 minimum… Phase 3 replaces this"; deploy_batbot 404 "until Track B exists" | Phase 3 signatures and Track B both shipped |

These SPEC to_build items are stated in the SPEC but not yet in the code:

| Requirement | Code at HEAD |
|---|---|
| R-076 evicting an unfinished session finishes it as stalled and publishes attack_run | state.py:157-176 drops it, closes the client, logs it, keeps no record |
| R-077 `make e2e` | no such Makefile target |
| R-078 README images exist | README.md:331 docs/images/dagster-lineage.png and :342 docs/images/redpanda-lag.png are missing |
| R-005, R-043, R-044, R-063 tests | not built (to_build) |
| R-061 line 9 shutdown wording | not verified here (to_build) |

## 5. Test findings

### TT-001 drive_honeypot test exercises a test-only wrapper

Location: tests/test_simulator_traffic.py:18-35
Class: ORPHAN
Rule: B10
Tied to: T-003
Action: rewrite to test behavior (call send_requests with request_specs_for("active_scan"); it is the only test that every driven request carries X-Attempt-Id, R-018)
Lines: 2

### TT-002 required-fields contract test

Location: tests/test_triage_llm.py:153-172
Class: ORPHAN
Rule: B10
Tied to: T-001
Action: delete with its code
Lines: 20

### TT-003 missing-fields warning test

Location: tests/test_triage_llm.py:147-151
Class: ORPHAN
Rule: B11
Tied to: T-001
Action: delete with its code
Lines: 5

### TT-004 unknown-kind schema test

Location: tests/test_consumer_schemas.py:52-61
Class: ORPHAN
Rule: B11
Tied to: T-004
Action: delete with its code
Lines: 10

### TT-005 Private parse helpers tested directly

Location: tests/test_triage_llm.py:47-87
Class: COUPLED
Rule: B10, B11
Tied to: none
Action: rewrite to test behavior (7 tests of `_strip_fences` and `_try_parse` become one table-driven test through triage_session, R-052)
Lines: 30

### TT-006 Private header parser tested directly

Location: tests/test_honeypot_routing.py:86-95
Class: COUPLED
Rule: B10
Tied to: none
Action: rewrite to test behavior (assert attempt_id on the published event in test_run_id_threaded_onto_event, R-006)
Lines: 8

### TT-007 EXTRACTION_VERSION existence test

Location: tests/test_console_batbot.py:203-210
Class: COUPLED
Rule: B10
Tied to: none (see U-002)
Action: drop
Lines: 8

### TT-008 Debug delay default test

Location: tests/test_consumer_loop.py:340-346
Class: COUPLED
Rule: B10
Tied to: none
Action: drop
Lines: 7

### TT-009 Constant-subset sanity test

Location: tests/test_triage_console_triage.py:155-159
Class: COUPLED
Rule: B10
Tied to: none (load_reference_profiles already raises on a feature mismatch, R-049)
Action: drop
Lines: 5

### TT-010 schema_drift_active asserts

Location: tests/test_simulator_pathologies.py:52-62
Class: COUPLED
Rule: B10
Tied to: T-007
Action: rewrite to test behavior (keep the decide() asserts, drop the two property asserts)
Lines: 2

### TT-011 Honeypot session gap variations

Location: tests/test_honeypot_session.py:10-62
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one table-driven test for R-003)
Lines: 30

### TT-012 Probability and detection variations

Location: tests/test_simulator_probability.py:43-122
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (11 tests become table-driven tests per rule, R-011 and R-012)
Lines: 50

### TT-013 Matcher variations

Location: tests/test_dbt_attack_patterns.py:79-172
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (table of payload → expected matcher, R-035)
Lines: 40

### TT-014 Baseline discriminator and technique-rule variations

Location: tests/test_triage_baseline.py:164-250
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (two tables, R-049 and R-050)
Lines: 40

### TT-015 Synthetic-manifest checker cases

Location: tests/test_no_ground_truth_leakage.py:166-235
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one table of manifest → expected leaks, R-039)
Lines: 35

### TT-016 Consumer quarantine variants

Location: tests/test_consumer_loop.py:204-254, 474-484
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one table of bad message → quarantine category; test_an_unparseable_message_is_quarantined_and_the_loop_continues repeats test_undeserializable_is_quarantined_and_the_loop_continues, R-024)
Lines: 35

### TT-017 Signature variations

Location: tests/test_simulator_signatures.py:9-71
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one table, R-016)
Lines: 26

### TT-018 Counterstrike line variations

Location: tests/test_console_counterstrike.py:26-89
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one table, R-061)
Lines: 24

### TT-019 Behavior-profile variations

Location: tests/test_simulator_behavior.py:14-53
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one table of stat → property, R-015)
Lines: 23

### TT-020 Identity variations

Location: tests/test_simulator_identity.py:8-37
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one table, R-017)
Lines: 15

### TT-021 Killer Croc stall asserted three times

Location: tests/test_simulator_catalog.py:16-23, 44-51; tests/test_simulator_session.py:172-185
Class: REDUNDANT
Rule: B11
Tied to: none
Action: drop two of the three (keep test_gating_is_self_consistent_for_all_twelve_villains plus one Croc case, R-010)
Lines: 14

### TT-022 partition_key duplicates the loop-level partition test

Location: tests/test_consumer_writer.py:50-62
Class: REDUNDANT
Rule: B11
Tied to: none
Action: drop test_partition_key_comes_from_received_at_in_utc (test_rows_are_partitioned_by_received_at_not_client_ts covers R-023)
Lines: 8

### TT-023 "Unknown event kind" test lands a known kind

Location: tests/test_consumer_writer.py:145-160
Class: UNCLEAR
Rule: B11
Tied to: none
Action: drop (its name and docstring claim an undeclared kind, but it writes chat_turn; test_list_valued_field_survives_the_round_trip already lands a chat_turn row)
Lines: 16

### TT-024 Em-dash guard

Location: tests/test_triage_prompt.py:101-107
Class: UNCLEAR
Rule: B11
Tied to: none
Action: drop (no R-ID requires it; the v1 fixture byte-identity test protects v1)
Lines: 7

Ratio: 50.8% before, about 47.1% after TT-001 to TT-024. The remaining excess over 35% is ACCEPTANCE tests that T2 requires ("test every acceptance criterion and the failure modes of critical paths"). They are not findings on the ratio alone.

## 6. Clarity findings

### TC-001 StageMachine._emit does four jobs in about 100 lines

Location: services/simulator/machine.py:383-481
Rule: CL2, CL3
What: one function resolves the attempt, shapes the body and headers, sends traffic with pathology injection, publishes the event and paces the next call.
Serves: R-018, R-020
Action: split (move the per-spec traffic loop into its own method)
Risk: Medium: the RNG call order is an invariant; the pinned digest in test_simulator_machine.py must still match
Lines: 50

### TC-002 build_session_context is 133 lines

Location: services/triage/context.py:74-206
Rule: CL3
What: one function assembles every context section the LLM receives.
Serves: R-051
Action: split (one helper per context section)
Risk: Medium: v1 must receive exactly the input it was measured on
Lines: 60

### TC-003 landing_check.report is 171 lines

Location: services/consumer/landing_check.py:97-267
Rule: CL2, CL3
What: one function prints five independent checks.
Serves: R-067
Action: split (one function per check section)
Risk: Low
Lines: 80

### TC-004 pathology_check.report is 149 lines

Location: services/simulator/pathology_check.py:89-237
Rule: CL3
What: one function counts and prints every pathology plus three cross-checks.
Serves: R-068
Action: split
Risk: Low
Lines: 70

### TC-005 run_finale_pipeline is 97 lines, nested 4 deep

Location: services/console/finale.py:175-271
Rule: CL3
What: ingest polling, the lock, dbt, scoring, attribution and emission sit in nested try blocks.
Serves: R-059
Action: flatten (extract wait-for-landing and the locked score-and-attribute phase)
Risk: Medium: lock release and failure-reason behavior must hold
Lines: 45

### TC-006 run_triage and triage_console_session repeat the per-session order logic

Location: services/triage/__main__.py:121-208; services/triage/console_triage.py:74-165
Rule: CL3
What: both functions are over 75 lines and inline the same baseline-order and LLM-order steps (and a byte-identical `_feature_dict`).
Serves: R-047, R-059
Action: split (one per-session function each calls)
Risk: Medium: snapshot ids and the console precedence rule must hold
Lines: 60

### TC-007 Console attempt endpoint is 80 lines

Location: services/console/app.py:309-388
Rule: CL3
What: validation, labelling, the attempt, stage advance, bat bot hand-off and finish are in one handler.
Serves: R-057
Action: split
Risk: Low
Lines: 35

### TC-008 Kafka producer config and delivery callback repeated

Location: services/honeypot/app.py:80-99; services/simulator/machine.py:224-230, 567-572; services/console/app.py:46-49; services/console/batbot.py:270-272; services/console/counterstrike.py:148-150
Rule: CL5
What: the same `{"acks": "all", "enable.idempotence": False}` producer appears 3 times and the same log-on-error delivery callback 4 times.
Serves: R-001, R-018, R-058, R-061 (DC-01: acks=all, idempotence off)
Action: deduplicate (one factory and one callback in services/common)
Risk: Low
Lines: 20

### TC-009 render_svg is 93 lines

Location: docs/images/generate_coverage_chart.py:58-150
Rule: CL3
What: layout, bars, labels and legend are built in one function.
Serves: R-078 (README chart provenance, README.md:191)
Action: split
Risk: Low
Lines: 40

## 7. Log entries that failed TR4, and SPECULATIVE decisions

- No docs/ENGINEERING_LOG.md exists. docs/09-engineering-log.md and docs/Master_Engineering_Log.md are narrative, with no Status, Basis or Evidence fields, so no entry meets TR4 and none was used as justification. Every trace in this review comes from SPEC requirements, components and DEC entries (which cite commit hashes), docs/01-08 and README.md.
- SPECULATIVE decision: DEC-5 keeps the injection patterns `union select`, `' or 1=1` and `<script` (transform/macros/attack_patterns.sql). No catalog technique emits them; the SPEC component list classes them "speculative". DEC-5 records the user's decision to keep them, so they are not a finding.

## 8. UNKNOWN items

- **U-001** services/simulator/separability.py:529-668, 671-695: R-068 asks `make separability` for villain effect sizes. `diagnostics`, `cluster_analysis`, `ablation`, `signature_feature_check` and the `--villains` / `--consume-only` options are Phase 3 investigation tools (about 200 lines). Question: should `make separability` keep these sections (then add them to R-068), or report effect sizes only (then delete them)?
- **U-002** services/console/batbot.py:131 `EXTRACTION_VERSION = "v1"`: no production code reads it. R-058 refers to "the v1 keyword module". Question: should chat_turn rows record the extraction version (as orders record PROMPT_VERSION), or should the constant be deleted?
- **U-003** services/triage/llm.py:255-270: after the retry, the final transport error goes only into `TriageResult.error`, which nothing logs or stores; the batch prints `parse_failed`. T2 says never swallow an error. Question: should run_triage and the finale log `result.error`, or is the parse_failed row enough?
- **U-004** tests/: none of the 316 test functions is named for its R-ID (B11). SPEC evidence maps most of them to R-IDs. Question: rename the tests to carry their R-IDs, or accept the SPEC evidence mapping as the trace?
- **U-005** Test ratio: after every TT finding the ratio is about 47% against the B12 cap of 35%, and what remains is ACCEPTANCE at T2. Question: do you accept this ratio as a recorded deviation?

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-14">
  <check n="1" result="pass">All 44 findings (11 T, 24 TT, 9 TC) carry every field of their format, and each Rule names a B or CL rule.</check>
  <check n="2" result="pass">Every SUSPECT cites a grep, ruff output or SPEC to_delete line showing no requirement and no reference.</check>
  <check n="3" result="pass">REQUIRED comes from SPEC requirements and components; no unit is REQUIRED because of its tests. fct_stage_progression and the chart script are EVIDENCED by docs.</check>
  <check n="4" result="pass">Each ORPHAN test (TT-001 to TT-004) is listed under T-001, T-003 or T-004.</check>
  <check n="5" result="pass">Ratio 50.8% computed and compared with T2 depth; no ACCEPTANCE test is a finding on the ratio alone (U-005).</check>
  <check n="6" result="pass">This review wrote only docs/trim/TRIM-REPORT.md. docs/KICKOFF/SPEC.md was already untracked before the review.</check>
  <summary>Full T2 review of Batcave_IDS at 5c78d2c against SPEC 1.0. The code traces to the SPEC well; the bloat is small. There are 11 SUSPECT units, about 85 lines plus 6 placeholder files: unread triage fields, test-only wrappers and properties, a re-export layer, an unknown-kind fallback, one-value parameters and dbt vars, and the two to_delete items. The larger problem is the test volume: 50.8% of implementation lines. 24 test findings (orphan, coupled, redundant variations to table-drive, unclear) would cut about 460 lines, to about 47%. Nine clarity findings split over-long REQUIRED functions and remove a repeated producer setup. Doc drift: the R-079 statements remain in docs/02, 03, 05 and 07 and in CLAUDE.md; R-076, R-077 and R-078 are not built. Five questions are left for you: the separability extras, EXTRACTION_VERSION, the swallowed transport error, R-ID test names, and accepting the ratio.</summary>
</gate_report>
