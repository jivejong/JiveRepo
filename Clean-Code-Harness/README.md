# Clean-Code-Harness

Two AI agents got the same spec and each built a leash for itself.

## Description

Two local harnesses run the build, trim, and follow-up stages (Stages 4 to 6) of the [clean-code prompt pipeline](prompts/README.md) inside an AI coding agent. Each enforces the prompts' rules in code instead of trusting the agent to remember them.

The prompts already ask the agent to check itself: bloat checks per slice, a 35% test-line cap, an evidence log, one stage per session. Over a long autonomous run those self-checks drift, and someone has to babysit the session. A harness moves the checks into hooks that run whether or not the agent remembers them. They stop drift and accidents, not an agent working to defeat them.

The two harnesses come from a bake-off. Claude Code and Antigravity (Gemini) each designed and built a harness for its own runtime from the same [starting spec](SPEC.md). Each followed the pipeline in `prompts/` and closed out on 2026-12-09. Each then kept its own copy of the spec in its folder, and those copies are the authority.

## Projects

### [Claude Code edition](Claude/README.md)

Hooks in `.claude/settings.json`, with slash commands for the decisions only a human makes. One pure transition function (`machine.py`) owns every status change, a shared `checks` pipeline serves the CLI and both gate hooks, and `git.py` runs every git command.

### [Antigravity edition](Gemini/README.md)

Hooks in `.agents/hooks.json`, with a `!harness` chat prefix for human-only commands. `cli.py` holds the subcommands and status transitions, and `adapters.py` holds the hook handlers, shell guard, and pre-commit dispatcher.

### [Prompt pipeline](prompts/README.md)

The stage prompts (1a to 6b), `engineering-log-standard.md`, and `tools/assemble.py`. Both harnesses read them and never modify them.

### [Fixtures](fixtures/)

`chuck-norris-vs-the-world` is a finished pipeline project, used as a read-only golden test fixture for log linting.

## Design

The two specs share the same twelve requirements (R-001 to R-012) and the same tier (T1). Both harnesses check at four points:

- **Before each file edit:** is this path writable in the current stage?
- **At the end of each turn:** do the write boundary, the engineering-log lint, the B12 test ratio, and the test suite pass? If not, the agent gets the rule IDs and tries again, up to 3 strikes.
- **At commit time:** a git pre-commit hook re-runs the gates, and a shell guard blocks `--no-verify`.
- **At stage boundaries:** the harness stops the agent and waits for you after 3 slices, at the end of a batch, when a review report is ready, or after 3 failed attempts. You answer from a terminal or from a phone.

### Shared behavior

| Concern | Behavior in both |
| ------- | ---------------- |
| Stages | 4 build, 5a trim review, 5b trim execute, 6a follow-up review, 6b follow-up execute |
| Log lint | Rules 1 to 9 of `engineering-log-standard.md`, with valid Stage, Type, and Basis values read from the standard at run time; rule 8 compares with the log at HEAD |
| B12 | Non-empty code lines; fails above 35% in Stages 4 and 6b unless an active DEVIATION names B12; only warns in 5a, 5b, and 6a |
| Work resolution | Next slice from PLAN.md and the log's SLICE/SPIKE entries; next finding from approved IDs not yet in a `trim:` or `followup:` commit subject and not blocked |
| State | `<project>/.harness/state.json` and `status.log`, excluded through `.git/info/exclude` |
| Monorepo scope | Every git query, count, and state file is limited to the project folder, so agents in sibling folders do not interfere |
| Exit codes | `0` pass, `1` gate error, `2` paused |
| Dependencies | None; Python 3.10+ standard library |

### Write boundaries

| Stage | Writable |
| ----- | -------- |
| 4 build | Anything but `SPEC.md`; `PLAN.md` and `DESIGN.md` only with a new PLAN_CHANGE, DEVIATION, or SPIKE log entry |
| 5a trim review | `docs/trim/` only; close-out widens it |
| 5b trim execute | Anything but `SPEC.md`, `DESIGN.md`, `PLAN.md` |
| 6a follow-up review | `docs/followup/` only; close-out widens it |
| 6b follow-up execute | Anything not protected |

The prompts, `BRAINSTORM.md`, and `HANDOFF.md` are protected in every stage.

### Statuses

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

## Comparison

### At a glance

| | Claude | Gemini |
| - | ------ | ------ |
| Runtime | Claude Code | Antigravity |
| SPEC | v0.12 (0.8 to 0.12 during the build) | v0.10 (frozen before the build) |
| Slices | 14 planned, 2 withdrawn when Antigravity left scope | 10 (2 spikes) |
| Spikes | SP-001: human channel, Windows hook shell, session IDs, project folder | SP-001: `PreInvocation` channel; SP-002: `Stop` display, `SessionStart` on resume and compaction |
| Modules, excluding entry points | 8 | 5 |
| Implementation lines | 1026 | 1421 |
| Tests | 41 in 10 modules, 604 lines | 16 in 3 modules, 564 lines |
| Test ratio (cap 35%) | 58.9%; recorded as PLAN_CHANGE entries raising the plan's done-check ratio to 0.60 | 39.7%; recorded as DEVIATION entries on the user's instruction (L-020, L-022) |
| Suite runtime | about 89 s | about 85 s |
| Log entries | 58 | 26 |
| Design decisions | 16 (5 superseded) | 7 (3 superseded) |
| Trim review | 17 findings, all waived at close-out | 13 findings waived; 2 bugs fixed after review |

### Design choices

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

### How the builds went

- **Spec handling.** Claude Code kept building and wrote accepted proposals back into its SPEC. Antigravity tightened its SPEC and plan before Stage 4 (L-006), then built straight through and logged three DEVIATIONs: the pre-commit shim, the `PostInvocation` banner, and the test ratio.
- **Test style.** Claude Code wrote many small table-driven tests and unit-tested the transition function directly. Antigravity wrote dense tests that drive the CLI end to end on temp repos. Claude's suite is larger and further over the 35% cap; Gemini's is closer to the cap but harder to read per case.
- **Runtime evidence.** Each ran live spikes before building its runtime bindings. Claude's showed that slash commands bypass `PreToolUse`, both locally and over mobile Remote Control. Gemini's found that Antigravity hides the `Stop` hook's reason text, which led to the extra `PostInvocation` hook.
- **Review outcome.** Both trim reviews found only small removals, mostly single-use wrappers, redundant checks, and Should-item test assertions. The Gemini review (run by Claude Code) also found two real bugs, fixed in L-024 and L-025. The shell-guard bypass does not exist in the Claude edition; the pre-commit prompt-directory gap does, and is still open there.

## Choosing and consolidating

Use the edition that matches your runtime; neither works on the other's runtime. The SPEC's later items include "one shared stdlib core with thin per-runtime adapters". Before that core can exist, these divergences need one answer each:

- **`reset` from ESCALATED:** READY (Claude) or IDLE (Gemini).
- **Pre-commit on a mixed commit:** check every armed project (Claude) or reject the commit (Gemini).
- **`commit --auto` with other files staged:** commit by pathspec (Claude) or refuse (Gemini).
- **`commit` while ESCALATED:** refuse (Claude) or allow if the gates pass (Gemini).
- **Edits outside the project:** allow (Claude) or deny (Gemini).
- **Fingerprint:** include untracked file contents (Claude) or not (Gemini).
- **Test-result reuse on Stop:** yes (Claude) or no (Gemini).
- **Spec features only Claude has:** Withdrawn PLAN rows and the no-re-pause rule from SPEC 0.12.
- **Prompt directory for pre-commit:** stored at install (Gemini) or not yet handled (Claude).

Each folder's `docs/CLOSE-OUT.md` lists its remaining open items.

## Quick start

1. Pick the edition that matches your runtime.
2. Follow its setup steps: [Claude Code](Claude/README.md#quick-start) or [Antigravity](Gemini/README.md#quick-start).

## Requirements

- Python 3.10 or later, available as `python`
- git
- Claude Code or Antigravity
- No third-party packages

## Tests

Each suite builds temporary git repositories and reads `prompts/` and `fixtures/` from this folder. From this folder, run:

```sh
(cd Claude && python -B -m unittest discover -s tests -v)
(cd Gemini && python -m unittest discover -s tests -t .)
```

## Skills and Technologies Demonstrated

- Agent runtime hooks for Claude Code and Antigravity
- Git pre-commit hooks and shell command guarding
- State machines, exit-code contracts, and a three-strike circuit breaker
- Python standard library only, tested with `unittest`
- Spec-driven development with an evidence-backed engineering log

## Attribution

Released under the [MIT License](../LICENSE), Copyright (c) 2026 Jong Lee.
