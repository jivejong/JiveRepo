# clean_code_harness (Gemini/Antigravity)

A local harness that drives Stages 4 to 6 of the clean-code prompt pipeline inside an Antigravity session. It enforces write boundaries per stage, lints `docs/ENGINEERING_LOG.md`, caps the test-to-implementation line ratio (B12), resolves the next slice or finding from the project's files, and pauses for human handoffs, approvals, and a 3-strike escalation. State lives in `<project>/.harness/state.json`. A one-line digest of each event is written to `<project>/.harness/status.log`.

## Prerequisites

- Python 3.10 or later (standard library only; no packages to install)
- git, with the project inside a git repository
- The pipeline prompt directory, at `<project>/prompts/` or passed with `--prompt-dir`
- For the runtime hooks: Antigravity, which reads `.agents/hooks.json`

## Setup

The harness runs as `python -m harness` from this folder, or from anywhere with this folder on `PYTHONPATH`.

Install it once per project. This writes `.harness/` to `.git/info/exclude`, stores the test command and prompt directory in `.harness/state.json`, and installs a pre-commit hook. The hook is shared by every project in a monorepo.

```sh
python -m harness --project path/to/project --prompt-dir path/to/prompts install --test-cmd "python -m unittest"
```

Install refuses to overwrite a pre-commit hook it did not write. Re-run it whenever the prompt directory moves, because git runs the pre-commit hook without arguments.

Copy `.agents/hooks.json` into the project and set `--prompt-dir` in each command to your prompt directory.

## Usage

Example run on a fresh repository whose `docs/KICKOFF/PLAN.md` lists slice `S-001`:

```text
$ python -m harness --prompt-dir ../prompts install --test-cmd "python -c pass"
Installed harness for .../demo (hook: .../demo/.git/hooks/pre-commit)
$ python -m harness --prompt-dir ../prompts start 4
Armed stage 4 (READY) for .../demo
$ python -m harness --prompt-dir ../prompts next
stage=4 target=S-001 prompt=.../prompts/04-build.md
$ python -m harness --prompt-dir ../prompts check
PASS: stage 4 checks clean (B12: 0.0% (0/1 lines))
$ python -m harness --prompt-dir ../prompts commit -m "S-001: first slice"
PROPOSED COMMIT: S-001: first slice
$ python -m harness reset
Reset state to IDLE for .../demo
```

Commands:

| Command | What it does |
| ------- | ------------ |
| `install --test-cmd <cmd>` | Sets up `.harness/`, stores the test command and prompt directory, and installs the pre-commit hook |
| `start <stage>` | Arms stage `4`, `5a`, `5b`, `6a`, or `6b`. Refuses with exit 1 if the project tree is dirty (4, 5b, 6b) |
| `next` | Prints the next slice or finding and its prompt file. Read-only |
| `check [--test-cmd <cmd>] [--no-state]` | Runs the write-boundary, log-lint, and B12 gates and the test command, then updates strikes and status. `--no-state` changes no state |
| `commit -m <msg> [--auto] [--test-cmd <cmd>]` | Runs the gates. Prints the proposed message, or with `--auto` stages only the project and commits |
| `block <id> -m <reason>` | Records an approved 5b or 6b finding as blocked |
| `approve <id...>` / `approve --close-out` | Human-only. Approves finding IDs from the review report, or approves close-out |
| `new-session` | Human-only. Clears the handoff lock and the per-session slice count |
| `reset` | Human-only. Returns to IDLE and keeps the test command and prompt directory |
| `hook --event <event>` | Entry point for `.agents/hooks.json` (`pre-tool`, `pre-prompt`, `stop`, `session-start`, `post-invocation`) |

Exit codes: `0` pass, `1` gate or environment error (rule IDs are printed on stderr), `2` paused (HANDOFF_REQUIRED, APPROVAL_REQUIRED, or ESCALATED).

Human-only commands are blocked when the agent runs them through a shell tool. Run them from a terminal, or type them in the Antigravity chat (including mobile Remote Control) as `!harness approve T-001`, `!harness reset`, or `!harness new-session`.

## Configuration

Configuration is command-line arguments only:

- `--project` (alias `--repo`): the project folder. Default: the current directory.
- `--prompt-dir`: the prompt directory. Default: `<project>/prompts/`. The harness never falls back to the repository root.
- `--stage`: the stage to use instead of the armed one.
- `--session-id`: the session ID to record.

`install` stores `test_cmd` and `prompt_dir` in `.harness/state.json` for the pre-commit hook.
