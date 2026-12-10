# clean_code_harness: Claude Code edition

A local harness that drives Stages 4 to 6 of the [clean-code prompt pipeline](../prompts/README.md) inside Claude Code. It does not replace the prompts. It enforces their rules in code, so a long autonomous run cannot drift past them:

- **Write boundaries per stage.** Stage 5a may write only `docs/trim/`, Stage 4 may not touch `SPEC.md`, and so on.
- **Engineering-log lint.** `docs/ENGINEERING_LOG.md` must satisfy rules 1 to 9 of `engineering-log-standard.md`.
- **B12 test ratio.** Test lines may not exceed 35% of implementation lines.
- **Work resolution from disk.** The next slice or finding comes from PLAN.md, the log, the review report, and git history, never from the chat.
- **Hard stops for a human.** After 3 slices, at the end of a batch, when a review is ready for approval, and after 3 failed checks in a row.
- **Safe commits.** A git pre-commit hook and a shell guard stop commits that skip the gates.

Built by Claude Code as one side of a two-agent bake-off; see [../README.md](../README.md) for how it compares with the Gemini / Antigravity edition.

| | |
| - | - |
| Runtime | Claude Code (CLI, IDE extensions, mobile Remote Control) |
| Spec | [SPEC.md](SPEC.md) v0.12, tier T1 |
| Code | Python 3.10+ standard library only; 9 modules, 1026 non-empty lines |
| Tests | 41 `unittest` tests, 604 non-empty lines (58.9%) |
| Status | Closed out 2026-12-09 ([docs/CLOSE-OUT.md](docs/CLOSE-OUT.md)) |

## Contents

- [How it works](#how-it-works)
- [Setup](#setup)
- [Running the pipeline stages](#running-the-pipeline-stages)
- [Command reference](#command-reference)
- [Claude Code hooks](#claude-code-hooks)
- [Architecture](#architecture)
- [Decisions](#decisions)
- [Testing](#testing)
- [Open issues](#open-issues)
- [Project documents](#project-documents)

## How it works

Each project you drive with the harness gets a `.harness/` folder. It is git-ignored locally through `.git/info/exclude`, never through `.gitignore`, and holds two files:

- `state.json`: the armed stage, the current target, the session ID and the session that ran the stage, slices done this session, strikes, the tree fingerprint, approved and blocked IDs, the stored test command, the last test result, and the status.
- `status.log`: one line per event (`stage=… | target=… | result=… | detail`), for checking progress from a phone.

The status moves through five values:

| Status | Meaning | What clears it |
| ------ | ------- | -------------- |
| `IDLE` | No stage armed | `start <stage>` |
| `READY` | A stage is armed and work can continue | — |
| `HANDOFF_REQUIRED` | 3 Stage 4 slices are done in this session, a 5b/6b batch has ended, or a different stage was started in the same session | `/clear` or a new session (the SessionStart hook), or `/new-session` |
| `APPROVAL_REQUIRED` | A 5a or 6a review report has its `Gate report` section | `/approve <ids>` or `/approve --close-out` |
| `ESCALATED` | 3 consecutive failing checks on a changing tree for the same target | `/reset`, which returns to `READY` with strikes at 0 |

A pause blocks only `start` and `next` (exit code 2). `check` and `commit` still run, so finished work can be verified and committed; `commit` is the exception under `ESCALATED`.

Strikes count only real attempts. A failing check adds a strike only when the tree fingerprint has changed since the last check. The fingerprint hashes `git status`, `git diff HEAD`, and the contents of untracked files in the project folder. A passing check resets the count.

All transitions live in one pure function (`machine.py`), so the same rules apply to the CLI, the Stop hook, and the tests.

Everything is scoped to the project folder, which may sit inside a larger monorepo. Every git query passes `-- <project>` and the state lives in the project, so a second agent working in a sibling folder does not affect this project.

Exit codes for every command: `0` pass, `1` gate or environment error (rule IDs on stderr), `2` paused or blocked.

## Setup

### Prerequisites

- Python 3.10 or later on `PATH` as `python`. On Windows, `python3` is often the Microsoft Store stub; the hooks run in Git Bash and call `python` (SP-001).
- git, with the project inside a git repository
- A prompt directory containing `engineering-log-standard.md` and the stage prompts `04-build.md`, `05a-trim-review.md`, `05b-trim-execute.md`, `06a-followup-review.md`, `06b-followup-execute.md`. By default the harness reads `<project>/prompts/`; see step 3 and [Open issues](#open-issues) if yours lives elsewhere.
- Claude Code

The harness runs as `python "<HARNESS_DIR>" <command>`, where `<HARNESS_DIR>` is the absolute path to `Clean-Code-Harness/Claude/harness`. Its `__main__.py` puts the package on the import path, so nothing needs installing and `PYTHONPATH` does not matter. `python -m harness` also works from this folder.

### 1. Copy the bindings into the project

```sh
mkdir -p <project>/.claude/commands
cp bindings/claude/settings.json <project>/.claude/settings.json
cp bindings/claude/commands/approve.md bindings/claude/commands/new-session.md bindings/claude/commands/reset.md <project>/.claude/commands/
```

If the project already has a `.claude/settings.json`, merge the `hooks` block by hand. The harness never edits that file.

### 2. Fill in the one placeholder

Replace `<HARNESS_DIR>` in the copied `settings.json` and the three command files with the absolute path to `Clean-Code-Harness/Claude/harness`. Use forward slashes, because the hooks run in Git Bash on Windows.

### 3. If the prompts are not in `<project>/prompts/`

Append `--prompts "<prompts-dir>"` to the `hook stop` and `hook pre-edit` commands in `settings.json`. Pass `--prompts` to `next`, `check`, and `commit` when you run them directly. The pre-commit hook has no such option; see [Open issues](#open-issues).

### 4. Install

Run once per project. It adds `.harness/` to `.git/info/exclude`, stores the test command in `.harness/state.json`, and writes `.git/hooks/pre-commit`:

```sh
python "<HARNESS_DIR>" install --test-cmd "python -m unittest discover -s tests" --repo "<project-dir>"
```

- **The pre-commit hook is shared.** One hook serves every harness project in the repository. A second project's `install` sees the harness marker and only stores that project's own test command.
- **Install refuses a foreign hook.** If `.git/hooks/pre-commit` was written by something else (for example the pre-commit framework), install exits 1, leaves the hook unchanged, and prints a one-line command (`… check --pre-commit || exit 1`) for you to add to your own hook.

### 5. Launch Claude Code from the project folder

Then `CLAUDE_PROJECT_DIR` names the project folder and `<project>/.claude/settings.json` loads. SP-001 confirmed this works for a subfolder of a larger repository.

## Running the pipeline stages

The stages, their prompts, and their artifacts are defined in [../prompts/README.md](../prompts/README.md). The harness adds the following around them. `H` stands for `python "<HARNESS_DIR>"`. Every command takes `--repo <project-dir>` after the subcommand; the default is the current folder.

### Stage 4: build

1. With a clean project tree, run `H start 4`. A dirty tree (outside `.harness/`) exits 1 and arms nothing.
2. Run `H next` to print `<slice-id> <prompt-path>`: the first incomplete slice in PLAN.md table order whose `Depends` are complete.
   - A slice is complete when the log holds an active `SLICE` or `SPIKE` entry tracing its S-ID.
   - A PLAN row whose goal starts with `Withdrawn` counts as complete.
   - `next` prints `DONE` when no slice remains and `IDLE` when nothing is armed.
3. The agent builds the slice. Edit tools pass through the pre-edit hook (Stage 4 blocks `SPEC.md`, the prompts, `BRAINSTORM.md`, and `HANDOFF.md`). `PLAN.md` and `DESIGN.md` may change only when the log gains a `PLAN_CHANGE`, `DEVIATION`, or `SPIKE` entry that is absent at HEAD.
4. At the end of each turn the Stop hook runs `check`, which covers the write boundary, the log lint, B12 (fails above 35% unless an active `DEVIATION` entry names B12), and the stored test command. A failure on a changed tree feeds the rule IDs back to the agent, which takes another turn. A failure on an unchanged tree, or a pause, stops the agent and shows you the reason.
5. Commit with `H commit -m "<message>"`. By default this proposes the message; add `--auto` to commit only the project folder.
6. After the third completed slice in one session, `check` sets `HANDOFF_REQUIRED`. Run `/clear` (or start a new session), which runs `new-session` through the SessionStart hook, and continue.

### Stage 5a: trim review

1. In a new session, run `H start 5a`. Starting 5a in the session that ran Stage 4 sets `HANDOFF_REQUIRED` instead. Arming 5a clears earlier approved IDs.
2. The review agent may write only `docs/trim/` (rule TR1). `check` never runs the test command in this stage, and B12 only warns.
3. Once `docs/trim/TRIM-REPORT.md` has a level-2 heading containing `Gate report`, `check` sets `APPROVAL_REQUIRED`.
4. Type `/approve T-001 TT-002` to approve findings by ID. IDs must appear as `### ID` headings in the report. Once IDs are approved, further passing checks in 5a stay `READY` (SPEC 0.12).
   - Or type `/approve --close-out` to waive the findings. With close-out recorded, the stage may also write `docs/ENGINEERING_LOG.md`, `docs/CLOSE-OUT.md`, and `README.md`, and `check` runs the test command.
5. The next `check` after a commit whose subject is exactly `trim: close-out` returns the project to `IDLE`.

### Stage 5b: trim execute

1. In a new session, run `H start 5b`. It exits 1 if no IDs are approved. Edits to `docs/trim/` and `docs/ENGINEERING_LOG.md` do not count as dirty.
2. `H next` names the first approved ID, in report order, that is neither applied nor blocked.
   - **Applied** means a commit touching this project has a subject that starts with `trim:` and contains the ID.
   - A `TT` finding also counts as applied when the `T` finding named on its `Tied to:` line is applied.
3. If the agent reverts a finding, it runs `H block T-003 -m "<reason>"` on a clean tree. The ID and reason go to state and `status.log`, and `next` moves on.
4. When every approved ID is applied or blocked and the log changes are committed, `check` sets `HANDOFF_REQUIRED`. Then `/approve --close-out` and commit `trim: close-out`.

### Stages 6a and 6b: follow-up

These work like 5a and 5b with these differences:

| | 5a / 5b | 6a / 6b |
| - | ------- | ------- |
| Report | `docs/trim/TRIM-REPORT.md` | `docs/followup/FOLLOWUP-PLAN.md` |
| Review write rule | TR1, `docs/trim/` | FR1, `docs/followup/` |
| Finding IDs | T, TT, TC | FU |
| Commit prefix | `trim:` | `followup:` |
| Close-out subject | `trim: close-out` | `followup: close-out` |

Stage 6b may edit `SPEC.md`. In 6b, B12 fails as it does in Stage 4.

### Human-only commands

`approve`, `reset`, and `new-session` are refused when the agent runs them through its Bash or PowerShell tool (R-009). You can run them in two ways:

- As slash commands in Claude Code, locally or from mobile Remote Control: `/approve T-001 T-002`, `/approve --close-out`, `/reset`, `/new-session`. Each command file runs the harness through embedded bash, which no `PreToolUse` hook sees (SP-001).
- From a separate terminal: `python "<HARNESS_DIR>" approve T-001 --repo "<project-dir>"`.

Do not use `!` shell mode from mobile: Remote Control turns it into an agent Bash call, which the guard blocks (SP-001).

## Command reference

| Command | Who | What it does |
| ------- | --- | ------------ |
| `install --test-cmd <cmd>` | developer | Sets up `.git/info/exclude`, stores `test_cmd`, installs the pre-commit hook |
| `start <4\|5a\|5b\|6a\|6b>` | agent or developer | Runs the cross-stage lock and the clean-tree preflight (4, 5b, 6b), then arms the stage. 5b and 6b need approved IDs |
| `next [--prompts <dir>]` | agent | Prints `<unit> <prompt-path>`, or `DONE`, or `IDLE`. Read-only |
| `check [--prompts <dir>]` | agent, Stop hook | Runs the gates and the test command, then updates strikes and status |
| `check --pre-commit` | git | Read-only gates and tests for every armed project the staged paths reach; writes no state |
| `commit -m <msg> [--auto] [--prompts <dir>]` | agent | Runs the gates when armed. Prints the proposed message, or with `--auto` runs `git add -A -- <project>` and `git commit -- <project>` |
| `block <id> -m <reason>` | agent | Records an approved 5b/6b finding as blocked; needs a clean tree outside the stage's exemptions |
| `approve <id...>` / `approve --close-out` | human | Approves report finding IDs, or approves close-out |
| `new-session` | human, SessionStart hook | Clears `HANDOFF_REQUIRED` and the per-session slice count |
| `reset` | human | From `ESCALATED`: back to `READY`, strikes 0. Otherwise: back to `IDLE`. Keeps `test_cmd` |
| `hook <pre-edit\|pre-bash\|stop\|session-start> [--prompts <dir>]` | `.claude/settings.json` | Runtime entry point; see below |

Every subcommand takes `--repo <project-dir>` (default `.`), which may sit below the git top level.

## Claude Code hooks

| Claude Code event | Matcher | `hook` event | What the harness does |
| ----------------- | ------- | ------------ | --------------------- |
| `PreToolUse` | `Edit\|Write\|MultiEdit\|NotebookEdit` | `pre-edit` | Exit 2 (blocks the edit, message to the agent) when the target breaks the stage's write boundary. Paths outside the project folder, and any edit while `IDLE`, pass |
| `PreToolUse` | `Bash\|PowerShell` | `pre-bash` | Exit 2 for `git commit --no-verify`, a short-flag cluster with `n`, `git -c core.hooksPath=…`, a harness `approve`/`reset`/`new-session`, or a command `shlex` cannot parse |
| `SessionStart` | all sources | `session-start` | Records the runtime `session_id`. On `startup` and `clear` it also releases the handoff lock; `resume` keeps it (`/compact` fires no SessionStart) |
| `Stop` | — | `stop` | Runs `check` and reuses the last test result if the tree is unchanged (D-014). A strike exits 2 with the rule IDs, so the agent continues. A pause or an unchanged failure exits 0 with `{"continue": false, "stopReason": "<status> <stage> <target>: <reason>"}` |

The project folder is `CLAUDE_PROJECT_DIR`, falling back to the event's `cwd`.

## Architecture

```mermaid
flowchart LR
    CC[Claude Code hooks<br/>.claude/settings.json] -->|hook event| HK[hook<br/>event adapter]
    SL[Slash commands<br/>or terminal] --> CLI[cli<br/>parser, subcommands, install]
    GIT[git commit] -->|check --pre-commit| CLI
    HK --> CH[checks<br/>shared check pipeline]
    CLI --> CH
    CH --> GA[gates<br/>pure checks]
    CH --> RS[resolver<br/>next unit, read-only]
    CH --> MC[machine<br/>one transition function]
    CH --> GT[git<br/>only module that runs git]
    CH --> ST[state<br/>state.json, status.log]
    CLI --> MC
```

| Module | Responsibility |
| ------ | -------------- |
| `cli.py` | Argument parser, subcommand handlers, `install` and the pre-commit hook file |
| `checks.py` | The check pipeline shared by `check`, `commit`, the pre-commit path, and the Stop hook: gates, test command (with D-014 reuse), fingerprint, transition, state write |
| `machine.py` | Pure state transitions for every R-004, R-005, and R-011 rule: arm, cross-stage lock, after-check, approve, block, reset, new session |
| `gates.py` | Pure checks over a snapshot: DC-05 write boundary, DC-04 log lint, DC-07 B12 ratio, shell guard |
| `resolver.py` | Read-only DC-06 resolution: next slice (including Withdrawn rows), next approved finding, report IDs, prompt file names |
| `git.py` | Every git call, each limited to `-- <project>`: changed paths, fingerprint, `show HEAD:`, commit subjects, `ls-files`, scoped commit |
| `hook.py` | Reads Claude Code's stdin JSON and turns check and guard results into Claude Code's hook replies |
| `state.py` | `state.json` load and atomic save, `status.log`, `.git/info/exclude` |
| `__main__.py` | Puts the package on `sys.path` so `python <path>/harness` works |

Gates and the resolver return plain results. Only `checks` and `cli` write state, and `next` and the pre-commit path never write it.

## Decisions

Full text with options and reasons: [docs/KICKOFF/DESIGN.md](docs/KICKOFF/DESIGN.md).

| ID | Decision | Status |
| -- | -------- | ------ |
| D-002 | One pure transition function owns every state change | active |
| D-003 | Every repo fact comes from the git CLI | active (fingerprint part replaced by D-015) |
| D-005 | The shell guard parses commands with `shlex` and denies hook bypasses and human-only commands | active |
| D-006 | One repo-wide pre-commit hook runs read-only checks for each armed project the staged paths reach; install never overwrites a foreign hook | active |
| D-008 | Stdlib `unittest` on generated temp repos, table-driven where possible | active |
| D-010 | SessionStart records the session for every source; only startup and clear release the lock | active |
| D-011 | One Claude Code template whose only placeholder is the harness path; the test command comes only from state | active |
| D-013 | The target is a project folder; git queries and `commit --auto` are limited to it | active |
| D-014 | The Stop hook reuses the last test result while the fingerprint is unchanged; close-out, CLI `check`, pre-commit, and `commit` always run tests | active |
| D-015 | The fingerprint also hashes untracked file contents | active |
| D-016 | The check pipeline lives in `checks` and the hook handlers in `hook`, keeping every module under about 300 lines | active |
| D-001, D-004, D-007, D-009, D-012 | Earlier versions, replaced by D-016, D-011, D-010, D-013, and D-014 | superseded |

The SPEC changed four times during the build, from 0.8 to 0.12, each time recorded in its change log:
- **0.9:** scoped to a project folder in a shared monorepo and dropped the Antigravity bindings.
- **0.10:** added Withdrawn PLAN rows.
- **0.11:** wrote four accepted build proposals into the spec: a missing log fails rule 1, `next` under IDLE, untracked file contents in the fingerprint, and the shell guard blocks a command it cannot parse.
- **0.12:** approving findings no longer re-triggers the approval pause.

## Testing

From this folder:

```sh
python -B -m unittest discover -s tests -v
```

The tests build temporary git repositories, so they take about 90 seconds. They read the prompts and the golden fixture from `../prompts/` and `../fixtures/chuck-norris-vs-the-world/`.

| Test module | Covers |
| ----------- | ------ |
| `test_skeleton.py` | Walking skeleton: SPEC.md protected in Stage 4, R-010 preflight, sibling isolation, no prompt duplication |
| `test_boundary.py` | R-001 boundary per stage, DESIGN/PLAN log condition, project scope |
| `test_loglint.py` | R-002 lint rules, rule 8, schema read from the standard, golden fixture |
| `test_ratio.py` | R-003 file classification, fail and warn by stage, per-project counting |
| `test_stage4.py` | R-004 slice resolution, 3-slice lock, IDLE `next`, SessionStart sources |
| `test_strikes.py` | R-005 strikes, escalation, fingerprint of untracked files, R-007 Stop replies |
| `test_commit.py` | R-006 commit gate and pre-commit, R-012 no tests in review passes |
| `test_guard.py` | R-006/R-009 shell guard, slash-command files |
| `test_review.py` | R-011 approval pause, close-out, cross-stage lock |
| `test_execute.py` | R-004 applied and blocked IDs, batch end, sibling commits, R-010 exemptions |

## Open issues

From the trim review ([docs/trim/TRIM-REPORT.md](docs/trim/TRIM-REPORT.md)) and close-out ([docs/CLOSE-OUT.md](docs/CLOSE-OUT.md)):

- **Pre-commit uses only the default prompts folder.** `check --pre-commit` always lints against `<project>/prompts/` (`checks.run_pre_commit`). When the prompts live elsewhere, every commit to an armed project fails the log lint. The Gemini edition fixed the same gap by storing the prompt dir at install (its L-024).
- **Hook template has no `--prompts`.** `bindings/claude/settings.json` does not pass it, so projects with prompts outside `<project>/prompts/` must add it by hand (Setup step 3).
- **Open proposals.** L-036: the shell guard's POSIX `shlex` drops backslashes in unquoted Windows PowerShell paths. L-056: `FINDING_DONE` is logged only for the current target, not for a `TT` applied in the same commit as its `T`.
- **Doc drift.** R-005 criterion 3 says strikes reset when the target changes, but a failing check records the strike before it checks for a target change, and `block` leaves strikes unchanged.
- **B12 ratio.** The ratio is 58.9% against the 35% cap. The build raised PLAN.md's done-check ratio through PLAN_CHANGE entries (L-024, L-030, L-046), not a DEVIATION naming B12, which is what the R-003 gate accepts.
- **Promotion candidates.** D-014 test-result reuse, the two-step `reset`, idempotent install over the harness's own hook, and the `COMMIT` status-log line are in the code but not in the SPEC.
- **Log hygiene.** L-020 is still `active` though L-045 superseded it. Several accepted proposals carry `Basis: SPECULATIVE` without citing the user's instruction in their Evidence.
- **Trim findings waived.** 17 trim findings were declined at close-out: 8 code findings (single-call wrappers and parameters), 5 test findings (call-count and coupled tests, R-008 assertions), and 4 clarity findings.
- **Lint rule 10.** Its wording in `engineering-log-standard.md` is still open. The harness reports it as `na`.

## Project documents

| File | Contents |
| ---- | -------- |
| [SPEC.md](SPEC.md) | Requirements R-001 to R-012, data contracts, non-goals, constraints (v0.12) |
| [docs/KICKOFF/DESIGN.md](docs/KICKOFF/DESIGN.md) | Shape, decisions D-001 to D-016, spike SP-001 |
| [docs/KICKOFF/PLAN.md](docs/KICKOFF/PLAN.md) | Slices S-001 to S-014 (S-002 and S-013 withdrawn) |
| [docs/ENGINEERING_LOG.md](docs/ENGINEERING_LOG.md) | 58 entries, L-001 to L-058 |
| [docs/trim/TRIM-REPORT.md](docs/trim/TRIM-REPORT.md) | Stage 5a review findings |
| [docs/CLOSE-OUT.md](docs/CLOSE-OUT.md) | Final measures, requirement coverage, open items |
| [CLAUDE.md](CLAUDE.md) | Working rules the build agent followed |
