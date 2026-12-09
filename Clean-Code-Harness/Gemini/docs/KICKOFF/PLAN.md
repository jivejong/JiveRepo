# PLAN: clean_code_harness (SPEC version: 0.10)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| S-001 | Spike `SP-001`: verify Antigravity `PreInvocation` human-only channel | R-009 | Verified `!harness` execution outside agent tools locally + Antigravity Remote Control | Live test on Antigravity `PreInvocation` (local + Remote Control); `SP-001` Result recorded in `DESIGN.md` and `SPIKE` entry in `docs/ENGINEERING_LOG.md` | S | none |
| S-002 | Spike `SP-002`: verify Antigravity `Stop` display and `SessionStart` lifecycle | R-004, R-007 | Verified Antigravity pause visibility on `Stop` `"allow"` and `SessionStart` silence on resume/compact | Live test in Antigravity of `Stop` (`"continue"` vs `"allow"`) and `SessionStart` (fresh vs resumed/compacted); `SP-002` Result recorded in `DESIGN.md` and `SPIKE` entry in `docs/ENGINEERING_LOG.md` | S | none |
| S-003 | Walking skeleton: `<project>`-scoped CLI, `.harness/` state, monorepo `install`, `start` preflight, and write-boundary gate | R-001, R-006, R-010 | Runnable `python3 -m harness` CLI enforcing `<project>`-scoped `DC-05`, normalized root `<project_rel>` (`""`), dirty-tree preflight, and idempotent `pre-commit` install | `python3 -m unittest tests.test_gates` exits 0 covering all 7 `R-001` criteria, all 3 `R-010` criteria, and `R-006` install checks | M | none |
| S-004 | Deterministic engineering log linter | R-002 | `check` validates `<project>/docs/ENGINEERING_LOG.md` rules 1–9 dynamically from `<project>/prompts/` (never `<repo_root>/prompts/`) and normalized `HEAD:<project_rel_prefix>docs/ENGINEERING_LOG.md` | `python3 -m unittest tests.test_gates` exits 0 covering all 7 `R-002` criteria including `fixtures/chuck-norris-vs-the-world/`, root `<project_rel>` `""`, and monorepo `prompts/` isolation | M | S-003 |
| S-005 | `<project>`-scoped B12 test-ratio gate and review-pass test suppression | R-003, R-012 | `check` enforces 35% B12 cap strictly within `<project>/` in `4`/`6b`, warns in `5a`/`5b`/`6a` or on logged B12 `DEVIATION`, and skips `--test-cmd` in non-close-out `5a`/`6a` | `python3 -m unittest tests.test_gates` exits 0 covering all 7 `R-003` criteria and `R-012` | S | S-003 |
| S-006 | Work resolver (`next`), `block`, `new-session`, and deduplicated hard-stop handoffs | R-004, R-008 | Read-only `next` resolves `<project>` units + `<project_rel>` `git log`; `block` records reverted findings; `completed_slices_in_session` deduplicates by `S-ID`; `check`/`start` enforce handoffs | `python3 -m unittest tests.test_lifecycle` exits 0 covering all 10 `R-004` criteria and `status.log` lines for `block`/handoffs | M | S-004, S-005 |
| S-007 | Review approval pause, `approve`, and latest-project-commit close-out lifecycle | R-011, R-008 | `check` sets `APPROVAL_REQUIRED` on `Gate report`; `approve <id...>` validates report headings; `approve --close-out` and `git log -n 1 --format=%s -- <project_rel>` return `IDLE` | `python3 -m unittest tests.test_lifecycle` exits 0 covering all 4 `R-011` criteria (including sibling commits after close-out) and `status.log` approval lines | S | S-006 |
| S-008 | 3-strike circuit breaker, `reset` preserving `test_cmd`, `.git/index`-safe `commit`, monorepo `pre-commit` dispatcher, and `status.log` digest | R-005, R-006, R-008 | `check` escalates on 3rd changed `<project_rel>` failure; `reset` clears run-state keeping `test_cmd`; `commit` refuses dirty out-of-project `.git/index` and `--auto` stages `<project>/` only; `pre-commit` rejects mixed armed commits | `python3 -m unittest tests.test_lifecycle` exits 0 covering all 4 `R-005` criteria, all `R-006` commit/`pre-commit` criteria, and `R-008` | M | S-007 |
| S-009 | Antigravity hook adapter and `.agents/hooks.json` with explicit `--prompt-dir` and `<project>/` containment | R-001, R-006, R-007, R-009 | `hook` adapter + `.agents/hooks.json` (supporting explicit `--prompt-dir`) enforce `<project>/` containment + `DC-05` pre-edit blocks, shell bypass/human-only blocks, `SessionStart`, and `Stop` | `python3 -m unittest tests.test_adapters` exits 0 covering all 6 `R-007` criteria, `R-006` shell bypasses, and `R-009` agent `run_command` blocks | M | S-002, S-008 |
| S-010 | Antigravity `PreInvocation` human-only command channel and full B12 self-audit | R-009, R-003 | `PreInvocation` intercepts `!harness approve|reset|new-session` outside agent tools; full regression suite passes within B12 35% cap | `python3 -m unittest discover -s tests` exits 0 covering `R-009` human channel and all prior criteria; harness B12 self-audit on `Gemini/` exits 0 (`ratio <= 35%`) | S | S-001, S-009 |

Notes: Total size is 7.5 sessions (5 S at 0.5 + 5 M at 1.0); zero L slices; no appetite constraint is set in `SPEC.md`. All monorepo scoping and shared-checkout concurrency guards (`D-007`) are built directly inside `S-003`–`S-009` (no separate rewrite slices). Tests use one tiny shared helper (`tests/fixtures.py`) and three compact table-driven `unittest` modules (`tests/test_gates.py`, `tests/test_lifecycle.py`, `tests/test_adapters.py`) against temporary fixture git repos and read-only `fixtures/chuck-norris-vs-the-world/`, tracking the running B12 ratio on every slice report (`B11`, `B12`).

## S-001 Spike `SP-001`: verify Antigravity `PreInvocation` human-only channel

Builds: Timeboxed live verification of `SP-001` on Antigravity (`PreInvocation` at `invocationNum == 0`, `lastUserInput`, `terminationBehavior: "terminate"`, `metadata.user_markdown`/`errorMessage`), locally and from Antigravity mobile Remote Control, confirming `!harness approve|reset|new-session` executes outside agent tool calls and suppresses the model turn (or documenting the verified fallback channel).
Touches: `docs/KICKOFF/DESIGN.md` (`SP-001` Result), `docs/ENGINEERING_LOG.md` (`SPIKE` entry)
Interfaces: Antigravity `PreInvocation` stdin/stdout protojson contract (`D-005`, `R-009`, `DC-01`)
Not in this slice: Production `pre-prompt` adapter implementation (`S-010`); `PreToolUse` agent-blocking hook (`S-009`); Claude Code bindings (`later`).

## S-002 Spike `SP-002`: verify Antigravity `Stop` display and `SessionStart` lifecycle

Builds: Timeboxed live verification of `SP-002` in Antigravity confirming (a) whether `Stop` returning `{"decision":"allow"}` displays a pause/escalation reason to the developer or requires a companion `PostInvocation`/`PreInvocation` (`metadata.user_markdown`) banner, and (b) whether `SessionStart` stays silent on resumed and compacted sessions.
Touches: `docs/KICKOFF/DESIGN.md` (`SP-002` Result), `docs/ENGINEERING_LOG.md` (`SPIKE` entry)
Interfaces: Antigravity `Stop`, `PostInvocation`, `PreInvocation`, and `SessionStart` protojson contracts (`D-006`, `R-004`, `R-007`)
Not in this slice: Production runtime adapter code (`S-009`); Claude Code bindings (`later`).

## S-003 Walking skeleton: `<project>`-scoped CLI, `.harness/` state, monorepo `install`, `start` preflight, and write-boundary gate

Builds: Pure Python 3 stdlib `harness` package under `Gemini/` with `cli` (`--project`/`--repo`, `--prompt-dir`, `--stage`, `--session-id`; resolves git top-level and normalizes repo-root `<project_rel>` to `""`, never `"."`; internal exit codes `0`/`1`/`2`), `state` (unanchored `.harness/` in `.git/info/exclude`, atomic `<project>/.harness/state.json` storing `test_cmd` and `completed_slices_in_session: []`, `IDLE` default, scoped `tree_fingerprint`), `install --test-cmd <cmd>` (adds unanchored `.harness/` to `.git/info/exclude`, stores `test_cmd` in `<project>/.harness/state.json`, and writes an idempotent harness-marked monorepo `.git/hooks/pre-commit` dispatcher refusing non-zero on unrecognized existing hooks), `start <stage>` (`<project_rel>`-scoped clean-tree preflight honoring `DC-05` exemptions without mutating `status` on failure, then arming `active_stage` and `status=READY`), and `check` write-boundary gate (`R-001`, `DC-05`: `<project>`-scoped tracked + untracked paths across `4`/`5a`/`5b`/`6a`/`6b` and `close_out`, Stage 4 `PLAN.md`/`DESIGN.md` log-entry guard, protected `prompts/`/`BRAINSTORM.md`/`HANDOFF.md`, `<project>/.harness/` exempt). Sets up `tests/fixtures.py` and `tests/test_gates.py`.
Touches: `cli`, `state`, `gates`, `adapters` (`pre-commit` dispatcher install)
Interfaces: `python3 -m harness install|start|check` (`DC-01`, `D-003`, `D-007`), `<project>/.harness/state.json` (`DC-02`), write-boundary rules (`DC-05`, `R-001`, `R-010`)
Not in this slice: Log linting (`S-004`), B12 counting and `--test-cmd` execution (`S-005`), cross-stage `HANDOFF_REQUIRED` (`S-006`), `pre-commit` runtime dispatch execution (`S-008`), config files (`non_goals`).

## S-004 Deterministic engineering log linter

Builds: Dynamic parser reading valid `Stage`, `Type`, and `Basis` sets at run time from `{a, b, or c}` lines in `<project>/prompts/engineering-log-standard.md` (or explicit `--prompt-dir`, never falling back to `<repo_root>/prompts/`, exiting 1 naming any unparseable line), plus full lint validation of `<project>/docs/ENGINEERING_LOG.md` rules 1–9 (`DC-04`): 5-line header, sequential `L-NNN` IDs, required fields and type-specific `Status`, ISO non-regressive dates, `SPECULATIVE` only on `PROPOSAL`, non-empty non-placeholder `Evidence`, 2-sentence cap ignoring backtick code spans, rule 8 immutability vs `git show HEAD:<project_rel_prefix>docs/ENGINEERING_LOG.md` (with `""` prefix when `<project>` is repo root), and rule 9 whole-word `(R|RD|D|SP|S|L)-NNN` trace resolution against `<project>/` artifacts (allowing `"Traces: none"` when first entry is `CLOSE`). Reports rule 10 as `na`. Integrated into `check` and `tests/test_gates.py`.
Touches: `gates`, `cli`
Interfaces: `check` log-lint gate (`DC-01`, `DC-04`, `R-002`, `D-007`), read-only `<project>/prompts/engineering-log-standard.md` (`DC-03`)
Not in this slice: Rewording lint rule 10 in read-only `prompts/engineering-log-standard.md` (`non_goals`); slice resolution (`S-006`).

## S-005 `<project>`-scoped B12 test-ratio gate and review-pass test suppression

Builds: `DC-07` non-empty source-line counter walking strictly inside `<project>/` (ignoring sibling monorepo projects) over recognized extensions, test path/glob classification, and exclusions (`node_modules`, `vendor`, `bin`, `obj`, `dist`, `build`, `target`, `.git`, `.harness`, `docs`, harness dir, lockfiles, non-code assets). Enforces `R-003` in `check`: fail non-zero in Stages `4` and `6b` when test lines exceed 35% of impl lines (or exceed 0 when impl lines == 0; `0/0` passes) unless `<project>/docs/ENGINEERING_LOG.md` holds an active `DEVIATION` naming `B12` in `What`/`Why` (pass + warn); warn-only (exit 0) in Stages `5a`, `5b`, `6a`. Adds `--test-cmd <cmd>` execution to `check`, skipping it during `5a`/`6a` when `close_out` is `false` and running it when `close_out` is `true` or in `4`/`5b`/`6b` (`R-012`). Tested in `tests/test_gates.py`.
Touches: `gates`, `cli`
Interfaces: `check [--test-cmd <cmd>]` (`DC-01`, `DC-07`, `R-003`, `R-012`, `D-007`)
Not in this slice: Strike increments on gate failure (`S-008`); `pre-commit` test dispatch (`S-008`).

## S-006 Work resolver (`next`), `block`, `new-session`, and deduplicated hard-stop handoffs

Builds: Read-only `resolver` (`DC-06`) backing `next` (never mutates `state.json`): Stage `4` picks first incomplete slice in `<project>/docs/KICKOFF/PLAN.md` table order whose `Depends` have active `SLICE`/`SPIKE` log entries (`04-build.md`); `5a`/`6a` resolve review prompt; `5b`/`6b` resolve unapplied, unblocked `approved_ids` in report order using `<project_rel>`-scoped `git log` whole-word `trim:`/`followup:` subjects and `TT` `"Tied to:"` lines. Adds `block <id> -m <reason>` (refuses exit 1 if `<id>` not in `approved_ids` or `<project_rel>` dirty outside `DC-05` exemptions; records `{id, reason}` in `blocked_ids` and appends `status.log`). Adds `new-session` (clears `HANDOFF_REQUIRED`, resets `completed_slices_in_session` and `slices_in_session`). Wires `HANDOFF_REQUIRED` locks: `check` appends completed Stage 4 `S-ID` to deduplicated `completed_slices_in_session` (triggering `HANDOFF_REQUIRED` at `len >= 3`, never double-counting repeated `check` before commit) and triggers batch-end lock when all `5b`/`6b` `approved_ids` are applied/blocked with clean `docs/ENGINEERING_LOG.md`; `start` records cross-stage lock; `start`/`next` exit 2 without mutating state while paused (`check`/`commit` stay allowed). Tested in `tests/test_lifecycle.py`.
Touches: `resolver`, `state`, `cli`
Interfaces: `next`, `block <id> -m <reason>`, `new-session`, `start`, `check` (`DC-01`, `DC-02`, `DC-03`, `DC-06`, `D-007`, `R-004`, `R-008`)
Not in this slice: `APPROVAL_REQUIRED` and `approve` (`S-007`), 3-strike `ESCALATED` (`S-008`), blocking agent shell calls (`S-009`), parallel worktrees (`later`).

## S-007 Review approval pause, `approve`, and latest-project-commit close-out lifecycle

Builds: `R-011` review-to-execute and close-out transitions: `check` inspects `<project>/docs/trim/TRIM-REPORT.md` (`5a`) or `<project>/docs/followup/FOLLOWUP-PLAN.md` (`6a`) for a `"Gate report"` section and transitions to `APPROVAL_REQUIRED` (exit 2, appending `status.log`) only when present; `approve <id...>` validates every ID against `"### ID"` headings in the active report (exiting 1 naming missing ID without changing state), stores `approved_ids`, and clears `APPROVAL_REQUIRED`; `approve --close-out` transitions from `APPROVAL_REQUIRED` (`5a`/`6a`) or `HANDOFF_REQUIRED`/`READY` (`5b`/`6b`) to `close_out=true, status=READY`; `check` transitions to `IDLE` (clearing `close_out`, `approved_ids`, `blocked_ids`) when `close_out` is `true` and `git log -n 1 --format=%s -- <project_rel>` (or repo-wide when `<project_rel>` is `""`) matches `"trim: close-out"` or `"followup: close-out"`, preventing sibling-project commits from masking close-out. Tested in `tests/test_lifecycle.py`.
Touches: `resolver`, `state`, `cli`
Interfaces: `approve <id...>`, `approve --close-out`, `check` (`DC-01`, `DC-02`, `DC-06`, `D-007`, `R-011`, `R-008`)
Not in this slice: Approval selectors or per-item overrides (`non_goals`); human-only channel enforcement (`S-009`, `S-010`).

## S-008 3-strike circuit breaker, `reset` preserving `test_cmd`, `.git/index`-safe `commit`, monorepo `pre-commit` dispatcher, and `status.log` digest

Builds: `R-005` 3-strike breaker in `check` (tracks `consecutive_failures` per `(active_stage, target_id)`, skips increment when `IDLE` or `<project_rel>`-scoped `tree_fingerprint` unchanged, resets to 0 on pass or `target_id` change, transitions to `ESCALATED` exit 2 on 3rd failure) and `reset` (clears run-state fields to `IDLE` while preserving `test_cmd` in `<project>/.harness/state.json`). Builds `R-006` safe commit boundary: `commit -m <message> [--auto] [--test-cmd <cmd>]` inspects `git diff --cached --name-only` first and refuses non-zero naming conflicting staged paths outside `<project>/`, runs read-only gatekeeper + required tests without mutating strikes, prints proposed message by default, and when `--auto` is set stages only `<project>/` (never `git add -A`) and commits. Implements monorepo `.git/hooks/pre-commit` dispatch over `git diff --cached --name-only`: maps staged paths to projects (walking up to `<project>/.harness/state.json`), rejects mixed staged commits spanning multiple projects when any touched project is armed, passes when all touched projects are `IDLE`, and runs the single affected armed project's read-only gatekeeper + stored `test_cmd` without mutating strikes. Completes `R-008` `status.log` digest. Tested in `tests/test_lifecycle.py`.
Touches: `cli`, `state`, `gates`, `adapters` (`pre-commit` dispatcher)
Interfaces: `check [--no-state]`, `commit -m <msg> [--auto] [--test-cmd <cmd>]`, `reset`, harness-marked `.git/hooks/pre-commit` (`DC-01`, `DC-02`, `D-003`, `D-007`, `R-005`, `R-006`, `R-008`)
Not in this slice: Runtime shell hook blocking `git commit --no-verify` / `core.hooksPath` (`S-009`); human-only `reset` guard (`S-009`, `S-010`).

## S-009 Antigravity hook adapter and `.agents/hooks.json` with explicit `--prompt-dir` and `<project>/` containment

Builds: Antigravity-only `adapters` hook dispatcher (`python3 -m harness hook --event pre-tool|stop|session-start`) plus ready-to-use `.agents/hooks.json` inside `Gemini/` (clearly documenting/supporting explicit `--prompt-dir` when `prompts/` lives at monorepo root) with zero prompt text duplicated from `prompts/`. Maps: (1) `pre-tool` file-edit tools (`edit_file`/`write_file`) blocking any path outside `<project>/` and enforcing `DC-05` write boundaries inside `<project>/`; (2) `pre-tool` `run_command` blocking `git commit --no-verify`, `-n`, `-an`, `git -c core.hooksPath=... commit` (`R-006`) and agent calls to `approve`, `reset`, `new-session` (`R-009`); (3) `session-start` invoking `new-session` on fresh session start only (per `SP-002`); (4) `stop` invoking `check` and translating `0`/`1`/`2` + changed/unchanged `tree_fingerprint` into `{"decision":"continue"}` feedback vs. clean developer stop (incorporating `SP-002` display finding). Tested in `tests/test_adapters.py`.
Touches: `adapters`, `cli`
Interfaces: `python3 -m harness hook --event pre-tool|stop|session-start`, `.agents/hooks.json` (`D-003`, `D-006`, `D-007`, `DC-01`, `DC-03`, `DC-05`, `R-001`, `R-006`, `R-007`, `R-009`)
Not in this slice: Pre-prompt human-only command execution (`S-010`); Claude Code bindings or cross-model routing (`later`).

## S-010 Antigravity `PreInvocation` human-only command channel and full B12 self-audit

Builds: `pre-prompt` event in `adapters` wired into `.agents/hooks.json` (`PreInvocation` at `invocationNum == 0`) — or verified fallback from `SP-001` — intercepting `!harness approve ...`, `!harness reset`, and `!harness new-session` from desktop or Antigravity mobile Remote Control chat, executing the CLI directly outside agent tool calls, displaying output to the developer, and terminating the turn without invoking the model. Runs full regression suite (`python3 -m unittest discover -s tests`) and runs the harness B12 self-audit on `Gemini/` verifying test lines `<= 35%` of implementation lines.
Touches: `adapters`, `cli`
Interfaces: `python3 -m harness hook --event pre-prompt`, `.agents/hooks.json` (`D-005`, `D-006`, `DC-01`, `R-009`, `R-003`)
Not in this slice: Web UI or notification SaaS (`non_goals`); shared core consolidation across `Claude/` and `Gemini/` (`later`).

## S-011 (Archived pre-build: folded into S-003–S-008)

Archived pre-build tombstone so historical log entry `L-004` stays trace-resolvable; all monorepo project-root scoping now ships in `S-003`–`S-008`.

## S-012 (Archived pre-build: folded into S-003, S-008, S-009)

Archived pre-build tombstone so historical log entry `L-004` stays trace-resolvable; monorepo `pre-commit` dispatch, `<project>`-scoped `commit`, and `PreToolUse` containment now ship in `S-003`, `S-008`, and `S-009`.

## Gate report (2026-12-09)

1. pass: All 12 active R-IDs (`R-001`–`R-012`) appear in `S-001`–`S-010`.
2. pass: Every slice (`S-001`–`S-010`) traces to active R-IDs.
3. pass: `D-001`, `D-002`, and `D-003` each carry `Basis: ACTUAL` and explicit R-ID/DC-ID/constraint traces.
4. pass: Blocking open questions converted to spikes `SP-001` (`R-009`) and `SP-002` (`R-004`, `R-007`); `fixtures/chuck-norris-vs-the-world/` verified present; remaining lint-rule-10 question blocks nothing.
5. pass: All 9 constraints from `SPEC.md` appear verbatim with their `basis` in `AGENTS.md`.
6. pass: No slice is size `L` (5 `S` + 5 `M` = 7.5 sessions).
7. na: Greenfield situation; no `to_delete` or `invariants_to_preserve` items.
8. pass: `docs/ENGINEERING_LOG.md` prepared with `engineering-log-standard 1.1` header and `DECISION` entries `L-001`–`L-003` (`SPIKE` entries open when `S-001`/`S-002` execute).
9. pass: Every slice has a detail block and every `Interfaces` line cites `D-ID`, `R-ID`, or `DC-ID`.
Summary: Locked a 5-component pure Python 3 stdlib harness (`cli`, `state`, `gates`, `resolver`, `adapters`) inside `Gemini/` serving both Antigravity and Claude Code with zero third-party dependencies (`B8`) and no `SPEC.md` edits (stays v0.8). Decided pre-prompt user-input hooks (`!harness`) + local terminal for human-only commands (`D-001`), a shared runtime hook adapter with declarative `.claude/settings.json` and `.agents/hooks.json` (`D-002`), and pure Python 3 stdlib + minimal `pre-commit` shim (`D-003`). Planned 10 slices (`S-001`–`S-010`, 7.5 sessions) starting with spikes `SP-001` and `SP-002` and walking skeleton `S-003`. Deferred: lint rule 10 wording in read-only `prompts/engineering-log-standard.md` and `SPEC.md` `<later>` items.

## Gate report (2026-12-09 — change mode v0.9)

1. pass: All affected active R-IDs (`R-001`–`R-007`, `R-010`, `R-011`) appear in new slices `S-011` and `S-012` (alongside `S-001`–`S-010`).
2. pass: Both `S-011` and `S-012` trace to active R-IDs.
3. pass: New decision `D-004` carries `Basis: ACTUAL` and traces to `R-001`–`R-007`, `R-010`, `R-011`, `DC-01`–`DC-07`, and constraint `Monorepo layout`; `D-001`–`D-003` re-checked under `D3` and remain `active`.
4. pass: No unblocked open questions added; monorepo behavior pinned by user choices `1A`, `2A`, `3B` in `Gemini/SPEC.md` v0.9.
5. pass: Added `Monorepo layout` constraint from `Gemini/SPEC.md` v0.9 verbatim with its `basis` to `AGENTS.md`.
6. pass: Neither `S-011` (`M`) nor `S-012` (`M`) is size `L` (total 9.5 sessions: 5 `S` + 7 `M`).
7. na: Greenfield situation; no `to_delete` or `invariants_to_preserve` items.
8. pass: `docs/ENGINEERING_LOG.md` appended (`L-004` `PLAN_CHANGE` citing `v0.8` and `v0.9`; `L-005` `DECISION` for `D-004`) without reopening or altering `L-001`–`L-003`.
9. pass: `S-011` and `S-012` each have a complete detail block and `Interfaces` citing `D-004`, `DC-IDs`, and `R-IDs`.
Summary: Updated `Gemini/SPEC.md` to v0.9 and ran design/plan `<change_mode>` for multi-project monorepos with concurrent sibling agents. Added `D-004` (project-root scoping of `.harness/` state, strict `<project>/prompts/` isolation ignoring `<repo_root>/prompts/`, path-scoped git status/diff/log/`HEAD`/B12 checks, `<project>`-scoped `commit --auto`, `PreToolUse` containment, and an idempotent harness-marked `.git/hooks/pre-commit` dispatcher rejecting mixed armed commits). Appended `S-011` and `S-012` (`M` each; total 9.5 sessions) without renumbering `S-001`–`S-010`, updated `AGENTS.md`, and appended `L-004` and `L-005` to `docs/ENGINEERING_LOG.md`.

## Gate report (2026-12-09 — pre-build tightening v0.10)

1. pass: All 12 active R-IDs (`R-001`–`R-012`) appear in consolidated slices `S-001`–`S-010`.
2. pass: Every active slice (`S-001`–`S-010`) traces directly to active R-IDs (`S-011`/`S-012` archived pre-build and folded into `S-003`–`S-009`).
3. pass: Active decisions `D-003`, `D-005`, `D-006`, and `D-007` carry `Basis: ACTUAL` and explicit traces; `D-001`, `D-002`, and `D-004` are preserved and marked superseded (`D-005`, `D-006`, `D-007`).
4. pass: Blocking unknowns remain converted to `SP-001` (`R-009`) and `SP-002` (`R-004`, `R-007`); all monorepo concurrency traps and state edge cases are pinned in `Gemini/SPEC.md` v0.10 and `D-007`.
5. pass: All 11 constraints from `Gemini/SPEC.md` v0.10 (including `Antigravity hooks`, `Shared-checkout branch boundary`, and exact `Gemini/`/`Claude/` casing) appear verbatim with their `basis` in `AGENTS.md`.
6. pass: No slice is size `L` (5 `S` + 5 `M` = 7.5 sessions across `S-001`–`S-010`).
7. na: Greenfield situation; no `to_delete` or `invariants_to_preserve` items.
8. pass: `docs/ENGINEERING_LOG.md` updated strictly under `L1` (only `Status:` updated on `L-001`, `L-002`, `L-004`, `L-005`; `L-006` `PLAN_CHANGE` and `L-007`–`L-009` `DECISION` entries appended).
9. pass: Every active slice `S-001`–`S-010` has a detail block whose `Interfaces` cite `D-ID`, `R-ID`, or `DC-ID`.
Summary: Tightened `Gemini/SPEC.md` to v0.10, `DESIGN.md`, `PLAN.md`, `AGENTS.md`, and `ENGINEERING_LOG.md` pre-build. Scoped `Gemini/` strictly to Antigravity (`D-005`, `D-006`; `.agents/hooks.json` with explicit `--prompt-dir` support), leaving cross-runtime consolidation in `<later>`. Folded monorepo scoping (`S-011`, `S-012`) into `S-003`–`S-009` (`D-007`), closing three concurrency traps (latest-project-commit `R-011` close-out, pre-stage `.git/index` conflict guard in `commit`, and `Shared-checkout branch boundary`), pinning deduplicated `completed_slices_in_session`, `reset` preserving `test_cmd`, and empty root `<project_rel>` normalization, and protecting B12 `<= 35%` via `tests/fixtures.py` + 3 table-driven test modules.
