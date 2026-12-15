# Close-out: Batcave_IDS

Date: 2026-12-14
SPEC version: 1.0
Tier: T2

## Baseline vs final

Baseline is 88d2ffd (docs/trim/BASELINE.md). Final is 278db69 plus the close-out changes, which
touch only README.md and docs/. Both ran the CI steps on a fresh copy with the committed sample
partition only, and both were counted the same way.

| Measure | Baseline | Final |
|---|---|---|
| pytest | 403 passed, 0 failed, 0 skipped, 10 warnings | 394 passed, 0 failed, 0 skipped, 10 warnings |
| dbt build | PASS=98, WARN=0, ERROR=0, SKIP=0 | PASS=98, WARN=0, ERROR=0, SKIP=0 |
| dbt build contents | 4 seeds, 35 table models, 59 data tests | 4 seeds, 35 table models, 59 data tests |
| ruff check, ruff format --check | clean | clean |
| sqlfluff lint models | clean | clean |
| Runtime | about 51 s | about 47 s |
| Coverage | not measured | not measured |
| Source lines | 12520 | 12581 |
| Source: Python, console SPA, dbt | 8867, 1093, 2560 | 8929, 1093, 2559 |
| Test lines | 6362 | 6051 |
| Tests: Python, dbt SQL | 5755, 607 | 5440, 611 |
| Test-to-implementation ratio | 50.8% | 48.1% |
| Files | 218 | 215 before this document |
| Dependencies | 15 runtime, 5 dev | 15 runtime, 5 dev |
| Deepest call chain | 6 project functions | 8 project functions |
| Deepest inheritance | 2 levels | 2 levels |

Source lines grew by 61. The removal findings took out about 72 lines, the function splits added
about 127, and U-002, U-003 and doc comments account for the rest. The longer call chain comes from
the same splits: console attempt endpoint, `start_finale`, `run_finale_pipeline`,
`_score_and_attribute`, `triage_console_session`, `write_session_llm`, `triage_session`,
`llm._call`.

The ratio is over the 35% cap and is recorded as a deviation (L-054).

## Requirement coverage

79 active requirements: 64 verified by passing tests, 5 by inspection, 1 partly, 9 open. On 2026-12-14 the user chose to
close out with the open and partial ones as listed.

| R-ID | Priority | Verified by | Result |
|---|---|---|---|
| R-001 | MUST | tests/test_honeypot_routing.py:test_absurd_http_methods_are_answered_not_405<br>tests/test_honeypot_wire.py | passed |
| R-002 | MUST | tests/test_honeypot_routing.py:test_route_status_codes<br>tests/test_honeypot_routing.py:test_knightfall_leaks_header_despite_403 | passed |
| R-003 | MUST | tests/test_honeypot_session.py:test_a_known_cookie_continues_its_session_only_within_the_gap<br>tests/test_honeypot_routing.py:test_cookie_carries_session_across_rotated_identity | passed |
| R-004 | MUST | tests/test_honeypot_routing.py:test_healthz_does_not_set_a_session_cookie | passed |
| R-005 | MUST | none | open gap: flag on/off test not built (port binding has a test) |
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
| R-024 | MUST | tests/test_consumer_loop.py:test_undeserializable_is_quarantined_and_the_loop_continues<br>tests/test_consumer_writer.py:test_quarantine_is_idempotent_on_replay | passed |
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
| R-037 | MUST | transform/tests/assert_stage_monotonic.sql | passed |
| R-038 | MUST | transform/tests/assert_threat_score_bounds.sql | passed |
| R-039 | MUST | tests/test_no_ground_truth_leakage.py:test_no_triage_input_model_descends_from_ground_truth | passed |
| R-040 | MUST | transform/tests/assert_no_attempt_id_in_triage_input.sql<br>tests/test_dbt_guard_tests.py | passed |
| R-041 | MUST | transform/tests/assert_probability_calibration.sql<br>transform/tests/assert_no_future_timestamps.sql | passed |
| R-042 | MUST | tests/test_dbt_empty_relations.py:test_empty_relation_is_valid_sql_and_returns_no_rows | passed |
| R-043 | MUST | none | open gap: 19-row pytest not built |
| R-044 | MUST | none | open gap: dbt schema tests not built |
| R-045 | MUST | tests/test_eval_snapshot.py<br>tests/test_eval_reconstruction.py | passed |
| R-046 | MUST | inspection: transform/dbt_project.yml sets table materialization, transform/profiles.yml sets TimeZone UTC | verified by inspection |
| R-047 | MUST | tests/test_triage_store.py | passed |
| R-048 | MUST | tests/test_triage_store.py<br>tests/test_triage_console_triage.py:test_re_triaging_the_same_session_overwrites_rather_than_duplicates | passed |
| R-049 | MUST | tests/test_triage_baseline.py:test_hard_discriminator_overrides_nearest_centroid | passed |
| R-050 | MUST | tests/test_triage_baseline.py:test_a_technique_is_predicted_only_from_its_own_evidence | passed |
| R-051 | MUST | tests/test_triage_context.py:test_path_sequence_truncates_at_forty_keeping_first_and_last_twenty | passed |
| R-052 | MUST | tests/test_triage_llm.py:test_triage_session_never_raises_on_transport_failure | passed |
| R-053 | MUST | tests/test_triage_llm.py:test_validate_flags_an_unknown_villain_but_keeps_the_value<br>tests/test_dbt_villain_names.py | passed |
| R-054 | MUST | tests/test_triage_prompt.py:test_observability_is_never_leaked<br>tests/test_triage_prompt.py:test_missing_signature_note_raises_rather_than_silently_omitting | passed |
| R-055 | MUST | tests/test_eval_snapshot.py<br>tests/test_eval_reconstruction.py | passed |
| R-056 | MUST | tests/test_console_api.py:test_list_villains_returns_all_twelve_with_live_gating<br>tests/test_console_api.py:test_create_session_rejects_unknown_villain | passed |
| R-057 | MUST | tests/test_console_api.py:test_attempt_rejects_a_technique_not_offered_this_stage<br>tests/test_console_api.py:test_clearing_stage_four_delivers_the_bat_bot_instead_of_finishing | passed |
| R-058 | MUST | tests/test_console_batbot.py:test_always_engaged_input_terminates_at_exactly_five_turns<br>tests/test_console_api.py | passed |
| R-059 | MUST | tests/test_console_finale.py:test_concurrent_finales_never_run_the_warehouse_phases_at_once<br>tests/test_triage_console_triage.py:test_refuses_a_headless_session | passed |
| R-060 | MUST | tests/test_console_api.py:test_a_played_session_reaches_a_terminal_state_and_finishes_exactly_once | passed |
| R-061 | MUST | tests/test_console_counterstrike.py:test_build_script_reads_out_the_prediction | open gap: line 9 not reworded to describe a shutdown |
| R-062 | MUST | none | open gap: relies on the R-077 smoke and checklist, not built |
| R-063 | MUST | none | open gap: scaffolding test not built |
| R-064 | SHOULD | tests/test_dashboard.py:test_dashboard_renders_all_seven_panels | passed |
| R-065 | SHOULD | tests/test_orchestration_fingerprint.py | passed |
| R-066 | SHOULD | transform/tests/assert_no_user_text_in_sample.sql | passed |
| R-067 | SHOULD | tests/test_consumer_landing_check.py:test_replayed_duplicate_and_twoface_duplicate_are_counted_separately | passed |
| R-068 | SHOULD | tests/test_simulator_separability.py, tests/test_simulator_pathology_check.py (not listed in SPEC, see L-062) | partly verified: live make targets not run |
| R-069 | MUST | tests/test_scaffolding.py:test_makefile_creates_topic_with_three_partitions | passed |
| R-070 | MUST | inspection: Makefile transform runs ensure_table, dbt deps, dbt build | verified by inspection |
| R-071 | MUST | inspection: .github/workflows/batcave-ids.yml has each listed step | verified by inspection |
| R-072 | SHOULD | inspection: sources.yml warn_after 1 h, error_after 6 h; Makefile freshness | verified by inspection |
| R-073 | MUST | tests/test_eval_reconstruction.py | passed |
| R-074 | MUST | transform/tests/assert_twelve_villains_seeded.sql | passed |
| R-075 | MUST | tests/test_console_api.py | passed |
| R-076 | MUST | none | open gap: not built |
| R-077 | MUST | none | open gap: not built |
| R-078 | MUST | none | open gap: two README images missing |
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

## Open items

Open proposals in docs/ENGINEERING_LOG.md:

| Entry | Proposal |
|---|---|
| L-004 | Finish evicted sessions as stalled (R-076) |
| L-005 | End-to-end smoke target (R-077) |
| L-006 | README images (R-078) |
| L-007 | Missing requirement tests (R-005, R-043, R-044, R-063) |
| L-008 | Counterstrike line 9 wording (R-061) |
| L-055 | The pathology check can report a false PASS (R-068) |
| L-056 | Three hard rules are untested (R-049) |
| L-057 | The clamp test never reaches a bound (R-011) |
| L-058 | run_triage has no test (R-047) |
| L-059 | The LLM failure reason is not in SPEC (R-050, R-059) |
| L-060 | triage_session is 79 lines |
| L-061 | SPEC's component list names removed code |
| L-062 | R-068 lists no test evidence for the pathology report |
| L-063 | README wording on the assistant endpoint. The close-out README update made this change; the entry stays open until the user sets its status. |

Promotion candidates: `fct_stage_progression` (R-037 or R-044), and the consumer's skip of Kafka
error messages. The third one in the report, the separability options, is now in R-068.

Doc drift left:

- README.md embeds docs/images/dagster-lineage.png and docs/images/redpanda-lag.png, which do not
  exist (R-078).
- README.md names Track C and Airflow, which SPEC lists as non-goals. The text is the author's, says
  they are planned and not built, and was left as written.
- The local CLAUDE.md still says pytest 403 under CURRENT POSITION.

Not verified: nothing ran against the live stack, so `make dev-up`, `attack`, `console`,
`dashboard`, `dagster` and the harness targets were not run. The honeypot image was not built. Run
`make dev-up` and one console finale before merging.

## Gate report

<gate_report stage="close_out" date="2026-12-14">
  <check n="1" result="pass">CI steps green: ruff, sqlfluff, dbt compile, dbt build 98/98, pytest 394 passed.</check>
  <check n="2" result="waived">9 open and 1 partly verified; the user chose to close out. None of pass, fixed or na would be accurate.</check>
  <check n="3" result="pass">Same steps and same line-count method as BASELINE.md.</check>
  <check n="4" result="pass">All 44 findings have a result; all 42 applied ones appear in a CHANGE entry.</check>
  <check n="5" result="pass">TT-024 and TC-002 are listed under Not touched.</check>
  <check n="6" result="pass">git log shows no deleted line in ENGINEERING_LOG.md since 2a0a25e.</check>
  <check n="7" result="fixed">README updated. Left as written: the two missing images (R-078) and the Track C mentions, which say it is not built.</check>
  <summary>SPEC 1.0 closed out at T2. 42 of 44 findings applied, 2 declined, all five questions decided. 64 requirements pass by test and 5 by inspection. Open: R-005, R-043, R-044, R-061, R-062, R-063, R-076, R-077, R-078; R-068 is partly verified. Source lines 12520 to 12581, test lines 6362 to 6051, ratio 50.8% to 48.1%. The live stack was not run.</summary>
</gate_report>
