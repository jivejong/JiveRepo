# Close-out: local-file-cleanup-agent

Date: 2026-12-30
SPEC version: 0.1
Tier: T1

## Baseline vs final

Measured with the command in [trim/BASELINE.md](trim/BASELINE.md). Final values are at 7ab925fc.

| Measure | Baseline | Final |
| --- | --- | --- |
| Tests passed / failed / skipped | 57 / 0 / 0 | 41 / 0 / 0 |
| Runtime (Python 3.12.10) | 25.73 s | 16.89 s |
| Coverage | not measured | not measured |
| Source lines | 882 | 893 |
| Spike lines | 115 | 0 |
| Test lines | 580 | 473 |
| Test-to-source ratio | 66% | 53% |
| Tracked files | 28 | 28 |
| Dependencies | 6 runtime, 1 dev | 6 runtime, 1 dev |
| Deepest call chain | 8 | 8 |

Source grew by 11 lines: splitting `build_parser` added more than the dead code removed. The ratio stays over the 35% cap of B12 because the remaining tests are acceptance tests, shared setup and the declined safety tests.

## Requirement coverage

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | Must | `test_r001_bad_source_exits_nonzero_without_writing`; valid paths through every CLI test | pass |
| R-002 | Must | `test_r002_scan_includes_nested_files_and_skips_excluded_folders` | pass |
| R-003 | Must | `test_r003_extra_copy_goes_to_duplicates` | pass |
| R-004 | Must | `test_r004_born_digital_text_becomes_a_bounded_snippet`, `test_r004_snippet_is_cut_at_snippet_chars`, `test_r004_r006_request_carries_file_details_and_folders` | pass |
| R-005 | Must | `test_r005_scan_is_sent_to_the_vision_model_or_ocr`, `test_r005_min_chars_decides_when_a_pdf_counts_as_a_scan` | pass |
| R-006 | Must | `test_r006_r007_reply_is_validated_and_routed`, `test_r006_taxonomy_file_replaces_the_approved_folders` | pass |
| R-007 | Must | `test_r006_r007_reply_is_validated_and_routed` | pass |
| R-008 | Must | `test_r008_dry_run_writes_only_the_plan` | pass |
| R-009 | Must | `test_r009_r010_apply_moves_and_undo_restores` | pass |
| R-010 | Must | `test_r009_r010_apply_moves_and_undo_restores`, `test_r010_undo_never_overwrites_and_picks_a_run` | pass |
| R-011 | Must | `test_r011_existing_destination_file_is_preserved` | pass |
| R-012 | Should | no test (T1 covers Must items) | not tested at HEAD |
| R-013 | Should | no test (T1 covers Must items) | not tested at HEAD |
| R-014 | Should | no test (T1 covers Must items); `--text-model` and `--vision-model` help output checked | not tested at HEAD |

R-012 to R-014 had passing tests at dea0fcdb.

Also run against gemma4:12b from a clean copy of 7ab925fc: dry run, `--apply` (2 of 2 moved), `--undo` (2 of 2 restored) and a `--taxonomy` run, all exit 0.

## Trim results

| Finding | Result | Commit or reason |
| --- | --- | --- |
| T-001 | applied | 922a7a9c |
| U-001 | answered: delete; applied | 922a7a9c |
| TT-001 | applied | 6b37ce85 |
| TT-002 | applied; cap check restored | 6b37ce85, e54f89c2 |
| TT-003 | applied | 6b37ce85 |
| TT-004 | declined | only test of a failed or cross-drive move |
| TT-005 | declined | only test that a taxonomy folder stays inside the destination |
| TT-006 | applied | 6b37ce85 |
| TT-007 | applied | 6b37ce85 |
| TT-008 | declined | guards in-place re-runs |
| TT-009 | applied | 6b37ce85 |
| TT-010 | applied | 6b37ce85 |
| TT-011 | applied | 6b37ce85 |
| TT-012 | declined | guards the tool's own `_logs` folder |
| TT-013 | applied | 6b37ce85 |
| TT-014 | applied | 6b37ce85 |
| TT-015 | declined | depended on TT-004 |
| TC-001 | applied | 922a7a9c |
| TC-002 | applied | 922a7a9c |
| TC-003 | applied | 922a7a9c |

## Not touched, and why

- TT-004, TT-005, TT-008, TT-012: declined on 2026-12-30 because they guard file safety.
- TT-015: the imports are still used by the test TT-004 covers.
- No code finding was left unapplied, and no UNKNOWN item remains.

## Open items

Proposals:

- L-025: print progress while classifying.
- L-036: skip hidden and system files. Until then `--apply` can move `desktop.ini`, `Thumbs.db` and dot-files.

Behavior to add to SPEC.md through the requirements stage:

- Links and junctions are not followed, and a destination inside the source is not scanned (L-007).
- An in-place run skips `_logs`, `_Quarantine`, `_Duplicates` and `_Review` (L-011, L-031).
- An unreadable file warns and stays in the plan; a bad model reply or damaged scan goes to `_Review` (L-015, L-020, L-028). These have no tests after the trim.
- A failed move or restore warns, the run continues and exits 1 (L-032).
- `_Duplicates` is not offered to the model (L-022).
- Model decisions are cached by a hash of the request (L-021). No test covers this after the trim.
- A `quarantine` decision below the threshold goes to `_Review`.
- The `--snippet-chars`, `--min-chars` and `--tier2-mode` flags.

Doc drift:

- DC-03 lists `_Duplicates` as an approved folder; the model is never offered it.
- DC-02 says `reason` is a single line; the schema does not check it.
- R-002 names hidden and system directories; a Windows folder with only the hidden attribute is scanned.
- SPEC.md still lists open questions that DESIGN.md settled.

Verification limits: the clean-copy install and run were on Windows only.

## Gate report

<gate_report stage="close_out" date="2026-12-30">
  <check n="1" result="pass">41 passed at 7ab925fc.</check>
  <check n="2" result="pass">All 11 Must requirements have tests; T1 asks for no more.</check>
  <check n="3" result="pass">Same command and Python version as the baseline.</check>
  <check n="4" result="pass">14 of 19 findings applied and 5 declined; CHANGE entries L-037, L-039 and L-040.</check>
  <check n="5" result="na">No code finding was left unapplied.</check>
  <check n="6" result="pass">Only L-009's Status changed.</check>
  <check n="7" result="pass">README.md written from the code; install and usage run from a clean copy.</check>
  <summary>SPEC 0.1 closed out. 14 of 19 trim findings applied, the spike probe removed, 5 test findings declined for file safety. Open: two proposals, behavior to add to the SPEC, four doc drift items, and no tests for the three Should requirements.</summary>
</gate_report>
