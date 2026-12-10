# Engineering log: clean_code_harness

Opened: 2026-12-09
SPEC version: 0.8
Lock: tier T1; situation greenfield; style minimalist_surgeon
Standard: engineering-log-standard 1.1

## L-001 Human-only command channel via pre-prompt hook and local CLI

Date: 2026-12-09
Stage: design
Type: DECISION
What: Run human-only commands (`approve`, `reset`, `new-session`) from a local terminal or a reserved chat prefix intercepted by Antigravity `PreInvocation` and Claude Code `UserPromptSubmit` before the model runs.
Why: Intercepting user input before model invocation enables mobile Remote Control while `PreToolUse` keeps blocking agent shell calls.
Basis: ACTUAL
Evidence: R-009, R-004, R-005, R-011, DC-01; `DESIGN.md` D-001.
Traces: R-009, R-004, R-005, R-011, D-001
Status: superseded by L-007

## L-002 Shared runtime hook adapter with declarative configs and Stop-gated checks

Date: 2026-12-09
Stage: design
Type: DECISION
What: Implement one shared Python hook adapter invoked by declarative `.claude/settings.json` and `.agents/hooks.json` configs to translate `PreToolUse`, `SessionStart`, and `Stop` events and CLI exit codes.
Why: Isolating protocol translation keeps core gates single-sourced while satisfying both Claude Code and Antigravity hook contracts.
Basis: ACTUAL
Evidence: R-001, R-004, R-005, R-006, R-007, DC-01; constraint Claude Code hooks; `DESIGN.md` D-002.
Traces: R-001, R-004, R-005, R-006, R-007, D-002
Status: superseded by L-008

## L-003 Pure Python 3 stdlib implementation across CLI, hooks, and pre-commit

Date: 2026-12-09
Stage: design
Type: DECISION
What: Implement the CLI, hook adapter, and `pre-commit` logic in pure Python 3 stdlib with a minimal `#!/bin/sh` shim in `.git/hooks/pre-commit` and stdlib `unittest` tests.
Why: Pure Python 3 stdlib satisfies B8 with zero third-party dependencies, works identically under Windows and POSIX hook runners, and keeps tests compact under B12.
Basis: ACTUAL
Evidence: R-002, R-006, R-007, DC-01; constraints B8 and B12; `DESIGN.md` D-003.
Traces: R-002, R-006, R-007, D-003
Status: active

## L-004 Bump Gemini SPEC from v0.8 to v0.9 for monorepo support

Date: 2026-12-09
Stage: design
Type: PLAN_CHANGE
What: Bump `Gemini/SPEC.md` from `v0.8` to `v0.9` and append monorepo slices S-011 and S-012 to `docs/KICKOFF/PLAN.md`.
Why: Multi-project monorepos with concurrent sibling agents and an unrelated root prompts directory require project-scoped state, git checks, and commit dispatch.
Basis: ACTUAL
Evidence: `Gemini/SPEC.md` `v0.9` change log; user instructions on 2026-12-09; `PLAN.md` Gate report.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-010, R-011, D-004, S-011, S-012
Status: superseded by L-006

## L-005 Monorepo project-root scoping and shared pre-commit dispatcher

Date: 2026-12-09
Stage: design
Type: DECISION
What: Scope CLI checks, `.harness/` state, `prompts/` lookup, git queries, B12 counting, and `PreToolUse` bounds to `<project>/` with an idempotent `pre-commit` dispatcher.
Why: Project-root scoping isolates sibling agents without worktrees for distinct projects, ignores `<repo_root>/prompts/`, and rejects cross-project commits touching armed projects.
Basis: ACTUAL
Evidence: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-010, R-011; constraint Monorepo layout; `DESIGN.md` D-004.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-010, R-011, D-004
Status: superseded by L-009

## L-006 Pre-build tightening to SPEC v0.10 and consolidated 10-slice plan

Date: 2026-12-09
Stage: design
Type: PLAN_CHANGE
What: Bump `Gemini/SPEC.md` from `v0.9` to `v0.10`, fold monorepo slices S-011 and S-012 into `S-003`–`S-009`, and adopt a compact 3-module table-driven test suite.
Why: Scopes `Gemini/` to Antigravity before Stage 4 starts, prevents rewriting modules mid-build, and keeps test lines within the 35% B12 cap.
Basis: ACTUAL
Evidence: `Gemini/SPEC.md` `v0.10` change log; user instructions on 2026-12-09; `PLAN.md` Gate report.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-009, R-010, R-011, D-005, D-006, D-007, L-004, S-003, S-004, S-005, S-006, S-007, S-008, S-009, S-010
Status: active

## L-007 Antigravity-only human-only command channel via PreInvocation and CLI

Date: 2026-12-09
Stage: design
Type: DECISION
What: Scope human-only commands (`approve`, `reset`, `new-session`) to a local terminal or Antigravity `PreInvocation` chat prefix without shipping Claude Code hooks in `Gemini/`.
Why: Satisfies `R-009` on Antigravity local and Remote Control sessions while keeping `Gemini/` minimal under `D3` and bake-off isolation.
Basis: ACTUAL
Evidence: `R-009`, `DC-01`, and constraints Isolation and Antigravity hooks; `DESIGN.md` D-005.
Traces: R-009, R-004, R-005, R-011, D-005, L-001
Status: active

## L-008 Antigravity-only hook adapter and explicit prompt-dir support

Date: 2026-12-09
Stage: design
Type: DECISION
What: Implement one Antigravity hook adapter invoked by `.agents/hooks.json` with explicit `--prompt-dir` support for `PreToolUse`, `SessionStart`, and `Stop`.
Why: Enforces `DC-05`, `R-006`, and `R-007` on Antigravity and supports root-level monorepo prompts without speculative Claude Code bindings.
Basis: ACTUAL
Evidence: `R-001`, `R-006`, `R-007`, `DC-01`, `DC-03`, and Antigravity hooks constraint; `DESIGN.md` D-006.
Traces: R-001, R-004, R-005, R-006, R-007, D-006, L-002
Status: active

## L-009 Monorepo scoping, shared-checkout concurrency guards, and state invariants

Date: 2026-12-09
Stage: design
Type: DECISION
What: Scope state, git/B12 checks, and `PreToolUse` containment to `<project>/`, while adding latest-project-commit close-out, pre-stage `.git/index` checks, deduplicated `completed_slices_in_session`, `reset` preserving `test_cmd`, and empty root `<project_rel>` normalization.
Why: Closes shared-checkout concurrency traps (`R-006`, `R-011`), prevents double-counted handoffs (`R-004`) and wiped `test_cmd` (`R-005`), and fixes root `HEAD` log lookups (`R-002`).
Basis: ACTUAL
Evidence: `R-001`–`R-007`, `R-010`, `R-011`, and constraints Monorepo layout and Shared-checkout branch boundary; `DESIGN.md` D-007.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-010, R-011, D-007, L-005
Status: active

## L-010 Verify Antigravity PreInvocation human-only channel (SP-001)

Date: 2026-12-09
Stage: build
Type: SPIKE
What: Confirmed Antigravity `PreInvocation` at `invocationNum == 0` intercepts `!harness` commands outside agent tools and suppresses the model turn on desktop and mobile Remote Control using `"terminationBehavior": "terminate"` with `errorMessage` or plain `systemMessage`. Observed that `systemMessage` with `metadata.user_markdown` fails strict protojson deserialization and fails open, and official Remote Control requires Antigravity desktop (not the VS Code extension).
Why: Resolves `SP-001` for `R-009` and `D-005` by pinning the exact working `PreInvocation` output schema before `S-010` implementation.
Basis: ACTUAL
Evidence: Live tests on 2026-12-09 in Antigravity VS Code and mobile Remote Control (`antigravity.google`): `!harness err test` and `!harness sys` terminated at `invocationNum == 0` with user-visible output, `!harness approve T-001` (`metadata.user_markdown`) failed open, and `ping` passed through; recorded in `DESIGN.md` `SP-001`.
Traces: S-001, SP-001, R-009, D-005
Status: active

## L-011 Verify Antigravity Stop display and SessionStart lifecycle (SP-002)

Date: 2026-12-09
Stage: build
Type: SPIKE
What: Confirmed `SessionStart` fires once on fresh conversations and stays silent on `/compact` and resume, while `Stop` returning `"allow"` hides `reason` from the UI and requires `PostInvocation` `errorMessage` with `"terminationBehavior": "terminate"` to display pause banners. Also observed that `Stop` `"continue"` re-enters the loop with `continuationActive` remaining `false` (while `executionNum` increments) and `Stop` still fires with `terminationReason` `"TERMINAL_CUSTOM_HOOK"` after custom hook termination or `/compact`.
Why: Resolves `SP-002` for `R-004`, `R-007`, and `D-006`, triggering `D-006`'s revisit condition so `S-009` pairs `Stop` with `PostInvocation`/`PreInvocation` `errorMessage` banners and filters non-`NO_TOOL_CALL` stop reasons.
Basis: ACTUAL
Evidence: Live Antigravity desktop test on 2026-12-09 (`sp002_spike.log` lines 1–23): `sp002-allow` hid `Stop` `reason`, `sp002-post-err` displayed visibly while `sp002-post-sys` did not, `sp002-continue` re-entered with `executionNum` 0→1→2 and `continuationActive` false, and `/compact` plus resumed `ping` emitted no `SessionStart`; recorded in `DESIGN.md` `SP-002`.
Traces: S-002, SP-002, R-004, R-007, D-006
Status: active

## L-012 Implement S-003 walking skeleton and write-boundary gates

Date: 2026-12-09
Stage: build
Type: SLICE
What: Built the pure Python 3 stdlib `harness` CLI (`install`, `start`, `check`), `.harness/state.json` and `.git/info/exclude` persistence, idempotent monorepo `.git/hooks/pre-commit` shim install, clean-tree preflight, and `<project>`-scoped `DC-05` write-boundary checks.
Why: Delivers the `S-003` walking skeleton covering `R-001`, `R-010`, and `R-006` install checks with monorepo isolation (`D-007`).
Basis: ACTUAL
Evidence: `python -m unittest tests.test_gates -v` ran 3 tests (12.635s) and passed (`OK`); B12 ratio 111/342 non-empty lines (32.5%).
Traces: S-003, R-001, R-006, R-010, D-003, D-007
Status: active

## L-013 Implement S-004 deterministic engineering log linter

Date: 2026-12-09
Stage: build
Type: SLICE
What: Added dynamic `<entry_schema>` loading from `<project>/prompts/engineering-log-standard.md`, rule 1-9 validation in `gates.py`, and `check` CLI integration with rule 10 reported as `na`.
Why: Delivers `S-004` (`R-002`, `DC-03`, `DC-04`, `D-007`) with normalized root `HEAD` comparisons, strict prompt-dir isolation, and 33.6% B12 test-to-implementation line ratio.
Basis: ACTUAL
Evidence: `python -m unittest tests.test_gates -v` ran 4 tests (28.635s) and passed (`OK`); `python -m unittest discover -s tests -v` ran 4 tests (28.173s) and passed (`OK`); B12 ratio 185/551 non-empty lines (33.6%).
Traces: S-004, R-002, D-003, D-007
Status: active

## L-014 Implement S-005 B12 test-ratio gate and review-pass test suppression

Date: 2026-12-09
Stage: build
Type: SLICE
What: Added `<project>`-scoped `DC-07` line counting and `R-003` B12 ratio checks in `gates.py`, plus `check --test-cmd` execution skipped in non-close-out Stages `5a` and `6a` (`R-012`) in `cli.py`.
Why: Delivers `S-005` (`R-003`, `R-012`, `DC-07`, `D-007`) with active B12 `DEVIATION` overrides, warn-only review/trim execution, and monorepo isolation.
Basis: ACTUAL
Evidence: `python -m unittest tests.test_gates -v` ran 6 tests (39.615s) and passed (`OK`); `python -m unittest discover -s tests -v` ran 6 tests (36.914s) and passed (`OK`); B12 ratio 227/664 non-empty lines (34.2%).
Traces: S-005, R-003, R-012, D-003, D-007
Status: active

## L-015 Implement S-006 work resolver, block, new-session, and handoffs

Date: 2026-12-09
Stage: build
Type: SLICE
What: Added read-only `resolver.py` (`DC-06`), `status.log` writer in `state.py`, and `next`, `block`, `new-session`, and `HANDOFF_REQUIRED` state transitions in `cli.py`.
Why: Delivers `S-006` (`R-004`, `R-008`, `D-007`) with `<project_rel>`-scoped git log resolution, deduplicated `completed_slices_in_session`, cross-stage locks, and 5b/6b batch-end locks.
Basis: ACTUAL
Evidence: `python -m unittest tests.test_lifecycle -v` ran 2 tests (11.702s) and passed (`OK`); `python -m unittest discover -s tests -v` ran 8 tests (51.803s) and passed (`OK`); B12 ratio 311/909 non-empty lines (34.2%).
Traces: S-006, R-004, R-008, D-003, D-007
Status: active

## L-016 Implement S-007 review approval pause, approve, and close-out lifecycle

Date: 2026-12-09
Stage: build
Type: SLICE
What: Added report `Gate report` and `<project_rel>`-scoped close-out commit helpers in `resolver.py`, plus `approve` (`<id...>` and `--close-out`), `APPROVAL_REQUIRED` pauses, and `IDLE` close-out transitions in `cli.py`.
Why: Delivers `S-007` (`R-011`, `R-008`, `D-007`) while preventing sibling-project close-out commits from masking project state and keeping B12 at 34.6%.
Basis: ACTUAL
Evidence: `python -m unittest tests.test_lifecycle -v` ran 3 tests (25.107s) and passed (`OK`); `python -m unittest discover -s tests -v` ran 9 tests (63.391s) and passed (`OK`); B12 ratio 350/1011 non-empty lines (34.6%).
Traces: S-007, R-011, R-008, D-003, D-007
Status: active

## L-017 Direct Python shebang in pre-commit hook instead of sh shim

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: `install_pre_commit_hook` writes a direct `#!<python>` script in `.git/hooks/pre-commit` instead of a `#!/bin/sh` shim delegating to Python.
Why: MSYS2 `sh.exe` fails with exit `3221225794` (`0xC0000142`) during `git commit` in this Windows environment, whereas Git executes `#!<python>` directly.
Basis: ACTUAL
Evidence: `git hook run pre-commit` exited `66` with `#!/bin/sh`, while `test_R006_R008_commit_and_pre_commit_dispatcher` passed with `#!<python>` in `adapters.py`.
Traces: S-008, R-006, D-003
Status: active

## L-018 Implement S-008 3-strike breaker, reset, commit, and pre-commit dispatch

Date: 2026-12-09
Stage: build
Type: SLICE
What: Added `run_read_only_gates` in `gates.py`, monorepo `run_pre_commit_dispatch` in `adapters.py`, and `--no-state`, 3-strike `ESCALATED` tracking, `reset`, and `.git/index`-safe `commit` in `cli.py`.
Why: Delivers `S-008` (`R-005`, `R-006`, `R-008`, `D-007`) with `test_cmd` preservation across `reset`, isolated `<project>/` commits, and 34.6% B12 test ratio.
Basis: ACTUAL
Evidence: `python -m unittest tests.test_lifecycle -v` ran 5 tests (46.511s) and passed (`OK`); `python -m unittest discover -s tests -v` ran 11 tests (85.695s) and passed (`OK`); B12 ratio 400/1155 non-empty lines (34.6%).
Traces: S-008, R-005, R-006, R-008, D-003, D-007, L-017
Status: active

## L-019 Add PostInvocation banner and NO_TOOL_CALL filter for Antigravity Stop

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: Added `PostInvocation` (`errorMessage` + `terminationBehavior: "terminate"`) to `.agents/hooks.json` and `adapters.py`, and filtered `Stop` to `NO_TOOL_CALL`.
Why: `SP-002` showed `Stop` `"allow"` hides `reason` from the Antigravity UI and still fires with `TERMINAL_CUSTOM_HOOK` after custom termination or `/compact`.
Basis: ACTUAL
Evidence: `DESIGN.md` `SP-002` Result, `L-011`, and `test_R004_R007_stop_post_invocation_and_session_start` in `tests/test_adapters.py`.
Traces: S-009, SP-002, R-007, D-006, L-011
Status: active

## L-020 Allow B12 test ratio above 35% for readable table-driven adapter tests

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: Permitted the B12 test-to-implementation ratio in `Gemini/` to rise to 38.0% (524/1380 lines) instead of compressing `tests/test_adapters.py` below 35%.
Why: User instruction on 2026-12-09 explicitly allowed raising the B12 test cap so required `R-007`, `R-006`, and `R-009` hook tests remain readable.
Basis: ACTUAL
Evidence: User instruction on 2026-12-09 ("you may raise the test cap if you need to"); `count_b12_lines` measured 524/1380 lines (38.0%).
Traces: S-009, R-003, D-003, D-006
Status: superseded by L-022

## L-021 Implement S-009 Antigravity hook adapter and hooks.json

Date: 2026-12-09
Stage: build
Type: SLICE
What: Added `check_path_write_boundary` in `gates.py`, `run_hook_event` (`pre-tool`, `stop`, `session-start`, `post-invocation`) in `adapters.py`, `hook` CLI in `cli.py`, and `.agents/hooks.json`.
Why: Delivers `S-009` (`R-001`, `R-006`, `R-007`, `R-009`, `D-006`, `D-007`) enforcing `<project>/` containment, `DC-05` boundaries, shell bypass/human-only blocks, and `SP-002` stop/resume behavior.
Basis: ACTUAL
Evidence: `python -m unittest tests.test_adapters -v` ran 3 tests (9.267s) and passed (`OK`); `python -m unittest discover -s tests -v` ran 14 tests (93.891s) and passed (`OK`); B12 ratio 524/1380 non-empty lines (38.0%, logged in `L-020`).
Traces: S-009, R-001, R-006, R-007, R-009, D-003, D-006, D-007, L-019, L-020
Status: active

## L-022 Allow B12 test ratio at 39.0% after S-010 PreInvocation tests

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: Permitted the B12 test-to-implementation ratio in `Gemini/` to reach 39.0% (552/1417 lines) after adding `S-010` `R-009` `PreInvocation` tests.
Why: User instruction on 2026-12-09 explicitly allowed raising the B12 test cap so required `R-006`, `R-007`, and `R-009` tests stay readable.
Basis: ACTUAL
Evidence: User instruction on 2026-12-09 ("you may raise the test cap if you need to"); `count_b12_lines` measured 552/1417 lines (39.0%).
Traces: S-010, R-003, D-003, D-005, L-020
Status: active

## L-023 Implement S-010 Antigravity PreInvocation human-only channel

Date: 2026-12-09
Stage: build
Type: SLICE
What: Added `pre-prompt` (`PreInvocation`) `!harness` routing in `adapters.py`, CLI hook wiring in `cli.py`, `PreInvocation` entry in `.agents/hooks.json`, and `R-009` tests in `tests/test_adapters.py`.
Why: Delivers `S-010` (`R-009`, `R-003`, `D-005`, `D-006`) enabling desktop and mobile Remote Control `!harness` execution outside agent tool calls.
Basis: ACTUAL
Evidence: `python -m unittest discover -s tests -v` ran 15 tests (99.749s) and passed (`OK`); `python -m harness check --stage 4 --no-state --project . --prompt-dir ../prompts` exited 0 with B12 ratio 39.0% (552/1417 lines, logged in `L-022`).
Traces: S-010, R-009, R-003, D-005, D-006, L-010, L-022
Status: active

## L-024 Pre-commit dispatcher reads the installed prompt directory

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: `install` now stores the resolved `--prompt-dir` as `prompt_dir` in `.harness/state.json`, `reset` preserves it, and `run_pre_commit_dispatch` passes it to `resolve_project`.
Why: Git runs pre-commit with no arguments, so the dispatcher linted against `<project>/prompts/` and rejected every armed commit when prompts live at the monorepo root (DC-01, DC-03).
Basis: ACTUAL
Evidence: `test_R006_pre_commit_uses_installed_prompt_dir` failed before the change (R-002 missing `proj_a/prompts/engineering-log-standard.md`) and passes after; `python -m unittest discover -s tests -t .` ran 16 tests and passed (`OK`).
Traces: R-006, R-002, S-008
Status: active

## L-025 Shell guard no longer skips the token after -S or -u

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Removed `-S` and `-u` from `COMMIT_VALUE_FLAGS` in `adapters.py`, because git takes their optional values attached (`-S<keyid>`, `-u<mode>`), never as the next token.
Why: The guard skipped the following token, so `git commit -S -n` and `git commit -u -n` bypassed the R-006 no-verify block.
Basis: ACTUAL
Evidence: `test_R001_R006_R007_R009_pre_tool_guards` cases `git commit -S -n` and `git commit -u -n` returned `allow` before the change and `deny` after; full suite ran 16 tests and passed (`OK`).
Traces: R-006, S-009
Status: active

## L-026 Close out SPEC v0.10 with trim findings waived

Date: 2026-12-09
Stage: close
Type: CLOSE
What: Closed out SPEC v0.10; findings were waived at review close-out (0 applied of 13 reported in TRIM-REPORT.md).
Why: User instruction on 2026-12-09 ("CLOSE OUT. The code removal would be minimal").
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`, `docs/trim/TRIM-REPORT.md`, and `python -m unittest discover -s tests -t .` ran 16 tests in 84.6s (`OK`).
Traces: L-025
Status: active
