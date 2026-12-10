# DESIGN: clean_code_harness (SPEC version: 0.10)

## Shape

Five components inside `Gemini/` with zero third-party dependencies (`B8`), keeping `<project>/prompts/` (or explicit `--prompt-dir`, never `<repo_root>/prompts/`) and `fixtures/` read-only:
- `cli` (`DC-01`): resolves `<project>`, git top-level, and normalized `<project_rel>` (`""` at repo root), parses subcommands (`install`, `start`, `next`, `block`, `check`, `commit`, `approve`, `new-session`, `reset`), and exits `0`/`1`/`2`.
- `state` (`DC-02`, `R-004`, `R-005`, `R-008`): manages unanchored `.harness/` in `.git/info/exclude`, atomic `<project>/.harness/state.json` (`test_cmd` preserved on `reset`, `completed_slices_in_session` deduplicated by `S-ID`), scoped `tree_fingerprint`, 3-strike counter, and `status.log`.
- `gates` (`R-001`–`R-003`, `R-010`, `R-012`, `DC-04`, `DC-05`, `DC-07`): checks `<project>`-scoped write boundaries, strict `<project>/prompts/` log lint (`HEAD:<project_rel_prefix>docs/ENGINEERING_LOG.md`), `<project>` B12 ratios, preflight, and optional tests.
- `resolver` (`R-004`, `R-011`, `DC-06`): read-only derivation of next work unit, prompt path, `<project_rel>`-scoped applied/blocked findings, report gate readiness, and close-out via latest project commit (`git log -n 1 --format=%s -- <project_rel>`).
- `adapters` (`R-006`, `R-007`, `R-009`): Antigravity-only hook adapter (`.agents/hooks.json` supporting explicit `--prompt-dir` and `<project>/` edit containment) and monorepo `.git/hooks/pre-commit` staged-path dispatcher.
- Runtime flow: Antigravity hook → `adapters` → `cli` → `gates`/`resolver`/`state` → exit `0`/`1`/`2` translated to Antigravity protojson.
- Commit flow: `commit` (checks `.git/index` for out-of-project staged files, `--auto` stages `<project>/` only) or `git commit` → harness-marked `pre-commit` dispatcher (rejects mixed armed commits) → `gates` (read-only) + `test_cmd`.

## Decisions

### D-001 Human-only command channel via pre-prompt hook and local CLI

Decision: Run human-only commands (`approve`, `reset`, `new-session`) either from a local terminal or via a reserved chat prefix (e.g., `!harness <cmd>`) intercepted by Antigravity `PreInvocation` and Claude Code `UserPromptSubmit` before the model runs.
Options: Local terminal + runtime `!` escape only (fails `R-009` if mobile Remote Control lacks `!` escape on either runtime) | Custom slash command/skill (fails `R-009` wherever slash commands execute as agent tool calls blocked by `PreToolUse`).
Why: Intercepting raw user input before model invocation lets the developer control pauses from mobile Remote Control while keeping `PreToolUse` hard-blocking agent shell calls (`R-009`).
Basis: ACTUAL
Traces: R-009, R-004, R-005, R-011, DC-01
Revisit when: Spike `SP-001` shows either runtime cannot suppress model invocation or display hook output on mobile Remote Control.
Status: superseded by D-005

### D-002 Shared runtime hook adapter with declarative configs and Stop-gated end-of-turn checks

Decision: Implement one Python hook adapter invoked by declarative `.claude/settings.json` and `.agents/hooks.json` configs, mapping `PreToolUse`, `SessionStart`, and `Stop` to the CLI and translating internal exit codes `0`/`1`/`2` to each runtime's contract.
Options: Antigravity `PostInvocation` as primary stop gate (fires after every tool round mid-turn, risking premature checks before an agent finishes edits).
Why: Isolating protocol translation in one thin adapter keeps core gates single-sourced (`DC-01`, `R-007`) while matching Claude Code's observed `Stop` contract and Antigravity's `.agents/hooks.json` contract (`PreToolUse` exit `0` + `{"decision":"deny"}`, `Stop` `{"decision":"continue"}` vs `"allow"`).
Basis: ACTUAL
Traces: R-001, R-004, R-005, R-006, R-007, DC-01 | constraint: Claude Code hooks
Revisit when: Spike `SP-002` shows Antigravity `Stop` hides pause reasons from the developer on `"allow"` or `SessionStart` fires on resume/compaction.
Status: superseded by D-006

### D-003 Pure Python 3 standard library implementation across CLI, hooks, and pre-commit

Decision: Write the CLI, runtime hook adapter, and `pre-commit` logic entirely in Python 3 stdlib (with a minimal `#!/bin/sh` shim in `.git/hooks/pre-commit` delegating to Python), tested with stdlib `unittest`.
Options: POSIX shell hook wrappers + Python core (splits logic across two languages, duplicates JSON/arg parsing, and breaks under Antigravity's Windows `cmd /c` hook runner).
Why: Pure Python 3 stdlib satisfies `B8` with zero third-party dependencies, executes identically under Windows `cmd /c` and POSIX `sh -c`, and keeps test code compact under the 35% `B12` cap.
Basis: ACTUAL
Traces: DC-01, R-002, R-006, R-007 | constraint: Standard library only (rule B8), Anti-bloat and readability
Revisit when: A target runtime environment lacks Python 3 in `PATH`.
Status: active

### D-004 Monorepo project-root scoping, per-project state, and shared pre-commit dispatcher

Decision: Scope CLI checks, `.harness/state.json`, `prompts/` lookup (never falling back to `<repo_root>/prompts/`), git status/diff/log/HEAD queries, B12 counting, `PreToolUse` edit containment, and `commit --auto` staging strictly to `<project>/`, while writing an idempotent harness-marked monorepo dispatcher to `.git/hooks/pre-commit` that reads `test_cmd` from each touched project's `.harness/state.json` and rejects cross-project staged commits whenever any touched project is armed.
Options: Allow mixed multi-project commits and run every touched armed project's gates | Keep repo-wide checks and require separate git worktrees for sibling agents | Fall back from `<project>/prompts/` to `<repo_root>/prompts/`.
Why: Scoping git and filesystem checks to `<project>/` isolates concurrent sibling-project agents sharing one working tree, strict `<project>/prompts/` lookup prevents an unrelated `<repo_root>/prompts/` from hijacking schema lint (`R-002`), and storing `test_cmd` in `<project>/.harness/state.json` with a single harness-marked `pre-commit` dispatcher satisfies `R-006` without adding a config file (`T1`).
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-010, R-011, DC-01, DC-02, DC-03, DC-04, DC-05, DC-06, DC-07 | constraint: Monorepo layout
Revisit when: Multi-project atomic commits touching armed projects become a requirement, or two agents need to edit the same project directory concurrently without worktrees.
Status: superseded by D-007

### D-005 Antigravity-only human-only command channel via PreInvocation and local CLI

Decision: Run human-only commands (`approve`, `reset`, `new-session`) from a local terminal or via a reserved chat prefix (e.g., `!harness <cmd>`) intercepted by Antigravity `PreInvocation` before the model runs, keeping Claude Code bindings out of `Gemini/`.
Options: Local terminal + runtime `!` escape only (fails `R-009` if Antigravity mobile Remote Control lacks `!` escape) | Dual-runtime Antigravity + Claude Code hooks inside `Gemini/` (fails `D3` deletion test under single-runtime bake-off isolation; consolidation stays in `<later>`).
Why: Intercepting raw user input in `PreInvocation` enables mobile Remote Control while `PreToolUse` keeps blocking agent `run_command` calls (`R-009`), and scoping `Gemini/` strictly to Antigravity avoids speculative sibling-runtime bindings.
Basis: ACTUAL
Traces: R-009, R-004, R-005, R-011, DC-01 | constraint: Antigravity hooks, Isolation
Revisit when: Spike `SP-001` shows Antigravity `PreInvocation` cannot suppress model execution or display output on mobile Remote Control, or post-bake-off consolidation starts.
Status: active

### D-006 Antigravity-only hook adapter and .agents/hooks.json with explicit --prompt-dir

Decision: Implement one Antigravity hook adapter invoked by `.agents/hooks.json` (with documented support for passing `--prompt-dir` explicitly when `prompts/` lives at monorepo root), mapping `PreToolUse`, `SessionStart`, and `Stop` to CLI exit codes `0`/`1`/`2`.
Options: Antigravity `PostInvocation` as sole stop gate (fires after every tool round mid-turn, risking premature checks) | Dual Claude Code + Antigravity configs in `Gemini/` (fails `D3` under bake-off isolation).
Why: Isolating Antigravity protojson translation in one adapter satisfies `R-007`, `R-006`, and `R-001` (`PreToolUse` exit `0` + `{"decision":"deny"}`, `Stop` `"continue"` vs `"allow"`), while supporting explicit `--prompt-dir` handles root-level `prompts/` monorepos without upward fallback (`DC-03`).
Basis: ACTUAL
Traces: R-001, R-004, R-005, R-006, R-007, DC-01, DC-03 | constraint: Antigravity hooks, Isolation
Revisit when: Spike `SP-002` shows Antigravity `Stop` hides pause reasons on `"allow"` or `SessionStart` fires on resume/compaction.
Status: active

### D-007 Monorepo scoping, shared-checkout concurrency guards, and state invariants

Decision: Scope checks, `.harness/state.json`, strict `<project>/prompts/` lookup, `<project_rel>` git/B12 checks (normalizing repo-root `<project_rel>` to `""`, never `"."`), and `PreToolUse` containment to `<project>/`, while using `git log -n 1 --format=%s -- <project_rel>` for close-out detection, refusing `commit` when `.git/index` holds staged files outside `<project>/`, deduplicating `completed_slices_in_session` by `S-ID`, preserving `test_cmd` across `reset`, and dispatching `.git/hooks/pre-commit` idempotently.
Options: Check literal `HEAD` for close-out (masked by sibling agent commits under `R-011`) | Stage/commit `<project>/` without checking `.git/index` for out-of-project staged files (leaks mixed index commits in shared checkouts) | Integer `slices_in_session` incremented on every `check` (double-counts repeated `check` before commit).
Why: These guards prevent cross-project masking, index contamination, shared-branch collisions, double-counted handoffs, wiped `test_cmd` on `reset`, and broken `HEAD:./docs/ENGINEERING_LOG.md` lookups while keeping single-checkout sibling agents isolated (`R-001`–`R-011`).
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-010, R-011, DC-01, DC-02, DC-03, DC-04, DC-05, DC-06, DC-07 | constraint: Monorepo layout, Shared-checkout branch boundary
Revisit when: Automated parallel git worktree execution (`<later>`) replaces single-checkout sibling concurrency.
Status: active

## Spikes

### SP-001 Verify Antigravity PreInvocation human-only command channel locally and on Remote Control

Blocks: R-009 / D-005
Timebox: one session
Exit: Live test in Antigravity (`PreInvocation` at `invocationNum == 0` with `terminationBehavior: "terminate"`), locally and from Antigravity mobile Remote Control, confirming `!harness approve|reset|new-session` executes outside agent tool calls, displays output to the developer, and skips the model turn (or records the verified fallback channel).
Result: Verified live on 2026-12-09 in Antigravity VS Code and mobile Remote Control (`antigravity.google` via Antigravity desktop app; Remote Control is not exposed in the VS Code extension). `PreInvocation` fires at `invocationNum: 0` with `lastUserInput` and suppresses the model turn with `"terminationBehavior": "terminate"` using `errorMessage: {"userMessage": "..."}` or plain `systemMessage: {"systemMessage": "..."}` (both render visibly on desktop and mobile; normal prompts pass through on `{}`). `systemMessage` with `metadata.user_markdown` (and `systemMessage: ""`) failed strict protojson deserialization and failed open, so `S-010` must use plain `systemMessage` (or `errorMessage` for errors) with `"terminationBehavior": "terminate"`; on Windows, `.agents/hooks.json` must invoke `python` rather than the Windows Store `python3` alias.

### SP-002 Verify Antigravity Stop pause display and SessionStart resume/compaction behavior

Blocks: R-004, R-007 / D-006
Timebox: one session
Exit: Live test in Antigravity confirming (a) whether `Stop` returning `"allow"` surfaces pause/escalation details to the developer or requires a companion `PostInvocation`/`PreInvocation` (`metadata.user_markdown`) banner, and (b) whether `SessionStart` stays silent on resumed and compacted sessions.
Result: Verified live on 2026-12-09 in Antigravity desktop. (a) `Stop` returning `{"decision":"allow","reason":"..."}` hides `reason` from the developer UI; `PostInvocation` with `errorMessage: {"userMessage":"..."}` and `"terminationBehavior":"terminate"` displays visibly and stops the turn (whereas `PostInvocation` `systemMessage` did not display visibly). (b) `SessionStart` fired once on fresh conversation start and stayed silent on `/compact` and on resuming the conversation (`ping`). Additional findings for `S-009` (triggers `D-006` revisit): `Stop` `"continue"` re-enters the loop, but `continuationActive` stayed `false` while `executionNum` incremented (`0`→`1`→`2`), and `Stop` still fires with `terminationReason: "TERMINAL_CUSTOM_HOOK"` after `PostInvocation` termination or `/compact` (so `Stop` must filter to `NO_TOOL_CALL`).

## Assumptions

- `install` stores `--test-cmd` in `<project>/.harness/state.json` (preserved by `reset`), while `.agents/hooks.json` passes `--prompt-dir` explicitly when `prompts/` lives outside `<project>/`: avoids any standalone config file system per `SPEC.md` `non_goals` (`T1`).
- `pre-commit` invokes the gatekeeper in a read-only mode (`no-state`) so committing never mutates strike counters (`R-006`).
- Tests use one tiny shared git-fixture helper (`tests/fixtures.py`) and three dense table-driven `unittest` modules (`tests/test_gates.py`, `tests/test_lifecycle.py`, `tests/test_adapters.py`) to obey `B11` and keep test lines <= 35% of implementation lines (`B12`).
- `Gemini/SPEC.md` v0.10 is the active specification for `Gemini/` (leaving `Clean-Code-Harness/SPEC.md` at v0.8 untouched).

## Open questions

- Lint rule 10 wording in `engineering-log-standard.md` (blocks: nothing; `R-002` reports rule 10 as `na`).

## Rejected (do not revisit without new evidence)

- Claude Code bindings (`.claude/settings.json`, `UserPromptSubmit`) inside `Gemini/` during the bake-off: fails `D3` under single-runtime isolation; consolidation stays in `<later>`.
- POSIX shell hook wrappers alongside Python core: breaks Windows `cmd /c` Antigravity hooks and duplicates JSON parsing.
- Custom slash command / skill as the `R-009` human-only channel: executes through agent tool calls that `PreToolUse` must block.
- Antigravity `PostInvocation` as sole stop gate: fires after every tool round rather than turn completion.
- Mixed multi-project commits when any touched project is armed, or unguarded `commit --auto` over a dirty shared `.git/index`: rejected in `pre-commit` and `commit` (`D-007`, `R-006`).
- Literal `HEAD` check for `R-011` close-out detection in monorepos: masked when a sibling agent lands a subsequent commit in another folder (`D-007`, `R-011`).
- Repo-wide `git status`/`git diff`/`tree_fingerprint` checks requiring worktrees for sibling agents: falsely break concurrent sibling-project agents (`D-007`, `R-001`, `R-005`, `R-010`).
- Upward fallback to `<repo_root>/prompts/`: conflicts with monorepos keeping an unrelated `prompts/` directory at repo root (`D-007`, `R-002`, `DC-03`).
