Repo HEAD: dea0fcdbc5ae530aefa6598f735da63a73147656
Scope: full
Tier: T1 (SPEC.md)
SPEC version: 0.1
Log: present
Lines: source 882, tests 580, ratio 66% (source excludes spikes/sp001_probe.py, 115 lines)

# Trim report: local-file-cleanup-agent

## 1. Summary

| Set | Total | REQUIRED | EVIDENCED | SUSPECT | UNKNOWN |
| --- | --- | --- | --- | --- | --- |
| Functions and classes | 61 | 59 | 2 (`is_link`, `review_failure`) | 0 | 0 |
| CLI arguments | 14 | 14 | 0 | 0 | 0 |
| Declared dependencies | 7 | 7 | 0 | 0 | 0 |
| Other units flagged | 2 | 0 | 0 | 1 (`UNCLASSIFIED`) | 1 (spike probe) |

Tests: 26 functions; 13 ACCEPTANCE and kept, 1 rewrite, 12 removable.

Findings: 1 code, 15 test, 3 clarity. Estimated removable: 5 source lines, 160 test lines (115 more if U-001 is answered "delete").

Test ratio after all TT findings: about 420 / 877 = 48%, still over the 35% cap of B12. The rest is ACCEPTANCE tests and shared setup, so the ratio is reported and trimming stops there.

Tools: vulture and ruff are not installed, so reference evidence is from reading every source and test file. No coverage report exists.

## 2. Code findings

### T-001 Dead "not classified yet" fallback

Location: file_cleanup/planner.py:9-11, 31
What: `build_plan` falls back to `UNCLASSIFIED` for a record with no decision, but every record now has one.
Rule: B4
Why suspect: The only caller is `__main__.py:67`; `classify_records` returns a decision for each kept record (`classifier.py:38-41`, all paths of `classify_record`) and `__main__.py:66` adds one for each duplicate. No test mentions "not classified yet".
Created by: commit b86dc578 (L-009); obsolete since S-006 (dea0fcdb's parent e2ade618)
Blast radius: `build_plan` only.
Risk: Low: a missing decision would raise `KeyError` instead of planning `keep`.
Action: delete; use `decisions[record.src_path]`
If wrongly removed: R-008
Orphan tests: none
Lines: 5

## 3. Promotion candidates

Deliberate behavior that SPEC.md does not state. Add through the requirements stage; do not delete.

- Links and junctions are not followed, and a destination inside the source is not scanned (L-007).
- An in-place run skips `_logs`, `_Quarantine`, `_Duplicates` and `_Review`, and does not move a file already in its target folder (L-011, L-031).
- An unreadable file warns and stays in the plan (L-015). A bad model reply or damaged scan goes to `_Review` (L-020, L-028).
- A failed move or restore warns, the run continues and exits 1 (L-032).
- `_Duplicates` is not offered to or accepted from the model (L-022).
- Model decisions are cached by a hash of the request (L-021).
- A `quarantine` decision below the confidence threshold goes to `_Review`, not `_Quarantine` (PLAN.md Notes; `validator.py:18-21`). This qualifies R-009.
- `--snippet-chars`, `--min-chars` and `--tier2-mode` flags (DESIGN.md, PLAN.md).

## 4. Doc drift

- README.md does not exist.
- DC-03 lists `_Duplicates` as an approved folder; the model is never offered it (`config.py:166-168`, L-022).
- DC-02 says `reason` is a single line; only the prompt asks for that, the schema does not check it (`validator.py:12`).
- R-002 names hidden and system directories; only dot-prefixed and named folders are skipped, so a Windows folder with the hidden attribute is scanned (`scanner.py:41`).
- SPEC.md open_questions and the "open" assumption on the Tier 2 default were settled in DESIGN.md (D-002, D-005) and are still listed as open.

## 5. Test findings

The format has no class for "deeper than the tier requires"; those findings are marked REDUNDANT with the T1 rule. T1 rule used below: "Test the acceptance criteria of Must items through observable behavior only."

TT-004, TT-005, TT-008 and TT-012 are the only guards on behavior that protects files during a move. The tier rule makes them findings; declining them is reasonable.

### TT-001 Collision naming tested through the internal function

Location: tests/test_apply_undo.py:74-85 (and the import at :9)
Class: COUPLED
Rule: T1 (observable behavior only), B10
Tied to: none
Action: drop; `test_r011_existing_destination_file_is_preserved` covers the R-011 criterion. This loses the case-only-collision and `_2` cases.
Lines: 12

### TT-002 Tier 1 tests read the manifest table

Location: tests/test_tier1_extract.py:30-53
Class: COUPLED
Rule: B10
Tied to: none
Action: rewrite to assert the snippet in the model request and the tier in the plan CSV; drop the new-cap re-extract assertions (lines 51-53, beyond T1).
Lines: 3

### TT-003 Image-only PDF tested twice

Location: tests/test_tier1_extract.py:56-59
Class: REDUNDANT
Rule: B11
Tied to: none
Action: drop; `test_r005_scan_is_sent_to_the_vision_model_or_ocr` asserts `tier2_vision` for a scanned PDF.
Lines: 4

### TT-004 Failed rename and cross-drive move

Location: tests/test_apply_undo.py:115-142
Class: REDUNDANT
Rule: T1 (failure mode)
Tied to: none
Action: drop. Cited by L-032; this is the only test of the `EXDEV` branch (L-033).
Lines: 28

### TT-005 Settings validation

Location: tests/test_classifier.py:95-110
Class: REDUNDANT
Rule: T1 (failure mode)
Tied to: none
Action: drop. This is the only test that a taxonomy folder cannot point outside the destination.
Lines: 16

### TT-006 Ollama failure

Location: tests/test_classifier.py:74-92
Class: REDUNDANT
Rule: T1 (failure mode)
Tied to: none
Action: drop. Cited by L-020.
Lines: 19

### TT-007 Unreadable born-digital file

Location: tests/test_tier1_extract.py:62-79
Class: REDUNDANT
Rule: T1 (failure mode)
Tied to: none
Action: drop. Cited by L-015.
Lines: 18

### TT-008 In-place re-run

Location: tests/test_apply_undo.py:145-151
Class: REDUNDANT
Rule: T1 (not a Must acceptance criterion)
Tied to: none
Action: drop. Cited by L-031.
Lines: 7

### TT-009 Damaged scan

Location: tests/test_tier2.py:78-92
Class: REDUNDANT
Rule: T1 (failure mode)
Tied to: none
Action: drop. Cited by L-028.
Lines: 15

### TT-010 Hash reuse

Location: tests/test_dedupe_cache.py:38-47
Class: REDUNDANT
Rule: T1 (Should item R-013)
Tied to: none
Action: drop
Lines: 10

### TT-011 Endpoint and model configuration

Location: tests/test_classifier.py:63-71
Class: REDUNDANT
Rule: T1 (Should item R-014)
Tied to: none
Action: drop
Lines: 9

### TT-012 In-place run skips _logs

Location: tests/test_skeleton.py:52-55
Class: REDUNDANT
Rule: T1 (not a Must acceptance criterion)
Tied to: none
Action: drop. Cited by L-011.
Lines: 4

### TT-013 Decision cache

Location: tests/test_classifier.py:50-60
Class: REDUNDANT
Rule: T1 (Should item R-013, failure mode)
Tied to: none
Action: rewrite to keep only the `--taxonomy` case, which covers the configurable list in R-006. Cited by L-020.
Lines: 8

### TT-014 Low-confidence row

Location: tests/test_classifier.py:29
Class: REDUNDANT
Rule: T1 (Should item R-012)
Tied to: none
Action: drop the row
Lines: 1

### TT-015 Unused imports after TT-004

Location: tests/test_apply_undo.py:1, 3
Class: ORPHAN
Rule: B7
Tied to: none (follows TT-004)
Action: delete with TT-004; skip if TT-004 is declined
Lines: 0 (counted in TT-004)

## 6. Clarity findings

### TC-001 `classify_text` also sends images

Location: file_cleanup/classifier.py:116, 66
Rule: CL1
What: The name says text, but the function posts the vision request too.
Serves: R-005, R-007
Action: rename to `request_decision`
Risk: Low: one caller. PLAN.md names the old function, so log a DEVIATION.
Lines: 2

### TC-002 The `_logs` folder is built in three places

Location: file_cleanup/__main__.py:27, file_cleanup/planner.py:38, file_cleanup/executor.py:81
Rule: CL5
What: `destination / "_logs"` is repeated, plus the literal in `scanner.py:10`.
Serves: R-008, R-010, R-013
Action: deduplicate with one constant
Risk: Low: a path constant.
Lines: 5

### TC-003 `build_parser` is 64 lines

Location: file_cleanup/config.py:90-153
Rule: CL3
What: Fourteen arguments in one function, over the limit of about 40 lines.
Serves: R-001, R-014
Action: split into run options and classification options
Risk: Low: argument definitions only.
Lines: 8

## 7. Log entries that failed TR4, and SPECULATIVE decisions

- L-017 fails TR4: it cites `MIN_CHARS` in `extractor.py`, which no longer exists (S-006 added `--min-chars`). The code it covered, `needs_tier2`, is REQUIRED through R-005.
- L-009 and L-023 are still `active` but describe behavior S-006 removed (rows "not classified yet"). The leftover code is T-001.
- SPECULATIVE entries are only the open proposals L-025 and L-036. No code was built from either.

## 8. UNKNOWN

### U-001 spikes/sp001_probe.py

It is a "throwaway probe" (PLAN.md S-001) that L-006 and DESIGN.md SP-001 cite as evidence.
Question: keep it as a re-runnable check for a new model, or delete it and rely on the recorded result?

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-30">
  <check n="1" result="pass">All findings carry every field and name a rule.</check>
  <check n="2" result="pass">T-001 cites the caller trace; no analysis tool installed.</check>
  <check n="3" result="pass">No unit is REQUIRED on tests or existence alone.</check>
  <check n="4" result="na">No ORPHAN test exercises SUSPECT code.</check>
  <check n="5" result="pass">Ratio 66%, about 48% after findings; no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">Only docs/trim/ is new.</check>
  <summary>One dead fallback in the source. Test depth exceeds T1: failure-mode and Should-item tests account for most of 160 removable lines, and four of them guard file safety. Three small clarity items. One UNKNOWN: whether to keep the spike probe. L-017 cites a constant that no longer exists.</summary>
</gate_report>
