# TRIM REPORT: synthetic-data-generator

Repo HEAD: 71f5f5a1124f4f15997ff15e277c86039767871f
Scope: full
Tier: T1 (SPEC.md; matches the CLAUDE.md lock)
SPEC version: 0.4
Log: present
Lines: source 768, tests 553, ratio 72.0%

Previous report: [TRIM-REPORT-f04e72f.md](TRIM-REPORT-f04e72f.md) (closed with no findings applied). Its open findings are raised again here under new IDs: TT-001 → TT-002, TC-002 → TC-007, TC-003 → TC-008, TC-004 → TC-009, TC-005 → TC-010, U-001 → U-003, U-002 → U-004. TC-001 is replaced by TC-006, because S-009 rewrote that code.

## 1. Summary

| Code units (86) | Count |
| --- | --- |
| REQUIRED | 85 |
| EVIDENCED | 0 |
| SUSPECT | 0 |
| UNKNOWN | 1 (U-003) |

| Tests (37) | Count |
| --- | --- |
| ACCEPTANCE | 36 |
| REDUNDANT | 1 (TT-002) |
| ORPHAN, COUPLED, UNCLEAR | 0 |

Findings: 0 code, 1 test, 5 clarity.
Estimated lines removable: 2 from findings. Up to about 277 more depend on answers to U-003 (42) and U-004 (about 235).
Tier used: T1.

Units counted: 7 modules (6 in `data_maker/`, 1 spike), 9 classes, 45 functions and methods, 15 module constants, 5 CLI arguments, 1 environment variable, 3 web routes, 1 dependency.

`ModelFailure`, `one_line` and the BOM handling were EVIDENCED in the previous report; SPEC 0.4 now states them (R-023, R-002), so they are REQUIRED.

Trace of REQUIRED units:

| Where | Traces |
| --- | --- |
| `core.py` input checks, schema parsing | S-001, S-002, S-007, S-011: R-001, R-002, R-003, R-005, R-017 |
| `core.py` pipeline, CSV writing | S-001, S-004, S-009: R-004, R-006, R-007, R-023, R-024 |
| `core.py` judging, sampling, repair, report | S-003, S-005, S-006, S-009: R-008 to R-016, R-024 |
| `model.py` | D-002 to D-004; S-001, S-003, S-004, S-005, S-007: R-004, R-006, R-012, R-013, R-017, R-023, R-026 |
| `cli.py`, `__main__.py`, `__init__.py` | D-008; S-001, S-002, S-004, S-006, S-007: R-001 to R-003, R-006, R-007, R-010, R-015 to R-018, R-023 |
| `web.py` | D-009; S-008, S-010: R-019 to R-023, R-025 |
| `google-genai` | D-002; L-016 |

Inputs:

- Used: SPEC.md, docs/KICKOFF/DESIGN.md, docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, CLAUDE.md (untracked; tier lock), docs/trim/TRIM-REPORT-f04e72f.md (for finding IDs), pyproject.toml, .gitignore, source, tests, spike, git log.
- Absent: AGENTS.md, project README, ADRs, CHANGELOG, TODO and issue files, coverage reports.
- Not read: .env; BRAINSTORM.md (excluded by CLAUDE.md); HANDOFF.md (not a listed input); `.venv/`, `__pycache__/`, `out/`, uv.lock.
- Tools: vulture, ruff, pyflakes, deptry, coverage, radon, knip, depcheck and ts-prune are not installed (checked on PATH and in `.venv`). Evidence comes from a word-count reference search and a read-only AST pass (unused imports, function lengths), run with `python -I -B` from the scratchpad.

Line counts are physical lines. Source is `data_maker/*.py`; the spike is excluded. Tests are `tests/*.py`, including `fake_model.py`.

## 2. Code findings

None.

Evidence:

- Unreferenced code (B7): a word search for every `def`, `class` and upper-case constant across `data_maker/`, `tests/` and `spikes/` found a single occurrence only for names a framework calls (`do_GET`, `do_POST`, `setUp`, the three TestCase classes). The AST pass found no unused import in any file.
- Dependencies (B8): one, google-genai, imported at `data_maker/model.py:6-7`.
- Non-goals and later items (B1): none implemented. The R-024 regeneration is the one top-up the non_goals allow.
- Open proposals L-057, L-058: none implemented.
- Parameters (B5): `main(argv, model)`, `create_server(model, port)` and `send_text(disposition)` each take more than one value across product and test callers.
- Single-implementation interface (B2): `ModelService` is named by DESIGN D-004.
- Retries (tier T1): only the R-024 further attempt, which the SPEC tier deviation allows. No caching, async or config system.
- Function length (CL3): longest is `run` at 39 lines (`core.py:304-342`); none over 40.

## 3. Promotion candidates

Deliberate behavior the SPEC does not state. Recommendation for each: add it to the SPEC through the requirements stage; do not delete it.

| ID | Behavior | Location | Evidence |
| --- | --- | --- | --- |
| P-011 | A failed judging request replaces every unwritten row of its batch: rows outside the sample that were never sent to the judge, and rows after row 100 when the request up to row 100 fails. R-024 names only the rows awaiting the failed request's verdict | `core.py:271-278` | L-054 (user answers, 2026-11-30) |
| P-012 | A quota refusal of the further generation request writes the old rows without a verdict; a refusal of the further judging request writes the new rows | `core.py:272-274`, `core.py:324-326` | L-055 (user answer, 2026-11-30) |

Previous candidates P-001 to P-010 are now stated in SPEC 0.4.

## 4. Doc drift

No project README exists.

| ID | SPEC claim | Code |
| --- | --- | --- |
| DD-003 | R-023: a failed model-service request stops the run and reports the cause in one line. R-017 criterion 4: any model-service failure exits with a one-line message | A response that passes the finish-reason check but is not valid JSON raises `json.JSONDecodeError` from `model.py:191`, outside the `try`. The run ends in a traceback, with no report or closing line and, for a judging request, no R-024 further attempt. Not observed live. Open PROPOSAL L-058 covers it. Whether this is drift depends on whether an unreadable response counts as a failed request; see L-058. |

DD-001 and DD-002 from the previous report are resolved by SPEC 0.4 (R-010, R-015, R-016 now say "command-line generation run"; R-013 criterion 3 excludes rows with no verdict).

## 5. Test findings

### TT-002 Inline-header test repeats an assertion
Location: tests/test_cli.py:100-101
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior: add the inline run's `[HEADER]` assertion to `test_r002_schema_file_sets_the_header_in_schema_order` (line 94), rename that test to cover both R-002 criteria, and delete `test_r002_inline_schema_gives_the_same_header`. The inline header is also asserted at line 127.
Lines: 2

Test budget (B12): 553 test lines against 768 source lines is 72.0%; the cap is 268 lines (35%). After TT-002 it is 551 lines (71.7%). The remaining tests are ACCEPTANCE tests and their support code, so the cap cannot be met without removing ACCEPTANCE tests. No further ratio findings. No SPEC constraint mandates exhaustive test vectors. The ratio rose from 63.9% at f04e72f: S-009 to S-011 added 96 test lines against 53 source lines.

Depth against tier T1: T1 asks for tests of Must acceptance criteria only. The suite also tests Should items R-013 to R-025 and cases no criterion names. PLAN done checks require unit tests for S-005 to S-010, and those tests verify acceptance criteria, so they are not listed as findings. See U-004.

Coverage note: `test_r025_a_second_server_fails_and_the_first_keeps_serving` asserts an `OSError` from `create_server`; the R-025 message and exit code are covered only by the manual check in L-059.

## 6. Clarity findings

### TC-006 The batch list is shared and mutated across three functions
Location: data_maker/core.py:163-174, 253-279, 304-327
Rule: CL6
What: `unwritten_batches` yields the same list until the caller empties it, `judge_next_part` replaces its contents in place (`unwritten[:] = ...`), `run` deletes from it (`del unwritten[:part_size]`), and the quota handler relies on the `for` target rebinding the outer `unwritten`, initialised to `[]` for a refusal on the first request; a reader must hold all four to follow which rows survive.
Serves: R-006, R-009, R-024
Action: rewrite plainly: one loop in `run` that generates a batch into a local list and judges its parts in an inner `while`, with the regeneration returning the new list rather than mutating the argument.
Risk: Medium: R-006 partial writes and the R-024 quota cases (L-055) depend on exactly which rows are in the list at each refusal point; `test_r006_r010_*`, `test_r024_*` and `test_r006_r024_*` cover them.
Lines: 30

Amended 2026-11-30 (user answer "A"): applied in part. Remove `unwritten_batches`, put the batch loop and an inner `while` in `run`, and move `RunResult` construction to `run_result`. `judge_next_part` keeps replacing rows in place, because a quota refusal of the further judging request must see the new rows (L-055), and judging them in `run` would nest four levels (CL3).

### TC-007 `judge_part` judges, tallies and partitions
Location: data_maker/core.py:222-250
Rule: CL2
What: Its docstring needs two jobs: return rows to write and rows to repair, and add the verdicts to `totals`.
Serves: R-008, R-011, R-013, R-015
Action: split: move the verdict tally (lines 239-242) into a function named for it.
Risk: Low: one caller; counts are asserted by the R-008, R-011 and R-015 tests.
Lines: 12

### TC-008 `sample_rate_for` and `sample_rate_from` differ by one preposition
Location: data_maker/core.py:184-195, 319
Rule: CL1
What: Neither name says that one looks up the R-009 table and the other fixes the rate once row 101 is reached.
Serves: R-009
Action: rename, for example `rate_for_rejections` and `rate_after_part`.
Risk: Low: both are used only inside core.py.
Lines: 4

### TC-009 Input-error formatting written three times
Location: data_maker/cli.py:35, data_maker/cli.py:65, data_maker/web.py:55
Rule: CL5
What: `f"error: {message}" for message in ...` is repeated for the CLI run, suggestion mode and the web form.
Serves: R-001, R-003, R-017, R-019
Action: deduplicate: one function in cli.py that returns the prefixed lines, used at all three sites.
Risk: Low: output text is unchanged.
Lines: 5

### TC-010 `row_1` and `row_99` hold verdict lists
Location: tests/test_cli.py:159-166
Rule: CL1
What: The names read as rows but hold scripted verdicts that reject row 1 or row 99.
Serves: R-006
Action: rename, for example `rejects_row_1` and `rejects_row_99`.
Risk: Low: local test variables.
Lines: 7

## 7. Log entries and TR4

Active entries that failed TR4: none. Entries since the previous report (L-049 to L-060) cite files, functions and user answers that exist; the test counts in L-056 (35), L-059 (36) and L-060 (37) match the `def test_` count at commits 75fec06, ab88146 and 71f5f5a. Test results and manual runs are accepted as recorded (nothing was executed).

SPECULATIVE design decisions: none (D-001 to D-010 are ACTUAL and trace to R-IDs).

SPECULATIVE log entries (justify nothing on their own):

| Entry | Status | Code produced | Carried by |
| --- | --- | --- | --- |
| L-013 | accepted | `__pycache__/` in .gitignore | L-014 |
| L-019 | accepted | `ModelFailure` and its handling | L-021; R-023 |
| L-020 | accepted | date in `prompt_header` | L-022; R-026 |
| L-028 | accepted | age sentence in `prompt_header` | L-031; R-026 |
| L-029 | accepted | write of unjudged rows on quota stop | L-030; R-006 |
| L-035 | rejected | none | L-049 |
| L-036 | accepted | regeneration in `judge_next_part` | L-051; R-024 |
| L-046 | rejected | none | L-050 |
| L-047 | accepted | `WebServer.allow_reuse_address = False` | L-052; R-025 |
| L-057 | open | none | n/a |
| L-058 | open | none | n/a (see DD-003) |

L-038 is superseded; `fail_schema` is carried by L-040 and R-015.

Caveat: L-010 is active but states Python >=3.10; D-010 and pyproject.toml say >=3.11 (L-015).

## 8. UNKNOWN items

### U-003 SP-001 spike script
Location: spikes/sp001_gemini.py:1-42
Facts: PLAN SP-001 calls it a throwaway script, and the spike is complete (L-012). Nothing imports it. L-012 cites the command that runs it. Unanswered as U-001 in the previous report.
Question: Delete `spikes/sp001_gemini.py` (it stays in git history from commit 5b9a496), or keep it as runnable evidence for L-012?

### U-004 Test depth beyond tier T1
Facts: This review's rules treat Should-item tests at T1 as excess depth, and also protect acceptance tests. PLAN S-005 to S-010 done checks require these tests, and an R-013 criterion names a test stand-in. Unanswered as U-002 in the previous report; S-009 and S-010 have since added more.

- Should-only tests, about 235 lines: `tests/test_cli.py` R-013 to R-018 tests (lines 256-323), R-023/R-024 tests (lines 325-387) and the `REPORT` constant (lines 20-29); all of `tests/test_web.py`; the R-013/R-014 and R-017 live tests (`tests/test_live.py:22-33`); and the `FakeModel` support only they use (`repairs`, `suggestion`, `failed_calls`, `batches`, `requested_counts`). Removing them leaves about 41%, still over the cap. `tests/test_web.py` imports `REPORT`, so the two go together.
- Cases no acceptance criterion names: `tests/test_cli.py:147-149` (non-string value, thousands separator, compact date), `187-188` (folder as `--out`, missing `--out`), `309` (empty suggestion), `tests/test_web.py:44` (empty web schema), the extra refusal points in `tests/test_cli.py:160-166`, and the L-054 cases in `tests/test_cli.py:359-361`.

Question: Keep these tests as PLAN requires (and record a tier deviation in the SPEC), or cut to Must acceptance criteria only? Answer separately for (a) the Should-only tests and (b) the extra cases.

## 9. Gate report

<gate_report stage="trim_review" date="2026-11-30">
  <check n="1" result="pass">TT-002 and TC-006 to TC-010 have every field and name B11 or a CL rule.</check>
  <check n="2" result="na">No SUSPECT findings.</check>
  <check n="3" result="pass">REQUIRED units trace through PLAN slices, DESIGN decisions, SLICE entries and commit R-IDs, not through tests or existence.</check>
  <check n="4" result="na">No ORPHAN tests.</check>
  <check n="5" result="pass">Ratio 72.0%; depth compared with T1 (U-004); no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">Only docs/trim/ changed: TRIM-REPORT.md renamed to TRIM-REPORT-f04e72f.md and a new TRIM-REPORT.md written.</check>
  <summary>No code bloat: no unused code or import, no unused dependency, no non-goal implementation, no SUSPECT unit. S-009 to S-011 added code that traces to R-023 to R-025 and R-002. One redundant test (2 lines) and five clarity findings, four carried from the previous report and one new (TC-006, shared mutable batch list). Two promotion candidates from L-054 and L-055. One possible doc drift (DD-003): an unreadable model response ends in a traceback, which open proposal L-058 covers. Left unknown: the spike (U-003, 42 lines) and test depth beyond T1 (U-004, about 235 lines). The test ratio rose to 72.0% and cannot reach 35% without removing acceptance tests. No project code, tests or build were run.</summary>
</gate_report>

## 10. Disposition

2026-11-30, user answers:

- U-003: "delete the spike script". Becomes T-001.
- U-004 (a): "Keep the tests for should". No finding. The T1 tier rule tests Must criteria only, so the SPEC needs a tier deviation for Should-item tests; that belongs to the requirements stage, not the execute stage.
- U-004 (b): "remove the extra cases". Becomes TT-003 to TT-006.
- "Approve all TC": TC-006, TC-007, TC-008, TC-009, TC-010 approved.
- TT-002: approved ("TT approve", 2026-11-30).

Correction to U-004 (b): on re-checking against the SPEC, these listed cases sit inside a criterion and stay: `tests/test_cli.py:147-149` (R-005 "does not parse as its type", with DC-01/DC-02 formats), `tests/test_cli.py:187` folder as `--out` (R-007 criterion 3, unwritable path), `tests/test_cli.py:309` empty suggestion (R-017 criterion 4). Within the refusal points, `refused_call` 3 (repair refusal, R-006 criterion 3) and 5 (judging refusal, R-006 criterion 2) stay. Within the R-024 cases, lines 355 and 357 (criteria 1 and 4) stay.

Approved for the execute stage: T-001, TT-002, TT-003, TT-004, TT-005, TT-006, TC-006, TC-007, TC-008, TC-009, TC-010.

### T-001 SP-001 spike script
Location: spikes/sp001_gemini.py:1-42
What: A finished throwaway spike script that nothing imports.
Rule: B7
Why suspect: word search finds no import of `sp001_gemini` in `data_maker/` or `tests/`; PLAN SP-001 calls it a throwaway script; its result is recorded in DESIGN SP-001 and L-012; user answer to U-003.
Created by: 5b9a496; L-012
Blast radius: no callers or tests. The PLAN SP-001 done-check command and L-012 Evidence name the file; both are historical records and stay as written, and the file remains in git history at 5b9a496. The `spikes/` folder becomes empty.
Risk: Low: nothing runs it.
Action: delete
If wrongly removed: none (R-006 depends on the recorded result, not the script).
Orphan tests: none
Lines: 42

### TT-003 Extra quota-refusal points
Location: tests/test_cli.py:159-166
Class: REDUNDANT
Rule: T1 tier rule (test Must acceptance criteria only); B11
Tied to: none
Action: drop the cases for `refused_call` 1, 7, 8 and the `row_99` case (lines 161, 164, 165, 166); keep the cases for 3 and 5. With `row_99` gone, `row_99` no longer exists for TC-010 to rename, and the comment on lines 156-157 about the straddling third batch no longer applies; reword or drop it.
Lines: 6

### TT-004 Missing `--out` case
Location: tests/test_cli.py:188
Class: UNCLEAR
Rule: T1 tier rule; B11
Tied to: none
Action: drop the `("--out", None)` case from the R-007 table; iterate over `cases` only.
Lines: 1

### TT-005 L-054 regeneration case
Location: tests/test_cli.py:351-352, 360-361
Class: REDUNDANT
Rule: T1 tier rule; B11
Tied to: none
Action: drop the case for rows after row 100 and its comment (lines 360-361), plus `short, lost_short` and their comment (lines 351-352), which only that case uses. It tests L-054, which the SPEC does not state (P-011); if P-011 is later promoted into R-024, it becomes an acceptance test again. Keep the case at lines 358-359.
Lines: 4

Amended 2026-11-30 (user answer "Keep"): this finding first also dropped the case at lines 358-359. That case is the only one that checks R-024 criterion 1, "judged under the same sampling rules", below a 100% sample rate, so it stays.

### TT-006 Empty web schema case
Location: tests/test_web.py:44
Class: UNCLEAR
Rule: T1 tier rule; B11
Tied to: none
Action: drop the `{"schema": ""}` case; with one case left, replace the table and `subTest` loop with a direct assertion for row count 9.
Lines: 5

Lines removable after disposition: 42 (T-001) + 18 (TT-002 to TT-006). Test ratio after TT-002 to TT-006: about 535 / 768 = 69.7% (source unchanged by T-001, which is outside the count).
