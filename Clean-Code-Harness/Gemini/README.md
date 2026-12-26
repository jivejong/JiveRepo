# clean_code_harness: Gemini / Antigravity edition

Antigravity built this harness to keep Antigravity grounded.

## Contents

- [Description](#description)
- [Design](#design)
- [Quick start](#quick-start)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Usage](#usage)
- [Tests](#tests)
- [Layout](#layout)
- [Skills and Technologies Demonstrated](#skills-and-technologies-demonstrated)
- [Notes](#notes)
- [Attribution](#attribution)

## Description

A local harness that drives Stages 4 to 6 of the [clean-code prompt pipeline](../prompts/README.md) inside an Antigravity session. It does not replace the prompts. It enforces their rules in code, so a long autonomous run cannot drift past them:

- **Write boundaries per stage.** Stage 5a may write only `docs/trim/`, Stage 4 may not touch `SPEC.md`, and so on.
- **Engineering-log lint.** `docs/ENGINEERING_LOG.md` must satisfy rules 1 to 9 of `engineering-log-standard.md`.
- **B12 test ratio.** Test lines may not exceed 35% of implementation lines.
- **Work resolution from disk.** The next slice or finding comes from PLAN.md, the log, the review report, and git history, never from the chat.
- **Hard stops for a human.** After 3 slices, at the end of a batch, when a review is ready for approval, and after 3 failed checks in a row.
- **Safe commits.** A git pre-commit hook and a shell guard stop commits that skip the gates.

Built by Antigravity (Gemini) as one side of a two-agent bake-off; see [../README.md](../README.md) for how it compares with the Claude Code edition.

| | |
| - | - |
| Runtime | Antigravity (desktop app and VS Code extension; mobile Remote Control through the desktop app) |
| Spec | [SPEC.md](SPEC.md) v0.10, tier T1 |
| Code | Python 3.10+ standard library only; 5 modules, 1421 non-empty lines |
| Tests | 16 `unittest` tests, 564 non-empty lines (39.7%) |
| Status | Closed out 2026-12-09 ([docs/CLOSE-OUT.md](docs/CLOSE-OUT.md)) |

## Design

### How it works

Each project you drive with the harness gets a `.harness/` folder. It is git-ignored locally through `.git/info/exclude`, never through `.gitignore`, and holds two files:

- `state.json`: the armed stage, the current target (slice or finding ID), the session's completed slices, the strike count, the tree fingerprint, approved and blocked finding IDs, the stored test command and prompt directory, and the status.
- `status.log`: one line per event (slice complete, approval, block, pause, escalation, commit, reset), for checking progress from a phone.

The status moves through five values:

| Status | Meaning | What clears it |
| ------ | ------- | -------------- |
| `IDLE` | No stage armed | `start <stage>` |
| `READY` | A stage is armed and work can continue | — |
| `HANDOFF_REQUIRED` | 3 Stage 4 slices are done in this session, a 5b/6b batch has ended, or a different stage was started in the same session | A fresh session: a new Antigravity conversation runs `new-session` automatically, or run `!harness new-session` |
| `APPROVAL_REQUIRED` | A 5a or 6a review report has its `Gate report` section | `approve <ids>` or `approve --close-out` |
| `ESCALATED` | 3 consecutive failing checks on a changing tree for the same target | `reset` |

`HANDOFF_REQUIRED` and `APPROVAL_REQUIRED` block only `start` and `next` (exit code 2). `check` and `commit` still run, so finished work can be verified and committed. `ESCALATED` also blocks `check` (`check --no-state` still reports), while `commit` still runs the gates and works if they pass.

Strikes count only real attempts. A failing check adds a strike only when the project's tree fingerprint (a hash of `git status` and `git diff` for the project folder) has changed since the last check. A passing check, or a change of target, resets the count to 0.

Everything is scoped to the project folder, which may sit inside a larger monorepo. Git status, diff, and log queries, B12 counting, and state are all limited to `<project>/`, so a second agent working in a sibling folder does not affect this project.

Exit codes for every command: `0` pass, `1` gate or environment error (rule IDs on stderr), `2` paused.

### Architecture

```mermaid
flowchart LR
    AG[Antigravity hooks<br/>.agents/hooks.json] -->|hook --event| CLI
    DEV[Developer terminal<br/>or !harness chat] --> CLI
    GIT[git commit] -->|.git/hooks/pre-commit| CLI
    CLI[cli<br/>parse, subcommands,<br/>state transitions] --> AD[adapters<br/>hook events, shell guard,<br/>pre-commit dispatch]
    AD -->|callbacks| CLI
    CLI --> G[gates<br/>write boundary, log lint,<br/>B12, preflight, tests]
    CLI --> R[resolver<br/>next unit, applied IDs,<br/>gate report, close-out]
    CLI --> S[state<br/>state.json, status.log,<br/>fingerprint, git runner]
    AD --> G
    R -->|log parser| G
    G --> S
    R --> S
```

| Module | Responsibility |
| ------ | -------------- |
| `cli.py` | Argument parsing, the 11 subcommands, and every status transition: arm, handoff locks, approval pause, strikes, escalation, close-out to IDLE |
| `gates.py` | Read-only checks: DC-05 write boundary (whole tree and single path), DC-04 log parsing and lint rules 1 to 9, DC-07 B12 counting, R-010 preflight, test command run |
| `resolver.py` | Read-only DC-06 resolution: next Stage 4 slice, approved IDs not yet applied or blocked, report finding IDs, `Gate report` detection, close-out commit detection |
| `adapters.py` | Antigravity event handlers, shell-command guard, pre-commit hook install, and the monorepo pre-commit dispatcher |
| `state.py` | Project context (repo root, `project_rel`, prompt dir), git subprocess runner, atomic `state.json` writes, `status.log`, tree fingerprint, `.git/info/exclude` |

The pre-commit dispatcher maps each staged path to the nearest folder holding `.harness/state.json`. When no touched project is armed, the commit passes untouched. When an armed project is touched along with any other project, the commit is rejected (R-006). Otherwise it runs the armed project's gates and stored test command without changing state.

### Antigravity hooks

Antigravity hook behavior was measured live in spikes SP-001 and SP-002 ([DESIGN.md](docs/KICKOFF/DESIGN.md#spikes)). The hooks always exit 0 and reply in JSON, because Antigravity fails open on a non-zero exit.

| Antigravity event | `--event` | What the harness does |
| ----------------- | --------- | --------------------- |
| `PreInvocation` | `pre-prompt` | On the first invocation of a turn, a message starting with `!harness` runs the human-only command and ends the turn with `terminationBehavior: "terminate"`. The output appears as `systemMessage`, or as `errorMessage` on failure. Other messages pass through |
| `PreToolUse` | `pre-tool` | File-edit tools: denies a path outside the project folder or outside the stage's write boundary. Shell tools: denies `git commit --no-verify`, `-n`, `-an`, any `core.hooksPath` override, and the human-only commands |
| `SessionStart` | `session-start` | Runs `new-session` on a fresh conversation. Resume and compaction leave the handoff lock in place |
| `Stop` | `stop` | Acts only when `terminationReason` is `NO_TOOL_CALL`. Runs `check`. A failure on a changed tree returns `{"decision":"continue"}` with the rule IDs; a pass, a pause, or a failure on an unchanged tree lets the agent stop |
| `PostInvocation` | `post-invocation` | While paused, ends the turn with an `errorMessage` banner showing the status, target, and reason. Antigravity hides `Stop`'s reason text (SP-002, L-019) |

Tool names and payload keys: the harness recognizes the edit tools `edit_file`, `write_file`, `write_to_file`, `replace_file_content`, and `multi_replace_file_content`, and the shell tools `run_command`, `bash`, `execute_command`, and `shell`. It also accepts both camelCase and snake_case payload keys. Only some of these were observed live; see [Notes](#notes).

### Decisions

Full text with options and reasons: [docs/KICKOFF/DESIGN.md](docs/KICKOFF/DESIGN.md).

| ID | Decision | Status |
| -- | -------- | ------ |
| D-003 | Pure Python 3 stdlib for CLI, hooks, and pre-commit; stdlib `unittest` | active (the pre-commit shim changed; see L-017) |
| D-005 | Human-only commands run from a terminal or a `!harness` chat prefix caught by `PreInvocation` | active |
| D-006 | One Antigravity hook adapter driven by `.agents/hooks.json`, with explicit `--prompt-dir` | active (extended by L-019) |
| D-007 | Monorepo scoping: per-project state, git queries, and B12; close-out from the latest commit touching the project; `commit` refuses out-of-project staged files; `completed_slices_in_session` de-duplicated by S-ID; `reset` keeps `test_cmd` | active |
| D-001, D-002, D-004 | Earlier dual-runtime (Antigravity + Claude Code) versions of D-005 to D-007 | superseded when SPEC 0.10 scoped this folder to Antigravity only |

Deviations recorded during the build:

- **L-017:** the pre-commit hook is a direct `#!<python>` script instead of a `#!/bin/sh` shim, because MSYS2 `sh.exe` crashed (`0xC0000142`) during `git commit` on the build machine.
- **L-019:** added the `PostInvocation` banner and a `Stop` filter on `NO_TOOL_CALL`. SP-002 showed that `Stop` hides its reason text and also fires after hook-initiated termination and `/compact`.
- **L-020 and L-022:** the B12 test ratio may exceed 35%, on the user's instruction, so the hook tests stay readable.

Changes after review: **L-024** made pre-commit use the installed prompt directory, and **L-025** closed the `git commit -S -n` and `-u -n` guard bypass.

## Quick start

If your prompts are not in `<project>/prompts/`, also see [Configuration](#configuration).

### 1. Make the package importable

The harness runs as `python -m harness`, so the `Gemini/` folder must be on `PYTHONPATH` wherever Antigravity runs hooks. In Bash:

```sh
export PYTHONPATH="/path/to/Clean-Code-Harness/Gemini"
```

In PowerShell:

```powershell
$env:PYTHONPATH = "C:\path\to\Clean-Code-Harness\Gemini"
```

Set it in the environment Antigravity starts from (for example, your user environment variables), not only in one terminal.

### 2. Install into the project

Run once per project. It adds `.harness/` to `.git/info/exclude`, stores the test command and prompt directory in `.harness/state.json`, and writes `.git/hooks/pre-commit`:

```sh
python -m harness --project path/to/project --prompt-dir path/to/prompts install --test-cmd "python -m unittest"
```

- **The pre-commit hook is shared.** One hook serves every harness project in the repository. A second project's `install` sees the harness marker and only stores that project's own test command.
- **Install refuses a foreign hook.** If `.git/hooks/pre-commit` exists and the harness did not write it, install exits 1, names it, and leaves it unchanged.
- **Re-run install after a move.** The hook starts with `#!<absolute path to python>` and the stored prompt directory is absolute, so re-run install whenever either one moves (L-017, L-024).

### 3. Add the Antigravity hooks

Copy [.agents/hooks.json](.agents/hooks.json) to `<project>/.agents/hooks.json`. Every command in it has the form:

```sh
python -m harness hook --event <event> --project . --prompt-dir ../prompts
```

Change `--prompt-dir` to your prompt directory, relative to the project folder or absolute. Open the project folder itself as the Antigravity workspace, so `--project .` names it.

## Requirements

- Python 3.10 or later on `PATH` as `python`. On Windows, `python3` is often the Microsoft Store stub, which the hooks must not use (SP-001).
- git, with the project inside a git repository that has at least one commit
- The pipeline prompt directory, containing `engineering-log-standard.md` and the stage prompts `04-build.md`, `05a-trim-review.md`, `05b-trim-execute.md`, `06a-followup-review.md`, `06b-followup-execute.md`
- Antigravity, for the runtime hooks

## Configuration

### Prompts outside `<project>/prompts/`

The default prompt directory is `<project>/prompts/`. The harness never looks in the repository root. If your prompts live elsewhere, every command you or the agent run directly (`start`, `next`, `check`, `commit`) needs `--prompt-dir`. Otherwise the log lint reports `R-002: missing .../prompts/engineering-log-standard.md`.

### Test command

`install --test-cmd` stores it in `.harness/state.json`. `check` and `commit` accept `--test-cmd` to override it for one run.

## Usage

### Running the pipeline stages

The stages, their prompts, and their artifacts are defined in [../prompts/README.md](../prompts/README.md). The harness adds the following around them. `P` stands for `python -m harness --prompt-dir <prompts>`.

#### Stage 4: build

1. With a clean project tree, run `P start 4`. A dirty tree (outside `.harness/`) exits 1 and arms nothing.
2. Run `P next` to get the first incomplete slice in PLAN.md table order whose `Depends` are complete, and the path of `04-build.md`. A slice is complete when the log holds an active `SLICE` or `SPIKE` entry tracing its S-ID.
3. The agent builds the slice. Each file edit passes through the pre-edit hook (Stage 4 blocks `SPEC.md`, the prompts, `BRAINSTORM.md`, and `HANDOFF.md`). `PLAN.md` and `DESIGN.md` may change only when the log gains a `PLAN_CHANGE`, `DEVIATION`, or `SPIKE` entry since HEAD.
4. At the end of each turn the Stop hook runs `check`, which covers the write boundary, the log lint, B12 (fails above 35% unless an active `DEVIATION` entry names B12), and the stored test command. A failure on a changed tree sends the rule IDs back to the agent as `Strike n/3`.
5. Commit with `P commit -m "<message>"`. By default this proposes the message; add `--auto` to stage only the project folder and commit.
6. After the third completed slice in one session, `check` sets `HANDOFF_REQUIRED`. Start a new Antigravity conversation, which runs `new-session` through the SessionStart hook, and continue.

#### Stage 5a: trim review

1. In a new session, run `P start 5a`. Starting 5a in the session that ran Stage 4 sets `HANDOFF_REQUIRED` instead.
2. The review agent may write only `docs/trim/` (rule TR1). `check` never runs the test command in this stage, and B12 only warns.
3. Once `docs/trim/TRIM-REPORT.md` has a `Gate report` heading, `check` sets `APPROVAL_REQUIRED`.
4. In the Antigravity chat, type `!harness approve T-001 TT-002` to approve findings by ID. IDs must appear as `### ID` headings in the report.
   - Or type `!harness approve --close-out` to waive the findings. With close-out recorded, the stage may also write `docs/ENGINEERING_LOG.md`, `docs/CLOSE-OUT.md`, and `README.md`, and `check` runs the test command.
5. A commit whose subject is exactly `trim: close-out` returns the project to `IDLE` at the next `check`.

#### Stage 5b: trim execute

1. In a new session, run `P start 5b`. Edits to `docs/trim/` and `docs/ENGINEERING_LOG.md` do not count as dirty here.
2. `P next` names the first approved ID, in report order, that is neither applied nor blocked.
   - **Applied** means a commit touching this project has a subject that starts with `trim:` and contains the ID.
   - A `TT` finding also counts as applied when the `T` finding named on its `Tied to:` line is applied.
3. If the agent reverts a finding, it runs `P block T-003 -m "<reason>"` on a clean tree. The ID and reason go to state and `status.log`, and `next` moves on.
4. When every approved ID is applied or blocked and the log changes are committed, `check` sets `HANDOFF_REQUIRED`. Then run `!harness approve --close-out` and commit `trim: close-out`.

#### Stages 6a and 6b: follow-up

These work like 5a and 5b with these differences:

| | 5a / 5b | 6a / 6b |
| - | ------- | ------- |
| Report | `docs/trim/TRIM-REPORT.md` | `docs/followup/FOLLOWUP-PLAN.md` |
| Review write rule | TR1, `docs/trim/` | FR1, `docs/followup/` |
| Finding IDs | T, TT, TC | FU |
| Commit prefix | `trim:` | `followup:` |
| Close-out subject | `trim: close-out` | `followup: close-out` |

Stage 6b may edit `SPEC.md`. In 6b, B12 fails as it does in Stage 4.

#### Human-only commands

`approve`, `reset`, and `new-session` are refused when the agent runs them through a shell tool (R-009). You can run them in two ways:

- From a terminal: `python -m harness --project <project> --prompt-dir <prompts> approve T-001`.
- From the Antigravity chat, on desktop or mobile Remote Control: `!harness approve T-001`, `!harness approve --close-out`, `!harness reset`, `!harness new-session`. The PreInvocation hook runs the command before the model sees the message, shows you the output, and ends the turn. Any other `!harness` subcommand is rejected.

### Command reference

Global options go before or after the subcommand: `--project` (alias `--repo`; default: current folder), `--prompt-dir` (default: `<project>/prompts/`), `--stage` (use this stage instead of the armed one), `--session-id`.

| Command | Who | What it does |
| ------- | --- | ------------ |
| `install --test-cmd <cmd>` | developer | Sets up `.git/info/exclude`, stores `test_cmd` and `prompt_dir`, installs the pre-commit hook |
| `start <4\|5a\|5b\|6a\|6b>` | agent or developer | Runs the clean-tree preflight (4, 5b, 6b), then arms the stage. Sets `HANDOFF_REQUIRED` when a 5a/5b/6a/6b start follows another stage in the same session |
| `next` | agent | Prints `stage=… target=… prompt=…`. Read-only; prints `IDLE: no active stage` when nothing is armed |
| `check [--test-cmd <cmd>] [--no-state]` | agent, hooks | Runs the gates and the test command, then updates strikes and status. `--no-state` only reports. `--test-cmd` overrides the stored command for this run |
| `commit -m <msg> [--auto] [--test-cmd <cmd>]` | agent | Refuses when files outside the project are staged, then runs the gates. Prints the proposed message, or with `--auto` runs `git add -- <project>` and commits |
| `block <id> -m <reason>` | agent | Records an approved 5b/6b finding as blocked; needs a clean tree outside the stage's exemptions |
| `approve <id...>` | human | Records approved finding IDs and clears `APPROVAL_REQUIRED`. Refused while `ESCALATED` |
| `approve --close-out` | human | Valid from `APPROVAL_REQUIRED` in 5a/6a and from `READY` or `HANDOFF_REQUIRED` in 5b/6b. Sets `close_out` and returns to `READY` |
| `new-session` | human, SessionStart hook | Clears `HANDOFF_REQUIRED` and the per-session slice list |
| `reset` | human | Returns to `IDLE` and clears run state; keeps `test_cmd` and `prompt_dir` |
| `hook --event <event>` | `.agents/hooks.json` | Runtime entry point; see below |
| `pre-commit` | git | Entry point of the installed pre-commit hook |

## Tests

From this folder:

```sh
python -m unittest discover -s tests -t .
```

The tests build temporary git repositories and run the CLI as a subprocess, so they take about 85 seconds. They read `../prompts/engineering-log-standard.md` and the golden fixture `../fixtures/chuck-norris-vs-the-world/`, so run them inside the `Clean-Code-Harness` checkout.

| Test module | Covers |
| ----------- | ------ |
| `test_gates.py` | R-001 write boundaries, R-002 log lint (including the golden fixture), R-003 B12, R-006 install and installed prompt dir, R-010 preflight, R-012 no tests in review passes |
| `test_lifecycle.py` | R-004 resolver and handoffs, R-005 strikes and reset, R-006 commit and pre-commit, R-011 approval and close-out (R-008 log lines asserted along the way) |
| `test_adapters.py` | R-007 hooks config and no prompt duplication, R-001/R-006/R-009 pre-tool guards, R-004/R-007 Stop, PostInvocation and SessionStart, R-009 `!harness` channel |

The harness can check itself:

```sh
python -m harness check --stage 4 --no-state --project . --prompt-dir ../prompts
```

## Layout

| File | Contents |
| ---- | -------- |
| [harness/](harness/) | The package |
| [tests/](tests/) | The `unittest` suite |
| [.agents/hooks.json](.agents/hooks.json) | Hook config to copy into a project |
| [SPEC.md](SPEC.md) | Requirements R-001 to R-012, data contracts DC-01 to DC-07, non-goals, constraints (v0.10) |
| [docs/KICKOFF/DESIGN.md](docs/KICKOFF/DESIGN.md) | Shape, decisions D-001 to D-007, spikes SP-001 and SP-002 |
| [docs/KICKOFF/PLAN.md](docs/KICKOFF/PLAN.md) | Slices S-001 to S-010 with done checks |
| [docs/ENGINEERING_LOG.md](docs/ENGINEERING_LOG.md) | 26 entries, L-001 to L-026 |
| [docs/trim/TRIM-REPORT.md](docs/trim/TRIM-REPORT.md) | Stage 5a review findings |
| [docs/CLOSE-OUT.md](docs/CLOSE-OUT.md) | Final measures, requirement coverage, open items |
| [AGENTS.md](AGENTS.md) | Working rules the build agent followed |

## Skills and Technologies Demonstrated

- Antigravity runtime hooks with JSON replies
- Git pre-commit hooks, shell command guarding, and monorepo scoping
- State persisted on disk, with a three-strike circuit breaker
- Python standard library only, tested with `unittest`

## Notes

- **Unverified hook payload keys (U-2).** SP-001 and SP-002 observed `invocationNum`, `lastUserInput`, and `terminationReason`. The other accepted keys and tool names (`bash`, `shell`, `execute_command`, snake_case variants) are unconfirmed.
- **Re-pause after approve.** In 5a or 6a, a passing `check` after `approve` sets `APPROVAL_REQUIRED` again, and `start 5b` then exits 2 until you approve again. The Claude edition fixed this in its SPEC 0.12. This SPEC (0.10) predates it.
- **Lint rule 10** is reported as `na`; its wording in `engineering-log-standard.md` is still open.

The rest of the open items are in [docs/CLOSE-OUT.md](docs/CLOSE-OUT.md), and the review findings in [docs/trim/TRIM-REPORT.md](docs/trim/TRIM-REPORT.md).

## Attribution

Released under the [MIT License](../../LICENSE), Copyright (c) 2026 Jong Lee.
