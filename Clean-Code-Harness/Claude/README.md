# clean_code_harness

## Purpose

A deterministic local inner-loop harness for Claude Code that drives Stages 4 through 6 of the clean-code pipeline (`04-build.md` through `06b-followup-execute.md`) without duplicating prompt text. It enforces per-stage write boundaries, engineering-log linting, B12 test-to-implementation ratio gates, disk-backed work-unit resolution, 3-slice and batch-end handoff locks, review approval pauses, 3-strike circuit-breaker escalation, safe commit gating, and human-only command guards.

## Prerequisites

- Python 3.10+ (standard library only; no third-party dependencies)
- `git`
- Claude Code with a read-only `prompts/` directory containing `engineering-log-standard.md` and the stage prompt files (`04-build.md`, `05a-trim-review.md`, `05b-trim-execute.md`, `06a-followup-review.md`, `06b-followup-execute.md`)

## Setup

1. Copy `bindings/claude/settings.json` to `<project>/.claude/settings.json`.
2. Copy `bindings/claude/commands/approve.md`, `new-session.md`, and `reset.md` to `<project>/.claude/commands/`.
3. Replace `<HARNESS_DIR>` in those copied files with the absolute path to `Clean-Code-Harness/Claude/harness`.
4. Run `install` against the target project folder to add `.harness/` to `.git/info/exclude`, store the project test command in `.harness/state.json`, and write `.git/hooks/pre-commit` (leaving any existing foreign hook untouched):

```sh
python "<HARNESS_DIR>" install --test-cmd "python -m unittest discover -s tests" --repo "<project-dir>"
```

5. Launch Claude Code from the project folder so `CLAUDE_PROJECT_DIR` resolves to the project folder and `<project>/.claude/settings.json` hooks load.

## Usage

All subcommands accept `--repo <path>` (default: `.`), which may sit below the git top level; every git query and commit is scoped to that project folder. Commands that read prompt files also accept `--prompts <path>` (default: `<repo>/prompts`).

```sh
# Arm Stage 4 (requires a clean project tree outside .harness/)
python "<HARNESS_DIR>" start 4 --repo "<project-dir>"

# Print the next work unit ID and prompt path (read-only)
python "<HARNESS_DIR>" next --repo "<project-dir>" --prompts "<prompts-dir>"

# Run active-stage gates and the stored test command (skipped in 5a/6a until close-out)
python "<HARNESS_DIR>" check --repo "<project-dir>" --prompts "<prompts-dir>"

# Propose a commit (default) or stage and commit only this project's paths (--auto)
python "<HARNESS_DIR>" commit -m "S-001: implement feature" --repo "<project-dir>" --prompts "<prompts-dir>"
python "<HARNESS_DIR>" commit -m "S-001: implement feature" --auto --repo "<project-dir>" --prompts "<prompts-dir>"

# Record a reverted 5b/6b finding as blocked (requires approved ID and clean tree outside preflight exemptions)
python "<HARNESS_DIR>" block T-001 -m "reverted after test failure" --repo "<project-dir>"
```

Human-only commands (blocked from the agent's shell by `hook pre-bash`; run from a local terminal or via `/approve`, `/new-session`, and `/reset` in Claude Code):

```sh
python "<HARNESS_DIR>" approve T-001 T-002 --repo "<project-dir>"
python "<HARNESS_DIR>" approve --close-out --repo "<project-dir>"
python "<HARNESS_DIR>" new-session --repo "<project-dir>"
python "<HARNESS_DIR>" reset --repo "<project-dir>"
```

Internal CLI exit codes: `0` pass/allow, `1` gate or environment error (rule IDs on stderr), `2` human pause (`HANDOFF_REQUIRED`, `APPROVAL_REQUIRED`, or `ESCALATED`). Runtime hook entry point: `python "<HARNESS_DIR>" hook <pre-edit|pre-bash|stop|session-start> [--prompts <path>]`. Pre-commit hook entry point: `python "<HARNESS_DIR>" check --pre-commit`.

## Configuration

No configuration file system is used (Tier T1). Runtime settings come from CLI arguments (`--repo`, `--prompts`, `--test-cmd`), the stored `.harness/state.json` fields (`test_cmd` set by `install`), `CLAUDE_PROJECT_DIR` (used by `hook`, falling back to event `cwd`), and module constants in `harness/`.
