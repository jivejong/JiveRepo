# Trim report: clean_code_harness (Gemini/)

Repo HEAD: 2b671ee3cce13cefb149e24495978c6d07e85b52
Scope: full
Tier: T1 (SPEC.md `<tier>`; matches AGENTS.md lock)
SPEC version: 0.10
Log: present
Lines: source 1417, tests 552, ratio 39.0%

Inputs used: SPEC.md, docs/KICKOFF/DESIGN.md, docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, AGENTS.md, .agents/hooks.json, .gitignore, harness/*.py, tests/*.py, git log scoped to Gemini/. Not present: README, ADRs, CHANGELOG, issue or TODO files, coverage reports. Not read: docs/KICKOFF/BRAINSTORM.md (archived; AGENTS.md forbids it). Tools: vulture, knip, ts-prune, and depcheck are not installed; evidence is grep reference counts plus reading the code. Lines are non-empty lines, counted the way DC-07 counts them.

## 1. Summary

| Class | Count |
| ----- | ----- |
| REQUIRED | 100 functions, 4 classes, 11 CLI subcommands, .agents/hooks.json (5 events), .gitignore. All except those listed below |
| EVIDENCED | 3: direct-Python pre-commit shebang (L-017), PostInvocation banner and Stop NO_TOOL_CALL filter (L-019), B12 ratio above 35% (L-022) |
| SUSPECT | 5 code findings (T-001 to T-005) |
| UNKNOWN | 2 (U-1, U-2) |
| Tests | 15 test methods, all ACCEPTANCE at method level; 3 assertion-level findings (TT-001 to TT-003) |
| Clarity | 5 (TC-001 to TC-005) |

Estimated lines removable: code about 28, tests about 9; up to about 9 more code lines depend on U-1 and U-2. Tier used: T1.

Reference check: every `def` in harness/ has at least one call site outside its definition (grep `-ow` count of 2 or more across harness/ and tests/). Every import is used. There are no dependencies (stdlib only, D-003). There are no to_delete items (greenfield).

## 2. Code findings

### T-001 Three single-use hook callbacks injected into run_hook_event

Location: harness/cli.py:428-453; harness/adapters.py:258-265, 296-307, 322-335
What: `run_hook_event` takes `run_check_fn`, `new_session_fn` and `run_cli_fn`, each of which always receives the same cli.py function. Two of those functions (`_run_check_captured` and `_run_new_session_quiet`) only re-implement what `_run_human_cli_captured` already does: they run one CLI command and capture its output.
Rule: B5 (parameters with one value), B2 (wrappers with one call site), CL5
Why suspect: grep finds exactly one caller each for `_run_check_captured`, `_run_new_session_quiet` and `_run_human_cli_captured` (cli.py:453). No DESIGN decision names callback injection; D-006 names "one Antigravity hook adapter" only.
Created by: 5bb06e2 (S-009), 329f0d5 (S-010)
Blast radius: `_handle_stop` and `_handle_session_start` call sites; test_R004_R007_stop_post_invocation_and_session_start, test_R009_pre_prompt_human_only_channel
Risk: Medium: these hooks are the R-007 and R-009 runtime path, and adapters.py cannot import cli.py at module level without a circular import.
Action: simplify. Pass one captured runner, for example `run_cli_fn(ctx, ["check"])` and `run_cli_fn(ctx, ["new-session", "--session-id", id])`, and delete `_run_check_captured` and `_run_new_session_quiet`.
If wrongly removed: R-007 (Stop feedback), R-004 (session-start unlock), R-009
Orphan tests: none
Lines: 10

### T-002 .harness/ filter in tree_fingerprint guards a state the exclude invariant rules out

Location: harness/state.py:125-133, 140-141
What: `_status_without_harness` re-parses porcelain output to drop `.harness/` lines before hashing. However, `start` (the only command that arms a stage) calls `ensure_harness_exclude` first, so git status never lists `.harness/`.
Rule: B4
Why suspect: DC-02 defines tree_fingerprint as a hash of `git status --porcelain -- <project_rel>` plus `git diff`, with no filter. Every path that writes `active_stage` goes through `_cmd_start`, which calls `ensure_harness_exclude` (grep `"active_stage"] =` returns cli.py:105 and cli.py:263, which writes None). The filter also duplicates porcelain parsing in gates.py:61-72.
Created by: 5bb06e2
Blast radius: compute_tree_fingerprint (cli.py start, check, strike; adapters.py stop); test_R005_R008_circuit_breaker_and_reset
Risk: Medium: if a user deletes the exclude line by hand, the first status.log write changes the fingerprint once.
Action: delete
If wrongly removed: R-005 (no strike on an unchanged tree)
Orphan tests: none
Lines: 10

### T-003 Swallowed chmod error on pre-commit install

Location: harness/adapters.py:57-60
What: `hook_path.chmod(0o755)` is wrapped in `try/except OSError: pass` on a file the same function wrote one line earlier.
Rule: B4; T1 tier rule (errors name the input and the cause, then exit non-zero)
Why suspect: the owner of a file it just wrote can always chmod it on POSIX, and Windows `Path.chmod` does not raise for mode bits. No log entry or requirement mentions chmod.
Created by: bb4c585
Blast radius: install; test_R006_install_and_monorepo_idempotency
Risk: Low: if chmod ever does raise, install fails with a traceback instead of passing silently.
Action: delete (keep the bare `hook_path.chmod(0o755)`)
If wrongly removed: R-006 (install)
Orphan tests: none
Lines: 3

### T-004 Empty-index check before git commit duplicates the commit-failure branch

Location: harness/cli.py:414-416
What: after `git add`, the code checks for an empty index and exits 1. When nothing is staged, `git commit` itself fails, and lines 417-421 already print that error and exit 1.
Rule: B4
Why suspect: R-006 and DC-01 require refusing foreign staged paths and staging only `<project>/`, and say nothing about an empty commit. The outcome is exit 1 in both branches.
Created by: 5bb06e2
Blast radius: `commit --auto` only
Risk: Low: only the error text changes, from the harness message to git's "nothing to commit".
Action: delete
If wrongly removed: R-006
Orphan tests: none
Lines: 3

### T-005 Fallbacks for values that internal code always sets

Location: harness/cli.py:301; harness/cli.py:308; harness/gates.py:194-195
What: (a) `_update_stage_progress` ends in `return 0` after branches that cover every value in VALID_STAGES. (b) `prev_key` falls back to rebuilding `stage:target` when `strike_key` is empty, but `start` and every passing check set `strike_key`. (c) `_load_log_schema` tests `values is None` and builds a fallback message, but `_parse_schema_values` never returns (None, None).
Rule: B4, B7
Why suspect: VALID_STAGES = ("4", "5a", "5b", "6a", "6b") is enforced by argparse choices. `strike_key` is written at cli.py:116, 310, 320 and 362. The return statements of `_parse_schema_values` (gates.py:173, 176, 179, 180) always pair None with an error string.
Created by: cb9baa4, 5bb06e2
Blast radius: none outside the three functions
Risk: Low: (b) matters only for a state.json written by hand without `strike_key`, which the tests do in `_arm`, but no test asserts strikes there.
Action: simplify
If wrongly removed: R-005 (b), R-002 (c)
Orphan tests: none
Lines: 2

## 3. Promotion candidates

- `approve` refuses while ESCALATED (cli.py:209-211). See U-1. If it is kept, add it to R-005 or R-011.
- `!harness` rejects subcommands other than approve, reset and new-session with an R-009 message (adapters.py:286-289). SPEC defines no behavior for other subcommands.
- The shell guard blocks a `core.hooksPath` override in any git command, not only in `commit` (adapters.py:173-174). R-006 names only the `commit` form.
- The B12 extension list adds .jsx, .tsx, .c, .cc, .cpp, .h, .hpp, .rb, .kt and .swift, and the exclusions add `__pycache__`, `.venv`, `venv` and `.pytest_cache` (gates.py:17-24). DC-07 says "including", so this is allowed, but the list is not pinned. Pin it in DC-07.
- `block` requires active stage 5b or 6b and a non-empty reason (cli.py:141-150). DC-01 implies this but does not state it.

## 4. Doc drift

- FIXED 2026-12-09 (L-024, user instruction): the pre-commit dispatcher ignored an explicit `--prompt-dir`. `run_pre_commit_dispatch` calls `resolve_project(str(proj), None)` (adapters.py:93), so it lints against `<project>/prompts/`. DC-01 and DC-03 allow prompts at the monorepo root through `--prompt-dir`, and this repository's own hooks.json passes `../prompts`. For Gemini/ there is no Gemini/prompts/, so while a stage is armed every `git commit` that touches Gemini/ fails with "R-002: missing .../prompts/engineering-log-standard.md". R-006 says pre-commit runs "the single affected armed project's read-only gatekeeper"; in this layout it cannot pass. This is a correctness gap, not a trim item.
- FIXED 2026-12-09 (L-025, user instruction): the R-006 shell guard did not catch `git commit -S -n` or `git commit -u -n`. A read-only probe of `_check_shell_tool` returned `allow` for both and `deny` for `git commit -n`. Cause: `-S` and `-u` are in COMMIT_VALUE_FLAGS (adapters.py:32), but git attaches their optional values (`-S<keyid>`, `-u<mode>`), so the next token (`-n`) is skipped. The four R-006 criterion forms are blocked.
- DC-07 excludes "the harness's own directory", but `_is_excluded_dir` counts it when the project is the harness itself (gates.py:425-426). The code follows PLAN S-010's B12 self-audit. SPEC DC-07 and PLAN S-010 disagree; record which one governs.
- DESIGN D-003 still describes a `#!/bin/sh` shim. The code writes `#!<python>`, as active DEVIATION L-017 records. D-003 text is stale.

## 5. Test findings

B12: 552/1417 = 39.0%, over the 35% cap by 56 lines. Active DEVIATION L-022 (user instruction, 2026-12-09) covers this. Removing every non-ACCEPTANCE fragment below brings it to about 38.3%. The remaining excess is ACCEPTANCE tests, so the cap cannot be met without removing one; ratio reported, stopping there.

### TT-001 Assertions for Should item R-008 at T1

Location: tests/test_lifecycle.py:45-46, 122, 146 (status.log clause), 174 (sha-in-status.log clause)
Class: UNCLEAR (beyond tier: T1 tests Must items only; R-008 is priority should)
Rule: T1 tier rule; B12
Tied to: none
Action: drop the R-008 assertions. Keep line 70 (status.log naming T-003), because that is R-004 criterion 9, a Must item.
Lines: 3

### TT-002 Failure-mode cases outside the acceptance criteria

Location: tests/test_gates.py:115-117 (unparseable `Stage: broken` schema line, DC-04); tests/test_gates.py:106 (second tuple, entry deleted since HEAD, DC-04); tests/test_adapters.py:138 (`!harness check`, bare `!harness`, unclosed quote); tests/test_lifecycle.py:103 (`approve --close-out` refused while READY in 5a)
Class: UNCLEAR (beyond tier: failure modes at T1)
Rule: T1 tier rule; B12
Tied to: none
Action: drop
Lines: 4

### TT-003 Assertion on the test environment, not on the harness

Location: tests/test_adapters.py:9, 33
What it asserts: `prompts/04-build.md` exists at the repo root. The marker scan above it uses hard-coded markers and never reads that directory.
Class: UNCLEAR
Rule: B11
Tied to: none
Action: drop
Lines: 2

## 6. Clarity findings

### TC-001 Read-and-parse of ENGINEERING_LOG.md written four times

Location: harness/gates.py:160-164, 334-348, 454-458; harness/resolver.py:28-32
Rule: CL5
What: four functions each build `docs/ENGINEERING_LOG.md`, test `is_file`, read it and call `_parse_log_entries`. resolver.py also imports the private `_parse_log_entries` across modules.
Serves: R-002, R-003, R-004, R-001 (Stage 4 PLAN/DESIGN guard)
Action: deduplicate into one public `read_log_entries(project_root) -> list[LogEntry]`
Risk: Low: pure read
Lines: 12

### TC-002 Git pathspec scope and porcelain status repeated

Location: harness/state.py:137-138; harness/gates.py:98, 103-104; harness/resolver.py:94, 144
Rule: CL5
What: `["--", ctx.project_rel] if ctx.project_rel else []` appears four times, and `status --porcelain -uall` runs from three places with the same flags.
Serves: R-001, R-005, R-004, R-011
Action: deduplicate (a `ProjectContext.git_scope` property and one porcelain-status helper)
Risk: Low
Lines: 8

### TC-003 _cmd_commit does five jobs

Location: harness/cli.py:388-425
Rule: CL2
What: one 38-line function validates the message, refuses foreign staged paths, runs gates, stages and commits, and logs. Describing it needs four "and"s.
Serves: R-006
Action: split (foreign-index refusal and auto-commit into named functions)
Risk: Low
Lines: 10

### TC-004 Multi-step one-liners

Location: harness/cli.py:393 and harness/adapters.py:76 (same staged-path comprehension); harness/gates.py:62-67; harness/adapters.py:120-123; harness/adapters.py:213-216
Rule: CL6
What: nested comprehensions with conditional splits, a compound repo-root heuristic in one condition, and `next()` over an index generator, where a loop or an if would read directly.
Serves: R-006, R-001, R-007, R-009
Action: rewrite plainly
Risk: Low
Lines: 15

### TC-005 Names that mislead or abbreviate

Location: harness/gates.py:361 (`_is_protected_prompt_or_kickoff` returns a message, not a bool); harness/gates.py:130-155 (`imm`, `cur_imm`); harness/gates.py:371 (`_check_single_path`)
Rule: CL1
What: an `is_` name returns `str | None`; `imm` abbreviates "immutable lines"; `_check_single_path` does not say which check it runs.
Serves: R-001, R-002
Action: rename (for example `protected_path_violation`, `immutable_lines`, `write_boundary_violation`)
Risk: Low
Lines: 8

## 7. Log entries that failed TR4; SPECULATIVE decisions

- L-011 (SPIKE, active): Evidence cites `sp002_spike.log` lines 1-23. No such file exists anywhere in the repository (git ls-files and find, 2026-12-09). The DESIGN.md SP-002 Result corroborates the same findings, so L-019 still stands on its own Evidence (DESIGN SP-002 and test_R004_R007_stop_post_invocation_and_session_start). Code produced: none directly.
- SPECULATIVE decisions: none. D-001 to D-007 and L-001 to L-023 all carry Basis ACTUAL, and no PROPOSAL entries exist.

## 8. UNKNOWN items

- U-1 ANSWERED 2026-12-09: keep the refusal (user: "U-1 yes"). It is now a promotion candidate: add "approve is refused while ESCALATED; only reset clears it" to R-005 through the requirements stage. Original item: cli.py:209-211, `approve` refused while ESCALATED (3 lines). Question: should a human `approve` be refused while ESCALATED, so that only `reset` clears an escalation? R-005 says the escalation holds "until cleared by a human-only command (R-009)", and approve is one of those. If yes, promote the rule to R-005. If no, delete the check; note that approve would then leave `consecutive_failures` at 3.
- U-2 STILL OPEN 2026-12-09 (user: "not sure"). Resolve it with a short spike: temporarily log each hook's raw stdin payload in Antigravity and keep only the keys and tool names that appear. Original item: adapters.py:26, 29-30, 239-240, 259-263, 276, 279, 297, hook payload key and tool-name variants (about 6 lines). Question: which tool names and payload keys does Antigravity actually send? SP-001 and SP-002 recorded only `invocationNum`, `lastUserInput` and `terminationReason`, and the PLAN names `run_command`, `edit_file` and `write_file`. The snake_case alternates (`invocation_num`, `last_user_input`, `termination_reason`, `tool_input`/`toolInput`/`input`), the extra tool names (`bash`, `shell`, `execute_command`, `write_to_file`, `replace_file_content`, `multi_replace_file_content`) and the SessionStart flags (`isResume`, `isCompacted`, `reason`) have no recorded evidence. Each key you confirm is REQUIRED; each one you do not confirm becomes SUSPECT under B1.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-09">
  <check n="1" result="pass">Every T, TT, and TC finding has all fields of its format, and each Rule names B-, CL-, or a T1 tier rule.</check>
  <check n="2" result="pass">Each SUSPECT cites a grep result, a contract (DC-01, DC-02), or the return paths that rule it out.</check>
  <check n="3" result="pass">REQUIRED units trace to PLAN S-003 to S-010, SLICE entries L-012 to L-023, or commit R-IDs, not to tests or the existence of code.</check>
  <check n="4" result="na">No ORPHAN tests: no test exercises only SUSPECT code.</check>
  <check n="5" result="pass">Ratio 39.0% computed; T1 depth compared (R-008 Should and failure-mode fragments flagged); no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">git status shows only Gemini/docs/trim/ added.</check>
  <summary>The Gemini harness traces cleanly to SPEC v0.10. It has no dead functions, no unused imports, and no dependencies. Five SUSPECT findings, about 28 lines: single-use hook callbacks injected as parameters (T-001), a redundant .harness/ filter in tree_fingerprint (T-002), a swallowed chmod error (T-003), a duplicate empty-commit check (T-004), and three unreachable fallbacks (T-005). Tests are at 39.0% against the 35% cap under active DEVIATION L-022. Only about 9 assertion lines (R-008 Should, failure modes, environment check) are beyond T1, so the rest of the excess is ACCEPTANCE. Five clarity findings, chiefly a log read repeated four times. Doc drift includes two correctness gaps: pre-commit ignores --prompt-dir, and the shell guard passes `git commit -S -n` and `-u -n`. Unknown: whether approve may clear ESCALATED (U-1), and which Antigravity payload keys are real (U-2). L-011 cites a missing spike log.</summary>
</gate_report>
