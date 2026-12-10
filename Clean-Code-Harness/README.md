# Clean-Code-Harness

Two local harnesses that run the build, trim, and follow-up stages (Stages 4 to 6) of the [clean-code prompt pipeline](prompts/README.md) inside an AI coding agent. Each enforces the prompts' rules in code instead of trusting the agent to remember them.

The two harnesses come from a bake-off. Two coding agents, Claude Code and Antigravity (Gemini), each designed and built a harness for its own runtime from the same starting spec. Each followed the pipeline in `prompts/` and closed out on 2026-12-09.

| Folder | Contents |
| ------ | -------- |
| [Claude/](Claude/README.md) | Claude Code edition: hooks in `.claude/settings.json`, human commands as slash commands |
| [Gemini/](Gemini/README.md) | Antigravity edition: hooks in `.agents/hooks.json`, human commands as a `!harness` chat prefix |
| [prompts/](prompts/README.md) | The pipeline prompts (stages 1a to 6b), `engineering-log-standard.md`, and `tools/assemble.py`. Both harnesses read them and never modify them |
| [fixtures/](fixtures/) | `chuck-norris-vs-the-world`: a finished pipeline project used as a read-only golden test fixture for log linting |
| [SPEC.md](SPEC.md) | The shared starting spec. Each harness then kept its own copy in its folder, and those copies are the authority |

## Why a harness

The prompts already ask the agent to check itself: bloat checks per slice, a 35% test-line cap, an evidence log, one stage per session. Over a long autonomous run those self-checks drift, and someone has to babysit the session. A harness moves the checks into hooks the agent cannot skip:

- **Before each file edit:** is this path writable in the current stage?
- **At the end of each turn:** do the write boundary, the engineering-log lint, the B12 test ratio, and the test suite pass? If not, the agent gets the rule IDs and tries again, up to 3 strikes.
- **At commit time:** a git pre-commit hook re-runs the gates, and a shell guard blocks `--no-verify`.
- **At stage boundaries:** the harness stops the agent and waits for you after 3 slices, at the end of a batch, when a review report is ready, or after 3 failed attempts. You answer from a terminal or from a phone.

## What both harnesses share

The two specs share the same twelve requirements (R-001 to R-012) and the same tier (T1).

| Concern | Behavior in both |
| ------- | ---------------- |
| Stages | 4 build, 5a trim review, 5b trim execute, 6a follow-up review, 6b follow-up execute |
| Write boundaries | Stage 4: anything but `SPEC.md`; `PLAN.md` and `DESIGN.md` only with a new PLAN_CHANGE, DEVIATION, or SPIKE log entry. 5a: `docs/trim/` only. 5b: anything but `SPEC.md`, `DESIGN.md`, `PLAN.md`. 6a: `docs/followup/` only. 6b: anything not protected. Close-out widens 5a and 6a. The prompts, `BRAINSTORM.md`, and `HANDOFF.md` are always protected |
| Log lint | Rules 1 to 9 of `engineering-log-standard.md`, with valid Stage, Type, and Basis values read from the standard at run time; rule 8 compares with the log at HEAD |
| B12 | Non-empty code lines; fails above 35% in Stages 4 and 6b unless an active DEVIATION names B12; only warns in 5a, 5b, and 6a |
| Work resolution | Next slice from PLAN.md and the log's SLICE/SPIKE entries; next finding from approved IDs not yet in a `trim:` or `followup:` commit subject and not blocked |
| State | `<project>/.harness/state.json` and `status.log`, excluded through `.git/info/exclude` |
| Monorepo scope | Every git query, count, and state file is limited to the project folder, so agents in sibling folders do not interfere |
| Exit codes | `0` pass, `1` gate error, `2` paused |
| Dependencies | None; Python 3.10+ standard library |

Both harnesses move a project through the same statuses:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> READY: start stage
    READY --> HANDOFF_REQUIRED: 3 slices, batch end, or stage switch
    HANDOFF_REQUIRED --> READY: fresh session (new-session)
    READY --> APPROVAL_REQUIRED: review report has Gate report
    APPROVAL_REQUIRED --> READY: approve IDs or --close-out
    READY --> ESCALATED: 3rd failing check on a changed tree
    ESCALATED --> READY: reset (Claude)
    ESCALATED --> IDLE: reset (Gemini)
    READY --> IDLE: close-out commit
```

## The two harnesses

### Claude Code edition ([Claude/](Claude/README.md))

A nine-module package built around one pure transition function (`machine.py`) that owns every status change. A shared `checks` pipeline serves the CLI, the Stop hook, and the pre-commit hook. One module (`git.py`) runs every git command.

- **Wiring.** `.claude/settings.json` wires `PreToolUse` (edit and shell tools), `SessionStart`, and `Stop`. Three slash commands (`/approve`, `/reset`, `/new-session`) are the human channel; SP-001 showed they bypass `PreToolUse` both locally and over mobile Remote Control.
- **Feedback and pauses.** Stop feedback uses Claude Code's exit-2 path. A pause stops the agent with `{"continue": false, "stopReason": …}`.
- **Spec growth.** The SPEC grew from 0.8 to 0.12 during the build as accepted proposals were written back into it.
- **Size.** 1026 implementation lines, 41 tests, 58.9% test ratio.

### Gemini / Antigravity edition ([Gemini/](Gemini/README.md))

A five-module package. `cli.py` holds the subcommands and the status transitions, and `adapters.py` holds the Antigravity hook handlers, the shell guard, and the pre-commit dispatcher.

- **Wiring.** `.agents/hooks.json` wires five events. `PreInvocation` turns a chat message starting with `!harness` into a human-only command before the model runs. `PostInvocation` shows pause banners, because SP-002 found that Antigravity hides the `Stop` hook's reason text.
- **Spec growth.** The SPEC was tightened to 0.10 before the build and not changed during it. Departures were logged as DEVIATION entries instead.
- **Size.** 1421 implementation lines, 16 tests, 39.7% test ratio.

## Differences

### At a glance

| | Claude | Gemini |
| - | ------ | ------ |
| Runtime | Claude Code | Antigravity |
| SPEC | v0.12 (0.8 to 0.12 during the build) | v0.10 (frozen before the build) |
| Slices | 14 planned, 2 withdrawn when Antigravity left scope | 10 (2 spikes) |
| Spikes | SP-001: human channel, Windows hook shell, session IDs, project folder | SP-001: `PreInvocation` channel; SP-002: `Stop` display, `SessionStart` on resume and compaction |
| Modules | 9 | 5 |
| Implementation lines | 1026 | 1421 |
| Tests | 41 in 10 modules, 604 lines | 16 in 3 modules, 564 lines |
| Test ratio (cap 35%) | 58.9%; recorded as PLAN_CHANGE entries raising the plan's done-check ratio to 0.60 | 39.7%; recorded as DEVIATION entries on the user's instruction (L-020, L-022) |
| Suite runtime | about 89 s | about 85 s |
| Log entries | 58 | 26 |
| Design decisions | 16 (5 superseded) | 7 (3 superseded) |
| Trim review | 17 findings, all waived at close-out | 13 findings waived; 2 bugs fixed after review |

### Design

| Concern | Claude | Gemini |
| ------- | ------ | ------ |
| How it runs | `python "<path>/harness" …`; `__main__.py` adds itself to the import path | `python -m harness …`; `Gemini/` must be on `PYTHONPATH` |
| State transitions | One pure function, `machine.py`, unit-tested without git | Written inline in each `cli.py` handler |
| Hook config | `.claude/settings.json` with one placeholder (harness path) plus 3 slash-command files | `.agents/hooks.json`, 5 events, `--prompt-dir` on each command |
| Human-only commands | Slash commands with embedded bash | `!harness …` chat prefix caught by `PreInvocation` |
| Feedback to the agent | `Stop` exits 2 with rule IDs on stderr | `Stop` returns `{"decision":"continue"}` with the rule IDs |
| Pause display | `Stop` returns `continue: false` with `stopReason` | `PostInvocation` `errorMessage` banner; `Stop` acts only on `NO_TOOL_CALL` |
| Sessions | `SessionStart` records the runtime session ID on every source; startup and clear release the lock | `SessionStart` runs `new-session` on a fresh conversation only; resume and compaction are skipped |
| Fingerprint | Status, `diff HEAD`, and untracked file contents | Status and diff (untracked files by name only) |
| Test runs | The `Stop` hook reuses the last result while the tree is unchanged | Every `check` runs the test command |
| `reset` from ESCALATED | Back to READY, strikes 0 | Back to IDLE |
| Pre-commit hook | `#!/bin/sh` one-liner; checks every armed project the commit touches | `#!<python>` script (sh crashed on the build machine, L-017); rejects a commit spanning an armed project and any other project |
| `commit --auto` | `git add -A -- <project>`, then `git commit -- <project>` | Refuses when files outside the project are staged, then `git add -- <project>` and `git commit` |
| Edits outside the project | Allowed by the pre-edit hook | Denied by the pre-edit hook |
| Unparseable shell command | Blocked | Falls back to whitespace splitting |
| Withdrawn PLAN rows | Supported (SPEC 0.10) | Not supported |
| Approve in a review stage | Stays READY after approval (SPEC 0.12) | A later passing check pauses again until you approve again |
| Prompt directory | `--prompts` per command; pre-commit always uses `<project>/prompts/` | `--prompt-dir` per command; stored by `install` for the pre-commit hook |
| B12 file list | `git ls-files` (tracked plus untracked, not ignored) | Directory walk with an exclusion list |

### Execution

- **Spec handling.** Claude Code kept building and wrote accepted proposals back into its SPEC four times. Antigravity front-loaded its changes: SPEC 0.8 to 0.10 and the plan were tightened before Stage 4 (L-006), then it built straight through. It logged three DEVIATIONs: the pre-commit shim, the PostInvocation banner, and the test ratio.
- **Test strategy.** Claude Code wrote many small table-driven tests (41) and unit-tested the transition function directly. Antigravity wrote three dense modules (16 tests) that drive the CLI end to end on temp repos. Claude's suite is larger and further over the 35% cap. Gemini's is closer to the cap but harder to read per case.
- **Runtime evidence.** Each team ran live spikes before building runtime bindings. Claude's spike settled the human channel, the Windows hook shell, and session IDs. Gemini's two spikes settled the `PreInvocation` channel and found that `Stop` hides its reason, which led to the extra `PostInvocation` hook.
- **Review outcome.** Both trim reviews found only small removals, mostly single-use wrappers, redundant checks, and Should-item test assertions, and both were waived. The Gemini review (run by Claude Code) found two real bugs, fixed in L-024 and L-025. The Gemini-only shell-guard bypass does not exist in the Claude edition; the pre-commit prompt-directory gap does, and is still open there.

## Choosing and consolidating

Use the edition that matches your runtime; neither works on the other's runtime. The SPEC's later items include "one shared stdlib core with thin per-runtime adapters". Before that core can exist, these divergences need one answer each:

- **`reset` from ESCALATED:** READY (Claude) or IDLE (Gemini).
- **Pre-commit on a mixed commit:** check every armed project (Claude) or reject the commit (Gemini).
- **`commit --auto` with other files staged:** commit by pathspec (Claude) or refuse (Gemini).
- **Edits outside the project:** allow (Claude) or deny (Gemini).
- **Fingerprint:** include untracked file contents (Claude) or not (Gemini).
- **Test-result reuse on Stop:** yes (Claude) or no (Gemini).
- **Spec features only Claude has:** Withdrawn PLAN rows and the no-re-pause rule from SPEC 0.12.
- **Prompt directory for pre-commit:** stored at install (Gemini) or not yet handled (Claude).

Each folder's `docs/CLOSE-OUT.md` lists its remaining open items.

## Running the tests

Each suite builds temporary git repositories and reads `prompts/` and `fixtures/` from this folder:

```sh
cd Claude && python -B -m unittest discover -s tests -v
cd Gemini && python -m unittest discover -s tests -t .
```
