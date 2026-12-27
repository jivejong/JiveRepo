# Close-out: Force_Balance_Pipeline

Date: 2026-12-26
SPEC version: 1.0
Tier: T2

## Baseline vs final

Measured using the identical `docs/trim/BASELINE.md` rule (`git ls-files .` inside `Force_Balance_Pipeline/`, excluding `docs/`, counting `.py`, `.js`, `.jsx`, `.sql`, `.ps1`, `.sh`, and `warehouse/dbt/models/**` `*unit_tests*.yml`, with the same test-path classification). Baseline HEAD: `7fd9ec55` (`docs/trim/BASELINE.md`). Final code HEAD: `8cbdeefe` (before adding `docs/CLOSE-OUT.md`).

| Measure | Baseline (`7fd9ec55`) | Final (`8cbdeefe`) | Delta |
| --- | ---: | ---: | ---: |
| Tests passed | 2,505 | 2,415 | -90 |
| Tests failed | 0 | 0 | 0 |
| Tests skipped | 1 | 0 | -1 |
| `check-dbt` manifest check | pass (`12 models, 5 seeds, 121 tests, 81 unit_tests, 2 sources`) | pass (`10 models, 4 seeds, 115 tests, 81 unit_tests, 2 sources`) | -2 models, -1 seed, -6 tests (Phase 0 deleted) |
| Suite runtime (sequential wall-clock sum) | 349.53 s | 345.51 s | -4.02 s |
| Coverage | Not measured (`coverage.py` / JS coverage not installed) | Not measured (`coverage.py` / JS coverage not installed) | unchanged |
| Source lines | 21,775 | 19,461 | -2,314 (-10.6%) |
| Source files | 163 | 153 | -10 |
| Test lines | 30,137 | 29,807 | -330 (-1.1%) |
| Test files | 140 | 137 | -3 |
| Test-to-implementation ratio | 138.4% (`30,137 / 21,775`) | 153.2% (`29,807 / 19,461`) | +14.8 pp |
| Tracked files (`Force_Balance_Pipeline/`) | 424 (`163` source, `140` test, `121` other) | 411 (`153` source, `137` test, `121` other; `412` with `docs/CLOSE-OUT.md`) | -13 (-12 with close-out) |
| Direct dependencies | 9 (`7` runtime, `2` dev) | 9 (`7` runtime, `2` dev) | 0 |
| Deepest inheritance chain (production Python) | depth 3 | depth 3 | 0 |
| Deepest intra-module call chain (production Python) | depth 6 | depth 6 | 0 |

### Per-suite breakdown

| Suite | Baseline (pass / fail / skip, wall s) | Final (pass / fail / skip, wall s) |
| --- | --- | --- |
| `test-agent` | 585 / 0 / 0 (`1.99 s`) | 584 / 0 / 0 (`2.87 s`, unittest `2.52 s`) |
| `test-edge` | 552 / 0 / 1 (`212.72 s`) | 548 / 0 / 0 (`204.48 s`, unittest `203.98 s`) |
| `test-ingest` | 401 / 0 / 0 (`21.90 s`) | 355 / 0 / 0 (`20.67 s`, unittest `20.26 s`) |
| `test-intake` | 384 / 0 / 0 (`7.18 s`) | 327 / 0 / 0 (`7.50 s`, unittest `7.13 s`) |
| `test-scripts` | 23 / 0 / 0 (`1.68 s`) | 34 / 0 / 0 (`4.27 s`, unittest `3.94 s`) |
| `test-serving` | 234 / 0 / 0 (`77.25 s`) | 238 / 0 / 0 (`93.20 s`, unittest `92.72 s`) |
| `test-node` | 205 / 0 / 0 (`0.25 s`) | 205 / 0 / 0 (`0.31 s`, node `0.23 s`) |
| `test-dashboard` | 49 / 0 / 0 (`1.34 s` combined JS) | 52 / 0 / 0 (`2.15 s` build + test, node `0.18 s`) |
| `pester` | 72 / 0 / 0 (`4.67 s`) | 72 / 0 / 0 (`3.93 s`) |
| `check-dbt` | pass (`18.61 s`) | pass (`6.13 s`) |

Notes on baseline-vs-final deltas:

- Passed tests dropped by 90 because orphan suites for deleted Phase 0/2/4/5 scripts and dead helpers were removed (`T-001`–`T-025`), partially offset by new `R-xxx` tests added in `S-004`–`S-014`.
- Skipped tests dropped from 1 to 0 when `S-010` (`R-068`) untracked `sensitive-strings.txt` and pointed `MachineIdGuardTests` at the local untracked file.
- Test-to-implementation ratio rose from 138.4% to 153.2% (above the 35% B12 cap) because trim removed 2,314 net source lines while `S-004`–`S-014` added `R-xxx` acceptance tests. Per B12, `ACCEPTANCE` tests are not deleted on ratio alone; test depth matches T2.
- Final production Python depth-3 inheritance chains: `agent/dbsql.py` (`StatementFailed`/`TransientHTTPError`/`StatementTimeout`/`ResultTooLarge -> StatementError -> Exception`), `agent/gemini.py` (`GeminiTransient`/`GeminiPermanent -> GeminiUnavailable -> Exception`), `serving/statements.py` (`StatementCap`/`SchemaMismatch`/`NotReadOnly -> StatementError -> Exception`), `intake/intake_server.py` (`Handler -> IntakeHandler -> BaseHTTPRequestHandler`), `serving/server.py` (`Handler -> DashboardHandler -> BaseHTTPRequestHandler`).
- Final production Python depth-6 intra-module call chains: `ingest/bridge/bridge.py` (`main -> run -> _configure_mqtt_client -> apply_mqtt_credentials -> mqtt_credentials -> read_mqtt_env_file`), `scripts/enrich_planets.py` (`main -> _run_from_response -> evaluate -> enforce_sigma_rows -> passthrough -> numeric_or_blank`), `serving/pull.py` (`run_pulls -> _read_source -> _read_over_the_cap -> _read_retention_pages -> build_select -> _select`).

## Requirement coverage

All 78 active `SPEC.md` v1.0 requirements (`71` must, `7` should; `R-070`–`R-076` are unused because those audit entries are in `non_goals`). For `R-028`–`R-037`, dbt unit/singular tests execute against Databricks when live and are parsed and manifest-pinned offline by `check-dbt` (`10 models, 4 seeds, 115 tests, 81 unit_tests, 2 sources`), paired with offline Python parity/lineage suites where noted.

| R-ID | Priority | Verification | Result |
| --- | --- | --- | --- |
| R-001 | must | `edge/tests/test_probe_runtime.py:SteadyStateTests` | pass |
| R-002 | must | `edge/tests/test_probe_runtime.py:ClockGateTests` | pass |
| R-003 | must | `edge/tests/test_probe_runtime.py:WriteAheadTests` | pass |
| R-004 | must | `edge/tests/test_probe_runtime.py:OverflowTests` | pass |
| R-005 | must | `edge/tests/test_probe_modes.py:TransitionTests` | pass |
| R-006 | must | `edge/tests/test_probe_outage.py:DrainInBatchesOfFiveHundredTests` | pass |
| R-007 | must | `edge/tests/test_probe_runtime.py:StealthTests` | pass |
| R-008 | should | `edge/tests/test_probe_modes.py:ScheduleTests` | pass |
| R-009 | must | `edge/tests/test_probe_faults.py:RateTests` | pass |
| R-010 | must | `edge/tests/test_probe_control.py:InjectTests` | pass |
| R-011 | must | `edge/tests/test_probe_tools.py:ProbeCtlValidationTests` | pass |
| R-012 | must | `edge/tests/test_walk.py:CalibrationTests` | pass |
| R-013 | must | `edge/tests/test_backfill_window.py:GuardTests` | pass |
| R-014 | must | `edge/tests/test_infra_phase3.py:DeployScriptTests` | pass |
| R-015 | must | `edge/tests/test_infra_phase3.py:AclTests` | pass |
| R-016 | must | `ingest/tests/test_batching.py:StructureTests` | pass |
| R-017 | must | `ingest/tests/test_batching.py:CompleteScanTests`, `ingest/tests/test_bridge_ack.py:ValveTests` | pass |
| R-018 | must | `ingest/tests/test_upload.py:ConflictTests` | pass |
| R-019 | must | `ingest/tests/test_bridge_ack.py:AckAfterSafeTests` | pass |
| R-020 | must | `ingest/tests/test_bridge_ack.py:test_r020_lasting_upload_failure_dead_letters_and_acknowledges` | pass |
| R-021 | must | `ingest/tests/test_bridge_resilience.py:SingleInstanceTests` | pass |
| R-022 | must | `ingest/tests/test_bridge_resilience.py:StartupTests` | pass |
| R-023 | should | `ingest/tests/test_monitor.py:SignalRuleTests` | pass |
| R-024 | must | `ingest/tests/test_cli.py` (`DATABRICKS_TOKEN` refusal tests) | pass |
| R-025 | must | `ingest/tests/test_notebook.py:NotebookContentTests` | pass |
| R-026 | must | `scripts/tests/test_ops_invariants.py:test_r026_job1_cadence_and_task_order` | pass |
| R-027 | must | `scripts/tests/test_ops_invariants.py:test_r027_job2_daily_baseline_rebuild` | pass |
| R-028 | must | `warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_report_reject_precedence_first_match_wins` (`check-dbt` parse + manifest) | pass |
| R-029 | must | `warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_force_report_duplicate_event_id_earliest_arrival_wins` (`check-dbt` parse + manifest) | pass |
| R-030 | must | `warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_is_replayed_1799_1800_1801_boundary` (`check-dbt` parse + manifest) | pass |
| R-031 | must | `edge/tests/test_dbt_lineage.py:BaselineIsProbeOnlyTests`, `warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_force_report_description_is_verbatim` (`check-dbt`) | pass |
| R-032 | must | `warehouse/dbt/tests/assert_baseline_probe_only.sql` (`check-dbt` parse + manifest), `edge/tests/test_dbt_lineage.py:BaselineIsProbeOnlyTests` | pass |
| R-033 | must | `edge/tests/test_dbt_doc_parity.py:ImbalanceScoreMacroParityTests`, `warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_imbalance_score_full_row` (`check-dbt`) | pass |
| R-034 | must | `edge/tests/test_dbt_doc_parity.py:ClassifySignatureMacroParityTests` | pass |
| R-035 | must | `warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_disturbance_two_sustained_scans_fire` (`check-dbt` parse + manifest) | pass |
| R-036 | must | `warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_disturbance_report_fires_alone` (`check-dbt` parse + manifest) | pass |
| R-037 | must | `warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_incremental_scores_a_late_report_by_arrival_not_by_event_time` (`check-dbt` parse + manifest) | pass |
| R-038 | must | `edge/tests/test_dbt_lineage.py:test_r038_source_health_reports_latest_probe_mode_completeness_and_null_buffer_depth` | pass |
| R-039 | must | `agent/tests/test_run.py:PollGate`, `infra/desktop/register-agent-task.Tests.ps1` | pass |
| R-040 | must | `agent/tests/test_run.py:HumanFirst` | pass |
| R-041 | must | `agent/tests/test_queries.py:WriteDecision` | pass |
| R-042 | must | `agent/tests/test_constraints.py:Order` | pass |
| R-043 | must | `agent/tests/test_constraints.py:ForcedStandDown` | pass |
| R-044 | must | `agent/tests/test_loop.py:Budgets` | pass |
| R-045 | must | `agent/tests/test_distance.py:PartyEta` | pass |
| R-046 | must | `agent/tests/test_eval.py:Status`, `agent/tests/test_eval.py:test_r046_latest_eval_results_record_24_of_24_passed_and_zero_flaky` (live 24/24 eval `L-062`) | pass |
| R-047 | should | `agent/tests/test_run.py:Pings` | pass |
| R-048 | must | `intake/tests/test_server_http.py:BrowserSafetyTests` | pass |
| R-049 | must | `intake/tests/test_inference.py:ClampTests` | pass |
| R-050 | must | `intake/tests/test_server_service.py:ErrorMappingTests` | pass |
| R-051 | must | `intake/tests/test_server_service.py:IdempotencyTests` | pass |
| R-052 | must | `intake/tests/test_server_service.py:CapTests` | pass |
| R-053 | should | `intake/web/tests/queue.test.js` (retry/24h window tests) | pass |
| R-054 | must | `serving/tests/test_publish.py:Skips` | pass |
| R-055 | must | `serving/tests/test_pull.py:Atomicity` | pass |
| R-056 | should | `serving/tests/test_pull.py:Retention` | pass |
| R-057 | should | `serving/tests/test_pull.py:OverTheCap` | pass |
| R-058 | must | `serving/tests/test_statements.py:StatementCap` | pass |
| R-059 | must | `serving/tests/test_server.py:Guards`, `serving/tests/test_deploy_api.py:test_r059_r060_early_rejected_posts_return_403_without_reset` | pass |
| R-060 | must | `serving/tests/test_deploy.py:ConstraintLayer`, `serving/tests/test_deploy_api.py:test_r059_r060_early_rejected_posts_return_403_without_reset` | pass |
| R-061 | must | `serving/tests/test_deploy_api.py:Enabled` | pass |
| R-062 | should | `serving/tests/test_views.py:Incidents` | pass |
| R-063 | must | `dashboard/tests/lib.test.js` (`poll` backoff/cap test) | pass |
| R-064 | must | `scripts/tests/test_demo.py:Isolation`, `scripts/tests/test_demo_backend.py` | pass |
| R-065 | must | `scripts/tests/test_enrich_cli.py:EnrichCliR065Tests` | pass |
| R-066 | must | `infra/desktop/register-{agent,bridge,serve}-task.Tests.ps1` | pass |
| R-067 | must | `ingest/tests/test_files_api.py:UserAgentTests`, `scripts/tests/test_http_path.py` | pass |
| R-068 | must | `edge/tests/test_no_sensitive_addresses.py:MachineIdGuardTests`, `R068GuardTests` | pass |
| R-069 | must | `scripts/tests/test_ops_invariants.py:test_r069_ci_and_docs_workflows_cover_offline_jobs_and_pages` | pass |
| R-077 | must | `scripts/tests/test_ops_invariants.py:test_r077_r078_live_runbook_exists_is_linked_and_ordered` | pass |
| R-078 | must | `scripts/tests/test_ops_invariants.py:test_r077_r078_live_runbook_exists_is_linked_and_ordered` | pass |
| R-079 | must | `scripts/tests/test_ops_invariants.py:test_r079_jobs_are_paused_by_default` | pass |
| R-080 | must | `scripts/tests/test_ops_invariants.py:test_r080_docs_match_observed_behavior_and_exclude_non_goals` | pass |
| R-081 | must | `serving/tests/test_deploy.py:ErrorPhases`, `serving/tests/test_deploy_api.py:test_r081_r082_post_deploy_returns_structured_status_and_phase`, `dashboard/tests/deploy.test.js` (`test_r081_*`) | pass |
| R-082 | must | `serving/tests/test_deploy.py:ErrorPhases`, `serving/tests/test_deploy_api.py:test_r081_r082_post_deploy_returns_structured_status_and_phase`, `dashboard/tests/deploy.test.js:test_r082_merge_result_unknown_is_labeled_as_service_error_not_constraint` | pass |
| R-083 | must | `agent/tests/test_run.py:test_r083_stops_retrying_after_three_permanent_error_cycles`, `test_r083_transient_errors_do_not_count_and_exhausted_incidents_do_not_starve_limit`, `agent/tests/test_seen.py:test_r083_permanent_error_entries_round_trip_and_keep_load_string_compatible` | pass |
| R-084 | must | `ingest/tests/test_bridge_ack.py:test_r084_deeply_nested_message_is_dead_lettered_acked_and_next_message_lands` | pass |
| R-085 | must | `agent/tests/test_run.py:test_r085_cli_rejects_limit_below_one_before_any_network_call` | pass |

## Trim results

73 total findings across `docs/trim/TRIM-REPORT-7a271c8.md` (54 findings: `T-001`–`T-025`, `TT-001`–`TT-018`, `TC-001`–`TC-011`) and `docs/trim/TRIM-REPORT.md` (19 findings: `T-026`–`T-033`, `TT-019`–`TT-024`, `TC-012`–`TC-016`): **66 applied, 7 deferred, 0 blocked, 0 unknown.**

| Finding | Report | Result | Commit / Reason |
| --- | --- | --- | --- |
| T-001 | `TRIM-REPORT-7a271c8.md` | applied | `7d8320bc` (`L-004`) |
| T-002 | `TRIM-REPORT-7a271c8.md` | applied | `219143ec` (`L-005`) |
| T-003 | `TRIM-REPORT-7a271c8.md` | applied | `457bbbd4` (`L-006`) |
| T-004 | `TRIM-REPORT-7a271c8.md` | applied | `cb00c3d8` (`L-021`) |
| T-005 | `TRIM-REPORT-7a271c8.md` | applied | `48b7cc66` (`L-007`) |
| T-006 | `TRIM-REPORT-7a271c8.md` | applied | `aa0dc843` (`L-036`; unblocked via `L-034`) |
| T-007 | `TRIM-REPORT-7a271c8.md` | applied | `0ff6add0` (`L-022`) |
| T-008 | `TRIM-REPORT-7a271c8.md` | applied | `6fbf7bc9` (`L-008`) |
| T-009 | `TRIM-REPORT-7a271c8.md` | applied | `b1bad448` (`L-037`; unblocked via `L-034`) |
| T-010 | `TRIM-REPORT-7a271c8.md` | applied | `18ef6abb` (`L-009`) |
| T-011 | `TRIM-REPORT-7a271c8.md` | applied | `65034cfa` (`L-010`) |
| T-012 | `TRIM-REPORT-7a271c8.md` | applied | `c57e3d9f` (`L-023`) |
| T-013 | `TRIM-REPORT-7a271c8.md` | applied | `c590bfe9` (`L-011`) |
| T-014 | `TRIM-REPORT-7a271c8.md` | applied | `de30c780` (`L-012`) |
| T-015 | `TRIM-REPORT-7a271c8.md` | applied | `cb3de2d8` (`L-024`) |
| T-016 | `TRIM-REPORT-7a271c8.md` | applied | `a0873575` (`L-013`) |
| T-017 | `TRIM-REPORT-7a271c8.md` | applied | `0ba8313b` (`L-025`) |
| T-018 | `TRIM-REPORT-7a271c8.md` | applied | `2ac74e18` (`L-014`) |
| T-019 | `TRIM-REPORT-7a271c8.md` | applied | `e8cdb0dd` (`L-015`) |
| T-020 | `TRIM-REPORT-7a271c8.md` | applied | `0f83b5fa` (`L-016`) |
| T-021 | `TRIM-REPORT-7a271c8.md` | applied | `7db6413a` (`L-017`) |
| T-022 | `TRIM-REPORT-7a271c8.md` | applied | `f6ca0e20` (`L-018`) |
| T-023 | `TRIM-REPORT-7a271c8.md` | applied | `86c4c0d1` (`L-019`) |
| T-024 | `TRIM-REPORT-7a271c8.md` | applied | `7db6413a` (`L-017`) |
| T-025 | `TRIM-REPORT-7a271c8.md` | applied | `c9a04e93` (`L-020`) |
| T-026 | `TRIM-REPORT.md` | applied | `e1a8d620` (`L-064`) |
| T-027 | `TRIM-REPORT.md` | applied | `026825ff` (`L-065`) |
| T-028 | `TRIM-REPORT.md` | applied | `abb8db52` (`L-068`) |
| T-029 | `TRIM-REPORT.md` | applied | `5ec8edb4` (`L-066`) |
| T-030 | `TRIM-REPORT.md` | applied | `e238d134` (`L-067`) |
| T-031 | `TRIM-REPORT.md` | applied | `46ea6696` (`L-069`) |
| T-032 | `TRIM-REPORT.md` | applied | `bb619122` (`L-070`) |
| T-033 | `TRIM-REPORT.md` | applied | `4a0563cc` (`L-071`) |
| TT-001 | `TRIM-REPORT-7a271c8.md` | applied | `aa0dc843` (with `T-006`, `L-036`) |
| TT-002 | `TRIM-REPORT-7a271c8.md` | applied | `de30c780` (with `T-014`, `L-012`) |
| TT-003 | `TRIM-REPORT-7a271c8.md` | applied | `c57e3d9f` (with `T-012`, `L-023`) |
| TT-004 | `TRIM-REPORT-7a271c8.md` | applied | `c590bfe9` (with `T-013`, `L-011`) |
| TT-005 | `TRIM-REPORT-7a271c8.md` | applied | `65034cfa` (with `T-011`, `L-010`) |
| TT-006 | `TRIM-REPORT-7a271c8.md` | applied | `a0873575` (with `T-016`, `L-013`) |
| TT-007 | `TRIM-REPORT-7a271c8.md` | applied | `e8cdb0dd` (with `T-019`, `L-015`) |
| TT-008 | `TRIM-REPORT-7a271c8.md` | applied | `7d8320bc` (with `T-001`, `L-004`) |
| TT-009 | `TRIM-REPORT-7a271c8.md` | applied | `6fbf7bc9` (with `T-008`, `L-008`) |
| TT-010 | `TRIM-REPORT-7a271c8.md` | applied | `977d04e4` (`L-038`) |
| TT-011 | `TRIM-REPORT-7a271c8.md` | applied | `f8490052` (`L-039`) |
| TT-012 | `TRIM-REPORT-7a271c8.md` | applied | `b1d0cfe0` (`L-026`) |
| TT-013 | `TRIM-REPORT-7a271c8.md` | applied | `0ba8313b` (with `T-017`, `L-025`) |
| TT-014 | `TRIM-REPORT-7a271c8.md` | deferred | Not approved; superseded by `TT-024` after `S-004`–`S-014` |
| TT-015 | `TRIM-REPORT-7a271c8.md` | applied | `7db6413a` (with `T-021`, `L-017`) |
| TT-016 | `TRIM-REPORT-7a271c8.md` | applied | `86c4c0d1` (with `T-023`, `L-019`) |
| TT-017 | `TRIM-REPORT-7a271c8.md` | applied | `7db6413a` (with `T-024`, `L-017`) |
| TT-018 | `TRIM-REPORT-7a271c8.md` | applied | `c9a04e93` (with `T-025`, `L-020`) |
| TT-019 | `TRIM-REPORT.md` | applied | `5ec8edb4` (with `T-029`, `L-066`) |
| TT-020 | `TRIM-REPORT.md` | applied | `026825ff` (with `T-027`, `L-065`) |
| TT-021 | `TRIM-REPORT.md` | deferred | Not approved before close-out |
| TT-022 | `TRIM-REPORT.md` | deferred | Not approved before close-out |
| TT-023 | `TRIM-REPORT.md` | deferred | Not approved before close-out |
| TT-024 | `TRIM-REPORT.md` | deferred | Not approved before close-out; `ACCEPTANCE` tests kept per B12 |
| TC-001 | `TRIM-REPORT-7a271c8.md` | applied | `fc68c1a1` (`L-027`) |
| TC-002 | `TRIM-REPORT-7a271c8.md` | applied | `7d4ca696` (`L-040`) |
| TC-003 | `TRIM-REPORT-7a271c8.md` | applied | `b14bdb56` (`L-041`) |
| TC-004 | `TRIM-REPORT-7a271c8.md` | applied | `88431b9d` (`L-028`) |
| TC-005 | `TRIM-REPORT-7a271c8.md` | applied | `f5636b26` (`L-029`) |
| TC-006 | `TRIM-REPORT-7a271c8.md` | applied | `ee9df386` (`L-042`) |
| TC-007 | `TRIM-REPORT-7a271c8.md` | applied | `9f300945` (`L-043`) |
| TC-008 | `TRIM-REPORT-7a271c8.md` | applied | `3b8f44da` (`L-030`) |
| TC-009 | `TRIM-REPORT-7a271c8.md` | applied | `7c772fce` (`L-044`) |
| TC-010 | `TRIM-REPORT-7a271c8.md` | applied | `44767ec9` (`L-031`) |
| TC-011 | `TRIM-REPORT-7a271c8.md` | applied | `c95f45b8` (`L-032`; characterization `7a482fc9`) |
| TC-012 | `TRIM-REPORT.md` | applied | `0339f526` (`L-072`) |
| TC-013 | `TRIM-REPORT.md` | applied | `5bbece8b` (`L-073`) |
| TC-014 | `TRIM-REPORT.md` | deferred | Medium risk security-relevant SQL guard; not approved before close-out |
| TC-015 | `TRIM-REPORT.md` | deferred | Medium risk production agent cycle guard; not approved before close-out |
| TC-016 | `TRIM-REPORT.md` | applied | `5eed6723` (`L-074`) |

## Not touched, and why

### Unapplied findings

Zero unapplied `T-xxx` code findings remain (`33/33` applied). The 7 unapplied test and clarity findings were deferred when the user elected to close out:

- **`TT-014` (`TRIM-REPORT-7a271c8.md`) and `TT-024` (`TRIM-REPORT.md`):** Pre-SPEC test files (`125` of `137`) lack `R-xxx` naming and the test-to-source ratio (`153.2%`) exceeds the 35% B12 cap. Left untouched because the user did not approve bulk renaming and `ACCEPTANCE` tests are not deleted on ratio alone under B12.
- **`TT-021` (`serving/tests/test_deploy.py:146-166`):** Coupled `OneHttpPath` internal-wiring tests; deferred without approval before close-out.
- **`TT-022` (`serving/tests/test_logrotate.py:76-82`, `serving/tests/test_publish.py:239-247,355-360,379-386`):** Coupled internal-wiring mock assertions; deferred without approval before close-out.
- **`TT-023` (`edge/tests/test_probe_main.py:143-154`, `serving/tests/test_pull.py:263-270,331-334`):** Coupled internal-dispatch mock tests; deferred without approval before close-out.
- **`TC-014` (`serving/statements.py:41-71`):** Medium-risk flatten of `_scrub()` at the read-only SQL guard boundary (`R-058`); deferred without approval before close-out.
- **`TC-015` (`agent/run.py:352-413`):** Medium-risk split of `run_guarded()` covering lock teardown, debounce, and S4 `/fail` pings (`R-039`, `R-047`); deferred without approval before close-out.

### UNKNOWN items

None remaining. All five original `UNKNOWN` groups (`U-001`–`U-005` in `TRIM-REPORT-7a271c8.md`) were resolved by user instruction on 2026-12-26: the five deleted items became `T-021`–`T-025` (all applied), and the eleven kept files moved to `EVIDENCED` promotion candidates.

### Untraced or incidental code not flagged for deletion

- **`EVIDENCED` portfolio and operator files (`14` source files, `1,841` lines + `10` test files, `1,781` lines):**
  - README-linked outage proof SQL (`ingest/phase3_checkpoint.sql`, `ingest/phase4_checkpoint.sql`, `ingest/phase8_outage_check.sql`) — retained as verifiable portfolio evidence linked from `README.md`.
  - Single outbound HTTP/TLS path guard (`scripts/tests/test_http_path.py`) — enforces `ingest/bridge/files_api.py` routing (User-Agent + `VERIFY_X509_PARTIAL_CHAIN`); listed for promotion into `R-067`.
  - User-kept operator/analysis/checkpoint tools from `U-001`–`U-005` (`edge/mqtt_check.py`, `ingest/workspace_check.py`, `intake/acl_check.py`, `intake/run_fixtures.py`, `edge/analyze_thresholds.py`, `edge/forcesim/thresholds.py`, `ingest/phase{2,5,6,7}_checkpoint.sql`, `ingest/job1_quota_watch.sql`) — kept by explicit user decision on 2026-12-26.
- **`SPEC.md` incidental components left separate by design:**
  - `edge/forcesim/envelope.py` ULID copy (and JS `intake/web/ulid.js`) — kept separate in `TC-007` (`L-043`) so the Raspberry Pi `edge/forcesim` package remains standalone.
  - `agent/lock.py:InstanceLock` vs `ingest/bridge/bridge.py:InstanceLock` — two copies (below CL5's third-occurrence threshold).
  - `infra/desktop/register-serve-task.ps1` vs `register-agent-task.ps1` — two copies, each self-contained with its own Pester suite.
  - `serving/sql/views.sql` threshold/epoch SQL literals — required in Postgres DDL and parity-tested by `serving/tests/test_views.py`.

## Open items

### Open PROPOSAL entries in `docs/ENGINEERING-LOG.md`

- **`L-033` (`Status: open`):** Clean up stale comments/docs referencing deleted files. Largely resolved by `S-009` (`L-056`), except `docs/05-platform-setup.md:185` still naming `ingest/verify_landing.py`.
- **`L-035` (`Status: open`):** Investigate transient loopback socket flakes under parallel load. The serving early-POST reset half was fixed in `L-049`; the intake parallel-load half remains open.
- **`L-045` (`Status: accepted`):** Closed 2026-12-26 (`FU-001`); the change was applied in `T-029`/`TT-019` (`L-066`).
- **`L-063` (`Status: open`):** Refresh `R-046` open note in `docs/07-implementation-plan.md:284,292` and `README.md` test counts. `README.md` test counts were updated during close-out; `docs/07-implementation-plan.md:284,292` remains open.
- **`L-075` (`Status: open`):** Align residual non-README docs and code comments (`docs/05-platform-setup.md:379-394,776,789`, `Makefile:61`, `agent/jobs.py:2`, `agent/budget.py:3`).
- *(Log hygiene note on `L-034`, closed 2026-12-26 (`FU-002`): `L-034`'s own `Evidence` omits the dated user instruction, but `L-036` and `L-037` trace to it and record `user-approved Option A (2026-12-26)`. `L-034` stays unedited under log rule `L1`.)*

### Promotion candidates (`TRIM-REPORT.md` Section 3)

1. README-linked outage proof SQL (`ingest/phase3_checkpoint.sql`, `ingest/phase4_checkpoint.sql`, `ingest/phase8_outage_check.sql`).
2. Single outbound HTTP/TLS path guard (`scripts/tests/test_http_path.py`) into `R-067`.
3. Live-start operator verification tools (`edge/mqtt_check.py`, `ingest/workspace_check.py`, `intake/acl_check.py`) under `R-077`.
4. Intake prompt fixture runner (`intake/run_fixtures.py`) alongside `R-046`/`R-049`.
5. Threshold-tuning provenance (`edge/analyze_thresholds.py`, `edge/forcesim/thresholds.py`).
6. Historical checkpoint and quota-watch SQL (`ingest/phase{2,5,6,7}_checkpoint.sql`, `ingest/job1_quota_watch.sql`).

### Remaining doc drift

`README.md:144-151` test counts were updated in close-out. Five non-README items from `TRIM-REPORT.md` Section 4 remain tracked under `L-033`, `L-063`, and `L-075`:

1. `docs/05-platform-setup.md:379-394`: still shows the deleted `local` (`type: postgres`) dbt target in `profiles.yml`.
2. `docs/05-platform-setup.md:185`: still cites deleted `ingest/verify_landing.py`.
3. `docs/07-implementation-plan.md:284,292`: still states `R-046` is open at `23 of 24 passed, 1 flaky` (now `24 of 24 passed, 0 flaky` in `agent/eval_results.md`).
4. `Makefile:61` and `docs/05-platform-setup.md:776,789`: `Makefile:61` comment says `47` dashboard tests (now `52`); doc 05 still mentions `POSTGRES_PASSWORD` / `fbp-docs-dummy-password`.
5. Stale code comments: `agent/jobs.py:2` (`serving.jobs`) and `agent/budget.py:3` (`MAX_MODEL_CALLS_PER_RUN`).

### Unanswered questions (`SPEC.md`)

- Has the Databricks token been rotated, and is the bridge's OAuth secret still valid? (Resolve at next live start per `R-077` / `docs/09-live-runbook.md`.) Status 2026-12-26 (`FU-003`): the token still gets HTTP 403 from the Jobs API (`logs/serve.log`, 2026-12-27T00:12:02Z). `.env.bridge` is unchanged since 2026-10-11 and the secret's documented expiry (2026-12-25 13:59Z) has passed, so it has probably lapsed. Rotate both at the next live start.
- Confirm Gemini key rotation in `.env.agent` (and `.env.intake`) at next live start (`SP-003` / `L-048` identified an invalid API key as the cause of the 2026-12-22/23 `http_400` errors). Status 2026-12-26 (`FU-004`): the cause is recorded in `SPEC.md` `open_questions`; the rotation is still outstanding.

## Gate report

<gate_report stage="close_out" date="2026-12-26">
  <check n="1" result="pass">Full offline suite green at HEAD (2,415 passed, 0 failed, 0 skipped across 9 test suites plus check-dbt manifest pass in 345.51s sequential wall-clock).</check>
  <check n="2" result="pass">All 78 active SPEC R-IDs (71 must, 7 should) have verified tests at T2 depth (78/78 passing offline; R-028..R-037 dbt unit/singular tests parsed and manifest-pinned by check-dbt alongside Python parity/lineage suites).</check>
  <check n="3" result="pass">Baseline and final sizes, file counts, dependencies, and call/inheritance chains were measured with the identical BASELINE.md git ls-files and classification rules.</check>
  <check n="4" result="pass">All 73 findings across TRIM-REPORT-7a271c8.md and TRIM-REPORT.md have a recorded result (66 applied, 7 deferred, 0 blocked), and all 66 applied findings trace to active CHANGE entries (L-004..L-032, L-036..L-044, L-064..L-074).</check>
  <check n="5" result="pass">Zero unapplied code findings remain; all 7 unapplied test/clarity findings (TT-014, TT-021..TT-024, TC-014, TC-015) and EVIDENCED/incidental code appear under Not touched, and why.</check>
  <check n="6" result="pass">Git history of docs/ENGINEERING-LOG.md confirms zero past structured entries were edited or deleted except Status updates in e2238376 and 9b3746e9.</check>
  <check n="7" result="fixed">Updated README.md test-count table to match verified HEAD (2,415 passed, 0 skipped) while preserving all human-authored sections; verified zero SPEC non_goals or later items are documented.</check>
  <summary>Closed out Force_Balance_Pipeline SPEC v1.0 (T2) on trim/2026-12-26. Applied 66 of 73 trim findings across both review passes (33/33 code findings including all 12 SPEC to_delete items, 19/24 test findings, 14/16 clarity findings) alongside all 14 PLAN slices (S-001..S-014). Source shrunk by 2,314 net lines (21,775 to 19,461 across 153 files) and tests by 330 net lines (30,137 to 29,807 across 137 files), with 2,415/2,415 tests passing, 0 skipped, and check-dbt green. Open items remain: 7 deferred findings (TT-014, TT-021..TT-024, TC-014, TC-015), 5 open proposals (L-033, L-035, L-045, L-063, L-075), 6 EVIDENCED promotion candidates, 5 residual doc/comment drift items outside README.md, and 2 live-start credential questions.</summary>
</gate_report>
