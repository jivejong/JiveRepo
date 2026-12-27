# Close-out: Force_Balance_Pipeline

Date: 2026-12-26
SPEC version: 1.2
Tier: T2
Follow-up: 2026-12-26 — updated by Stage 6 (see Follow-up results)

## Baseline vs final

Measured using the identical `docs/trim/BASELINE.md` rule (`git ls-files .` inside `Force_Balance_Pipeline/`, excluding `docs/`, counting `.py`, `.js`, `.jsx`, `.sql`, `.ps1`, `.sh`, and `warehouse/dbt/models/**` `*unit_tests*.yml`, with the same test-path classification). Baseline HEAD: `7fd9ec55` (`docs/trim/BASELINE.md`). Final code HEAD: `ec8a2e9c` plus the `R-087` test added at Stage 6 close-out (Stage 5 final was `8cbdeefe`).

| Measure | Baseline (`7fd9ec55`) | Final (`8cbdeefe`) | Delta |
| --- | ---: | ---: | ---: |
| Tests passed | 2,505 | 2,417 | -88 |
| Tests failed | 0 | 0 | 0 |
| Tests skipped | 1 | 0 | -1 |
| `check-dbt` manifest check | pass (`12 models, 5 seeds, 121 tests, 81 unit_tests, 2 sources`) | pass (`10 models, 4 seeds, 115 tests, 81 unit_tests, 2 sources`) | -2 models, -1 seed, -6 tests (Phase 0 deleted) |
| Suite runtime (sequential wall-clock sum) | 349.53 s | 335.52 s | -14.01 s |
| Coverage | Not measured (`coverage.py` / JS coverage not installed) | Not measured (`coverage.py` / JS coverage not installed) | unchanged |
| Source lines | 21,775 | 19,462 | -2,313 (-10.6%) |
| Source files | 163 | 153 | -10 |
| Test lines | 30,137 | 29,847 | -290 (-1.0%) |
| Test files | 140 | 137 | -3 |
| Test-to-implementation ratio | 138.4% (`30,137 / 21,775`) | 153.4% (`29,847 / 19,462`) | +15.0 pp |
| Tracked files (`Force_Balance_Pipeline/`) | 424 (`163` source, `140` test, `121` other) | 413 (`153` source, `137` test, `123` other) | -11 |
| Direct dependencies | 9 (`7` runtime, `2` dev) | 9 (`7` runtime, `2` dev) | 0 |
| Deepest inheritance chain (production Python) | depth 3 | depth 3 | 0 |
| Deepest intra-module call chain (production Python) | depth 6 | depth 6 | 0 |

### Per-suite breakdown

| Suite | Baseline (pass / fail / skip, wall s) | Final (pass / fail / skip, wall s) |
| --- | --- | --- |
| `test-agent` | 585 / 0 / 0 (`1.99 s`) | 584 / 0 / 0 (`2.98 s`, unittest `2.36 s`) |
| `test-edge` | 552 / 0 / 1 (`212.72 s`) | 548 / 0 / 0 (`198.13 s`, unittest `197.56 s`) |
| `test-ingest` | 401 / 0 / 0 (`21.90 s`) | 356 / 0 / 0 (`21.73 s`, unittest `21.23 s`) |
| `test-intake` | 384 / 0 / 0 (`7.18 s`) | 328 / 0 / 0 (`7.67 s`, unittest `7.17 s`) |
| `test-scripts` | 23 / 0 / 0 (`1.68 s`) | 34 / 0 / 0 (`3.93 s`, unittest `3.60 s`) |
| `test-serving` | 234 / 0 / 0 (`77.25 s`) | 238 / 0 / 0 (`90.08 s`, unittest `89.57 s`) |
| `test-node` | 205 / 0 / 0 (`0.25 s`) | 205 / 0 / 0 (`0.35 s`) |
| `test-dashboard` | 49 / 0 / 0 (`1.34 s` combined JS) | 52 / 0 / 0 (`2.11 s` build + test) |
| `pester` | 72 / 0 / 0 (`4.67 s`) | 72 / 0 / 0 (`2.45 s`) |
| `check-dbt` | pass (`18.61 s`) | pass (`6.09 s`) |

Notes on baseline-vs-final deltas:

- Passed tests dropped by 88 (Stage 6 added 2 tests) because orphan suites for deleted Phase 0/2/4/5 scripts and dead helpers were removed (`T-001`–`T-025`), partially offset by new `R-xxx` tests added in `S-004`–`S-014`.
- Skipped tests dropped from 1 to 0 when `S-010` (`R-068`) untracked `sensitive-strings.txt` and pointed `MachineIdGuardTests` at the local untracked file.
- Test-to-implementation ratio rose from 138.4% to 153.4% (above the 35% B12 cap) because trim removed 2,313 net source lines while `S-004`–`S-014` added `R-xxx` acceptance tests. Per B12, `ACCEPTANCE` tests are not deleted on ratio alone; test depth matches T2.
- Final production Python depth-3 inheritance chains: `agent/dbsql.py` (`StatementFailed`/`TransientHTTPError`/`StatementTimeout`/`ResultTooLarge -> StatementError -> Exception`), `agent/gemini.py` (`GeminiTransient`/`GeminiPermanent -> GeminiUnavailable -> Exception`), `serving/statements.py` (`StatementCap`/`SchemaMismatch`/`NotReadOnly -> StatementError -> Exception`), `intake/intake_server.py` (`Handler -> IntakeHandler -> BaseHTTPRequestHandler`), `serving/server.py` (`Handler -> DashboardHandler -> BaseHTTPRequestHandler`).
- Final production Python depth-6 intra-module call chains: `ingest/bridge/bridge.py` (`main -> run -> _configure_mqtt_client -> apply_mqtt_credentials -> mqtt_credentials -> read_mqtt_env_file`), `scripts/enrich_planets.py` (`main -> _run_from_response -> evaluate -> enforce_sigma_rows -> passthrough -> numeric_or_blank`), `serving/pull.py` (`run_pulls -> _read_source -> _read_over_the_cap -> _read_retention_pages -> build_select -> _select`).

## Requirement coverage

All 82 active `SPEC.md` v1.2 requirements (`73` must, `9` should; `R-070`–`R-076` are unused because those audit entries are in `non_goals`). For `R-028`–`R-037`, dbt unit/singular tests execute against Databricks when live and are parsed and manifest-pinned offline by `check-dbt` (`10 models, 4 seeds, 115 tests, 81 unit_tests, 2 sources`), paired with offline Python parity/lineage suites where noted.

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
| R-050 | must | `intake/tests/test_server_service.py:ErrorMappingTests`, `intake/tests/test_server_http.py:test_r050_reports_sent_while_the_server_is_busy_are_all_filed` | pass |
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
| R-067 | must | `ingest/tests/test_files_api.py:UserAgentTests`, `SslContextTests`, `scripts/tests/test_http_path.py:HttpPath` | pass |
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
| R-086 | must | `ingest/tests/test_phase{3,4}_checkpoint.py` and `test_phase8_outage_check.py` (`StructureTests`, `ClaimTests`) | pass |
| R-087 | must | `ingest/tests/test_workspace_check.py` (incl. `test_r087_the_command_exits_1_when_a_check_fails_and_0_when_all_pass`), `edge/tests/test_probe_tools.py:MqttCheckTests`, `intake/tests/test_acl_check.py:AclCheckTests` | pass |
| R-088 | should | `intake/tests/test_runner.py:MainTests` | pass |
| R-089 | should | `edge/tests/test_thresholds.py:AnalysisTests`, `CommandLineTests` | pass |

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

## Follow-up results

Stage 6, from `docs/followup/FOLLOWUP-PLAN.md`: 17 applied, 0 rejected, 0 routed to 2a, 0 blocked, 0 deferred.

| Item | Result | Commit / Note |
| --- | --- | --- |
| FU-001 | applied | `a29c6394`; `L-045` accepted |
| FU-002 | applied | `a29c6394`; `L-034` left unedited |
| FU-003 | applied | `a29c6394`; status recorded, rotation still outstanding |
| FU-004 | applied | `a29c6394`; `SPEC.md` 1.1 |
| FU-005 | applied | `a29c6394`; `R-086` |
| FU-006 | applied | `a29c6394`; `R-067` amended |
| FU-007 | applied | `a29c6394`; `R-087`, exit-code test added at close-out |
| FU-008 | applied | `a29c6394`; `R-088` |
| FU-009 | applied | `a29c6394`; `R-089` |
| FU-010 | applied | `a29c6394`; new constraint |
| FU-011 | applied | `a29c6394`; `L-033` accepted |
| FU-012 | applied | `a29c6394`; `L-063` accepted |
| FU-013 | applied | `a29c6394`; `L-075` accepted |
| FU-014 | applied | `a29c6394` |
| FU-015 | applied | `a29c6394` |
| FU-016 | applied | `a29c6394` |
| FU-017 | applied | `ec8a2e9c`; `SPEC.md` 1.2, `L-035` accepted |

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

- **`L-081` (`Status: open`):** Refresh the `docs/05-platform-setup.md` line references in `SPEC.md`, or cite section headings instead.
- **`L-084` (`Status: open`):** Consider a longer listen queue for `DashboardServer`. No failed request has been observed.

### Promotion candidates

None.

### Remaining doc drift

None tracked.

### Operator actions before the next live start (`SPEC.md` `open_questions`)

- Has the Databricks token been rotated, and is the bridge's OAuth secret still valid? (Resolve at next live start per `R-077` / `docs/09-live-runbook.md`.) Status 2026-12-26 (`FU-003`): the token still gets HTTP 403 from the Jobs API (`logs/serve.log`, 2026-12-27T00:12:02Z). `.env.bridge` is unchanged since 2026-10-11 and the secret's documented expiry (2026-12-25 13:59Z) has passed, so it has probably lapsed. Rotate both at the next live start.
- Replace the Gemini API key in `.env.agent` and `.env.intake` (`SP-003` / `L-048`: an invalid key caused the 2026-12-22/23 `http_400` errors).

## Gate report

<gate_report stage="close_out" date="2026-12-26">
  <check n="1" result="pass">Full offline suite green: 2,417 passed, 0 failed, 0 skipped, plus check-dbt (10 models, 4 seeds), 335.52 s sequential wall-clock.</check>
  <check n="2" result="fixed">All 82 active R-IDs are verified at T2 depth after adding the missing R-087 exit-code test for workspace_check.py.</check>
  <check n="3" result="pass">Final sizes and counts were re-measured with the BASELINE.md rule; the baseline column is unchanged.</check>
  <check n="4" result="pass">FU-001 to FU-017 each have a result, and the applied changes are logged in L-077 to L-083.</check>
  <check n="5" result="pass">Open items hold two proposals (L-081, L-084) and two operator actions.</check>
  <check n="6" result="pass">Against 3d4e0921, the only changed lines in past log entries are Status lines.</check>
  <check n="7" result="fixed">README.md ingest and intake test counts updated (356, 328); no non_goals or later items added.</check>
  <summary>Stage 6 applied all 17 follow-ups: SPEC 1.2 (R-086 to R-089 added, R-050 and R-067 amended, one constraint), documentation and comment drift removed, and the intake server now queues simultaneous reports. Remaining: L-081, L-084, the 7 deferred trim findings, and rotating the Databricks token, bridge secret and Gemini key before the next live start.</summary>
</gate_report>
