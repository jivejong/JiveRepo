# Close-out: Batcave_IDS

Date: 2026-12-14
Follow-up: 2026-12-15 — updated by Stage 6 (see Follow-up results)
SPEC version: 1.11
Tier: T2

## Baseline vs final

Baseline is 88d2ffd (docs/trim/BASELINE.md). Final is 7ea7799 plus the Stage 6 close-out changes, which
touch only README.md and docs/. Both ran the CI steps on a fresh copy with the committed sample
partition only, and both were counted the same way.

| Measure | Baseline | Final |
|---|---|---|
| pytest | 403 passed, 0 failed, 0 skipped, 10 warnings | 433 passed, 0 failed, 0 skipped, 2 warnings |
| dbt build | PASS=98, WARN=0, ERROR=0, SKIP=0 | PASS=110, WARN=0, ERROR=0, SKIP=0 |
| dbt build contents | 4 seeds, 35 table models, 59 data tests | 4 seeds, 35 table models, 71 data tests |
| ruff check, ruff format --check | clean | clean |
| sqlfluff lint models | clean | clean |
| Runtime | about 51 s | about 29 s |
| Coverage | not measured | not measured |
| Source lines | 12520 | 12840 |
| Source: Python, console SPA, dbt | 8867, 1093, 2560 | 9188, 1093, 2559 |
| Test lines | 6362 | 6693 |
| Tests: Python, dbt SQL | 5755, 607 | 6021, 672 |
| Test-to-implementation ratio | 50.8% | 52.1% |
| Files | 218 | 225 |
| Dependencies | 15 runtime, 5 dev | 15 runtime, 5 dev |
| Deepest call chain | 6 project functions | 8 project functions |
| Deepest inheritance | 2 levels | 2 levels |

Source lines grew by 61 during trimming and by 259 during Stage 6 (`FU-009`, `FU-013`, `FU-016`, `FU-019`); test lines grew by 642 in Stage 6 across `FU-010` through `FU-019`. Note that accumulating repeated fixed-seed `make pathology-check` and `make separability` runs in local gitignored `data/raw/` inflated `audio_capture` to 582 rows from 222 distinct `(roll, computed_probability)` draws (`z=3.23` in local `data/warehouse.duckdb`), whereas the CI committed-sample `dbt build` passes `110/110`.

The ratio is over the 35% cap and is recorded as a deviation (L-054).

## Requirement coverage

79 active requirements: 74 verified by passing tests, 5 by inspection, 0 partly verified, 0 open.

| R-ID | Priority | Verified by | Result |
|---|---|---|---|
| R-001 | MUST | tests/test_honeypot_routing.py:test_absurd_http_methods_are_answered_not_405<br>tests/test_honeypot_wire.py | passed |
| R-002 | MUST | tests/test_honeypot_routing.py:test_route_status_codes<br>tests/test_honeypot_routing.py:test_knightfall_leaks_header_despite_403 | passed |
| R-003 | MUST | tests/test_honeypot_session.py:test_a_known_cookie_continues_its_session_only_within_the_gap<br>tests/test_honeypot_routing.py:test_cookie_carries_session_across_rotated_identity | passed |
| R-004 | MUST | tests/test_honeypot_routing.py:test_healthz_does_not_set_a_session_cookie | passed |
| R-005 | MUST | tests/test_honeypot_routing.py:test_forwarded_for_is_trusted_only_when_flag_is_on<br>tests/test_scaffolding.py:test_compose_publishes_ports_on_loopback_only | passed |
| R-006 | MUST | tests/test_honeypot_routing.py:test_run_id_threaded_onto_event | passed |
| R-007 | MUST | tests/test_honeypot_routing.py:test_pathology_field_mutations<br>tests/test_honeypot_routing.py:test_pathology_duplicate_delivery_produces_two_identical_values | passed |
| R-008 | MUST | tests/test_honeypot_routing.py (MAX_BODY_BYTES) | passed |
| R-009 | MUST | tests/test_simulator_session.py | passed |
| R-010 | MUST | tests/test_simulator_catalog.py:test_ras_al_ghul_reaches_everything_except_privesc_exploit<br>transform/tests/assert_technique_gating_respected.sql | passed |
| R-011 | MUST | tests/test_simulator_probability.py:test_probability_clamped_to_bounds<br>transform/tests/assert_probability_calibration.sql | passed |
| R-012 | MUST | tests/test_simulator_probability.py:test_detection_rises_with_noise_and_falls_with_evasion | passed |
| R-013 | MUST | tests/test_simulator_session.py:test_technique_selection_reaches_the_whole_gated_catalog_over_many_seeds<br>tests/test_simulator_machine.py:test_seeded_attempt_sequence_is_pinned_across_the_stage_machine_extraction | passed |
| R-014 | MUST | tests/test_simulator_signatures.py (grind) | passed |
| R-015 | MUST | tests/test_simulator_behavior.py:test_a_higher_stat_gives_a_higher_property | passed |
| R-016 | MUST | tests/test_simulator_signatures.py:test_each_villain_signature_has_its_quirk | passed |
| R-017 | MUST | tests/test_simulator_identity.py:test_source_ip_is_test_net | passed |
| R-018 | MUST | tests/test_simulator_session.py:test_every_attempt_is_published_to_kafka_with_matching_key<br>tests/test_simulator_traffic.py:test_every_driven_request_carries_the_attempt_id | passed |
| R-019 | MUST | tests/test_consumer_schemas.py:test_landed_schema_covers_every_model_field | passed |
| R-020 | MUST | tests/test_simulator_pathologies.py:test_rates_fire_at_roughly_their_configured_frequency<br>tests/test_simulator_session.py:test_pathologies_ride_headers_to_the_honeypot_and_run_id_is_stamped | passed |
| R-021 | MUST | tests/test_simulator_session.py (session-bootstrap) | passed |
| R-022 | MUST | tests/test_consumer_loop.py:test_every_write_completes_before_the_offset_commit<br>tests/test_consumer_loop.py:test_a_failed_write_prevents_the_commit | passed |
| R-023 | MUST | tests/test_consumer_loop.py:test_rows_are_partitioned_by_received_at_not_client_ts<br>tests/test_consumer_writer.py:test_write_parquet_lands_at_the_hive_path_and_leaves_no_temp_file | passed |
| R-024 | MUST | tests/test_consumer_loop.py:test_undeserializable_is_quarantined_and_the_loop_continues<br>tests/test_consumer_loop.py:test_a_kafka_error_message_is_skipped_without_buffering<br>tests/test_consumer_writer.py:test_quarantine_is_idempotent_on_replay | passed |
| R-025 | MUST | tests/test_consumer_loop.py:test_unusable_received_at_falls_back_to_landed_at | passed |
| R-026 | MUST | tests/test_consumer_writer.py:test_schema_drift_lands_as_an_extra_string_column | passed |
| R-027 | MUST | tests/test_consumer_loop.py:test_graceful_stop_drains_the_buffer_before_exit | passed |
| R-028 | MUST | transform/tests/assert_twoface_duplicates_survive.sql<br>transform/tests/assert_twoface_test_is_not_vacuous.sql | passed |
| R-029 | MUST | transform/models/staging/schema.yml:quarantine_reason accepted_values | passed |
| R-030 | MUST | tests/test_dbt_macros.py:test_only_json_shaped_bodies_are_ever_judged | passed |
| R-031 | MUST | tests/test_triage_context.py | passed |
| R-032 | MUST | transform/tests/assert_no_negative_durations.sql | passed |
| R-033 | MUST | transform/tests/assert_no_negative_durations.sql<br>transform/tests/assert_session_ordering_preserved.sql | passed |
| R-034 | MUST | transform/tests/assert_high_observability_techniques_leave_evidence.sql | passed |
| R-035 | MUST | tests/test_dbt_attack_patterns.py:test_a_payload_matches_only_its_own_matcher | passed |
| R-036 | MUST | tests/test_dbt_guard_tests.py<br>transform/tests/assert_chat_features_excluded_from_threat_score.sql | passed |
| R-037 | MUST | transform/tests/assert_stage_monotonic.sql<br>tests/test_no_ground_truth_leakage.py (fct_stage_progression) | passed |
| R-038 | MUST | transform/tests/assert_threat_score_bounds.sql | passed |
| R-039 | MUST | tests/test_no_ground_truth_leakage.py:test_no_triage_input_model_descends_from_ground_truth | passed |
| R-040 | MUST | transform/tests/assert_no_attempt_id_in_triage_input.sql<br>tests/test_dbt_guard_tests.py | passed |
| R-041 | MUST | transform/tests/assert_probability_calibration.sql<br>transform/tests/assert_no_future_timestamps.sql | passed |
| R-042 | MUST | tests/test_dbt_empty_relations.py:test_empty_relation_is_valid_sql_and_returns_no_rows | passed |
| R-043 | MUST | tests/test_dbt_reconciliation.py:test_mart_reconciliation_matches_sample_partition | passed |
| R-044 | MUST | transform/models/marts/schema.yml<br>transform/tests/assert_analytic_mart_bounds.sql | passed |
| R-045 | MUST | tests/test_eval_snapshot.py<br>tests/test_eval_reconstruction.py | passed |
| R-046 | MUST | inspection: transform/dbt_project.yml sets table materialization, transform/profiles.yml sets TimeZone UTC | verified by inspection |
| R-047 | MUST | tests/test_triage_store.py (run_triage + U-003 error=) | passed |
| R-048 | MUST | tests/test_triage_store.py<br>tests/test_triage_console_triage.py:test_re_triaging_the_same_session_overwrites_rather_than_duplicates | passed |
| R-049 | MUST | tests/test_triage_baseline.py:test_hard_discriminator_overrides_nearest_centroid<br>tests/test_triage_baseline.py:test_a_hard_discriminator_fires_only_on_its_own_evidence | passed |
| R-050 | MUST | tests/test_triage_baseline.py:test_a_technique_is_predicted_only_from_its_own_evidence | passed |
| R-051 | MUST | tests/test_triage_context.py:test_path_sequence_truncates_at_forty_keeping_first_and_last_twenty | passed |
| R-052 | MUST | tests/test_triage_llm.py:test_triage_session_never_raises_on_transport_failure | passed |
| R-053 | MUST | tests/test_triage_llm.py:test_validate_flags_an_unknown_villain_but_keeps_the_value<br>tests/test_dbt_villain_names.py | passed |
| R-054 | MUST | tests/test_triage_prompt.py:test_observability_is_never_leaked<br>tests/test_triage_prompt.py:test_missing_signature_note_raises_rather_than_silently_omitting | passed |
| R-055 | MUST | tests/test_eval_snapshot.py<br>tests/test_eval_reconstruction.py | passed |
| R-056 | MUST | tests/test_console_api.py:test_list_villains_returns_all_twelve_with_live_gating<br>tests/test_console_api.py:test_create_session_rejects_unknown_villain | passed |
| R-057 | MUST | tests/test_console_api.py:test_attempt_rejects_a_technique_not_offered_this_stage<br>tests/test_console_api.py:test_clearing_stage_four_delivers_the_bat_bot_instead_of_finishing | passed |
| R-058 | MUST | tests/test_console_batbot.py:test_always_engaged_input_terminates_at_exactly_five_turns<br>tests/test_console_api.py | passed |
| R-059 | MUST | tests/test_console_finale.py:test_concurrent_finales_never_run_the_warehouse_phases_at_once<br>tests/test_console_finale.py:test_finale_reports_llm_fallback_reason_on_ready<br>tests/test_triage_console_triage.py:test_refuses_a_headless_session<br>tests/test_triage_console_triage.py:test_console_triage_falls_back_to_baseline_with_llm_error | passed |
| R-060 | MUST | tests/test_console_api.py:test_a_played_session_reaches_a_terminal_state_and_finishes_exactly_once | passed |
| R-061 | MUST | tests/test_console_counterstrike.py:test_build_script_reads_out_the_prediction | passed |
| R-062 | MUST | tests/test_e2e.py:test_e2e_scaffolding_and_browser_checklist<br>docs/exercises.md | passed |
| R-063 | MUST | tests/test_scaffolding.py:test_makefile_console_target_sets_stack_overrides | passed |
| R-064 | SHOULD | tests/test_dashboard.py:test_dashboard_renders_all_seven_panels | passed |
| R-065 | SHOULD | tests/test_orchestration_fingerprint.py | passed |
| R-066 | SHOULD | transform/tests/assert_no_user_text_in_sample.sql | passed |
| R-067 | SHOULD | tests/test_consumer_landing_check.py:test_replayed_duplicate_and_twoface_duplicate_are_counted_separately | passed |
| R-068 | SHOULD | tests/test_simulator_separability.py<br>tests/test_simulator_pathology_check.py<br>live harness targets run 2026-12-15 (L-097) | passed |
| R-069 | MUST | tests/test_scaffolding.py:test_makefile_creates_topic_with_three_partitions | passed |
| R-070 | MUST | inspection: Makefile transform runs ensure_table, dbt deps, dbt build | verified by inspection |
| R-071 | MUST | inspection: .github/workflows/batcave-ids.yml has each listed step | verified by inspection |
| R-072 | SHOULD | inspection: sources.yml warn_after 1 h, error_after 6 h; Makefile freshness | verified by inspection |
| R-073 | MUST | tests/test_eval_reconstruction.py | passed |
| R-074 | MUST | transform/tests/assert_twelve_villains_seeded.sql | passed |
| R-075 | MUST | tests/test_console_api.py | passed |
| R-076 | MUST | tests/test_console_api.py:test_live_sessions_are_capped_finished_ones_going_first<br>tests/test_console_api.py:test_evicting_batbot_pending_session_finishes_as_stalled | passed |
| R-077 | MUST | tests/test_e2e.py<br>docs/exercises.md | passed |
| R-078 | MUST | tests/test_scaffolding.py:test_readme_images_exist | passed |
| R-079 | MUST | inspection: doc fixes in 123a3be; grep finds no forbidden claim | verified by inspection |

## Trim results

44 findings in TRIM-REPORT.md: 42 applied, 2 declined, 0 blocked, 0 deferred, 0 unknown. There are no earlier TRIM-REPORT-*.md files. T-004 was blocked
once on a test line the report had not listed, then applied after approval (L-014).

| Finding | Title | Result | Commit or reason |
|---|---|---|---|
| T-001 | TriageResult carries fields and checks nothing reads | applied | d0a4720 |
| T-002 | Re-exports in session.py for "older importers" | applied | d0a4720 |
| T-003 | drive_honeypot is a test-only wrapper | applied | d0a4720 |
| T-004 | Unknown-kind fallback in the landed schema | applied | 7a7ab58 |
| T-005 | Four dbt vars with one value each, for data-test thresholds | applied | da3eeca |
| T-006 | autopilot_choice is a one-call static method | applied | da3eeca |
| T-007 | schema_drift_active is a test-only property | applied | 0207335 |
| T-008 | SIMULATOR_TOKENS (SPEC to_delete) | applied | 0207335 |
| T-009 | SessionTracker.eviction_multiple has one production value | applied | 0207335 |
| T-010 | landing_check._read takes a connection it never uses | applied | db781bc |
| T-011 | Six .gitkeep placeholders (SPEC to_delete) | applied | db781bc |
| TT-001 | drive_honeypot test exercises a test-only wrapper | applied | d0a4720 |
| TT-002 | required-fields contract test | applied | d0a4720 |
| TT-003 | missing-fields warning test | applied | d0a4720 |
| TT-004 | unknown-kind schema test | applied | 7a7ab58 |
| TT-005 | Private parse helpers tested directly | applied | 6546cc2 |
| TT-006 | Private header parser tested directly | applied | 6546cc2 |
| TT-007 | EXTRACTION_VERSION existence test | applied | 6546cc2 |
| TT-008 | Debug delay default test | applied | 6546cc2 |
| TT-009 | Constant-subset sanity test | applied | bba7538 |
| TT-010 | schema_drift_active asserts | applied | 0207335 |
| TT-011 | Honeypot session gap variations | applied | bba7538 |
| TT-012 | Probability and detection variations | applied | bba7538 |
| TT-013 | Matcher variations | applied | bba7538 |
| TT-014 | Baseline discriminator and technique-rule variations | applied | 23f1c8f |
| TT-015 | Synthetic-manifest checker cases | applied | 23f1c8f |
| TT-016 | Consumer quarantine variants | applied | 23f1c8f |
| TT-017 | Signature variations | applied | 23f1c8f |
| TT-018 | Counterstrike line variations | applied | 8e9b002 |
| TT-019 | Behavior-profile variations | applied | 8e9b002 |
| TT-020 | Identity variations | applied | 8e9b002 |
| TT-021 | Killer Croc stall asserted three times | applied | 8e9b002 |
| TT-022 | partition_key duplicates the loop-level partition test | applied | 538424d |
| TT-023 | "Unknown event kind" test lands a known kind | applied | 538424d |
| TT-024 | Em-dash guard | declined | declined at approval (L-001); the guard stays |
| TC-001 | StageMachine._emit does four jobs in about 100 lines | applied | 96de4de |
| TC-002 | build_session_context is 133 lines | declined | declined at approval (L-001) |
| TC-003 | landing_check.report is 171 lines | applied | f3c267d |
| TC-004 | pathology_check.report is 149 lines | applied | 6956de6 |
| TC-005 | run_finale_pipeline is 97 lines, nested 4 deep | applied | 96de4de |
| TC-006 | run_triage and triage_console_session repeat the per-session order logic | applied | 5d3520a |
| TC-007 | Console attempt endpoint is 80 lines | applied | 5d3520a |
| TC-008 | Kafka producer config and delivery callback repeated | applied | 5d3520a |
| TC-009 | render_svg is 93 lines | applied | 5d3520a |

Questions from the report's UNKNOWN items:

| Item | Decision | Commit |
|---|---|---|
| U-001 separability extras | kept, added to R-068 (L-050) | 1817dc8 |
| U-002 EXTRACTION_VERSION | deleted (L-051) | 52e8cc4 |
| U-003 swallowed Gemini error | shown in the status line and finale reason (L-052) | 43fabb6 |
| U-004 test names | unchanged; SPEC evidence is the trace (L-053) | none |
| U-005 test ratio | accepted as a deviation (L-054) | none |

The doc drift in report section 4 is fixed in 123a3be (L-049). The CLAUDE.md fixes are local only,
because the file is gitignored.

## Not touched, and why

- TT-024, the em-dash guard: declined, stays.
- TC-002, `build_session_context` (133 lines): declined, with no reason recorded. The report
  rates a split medium risk, because prompt v1 must receive exactly the input it was measured on.
- U-004, test names: no rename.
- `fct_stage_progression`: listed in docs/02 but no requirement names it. It is a promotion
  candidate, not a removal.
- The consumer's skip of Kafka error messages: tested behaviour that no requirement states.
- The speculative injection patterns (`union select`, `' or 1=1`, `<script`): kept by DEC-5.
- The unbuilt requirements (R-076, R-077, R-078, R-061, and the tests for R-005, R-043, R-044 and
  R-063): the trim adds no behaviour. They wait for a separate session.

## Follow-up results

19 items in docs/followup/FOLLOWUP-PLAN.md: 19 applied, 0 rejected, 0 routed to 2a, 0 blocked, 0 deferred (plus 1 Noticed proposal L-092 applied during close-out).

| Item | Title | Disposition | Result | Commit or reason |
|---|---|---|---|---|
| FU-001 | Keep README Track C and Airflow non-goal mentions as written | hygiene | applied | 4078bb8 (L-070) |
| FU-002 | Record live-stack verification status after trim merge | hygiene | applied | a025724 (L-071) |
| FU-003 | Remove deleted trim components from SPEC.md | spec | applied | 230948d (L-072) |
| FU-004 | Add unit-test evidence to R-068 in SPEC.md | spec | applied | 230948d (L-072) |
| FU-005 | Promote `fct_stage_progression` mart into SPEC.md (R-037) | spec | applied | 230948d (L-072) |
| FU-006 | Promote consumer skip of Kafka error messages into SPEC.md (R-024) | spec | applied | 230948d (L-072) |
| FU-007 | Update stale pytest count in local `CLAUDE.md` | doc | applied | a025724 (L-073, local gitignored) |
| FU-008 | Resolve broken README embeds for missing screenshots | doc | applied | 789fb4b (L-091, resolved via FU-018) |
| FU-009 | Split repair-retry helper out of `triage_session` | cleanup | applied | 52f2bed (L-074) |
| FU-010 | Exercise both clamp bounds in probability test (R-011) | small_fix | applied | 25536d0 (L-075, L-076) |
| FU-011 | Add tests for the three untested baseline hard rules (R-049) | small_fix | applied | 2693ddb (L-077, L-078) |
| FU-012 | Reword counterstrike line 9 to describe a system shutdown (R-061) | small_fix | applied | c72a77d (L-079, L-080) |
| FU-013 | Initialize all 12 pathology counts in `pathology_check` (R-068) | small_fix | applied | e6b9e1c (L-081, L-082) |
| FU-014 | Add observable tests for `run_triage` batch orchestration (R-047) | small_fix | applied | d08e2d4 (L-083, L-084) |
| FU-015 | Specify and test visible LLM failure reasons (R-047, R-059) | small_fix | applied | 2db4a40 (L-085, L-086) |
| FU-016 | Finish evicted unfinished console sessions as stalled (R-076) | small_fix | applied | d589dda (L-093, L-094) |
| FU-017 | Build missing T2 acceptance tests for R-005, R-043, R-044, R-063 | small_fix | applied | 996a7a9 (L-087, L-088) |
| FU-018 | Capture missing README screenshots and add image-existence test (R-078) | small_fix | applied | 789fb4b (L-089, L-090) |
| FU-019 | Build end-to-end `make e2e` smoke target and manual browser checklist (R-077) | small_fix (user override of route_to_2a) | applied | 7ea7799 (L-095, L-096) |

## Open items

None. All 19 items from docs/followup/FOLLOWUP-PLAN.md (13 open proposals, 2 promotion candidates, 3 doc-drift items, 1 operational question) and Noticed proposal L-092 have been resolved and closed.

Operational note: run `make dev-reset` if you want to clear accumulated local repeated-seed runs in gitignored `data/raw/` before running `make transform` or `make e2e`.

## Gate report

<gate_report stage="close_out" date="2026-12-15">
  <check n="1" result="pass">CI steps green at 7ea7799: ruff check/format (118 files), sqlfluff, dbt build over committed sample (PASS=110: 4 seeds, 35 models, 71 tests), pytest 433 passed.</check>
  <check n="2" result="pass">All 79 active requirements verified at T2 depth: 74 by passing tests and 5 by inspection; 0 open or partial gaps remain.</check>
  <check n="3" result="pass">Baseline column preserved from 88d2ffd; Final column refreshed at 7ea7799 (Source 12840, Tests 6693, Ratio 52.1%, Files 225, Deps 15 runtime / 5 dev).</check>
  <check n="4" result="pass">All 19 items in FOLLOWUP-PLAN.md (FU-001..FU-019) plus L-092 have Follow-up results rows and matching ENGINEERING_LOG.md entries (L-070..L-098).</check>
  <check n="5" result="pass">Open items cleared; 0 deferred, 0 routed, and 0 open proposals remain in ENGINEERING_LOG.md.</check>
  <check n="6" result="pass">Only Status lines changed on past ENGINEERING_LOG.md entries (L-004..L-008, L-055..L-062, L-066, L-092); all new events appended.</check>
  <check n="7" result="fixed">README.md updated for R-076 (FU-016) and L-092 (obsolete screenshot capture instructions removed); both screenshots committed and tested.</check>
  <summary>Stage 6 follow-up closed out at SPEC v1.11 (T2). All 19 items from FOLLOWUP-PLAN.md (plus Noticed L-092) were applied across commits 4078bb8..7ea7799. Active requirement coverage rose from 64 test / 5 inspection / 1 partial / 9 open to 74 test / 5 inspection / 0 open. Full suite passes at HEAD (pytest 433 passed, sample dbt build 110/110, ruff and sqlfluff clean).</summary>
</gate_report>
