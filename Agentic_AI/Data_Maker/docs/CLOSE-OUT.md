# Close-out: synthetic-data-generator

Date: 2026-12-01
SPEC version: 0.9
Tier: T1

This covers slices S-012 to S-016, built after the SPEC 0.4 close-out of 2026-11-30. Final measures and test results are from commit ac0a113 on branch `main`. They are compared with the previous close-out, measured at 535538f; that report is in git history at 7635377. Writing this report led to documentation changes only, among them SPEC 0.9, which states the page scrolling already built.

## What changed

The web UI became Canonical Data Maker, a comic book themed page on which characters present each run. The command line behaves as before, except that an unreadable model response is now handled as a model failure instead of ending the run in a traceback.

| Slice | Delivered | Requirements | Commit | Log |
| --- | --- | --- | --- | --- |
| S-012 | Comic book theme and title | R-027 | cc67707 | L-078 |
| S-013 | Characters shown during a run, in a panel over the window | R-028 | 7e312b6 | L-079 |
| S-014 | Characters kept on the page; generation, data quality and retcon reports | R-028 to R-031 | d692adb | L-082 |
| S-015 | Unreadable responses treated as model failures; errors in a character's voice | R-023, R-032 | cd98524 | L-084 |
| S-016 | Token usage report | R-033 | ac0a113 | L-087 |

S-014 replaced the S-013 panel after a live run showed it passed too quickly to read (L-080). All five slices fall outside the 11-hour appetite, which is unchanged (PLAN).

## Previous close-out vs final

| Measure | Previous (535538f) | Final (ac0a113) |
| --- | --- | --- |
| Tests passed | 33 | 70 |
| Tests failed | 0 | 0 |
| Tests skipped (live tests, no API key in the shell) | 3 | 4 |
| Test runtime, unittest / wall | 3.5 s / 4.3 s | 5.1 s / 5.9 s |
| Coverage | not measured | not measured |
| Source lines | 781 | 1,255 |
| Test lines | 539 | 1,001 |
| Test-to-implementation ratio | 69.0% | 79.8% |
| Style sheet lines (outside both line counts) | 0 | 233 |
| Tracked files | 21, before that report | 29, the previous report included |
| Python files | 11 | 14 |
| Image files | 0 | 3 |
| Direct dependencies | 1 | 1 |
| Packages in uv.lock, the project included | 28 | 28 |
| Deepest call chain | 8 project functions | 12 project functions |
| Deepest inheritance chain | 1 | 1 in source; 2 in tests |

- The deepest call chain runs from `WebHandler.do_POST` through `run_form`, `run`, `judge_next_part`, `judge_part`, `judge_sample`, `NarratedModel.judge`, `GeminiService.judge`, `request_json_array`, `request_text` and `read_response` to `read_usage`.
- The chain of 2 is a test class that extends `GeminiService` to script its replies.
- The live tests were also run on their own on 2026-12-01 with `uv run --env-file .env python -m unittest tests.test_live -v`: 4 passed, none skipped. The code and tests then matched ac0a113.

## Checks outside the test suite

| Check | Result | Log |
| --- | --- | --- |
| Browser check of S-012 | User: "the page looks right" | L-078 |
| Browser check of S-013 | User: "It works", with the panels too quick to read | L-079 |
| Browser check of S-014 | User: "pass" | L-082 |
| Live tests and browser check of S-015 | User: "pass" | L-084 |
| Live tests and browser check of S-016 | User: "Pass" | L-087 |
| Old and new `core.py` on 5,000 random model scripts (S-014) | Same CSV and result | L-082 |
| Browser-closing and panel-order tests against deliberately broken copies (S-013) | Failed as intended | L-079 |
| Headless Edge with web fonts blocked (S-012) | Installed fonts used | L-078 |
| Headless Edge during a run (S-014) | Page scrolled to the panels | L-081 |
| Headless Edge after a form with an input error (2026-12-01) | Error in view | L-088 |

## Requirement coverage

"Pass" means the named tests passed at ac0a113. Tier T1 requires tests for the acceptance criteria of Must items only. Model behavior in the offline tests comes from stand-ins for the model service (D-004).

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
| R-010 | must | `test_r010_closing_line_shows_the_judging_summary`, `test_r006_r010_...` | Pass |
| R-011 | must | `test_r011_rejected_rows_are_absent`, `test_r011_r013_r014_a_repair_is_written_only_if_changed_and_schema_valid`; "no check failure counted" is asserted only in `test_r015_report_shows_the_row_counts_and_each_failure_count` | Pass |
| R-012 | must | `test_r012_unstated_age_range_comes_from_the_models_knowledge` (live only) | Pass in the live run |
| R-013 | should | `test_r011_r013_r014_...`, `test_r013_each_rejected_row_gets_exactly_one_repair_request`, live `test_r013_r014_repair_of_a_negative_age_passes_the_schema_check` | Pass |
| R-014 | should | `test_r011_r013_r014_...`, `test_r015_report_shows_...`, live `test_r013_r014_...` | Pass |
| R-015 | should | `test_r015_report_shows_the_row_counts_and_each_failure_count`, `test_r015_r016_report_file_matches_the_latest_terminal_report` | Pass |
| R-016 | should | `test_r015_r016_...`; no test for a report file that cannot be written | Pass for the tested criteria |
| R-017 | should | `test_r017_suggestion_prints_one_schema_line_and_writes_no_csv`, `test_r017_unusable_suggestion_or_missing_row_count_prints_no_schema`, live `test_r017_suggested_schema_for_a_fictional_census_parses`; no command-line test for a model-service failure during suggestion | Pass for the tested criteria |
| R-018 | should | `test_r018_printed_suggestion_works_as_the_inline_schema` | Pass |
| R-019 | should | `test_r019_r021_valid_form_runs_and_shows_the_report`, `test_r019_invalid_input_is_shown_and_nothing_is_generated`; no test for a missing API key at web start | Pass for the tested criteria |
| R-020 | should | `test_r020_finished_run_offers_its_csv_as_a_download`, `test_r020_quota_stop_names_the_refusal_and_keeps_validated_rows`; no test for a download before any run | Pass for the tested criteria |
| R-021 | should | `test_r019_r021_...`; no test that a web run writes no report file | Pass for the tested criteria |
| R-022 | should | `test_r022_page_loads_from_a_server_bound_to_loopback_only`; refusal on network addresses checked against the running server (L-048) | Pass |
| R-023 | should | `test_r023_r024_a_failure_in_the_further_attempt_stops_the_run`, `test_r023_an_unreadable_reply_is_a_model_failure`, `test_r023_a_readable_reply_is_returned`, `test_r023_r032_a_web_run_with_an_unreadable_reply_still_reports` | Pass |
| R-024 | should | `test_r023_r024_...`, `test_r024_a_failed_judging_request_replaces_every_unwritten_row`, `test_r006_r024_...` | Pass |
| R-025 | should | `test_r025_a_second_server_fails_and_the_first_keeps_serving`; exit code and message checked by starting two servers (L-059) | Pass |
| R-026 | should | No automated test | Not tested |
| R-027 | should | `test_r027_the_tab_title_and_heading_name_the_tool`; colors and font fallback checked in a browser only (L-078) | Pass |
| R-028 | should | `test_r028_each_step_is_shown_before_its_request_is_made`, `test_r028_a_shown_character_stays_on_the_page_until_the_run_ends`, `test_r028_a_run_with_no_repair_request_shows_no_repair_step`, `test_r028_a_run_finishes_after_the_browser_closes`, `test_r028_r033_only_the_character_images_are_served`; that panels stay uncovered was checked in a browser (L-082), and so was the scrolling (L-081, L-088). `test_r022_...` and `test_r025_...` check that the form posts to `/run#report`; no test covers the scroll as a run starts | Pass for the tested criteria |
| R-029 | should | Four `test_r029_` tests in `test_reports.py`, `test_r029_r031_no_model_request_is_made_for_a_remark` | Pass |
| R-030 | should | Seven `test_r030_` tests in `test_reports.py`, one for each criterion | Pass |
| R-031 | should | `test_r031_stan_lee_states_the_rows_requested_and_delivered`, `test_r029_r031_...` | Pass |
| R-032 | should | Five `test_r032_` tests in `test_reports.py`, `test_r023_r032_...` | Pass |
| R-033 | should | Six `test_r033_` tests in `test_reports.py`, four in `test_model.py`, live `test_r033_a_request_reports_the_tokens_it_used` | Pass |

Of the real service's error handling, tests cover blocked, cut off, empty and unreadable replies. No automated test covers how `GeminiService` turns the client library's errors into a quota refusal or a model failure. L-034 records a check against a local stub.

## Trim results

No trim review was run on S-012 to S-016. The results of the SPEC 0.4 trim stand: see [trim/TRIM-REPORT.md](trim/TRIM-REPORT.md), [trim/TRIM-REPORT-f04e72f.md](trim/TRIM-REPORT-f04e72f.md) and the previous close-out.

## Not touched, and why

- Test ratio: 79.8% against the 35% cap (B12), which allows 439 test lines where there are 1,001. The user kept the tests of Should items on 2026-11-30, and the new web slices planned tests for their Should criteria (PLAN S-012 to S-016).
- The new code has had no trim review, so untraced code in it has not been looked for.
- From the SPEC 0.4 trim: `judge_next_part` still replaces the unwritten rows in place (TC-006, applied in part), and the sampled regeneration case stays (TT-005, as amended).
- PLAN SP-001, L-011 and L-012 still name the deleted spike script. They are historical records, and the file is in history at 5b9a496.

## Known limitations of the web UI

- An error other than a model failure or quota refusal ends a web run with the progress panels showing and no report.
- On a long run, nothing new appears once every progress panel is showing.
- The judge does not say which field failed, so the data quality remark identifies the rejected row by its first field.
- Remarks are fixed lines, so similar results get the same one.
- The page loads its fonts from Google Fonts, so the browser contacts Google when the page opens.
- The character images are likely copyrighted art in a public repository. The user chose to commit them (L-077).
- Token counts appear on the web page only, are not saved, and carry no cost estimate (PLAN S-016).

## Open items

Open proposals:

| Entry | Proposal |
| --- | --- |
| L-057 | Tell the user when rows were regenerated |
| L-072 | Restore a test for a blank schema in the web form |
| L-073 | State a SPEC tier deviation for Should-item tests; its trace list stops at R-025, and R-027 to R-033 are now tested too |

Closed since the previous report:

- L-058 was accepted and built in S-015, which also resolves DD-003.
- P-013, the page scrolling (L-081), was found while writing this report and is stated in SPEC 0.9 (L-088).
- DD-004, DESIGN D-011 naming two character images where there are three, was found and fixed the same way (L-088).
- DD-005, image changes in cd98524 with no log entry, is recorded in L-089.

Promotion candidates (behavior to add to the SPEC):

- P-011: a failed judging request replaces every unwritten row of its batch (L-054). No test covers the rows after row 100 in that case.
- P-012: which rows a quota refusal keeps during the further attempt (L-055).

Doc drift:

- L-010 states Python 3.10 or later; DESIGN D-010 and `pyproject.toml` say 3.11 or later (L-015).

Unanswered questions:

- Whether tier T1 needs a guard against generated values that match real people's data (SPEC open question, blocks nothing).
- The SPEC still lists the test-fixture question as open, although DESIGN D-004 answers it.

## Gate report

<gate_report stage="close_out" date="2026-12-01">
  <check n="1" result="pass">At ac0a113 the suite ran 74 tests, OK with 4 skipped.</check>
  <check n="2" result="pass">R-001 to R-012 each have a passing test, R-012 in the live run of 2026-12-01.</check>
  <check n="3" result="pass">Same commands and line counting as trim/BASELINE.md. The style sheet is counted separately.</check>
  <check n="4" result="na">No trim report for S-012 to S-016.</check>
  <check n="5" result="na">No unapplied code finding.</check>
  <check n="6" result="pass">Since 535538f the engineering log has additions only, with one note: the status of L-058 changed from open to accepted, as L-047 was marked when accepted. The user passed the check with this note on 2026-12-01.</check>
  <summary>S-012 to S-016 are built, each with a SLICE entry, and the user passed each manual check. The offline suite is green at 74 tests with 4 live tests skipped, and those 4 passed in a separate live run. Source grew from 781 to 1,255 lines and tests from 539 to 1,001, with no new dependency. Open: proposals L-057, L-072 and L-073, promotion candidates P-011 and P-012, one doc drift item (L-010), and two SPEC questions. The new code has had no trim review.</summary>
</gate_report>
