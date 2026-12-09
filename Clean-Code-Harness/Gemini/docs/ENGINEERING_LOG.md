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
