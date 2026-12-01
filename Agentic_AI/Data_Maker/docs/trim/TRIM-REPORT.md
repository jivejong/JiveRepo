# TRIM REPORT: synthetic-data-generator

Repo HEAD: f04e72fe6227b75afd71bea4b2677a03ace552df
Scope: full
Tier: T1 (SPEC.md)
SPEC version: 0.3
Log: present
Lines: source 715, tests 457, ratio 63.9%

## 1. Summary

| Code units (78) | Count |
| --- | --- |
| REQUIRED | 75 |
| EVIDENCED | 2 (`ModelFailure`, L-021; `one_line`, L-044) |
| SUSPECT | 0 |
| UNKNOWN | 1 (U-001) |

| Tests (32) | Count |
| --- | --- |
| ACCEPTANCE | 31 |
| REDUNDANT | 1 (TT-001) |
| ORPHAN, COUPLED, UNCLEAR | 0 |

Findings: 0 code, 1 test, 5 clarity.
Estimated lines removable: 2 from findings. Up to about 203 more depend on answers to U-001 (42) and U-002 (about 161).
Tier used: T1.

Units counted: 7 modules (6 in `data_maker/`, 1 spike), 8 classes, 38 functions and methods, 15 module constants, 5 CLI arguments, 1 environment variable, 3 web routes, 1 dependency.

Trace of REQUIRED units:

| Where | Traces |
| --- | --- |
| `core.py` input checks, schema parsing | S-001, S-002, S-007: R-001, R-002, R-003, R-005, R-017 |
| `core.py` pipeline, CSV writing | S-001, S-004: R-004, R-006, R-007 |
| `core.py` judging, sampling, repair, report | S-003, S-005, S-006: R-008 to R-016 |
| `model.py` | D-002 to D-004; S-001, S-003, S-004, S-005, S-007: R-004, R-006, R-012, R-013, R-017 |
| `cli.py`, `__main__.py`, `__init__.py` | D-008; S-001, S-002, S-004, S-006, S-007: R-001 to R-003, R-006, R-007, R-010, R-015 to R-018 |
| `web.py` | D-009; S-008: R-019 to R-022 |
| `google-genai` | D-002; L-016 |

Inputs:

- Used: SPEC.md, docs/KICKOFF/DESIGN.md, docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, CLAUDE.md (untracked; read as the tier lock), pyproject.toml, .gitignore, source, tests, spike, git log.
- Absent: AGENTS.md, project README, ADRs, CHANGELOG, TODO and issue files, coverage reports.
- Not read: .env; BRAINSTORM.md (excluded by CLAUDE.md); HANDOFF.md (not a listed input); `.venv/`, `__pycache__/`, `out/`. uv.lock was searched only for the google-genai pin that L-016 cites.
- Tools: vulture, ruff, pyflakes, deptry, coverage, radon, knip, depcheck and ts-prune are not installed (checked on PATH; the Python ones also as system modules). Reference search (grep) and a read-only AST pass for function lengths were used.

Line counts are physical lines. Source is `data_maker/*.py`; the spike is excluded. Tests are `tests/*.py`, including `fake_model.py`.

Paths below are relative to the project root. Git tracks this folder as `Agentic_AI/Data_Maker/`.

## 2. Code findings

None.

Evidence:

- Unreferenced code (B7): a word search for every `def`, `class` and upper-case constant across `data_maker/`, `tests/` and `spikes/` found a single occurrence only for names a framework calls (`do_GET`, `do_POST`, `setUp`, and the three TestCase classes). Imports, dataclass fields and names that are common words were checked by reading each file.
- Dependencies (B8): one, google-genai, imported at `data_maker/model.py:6-7`.
- Non-goals and later items (B1): none implemented in the source read.
- Open proposals L-035, L-036, L-046, L-047: none implemented.
- Parameters (B5): `main(argv, model)`, `create_server(port)`, `send_text(disposition)` and `check_inputs(schema_file)` each take more than one value across product and test callers.
- Single-implementation interface (B2): `ModelService` is named by DESIGN D-004.
- Retries, caching, async, config system (tier T1): none.

## 3. Promotion candidates

Deliberate behavior the SPEC does not state. Recommendation for each: add it to the SPEC through the requirements stage; do not delete it.

| ID | Behavior | Location | Evidence |
| --- | --- | --- | --- |
| P-001 | A non-quota model failure gives a one-line error; generation runs keep their counts, the CLI exits 1, the web page shows the error | `model.py:170-190`, `core.py:288-289`, `cli.py:87-98`, `web.py:39-40` | L-021, L-033, L-045 |
| P-002 | Prompts state today's date and how to count an age (L-035, open, reports the age wording is still unreliable) | `model.py:78-85` | L-022, L-031 |
| P-003 | A quota stop during judging writes the rows awaiting a verdict; during repair, rejected rows stay out | `core.py:281-286` | L-030, L-039 |
| P-004 | Missing output folders are created | `cli.py:39` | L-017 |
| P-005 | A repair that writes the same CSV line as the rejected row is dropped | `core.py:258-260` | L-037 |
| P-006 | Rejected: whitespace-only description, schema with no fields, unnamed field, non-lowercase type. Field names are case-sensitive. L-023 says this is pending your review | `core.py:42-61`, `core.py:86` | L-023 |
| P-007 | A row with no verdict is dropped and counted judged and rejected; a run that never reaches 100 valid rows reports 100%; a failed repair counts as a schema failure; an unusable suggestion exits non-zero | `core.py:223-237`, `core.py:176-183`, `core.py:256-257`, `cli.py:74-77` | DESIGN Assumptions (accepted 2026-11-29) |
| P-008 | A report file that cannot be written gives an error naming its path | `cli.py:93-96` | L-040 |
| P-009 | Web: download before any run returns 404; the key is checked at server start | `web.py:64-68`, `web.py:101` | L-045 |
| P-010 | A schema file may start with a byte order mark | `core.py:67-68` | Code comment only; no log entry |

## 4. Doc drift

No project README exists. SPEC claims the code does not meet as written:

| ID | SPEC claim | Code |
| --- | --- | --- |
| DD-001 | R-010: a closing line "at the end of every run". R-015: the report "at the end of every run". R-016: a report file | Web runs print no closing line and write no report file (`web.py:47-57`). Suggestion mode prints neither report nor closing line (`cli.py:28-30`). L-042 and L-045 record this reading; the SPEC does not. |
| DD-002 | R-013: one repair attempt "on each row the judge rejects" | A row with no verdict is counted as rejected (`core.py:224-228`) but gets no repair (`core.py:233-237`). DESIGN Assumptions and L-039 record this; the SPEC does not. |

## 5. Test findings

### TT-001 Inline-header test repeats an assertion
Location: tests/test_cli.py:92-93
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior: move the inline run's `[HEADER]` assertion into the schema-file test (line 86), rename that test to cover both R-002 criteria, and delete `test_r002_inline_schema_gives_the_same_header`. The inline header is also asserted at line 79.
Lines: 2

Test budget (B12): 457 test lines against 715 source lines is 63.9%; the cap is 250 lines (35%). After TT-001 it is 455 lines (63.6%). The remaining tests are ACCEPTANCE tests and their support code, so the cap cannot be met without removing ACCEPTANCE tests. No further ratio findings. No SPEC constraint mandates exhaustive test vectors.

Depth against tier T1: T1 asks for tests of Must acceptance criteria only. The suite also tests Should items R-013 to R-022 and some cases no criterion names. PLAN done checks require unit tests for S-005 to S-008, and those tests verify acceptance criteria, so they are not listed as findings. See U-002.

## 6. Clarity findings

### TC-001 `schema_valid_parts` does several jobs behind one name
Location: data_maker/core.py:148-169, consumed at 267-283
Rule: CL2
What: It calls the model, filters by schema, adds failures to `totals` and splits batches at row 100, then yields an unnamed three-item tuple whose third item is `tail` in the generator and `later_rows` in `run`.
Serves: R-004, R-005, R-009
Action: split: separate batch generation and schema filtering from the split at row 100, and use one name for the later rows.
Risk: Medium: the quota-stop bookkeeping in `run` (R-006) depends on the order and content of the parts.
Lines: 25

### TC-002 `judge_part` judges, tallies and partitions
Location: data_maker/core.py:210-238
Rule: CL2
What: Its docstring needs two jobs: return rows to write and rows to repair, and add the verdicts to `totals`.
Serves: R-008, R-011, R-013, R-015
Action: split: move the verdict tally (lines 227-230) into a function named for it.
Risk: Low: one caller; counts are asserted by the R-008, R-011 and R-015 tests.
Lines: 12

### TC-003 `sample_rate_for` and `sample_rate_from` differ by one preposition
Location: data_maker/core.py:172-183, 279
Rule: CL1
What: Neither name says that one looks up the R-009 table and the other fixes the rate once row 101 is reached.
Serves: R-009
Action: rename, for example `rate_for_rejections` and `rate_after_part`.
Risk: Low: both are used only inside core.py.
Lines: 4

### TC-004 Input-error formatting written three times
Location: data_maker/cli.py:35, data_maker/cli.py:65, data_maker/web.py:54
Rule: CL5
What: `f"error: {message}" for message in ...` is repeated for the CLI run, suggestion mode and the web form.
Serves: R-001, R-003, R-017, R-019
Action: deduplicate: one function in cli.py that returns the prefixed lines, used at all three sites.
Risk: Low: output text is unchanged.
Lines: 5

### TC-005 `row_1` and `row_99` hold verdict lists
Location: tests/test_cli.py:147-154
Rule: CL1
What: The names read as rows but hold scripted verdicts that reject row 1 or row 99.
Serves: R-006
Action: rename, for example `rejects_row_1` and `rejects_row_99`.
Risk: Low: local test variables.
Lines: 7

## 7. Log entries and TR4

Active entries that failed TR4: none. Cited files, tests and functions exist, and the test counts cited by the SLICE entries match the `def test_` count at each slice commit. Not checkable from the repository, and accepted as recorded: user instructions, test results and live or stub runs (nothing was executed).

SPECULATIVE design decisions: none (D-001 to D-010 are ACTUAL and trace to R-IDs).

SPECULATIVE log entries (justify nothing on their own):

| Entry | Status | Code produced | Carried by |
| --- | --- | --- | --- |
| L-013 | accepted | `__pycache__/` in .gitignore | L-014 |
| L-019 | accepted | `ModelFailure` and its handling | L-021 |
| L-020 | accepted | date in `prompt_header` | L-022 |
| L-028 | accepted | age sentence in `prompt_header` | L-031 |
| L-029 | accepted | write of unjudged rows on quota stop | L-030 |
| L-035 | open | none | n/a |
| L-036 | open | none | n/a |
| L-046 | open | none | n/a |
| L-047 | open | none | n/a |

L-038 is superseded; `fail_schema` is carried by L-040 and R-015.

Passing entries with a caveat:

- L-010 is active but states Python >=3.10; D-010 and pyproject.toml say >=3.11 (L-015).
- L-023's evidence is only its own implementation and tests. The code it covers traces to R-001 and R-002 regardless. See P-006.

## 8. UNKNOWN items

### U-001 SP-001 spike script
Location: spikes/sp001_gemini.py:1-42
Facts: PLAN SP-001 calls it a throwaway script, and the spike is complete (L-012). Nothing imports it. L-012 cites the command that runs it.
Question: Delete `spikes/sp001_gemini.py` (it stays in git history from commit 5b9a496), or keep it as runnable evidence for L-012?

### U-002 Test depth beyond tier T1
Facts: This review's rules treat Should-item tests at T1 as excess depth, and also protect acceptance tests. PLAN S-005 to S-008 done checks require these tests, and an R-013 criterion names a test stand-in.

- Should-only tests, about 161 lines: `tests/test_cli.py` R-013, R-015, R-016, R-017, R-018 tests (lines 244-311) and the `REPORT` constant (lines 20-29); all of `tests/test_web.py`; the R-013/R-014 and R-017 live tests (`tests/test_live.py:22-33`). Removing them leaves about 41% before TT-001, still over the cap. `tests/test_web.py` imports `REPORT`, so the two go together.
- Cases no acceptance criterion names: `tests/test_cli.py:82` (whitespace description), `101-102` (unnamed field, no fields), `176` (missing `--out`), `295-297` (unusable suggestion), `tests/test_web.py:44` (empty web schema), and the extra refusal points in `tests/test_cli.py:149-154`.

Question: Keep these tests as PLAN requires (and record a tier deviation), or cut to Must acceptance criteria only? Answer separately for (a) the Should-only tests and (b) the extra cases.

## 9. Gate report

<gate_report stage="trim_review" date="2026-11-30">
  <check n="1" result="pass">TT-001 and TC-001 to TC-005 have every field and name B11 or a CL rule.</check>
  <check n="2" result="na">No SUSPECT findings.</check>
  <check n="3" result="pass">REQUIRED units trace through PLAN slices, DESIGN decisions and SLICE entries, not through tests or existence.</check>
  <check n="4" result="na">No ORPHAN tests.</check>
  <check n="5" result="pass">Ratio 63.9%; depth compared with T1 (U-002); no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">git status shows only docs/trim/TRIM-REPORT.md.</check>
  <summary>No code bloat found: no unused code, unused dependency, non-goal implementation or SUSPECT unit. One redundant test (2 lines) and five clarity findings. Left unknown: whether to delete the throwaway spike (U-001, 42 lines) and whether to keep tests beyond T1 depth that PLAN requires (U-002). Two SPEC statements are narrower in code than written (DD-001, DD-002). Ten behaviors are candidates for the SPEC. The test ratio cannot reach 35% without removing acceptance tests. No project code, tests or build were run.</summary>
</gate_report>

## 10. Disposition

2026-11-30: The user closed this phase without running the execute stage because there were too few actionable findings. No finding is approved or applied. U-001 and U-002 are unanswered, so code and tests stay as reviewed.
