# Close-out: synthetic-data-generator

Date: 2026-11-30
SPEC version: 0.4
Tier: T1

Final measures and test results are from commit 535538f on branch `trim/2026-11-30`. The baseline is [trim/BASELINE.md](trim/BASELINE.md), measured at 71f5f5a.

## Baseline vs final

| Measure | Baseline | Final |
| --- | --- | --- |
| Tests passed | 34 | 33 |
| Tests failed | 0 | 0 |
| Tests skipped (live tests, no API key in the shell) | 3 | 3 |
| Test runtime, unittest / wall | 3.5 s / 4.4 s | 3.5 s / 4.3 s |
| Coverage | not measured | not measured |
| Source lines | 768 | 781 |
| Test lines | 553 | 539 |
| Test-to-implementation ratio | 72.0% | 69.0% |
| Tracked files | 20 | 21, before this report |
| Python files | 12 | 11 |
| Spike lines (outside both line counts) | 42 | 0 |
| Direct dependencies | 1 | 1 |
| Packages in uv.lock, the project included | 28 | 28 |
| Deepest call chain | 8 project functions | 8 project functions |
| Deepest inheritance chain | 1 | 1 |

- Two tests were merged into one, so 36 tests run where 37 did.
- Source lines grew by 13 because the clarity findings split out functions. The 42 spike lines are not in that figure.
- The live tests were also run on their own at 535538f with `uv run --env-file .env python -m unittest tests.test_live -v`: 3 passed, none skipped. The baseline did not include a live run.

## Requirement coverage

"Pass" means the named tests passed at 535538f. Tier T1 requires tests for the acceptance criteria of Must items only. Model behavior in the offline tests comes from the `FakeModel` stand-in (D-004).

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | must | `test_r001_non_empty_description_starts_generation`, `test_r001_empty_or_missing_description_is_rejected` | Pass |
| R-002 | must | `test_r002_file_and_inline_schemas_set_the_header_in_schema_order`, `test_r002_bad_schema_is_rejected_naming_the_problem`, `test_r002_schema_file_with_inline_schema_is_rejected`, `test_r002_field_names_differing_in_letter_case_are_separate` | Pass |
| R-003 | must | `test_r003_row_counts_at_the_limits_start_the_run`, `test_r003_other_row_counts_are_rejected` | Pass |
| R-004 | must | `test_r004_csv_holds_between_zero_and_n_rows` | Pass |
| R-005 | must | `test_r005_rows_failing_the_schema_are_absent` | Pass |
| R-006 | must | `test_r006_r010_quota_stop_keeps_validated_rows_and_prints_the_summary`, `test_r006_r024_quota_stop_in_the_further_attempt_keeps_validated_rows` | Pass |
| R-007 | must | `test_r007_file_holds_only_the_latest_run` (its path is in a folder that does not exist yet), `test_r007_unwritable_path_is_rejected_naming_it` | Pass |
| R-008 | must | `test_r008_up_to_100_rows_every_schema_valid_row_is_judged` | Pass |
| R-009 | must | `test_r009_rate_is_fixed_by_the_first_100_schema_valid_rows` | Pass |
| R-010 | must | `test_r010_closing_line_shows_the_judging_summary`, `test_r006_r010_quota_stop_keeps_validated_rows_and_prints_the_summary` | Pass |
| R-011 | must | `test_r011_rejected_rows_are_absent`, `test_r011_r013_r014_a_repair_is_written_only_if_changed_and_schema_valid`; "no check failure counted" is asserted only in `test_r015_report_shows_the_row_counts_and_each_failure_count` | Pass |
| R-012 | must | `test_r012_unstated_age_range_comes_from_the_models_knowledge` (live only) | Pass in the live run |
| R-013 | should | `test_r011_r013_r014_...`, `test_r013_each_rejected_row_gets_exactly_one_repair_request`, live `test_r013_r014_repair_of_a_negative_age_passes_the_schema_check` | Pass |
| R-014 | should | `test_r011_r013_r014_...`, `test_r015_report_shows_...`, live `test_r013_r014_...` | Pass |
| R-015 | should | `test_r015_report_shows_the_row_counts_and_each_failure_count`, `test_r015_r016_report_file_matches_the_latest_terminal_report` | Pass |
| R-016 | should | `test_r015_r016_report_file_matches_the_latest_terminal_report`; no test for a report file that cannot be written | Pass for the tested criteria |
| R-017 | should | `test_r017_suggestion_prints_one_schema_line_and_writes_no_csv`, `test_r017_unusable_suggestion_or_missing_row_count_prints_no_schema`, live `test_r017_suggested_schema_for_a_fictional_census_parses`; no test for a model-service failure during suggestion | Pass for the tested criteria |
| R-018 | should | `test_r018_printed_suggestion_works_as_the_inline_schema` | Pass |
| R-019 | should | `test_r019_r021_valid_form_runs_and_shows_the_report`, `test_r019_invalid_input_is_shown_and_nothing_is_generated`; no test for a missing API key at web start | Pass for the tested criteria |
| R-020 | should | `test_r020_finished_run_offers_its_csv_as_a_download`, `test_r020_quota_stop_names_the_refusal_and_keeps_validated_rows`; no test for a download before any run | Pass for the tested criteria |
| R-021 | should | `test_r019_r021_valid_form_runs_and_shows_the_report`; no test that a web run writes no report file | Pass for the tested criteria |
| R-022 | should | `test_r022_page_loads_from_a_server_bound_to_loopback_only`; refusal on network addresses checked against the running server (L-048) | Pass |
| R-023 | should | `test_r023_r024_a_failure_in_the_further_attempt_stops_the_run`; no test for a failure in a web run | Pass for the tested criteria |
| R-024 | should | `test_r023_r024_...`, `test_r024_a_failed_judging_request_replaces_every_unwritten_row`, `test_r006_r024_...` | Pass |
| R-025 | should | `test_r025_a_second_server_fails_and_the_first_keeps_serving`; exit code and message checked by starting two servers (L-059) | Pass |
| R-026 | should | No automated test | Not tested |

No automated test covers how `GeminiService` turns the real service's errors into a quota refusal or a model failure. L-034 records a check against a local stub.

## Trim results

[trim/TRIM-REPORT.md](trim/TRIM-REPORT.md): 11 findings, all applied.

| Finding | Result | Commit or reason | Log |
| --- | --- | --- | --- |
| T-001 | applied | 1147d77 | L-061 |
| TT-002 | applied | a6de2a4 | L-062 |
| TT-003 | applied | 0cd520f | L-063 |
| TT-004 | applied | 69c607a | L-064 |
| TT-005 | applied, as amended | 01e3cdc | L-065 |
| TT-006 | applied | f95d233 | L-066 |
| TC-006 | applied in part | ae44523 | L-067 |
| TC-007 | applied | a7ac041 | L-068 |
| TC-008 | applied | bf89934 | L-069 |
| TC-009 | applied | 4ebf550 | L-070 |
| TC-010 | applied | 9097554 | L-071 |

[trim/TRIM-REPORT-f04e72f.md](trim/TRIM-REPORT-f04e72f.md): 6 findings. That phase closed on 2026-11-30 with none applied, and each was raised again.

| Finding | Result | Reason |
| --- | --- | --- |
| TT-001 | deferred | Raised again as TT-002, applied in a6de2a4 |
| TC-001 | deferred | S-009 rewrote the code; replaced by TC-006, applied in part in ae44523 |
| TC-002 | deferred | Raised again as TC-007, applied in a7ac041 |
| TC-003 | deferred | Raised again as TC-008, applied in bf89934 |
| TC-004 | deferred | Raised again as TC-009, applied in 4ebf550 |
| TC-005 | deferred | Raised again as TC-010, applied in 9097554 |

## Not touched, and why

- TC-006, in part: `judge_next_part` still replaces the unwritten rows in place. A quota refusal of the further judging request must see the new rows (L-055), and judging them in `run` would nest four levels (CL3). The user chose this on 2026-11-30.
- TT-005, amended: the sampled regeneration case stays, because it alone checks R-024 criterion 1 below a 100% sample rate.
- UNKNOWN items: all are answered. U-001 and U-003 (spike script) led to T-001. For U-002 and U-004, the user kept the tests for Should items and asked to remove the extra cases (TT-003 to TT-006).
- Extra cases kept on re-check, because a criterion covers them: the unparseable values in the R-005 test, a folder given as `--out`, an empty schema suggestion, and the refused repair and judging requests in the R-006 test.
- Test ratio: 69.0% against the 35% cap (B12). Removing acceptance tests or the kept Should tests was not approved.
- PLAN SP-001, L-011 and L-012 still name the deleted spike script. They are historical records, and the file is in history at 5b9a496.
- Untraced code the review did not flag: none known.

## Open items

Open proposals:

| Entry | Proposal |
| --- | --- |
| L-057 | Tell the user when rows were regenerated |
| L-058 | Treat an unreadable model response as a model failure |
| L-072 | Restore a test for a blank schema in the web form |
| L-073 | State a SPEC tier deviation for Should-item tests |

Promotion candidates (behavior to add to the SPEC):

- P-011: a failed judging request replaces every unwritten row of its batch (L-054). Since TT-005, no test covers the rows after row 100 in that case.
- P-012: which rows a quota refusal keeps during the further attempt (L-055).

Doc drift:

- DD-003: a model response that is not valid JSON ends the run in a traceback, not the one-line error of R-023 and R-017 (see L-058).
- L-010 states Python 3.10 or later; DESIGN D-010 and `pyproject.toml` say 3.11 or later (L-015).

Unanswered questions:

- Whether tier T1 needs a guard against generated values that match real people's data (SPEC open question, blocks nothing).
- The SPEC still lists the test-fixture question as open, although DESIGN D-004 answers it.

## Gate report

<gate_report stage="close_out" date="2026-11-30">
  <check n="1" result="pass">At 535538f the suite ran 36 tests, OK with 3 skipped; those 3 passed in a separate live run.</check>
  <check n="2" result="pass">R-001 to R-012 each have a passing test, R-012 in the live run. T1 requires none for Should items.</check>
  <check n="3" result="pass">Same commands and counting as BASELINE.md.</check>
  <check n="4" result="pass">Both reports' findings have a result; the 11 applied have CHANGE entries L-061 to L-071.</check>
  <check n="5" result="na">No unapplied code finding.</check>
  <check n="6" result="pass">Since 71f5f5a the engineering log has additions only.</check>
  <summary>All 11 approved findings are applied, TT-005 as amended and TC-006 in part. The suite is green and every Must requirement has a passing test, R-012 only through the live run. The spike script and a net 14 test lines are gone; source grew by 13 lines from clarity splits, and the test ratio fell from 72.0% to 69.0%. Open: proposals L-057, L-058, L-072 and L-073, promotion candidates P-011 and P-012, doc drift DD-003, and two SPEC questions. Several Should criteria and the real service's error mapping have no automated test.</summary>
</gate_report>
