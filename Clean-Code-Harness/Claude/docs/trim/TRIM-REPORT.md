Repo HEAD: 2b671ee3cce13cefb149e24495978c6d07e85b52
Scope: full
Tier: T1 (SPEC.md, CLAUDE.md)
SPEC version: 0.12
Log: present
Lines: source 1026, tests 604, ratio 58.9%

## 1. Summary

- Documents used: `SPEC.md` (v0.12), `CLAUDE.md` (lock: T1, greenfield, minimalist_surgeon), `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md` (L-001 to L-057), `tests/`, and git log (6 commits touching `Clean-Code-Harness/Claude/`). Absent: `README.md`, `AGENTS.md`, ADRs, CHANGELOG, issue/TODO files, prior `docs/trim/TRIM-REPORT.md`.
- Static analysis tools (TR2): `vulture`, `pyflakes`, `ruff`, `flake8`, `pylint`, and `mypy` are not installed (not installed during review). Evidence comes from Python stdlib `ast` call-site/dead-code analysis and `Select-String` reference searches.
- Tier used: `T1` (from `SPEC.md` and `CLAUDE.md`).
- Dependencies: 0 third-party dependencies (Python 3 stdlib only, B8 clean). `.gitignore` contains only `__pycache__/` (repo hygiene, not a finding).
- Code inventory (115 top-level Python units across 10 files in `harness/`, plus 4 static files in `bindings/claude/`):
  - REQUIRED: 110 top-level Python units (105 functions, 5 classes) + 4 binding files (4 REQUIRED functions also carry EVIDENCED behaviors listed under Section 3).
  - EVIDENCED: 4 behaviors inside REQUIRED functions (no standalone EVIDENCED modules or functions).
  - SUSPECT: 8 findings (`T-001` to `T-008`: 5 helper/wrapper functions, 1 duplicate constant, 2 single-value parameters).
  - UNKNOWN: 0.
- Test inventory (41 test methods across 10 files in `tests/`, plus `tests/repo.py`):
  - ACCEPTANCE: 39 test methods (6 also carry partial excess assertions in `TT-003` to `TT-005`).
  - ORPHAN: 0.
  - COUPLED: 2 test methods (`TT-001`, `TT-002`).
  - REDUNDANT: 1 partial assertion block (`TT-005`).
  - UNCLEAR / beyond T1 tier: 2 assertion groups (`TT-003`, `TT-004`).
- Clarity findings on REQUIRED/EVIDENCED code: 4 (`TC-001` to `TC-004`).
- Estimated lines removable: 57 non-empty lines (15 source lines, 42 test lines). Clarity changes touch ~9 lines.

## 2. Code findings

### T-001 Deduplicate path relativization in `hook.edited_path`

Location: `harness/hook.py:20-27, 80`
What: `edited_path` reimplements `checks.inside_project`'s `Path(...).resolve().relative_to(project.root).as_posix()` + `except ValueError: return None` utility instead of calling `checks.inside_project`.
Rule: B1, B2
Why suspect: AST reference scan found `edited_path` has one call site (`hook.py:80`), while `hook.py:6` already imports `checks` and `checks.py:104-109` already defines `inside_project(project, directory)`; `hook.py:79` already holds `project`, and `DESIGN.md` does not name `edited_path`.
Created by: `d9e619b` (L-021), duplicated after `checks.inside_project` was split out in `2b671ee` (L-045)
Blast radius: `hook.handle` (`hook.py:80`); `tests/test_skeleton.py`, `tests/test_boundary.py`.
Risk: Low: `checks.inside_project(project, Path(target))` runs the identical `resolve().relative_to(project.root).as_posix()` logic and returns `None` on `ValueError`.
Action: inline
If wrongly removed: R-007 criterion 5 (pre-edit hook path resolution).
Orphan tests: none
Lines: 5

### T-002 Inline single-call forwarding wrapper `hook.read_event`

Location: `harness/hook.py:9-10, 78`
What: `read_event()` is a one-line wrapper whose body only calls `json.load(sys.stdin)`.
Rule: B2, B3
Why suspect: AST reference scan found one call site (`hook.py:78`) inside the 17-line `handle` function, and `DESIGN.md` does not name `read_event`.
Created by: `d9e619b` (L-021)
Blast radius: `hook.handle` (`hook.py:78`); all hook tests (`test_skeleton.py`, `test_boundary.py`, `test_stage4.py`, `test_strikes.py`, `test_guard.py`, `test_review.py`).
Risk: Low: direct inline substitution of `json.load(sys.stdin)`.
Action: inline
If wrongly removed: R-007 (Claude Code hook stdin parsing).
Orphan tests: none
Lines: 2

### T-003 Inline single-call helper `hook.project_dir`

Location: `harness/hook.py:16-17, 79`
What: `project_dir(event)` is a one-line helper with a single call site inside `handle`.
Rule: B2
Why suspect: AST reference scan found one call site (`hook.py:79`) inside the 17-line `handle` function, not split out under CL2/CL3, and `DESIGN.md` does not name `project_dir`.
Created by: `d9e619b` (L-021)
Blast radius: `hook.handle` (`hook.py:79`); all hook tests.
Risk: Low: direct inline substitution of `os.environ.get("CLAUDE_PROJECT_DIR") or event["cwd"]`.
Action: inline
If wrongly removed: R-007, D-011 (project folder lookup from `CLAUDE_PROJECT_DIR` or `cwd`).
Orphan tests: none
Lines: 2

### T-004 Inline single-call forwarding wrapper `checks.next_stage_4_slice`

Location: `harness/checks.py:42-43, 62`
What: `next_stage_4_slice(project)` is a one-line forwarding wrapper around `resolver.next_slice(...)` called only by `next_unit`.
Rule: B2, B3
Why suspect: AST reference scan found one call site (`checks.py:62`) inside the 7-line `next_unit` function (which already resolves review and execute stages inline), and `DESIGN.md` does not name `next_stage_4_slice`.
Created by: `0aad993` (L-027), moved to `checks.py` in `2b671ee` (L-045)
Blast radius: `checks.next_unit` (`checks.py:62`); `tests/test_stage4.py`, `tests/test_strikes.py`, `tests/test_commit.py`.
Risk: Low: direct inline substitution inside `checks.next_unit`.
Action: inline
If wrongly removed: R-004 criterion 1 (Stage 4 slice resolution).
Orphan tests: none
Lines: 2

### T-005 Inline single-call helper `gates._writable_in_review`

Location: `harness/gates.py:70-71, 84`
What: `_writable_in_review` is a one-line predicate helper with a single call site inside the 16-line `boundary` function.
Rule: B2
Why suspect: AST reference scan found one call site (`gates.py:84`), `boundary` stays under 20 lines and nesting 2 when inlined, and `DESIGN.md` does not name `_writable_in_review`.
Created by: `0aad993` (L-025)
Blast radius: `gates.boundary` (`gates.py:84`); `tests/test_boundary.py`.
Risk: Low: direct inline substitution of `_within(path, review.folder) or (close_out and path in review.close_out_paths)`.
Action: inline
If wrongly removed: R-001 criteria 1-3 (Stage 5a and 6a review and close-out write boundaries).
Orphan tests: none
Lines: 2

### T-006 Delete duplicate constant `checks.REVIEW_STAGES`

Location: `harness/checks.py:8, 150`
What: `checks.REVIEW_STAGES = ("5a", "6a")` duplicates `resolver.REVIEW_UNITS`, which `checks.py` already uses for the same stage check on lines 63 and 81.
Rule: B1
Why suspect: AST reference scan found one reference (`checks.py:150`) while `checks.py:63, 81` already check `stage in resolver.REVIEW_UNITS` (exact same keys `"5a"`, `"6a"`), and `gates.py:52` defines a different dict under the same name `REVIEW_STAGES`.
Created by: `2b671ee` (L-045)
Blast radius: `checks.test_findings` (`checks.py:150`); `tests/test_commit.py`.
Risk: Low: `resolver.REVIEW_UNITS` has identical keys `("5a", "6a")` and is already imported in `checks.py`.
Action: delete
If wrongly removed: R-012 (skipping tests during 5a/6a review passes).
Orphan tests: none
Lines: 1

### T-007 Remove single-value parameter `target_id` from `machine.arm`

Location: `harness/machine.py:21-31`, `harness/cli.py:65-66`
What: `machine.arm(state, stage, target_id)` accepts `target_id`, but its only caller always passes `None` and overwrites `"target_id"` on the next line.
Rule: B5
Why suspect: AST reference scan found one call site across `harness/` and `tests/` (`cli.py:65`: `machine.arm(current, args.stage, None)`), immediately followed by `{**armed, "target_id": checks.next_unit(project, armed)}` on `cli.py:66`.
Created by: `d9e619b` (L-021), made single-value in `2b671ee` (L-051)
Blast radius: `cli.cmd_start` (`cli.py:65-66`); all tests calling `start`.
Risk: Low: removing the parameter and `"target_id": target_id,` (since `cli.py:66` sets `"target_id"` before saving) changes no behavior.
Action: simplify
If wrongly removed: R-004, R-010 (stage arming via `start`).
Orphan tests: none
Lines: 1

### T-008 Remove single-value parameter `argv=None` from `cli.main`

Location: `harness/cli.py:201-202`
What: `main(argv=None)` accepts an `argv` argument that no caller or test ever supplies.
Rule: B5
Why suspect: AST reference scan found one call site across `harness/` and `tests/` (`harness/__main__.py:9`: `sys.exit(cli.main())`); all tests run the package as a subprocess.
Created by: `d9e619b` (L-021)
Blast radius: `harness/__main__.py:9`; all CLI subprocess tests.
Risk: Low: `build_parser().parse_args()` already defaults to `sys.argv[1:]`.
Action: simplify
If wrongly removed: DC-01 (CLI entry point).
Orphan tests: none
Lines: 0

## 3. Promotion candidates

- **`last_test` result reuse on routine Stop checks (`D-014`)**: `harness/checks.py:143-156, 180-182`, `harness/state.py:23`, `harness/hook.py:63`. Evidenced by active `L-015` (developer instruction 2026-12-09). `SPEC.md` DC-02 omits `last_test` and neither R-005 nor R-012 specifies test-result caching; recommend adding to `SPEC.md` DC-02 / R-012.
- **Two-step `reset` state transitions**: `harness/machine.py:96-100`. Evidenced by `DESIGN.md` Assumptions and `PLAN.md` (user confirmation 2026-12-09: `ESCALATED -> READY` with 0 strikes; any other status -> `IDLE`). `SPEC.md` DC-01 says only "clear ESCALATED or return to IDLE"; recommend clarifying in `SPEC.md` DC-01 / R-005.
- **Idempotent `install` over the harness's own pre-commit hook**: `harness/cli.py:8, 24-25`. Evidenced by active `L-006` (`D-006`) and `DESIGN.md` Assumptions (user 2026-12-09). `SPEC.md` R-006 criterion 6 states any existing `.git/hooks/pre-commit` exits non-zero without carving out the harness's own marker hook; recommend adding the marker carve-out to `SPEC.md` R-006.
- **`COMMIT` event logged to `.harness/status.log` on armed `commit --auto`**: `harness/cli.py:119-120`. Evidenced by `PLAN.md` S-009 and active `L-033`/`L-034`. `SPEC.md` R-008 does not list commits among the logged events; recommend adding to `SPEC.md` R-008 if desired.

## 4. Doc drift

- **R-005 target-change strike reset (`SPEC.md` R-005 statement & criterion 3; `PLAN.md` S-008)**: `SPEC.md` claims `check` resets `consecutive_failures` to 0 when `target_id` changes from `S-004` to `S-005` after 2 failures. In `harness/machine.py:56-58`, `after_check` calls `record_failure` on `if violations:` before checking whether the resolved unit changed, and `machine.block` (`machine.py:128`) leaves `target_id` and `consecutive_failures` untouched. Only a passing check (`machine.py:58`) or `start` (`machine.py:28`) resets strikes; a failing check after the active target advances increments strikes instead of resetting.
- **Harness's own B12 ratio cap (`SPEC.md` technical constraint vs `docs/ENGINEERING_LOG.md`)**: `SPEC.md` constrains the harness itself to the 35% B12 test-to-implementation cap, while actual non-empty ratio is `58.9%` (`604 / 1026`). `L-024`, `L-030`, and `L-046` raised `PLAN.md`'s `RATIO` check to `0.60` as `Type: PLAN_CHANGE` entries rather than an active `Type: DEVIATION` naming `B12` (so the harness's own `gates.ratio_findings` gate would fail on itself).
- **R-008 multi-finding `FINDING_DONE` logging (`SPEC.md` R-008)**: `SPEC.md` states a `status.log` line is appended on every completed finding, while `harness/machine.py:75-85` logs `FINDING_DONE` only for the current `target_id` (tracked as open proposal `L-056`).

## 5. Test findings

Test budget: source `1026` non-empty lines, tests `604` non-empty lines, ratio **`58.9%`** (cap: `35%`, i.e., `359` lines; `245` lines over cap). Applying `TT-001` to `TT-005` removes `42` test lines, bringing the ratio to `54.8%` (`562 / 1026`, or `55.6%` against `1011` source lines if `T-001` to `T-008` are applied). Every remaining test (39 test methods + `tests/repo.py`) is `ACCEPTANCE` for Must R-IDs; per `<test_budget>`, no `ACCEPTANCE` test is flagged on ratio alone, so findings stop here and the remaining ratio is reported.

### TT-001 Drop `D-014` test-execution call-count test

Location: `tests/test_commit.py:70-84`
Class: COUPLED
Rule: B10, B11, B12
Tied to: none
Action: drop
Lines: 15

### TT-002 Rewrite coupled `machine.after_check` unit test to CLI behavior

Location: `tests/test_strikes.py:4-5, 10, 23-34`
Class: COUPLED
Rule: B10, B11, B12
Tied to: none
Action: rewrite to test behavior
Lines: 13

### TT-003 Drop redundant `hook stop` and `check` assertions in skeleton test

Location: `tests/test_skeleton.py:16, 18, 20-23`
Class: REDUNDANT
Rule: B11, B12
Tied to: none
Action: drop
Lines: 4

### TT-004 Drop Should-item R-008 `status.log` assertions at T1

Location: `tests/test_stage4.py:57-58`, `tests/test_execute.py:42-44`, `tests/test_strikes.py:46`, `tests/test_review.py:29, 82-83`
Class: UNCLEAR
Rule: T1 (test acceptance criteria of Must items only; R-008 is priority="should"), B12
Tied to: none
Action: drop
Lines: 9

### TT-005 Drop undocumented `result=COMMIT` `status.log` assertion

Location: `tests/test_commit.py:52-53`
Class: UNCLEAR
Rule: B11, T1 (no Must R-ID specifies a COMMIT `status.log` line), B12
Tied to: none
Action: drop
Lines: 1

## 6. Clarity findings

### TC-001 Split side-effecting print out of predicate-named `cli.paused`

Location: `harness/cli.py:38-43, 55`
Rule: CL2
What: `paused(current)` both checks pause status and prints to stderr, causing `cli.py:55` to invoke a boolean-named predicate solely for its side effect (`paused(locked)`).
Serves: R-004
Action: split
Risk: Low: call `checks.report([machine.pause_message(locked)])` directly on line 55 and rename or split the check-and-report helper so the name states its side effect.
Lines: 3

### TC-002 Replace `chr(10)` with `"\n"` in `state.log_status`

Location: `harness/state.py:46`
Rule: CL6
What: `status_log.write(line + chr(10))` uses `chr(10)` instead of a plain newline literal, unlike `"\n"` ten lines below on line 56.
Serves: R-008, R-004
Action: rewrite plainly
Risk: Low: `line + "\n"` produces the identical byte with `newline=""`.
Lines: 1

### TC-003 Rename misleading `head` parameter in `machine.after_check` and `checks.run_check`

Location: `harness/machine.py:47-52, 68`, `harness/checks.py:183-185`
Rule: CL1
What: Parameter/variable `head` holds the short hash of the commit that applied a finding in Stages 5b/6b (not `HEAD`), forcing a docstring caveat and a rename to `commit` in `finish_finding`.
Serves: R-004, R-008
Action: rename
Risk: Low: local variable and positional parameter rename only (no keyword callers).
Lines: 4

### TC-004 Flatten chained slice-and-read one-liner in `git.fingerprint`

Location: `harness/git.py:83`
Rule: CL6
What: `digest.update(b"\0" + (project.root / entry[3:][len(project.prefix):]).read_bytes())` chains two slices, a path join, a file read, byte concatenation, and a digest update on one line.
Serves: R-005
Action: rewrite plainly
Risk: Low: bind `relative = entry[3 + len(project.prefix):]` on its own line before reading bytes and updating the digest.
Lines: 2

## 7. Log entries that failed TR4, SPECULATIVE decisions, and the code each one produced

- **`L-020` (DEVIATION, Status: `active`, Basis: `ACTUAL`) — failed TR4**: Evidence claims `harness/cli.py has no --prompts and cmd_hook holds the translation`, neither of which exists at HEAD (`cli.py:171, 174, 186, 196` define `--prompts`, `cmd_hook` was removed in `L-045`, and `harness/hook.py` owns the Stop translation). Should have been marked `superseded by L-045`. Produced no surviving unverified code.
- **`L-023`, `L-028`, `L-029`, `L-032`, `L-037`, `L-050` (PROPOSAL, Status: `accepted`, Basis: `SPECULATIVE`) — failed TR4 / L9**: All six carry `Basis: SPECULATIVE` and none cites the user's acceptance instruction in its own `Evidence` line (acceptance was logged separately in active `ACTUAL` decisions `L-039` and `L-052`; `L-023` also cites `harness/cli.py lint_log_file`, which moved to `harness/checks.py:87`). Because all six were promoted into active SPEC 0.11/0.12 requirements (`R-002` c7, `R-004` c13, `R-005` c5, `R-006` c8, `R-011` c5-6) or active `D-016` (`L-043`), the code they produced is independently `REQUIRED`, not `SUSPECT`.
- **`L-019` (PROPOSAL, `rejected`, `SPECULATIVE`)**, **`L-036` (PROPOSAL, `open`, `SPECULATIVE`)**, and **`L-056` (PROPOSAL, `open`, `SPECULATIVE`)**: justify nothing and produced no code.
- **SPECULATIVE DESIGN decisions**: none (all 16 decisions `D-001` to `D-016` have `Basis: ACTUAL` and trace to active R-IDs).

## 8. UNKNOWN items

None.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-09">
  <check n="1" result="pass">Every T, TT, and TC finding includes all required fields and names a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">All 8 SUSPECT code findings cite AST reference-scan evidence showing no requirement or extra call site.</check>
  <check n="3" result="pass">No unit was classified REQUIRED from test presence or code existence; all trace to SPEC 0.12, DESIGN, or active log entries.</check>
  <check n="4" result="na">Zero ORPHAN tests found; every code finding explicitly lists Orphan tests: none.</check>
  <check n="5" result="pass">Ratio computed (58.9%, 604/1026 non-empty lines), T1 depth audited (Should-item R-008 and COMMIT assertions flagged), and zero ACCEPTANCE tests flagged.</check>
  <check n="6" result="pass">git status confirms only Clean-Code-Harness/Claude/docs/trim/TRIM-REPORT.md changed.</check>
  <summary>Audited Clean-Code-Harness/Claude at HEAD 2b671ee against SPEC v0.12 (T1). The implementation is lean: 8 low-risk code findings (15 removable non-empty lines: duplicate path helper, four 1-call wrappers, one duplicate constant, two single-value parameters), 4 clarity findings on kept code, 4 promotion candidates, and 3 doc-drift items (notably R-005 target-change strike reset missing on failing checks). Test ratio is 58.9% vs the 35% B12 cap; 5 test findings remove 42 non-empty lines (two coupled tests, one redundant block, and T1-excess Should/COMMIT assertions), stopping at 54.8–55.6% because the remaining 39 tests are Must ACCEPTANCE tests. Zero UNKNOWN items remain.</summary>
</gate_report>
