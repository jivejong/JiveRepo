# DESIGN: clean_code_harness (SPEC version: 0.12)

## Shape

- One stdlib Python package, `harness`, run as `python -m harness <subcommand>` against a target project folder, which may sit inside a larger git repo (DC-01, D-009). Components:
  - `cli`: parses DC-01 arguments, dispatches the subcommands, and owns exit codes 0, 1, and 2.
  - `checks`: the check pipeline that `check`, `commit`, the pre-commit path, and the Stop hook share. It runs the gates and the recorded test command, calls `machine`, and writes the new state (D-016).
  - `git`: the only module that runs `git`. Every query is limited to the project folder. It provides the changed paths, the fingerprint, files at HEAD, and commit subjects.
  - `state`: reads and writes `.harness/state.json`, appends to `.harness/status.log`, and registers `.git/info/exclude` (DC-02).
  - `gates`: pure checks over a repo snapshot. These are the write boundary (DC-05), log lint (DC-04), B12 ratio (DC-07), and the shell-command guard.
  - `resolver`: next work unit and prompt path (DC-06). It reads only.
  - `machine`: one transition function, (state, gate results, repo facts) → (new state, exit code, status line), for every R-004, R-005, and R-011 transition.
  - `hook`: adapter that reads the runtime's hook input, runs the matching check or guard, and turns the DC-01 exit code into the runtime's reply (R-007, D-016).
- Data flow: a runtime hook or the git pre-commit hook calls `hook` or `cli`. Both go through `checks`, which builds a snapshot through `git` and `state`, runs `gates` and `resolver`, and passes the results to `machine`. Only `checks` and `cli` write the new state and status line.
- Bindings: static Claude Code templates under `bindings/claude/`, plus the `pre-commit` script that `install` writes. Antigravity is a non_goal for this folder (SPEC 0.9).

## Decisions

### D-001 One stdlib Python package with a pure gate core

Decision: The harness is one Python 3.10+ stdlib package of about seven small modules, run as `python -m harness`, with no third-party packages and no shell logic beyond a one-line pre-commit hook.
Options: One single-file script; why not: about 1,000 lines in one file breaks readability@1 (CL1 to CL6) | Python core plus POSIX shell scripts; why not: two languages, and Git Bash on Windows changes quoting and paths.
Why: The constraints require stdlib only (B8) and T1 readability, and every DC-01 subcommand shares the same git snapshot and state code.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004 | constraint: standard library only (B8); anti-bloat and readability
Revisit when: one module passes about 300 lines, or a second language becomes necessary.
Status: superseded by D-016

### D-002 One transition function owns every state change

Decision: Gates and the resolver return plain results. One `machine.transition` function decides the new status, strikes, locks, and exit code, and `cli` writes the result. `next` and the pre-commit path never call it.
Options: Transitions written inline in each subcommand; why not: the HANDOFF, APPROVAL, ESCALATED, and IDLE rules spread over five commands and drift apart | An explicit state-transition table data structure; why not: the guards depend on several facts (fingerprint, target, close_out, session), which a table expresses worse than one function.
Why: R-004, R-005, and R-011 interact (a pause blocks only start and next; strikes skip IDLE and an unchanged fingerprint). One pure function can be tested with table-driven cases without git, which keeps the harness under its own 35% B12 cap.
Basis: ACTUAL
Traces: R-004, R-005, R-011, R-012 | constraint: anti-bloat (B12 35% cap)
Revisit when: a new status or transition is added to DC-02.
Status: active

### D-003 Git access through the git CLI only

Decision: Every repo fact comes from `git` subprocess calls:
- `status --porcelain=v1 -z --untracked-files=all` for tracked and untracked changes;
- `diff HEAD` for the fingerprint, hashed with SHA-256 over status plus diff;
- `show HEAD:<path>` for rule 8 and for "entry added since HEAD";
- `log --format=%s` for applied IDs and close-out commits;
- `ls-files` for B12 counting.
Options: Read `.git` directly; why not: packfiles and the index format need many lines of parsing code | dulwich or GitPython; why not: third-party, which breaks B8.
Why: R-001 needs both tracked and untracked non-ignored paths, DC-02 defines the fingerprint over `git status` and `git diff` output, and DC-04 rule 8 compares against `git show HEAD`.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004, R-005, R-010 | DC-02, DC-04, DC-06, DC-07
Revisit when: a target repo has no commits (no HEAD); this is handled as "every log entry is new" and "no commit subjects".
Status: active; the fingerprint line is replaced by D-015

### D-004 One hook adapter with static runtime templates

Decision: The runtime bindings are static template files that the developer copies into the target repo and edits in two places (the absolute harness path and `--test-cmd`).
- Every runtime event calls `python -m harness hook <event>`. The adapter reads the runtime's stdin JSON, runs the matching gate or CLI command, and translates DC-01 exit codes.
- Claude Code events:
  - `PreToolUse` on Edit, Write, MultiEdit, and NotebookEdit runs the DC-05 path check. A violation exits 2 with the rule and path, which blocks the edit.
  - `PreToolUse` on Bash runs the shell guard (D-005).
  - `Stop` runs `check`:
    - exit 1 on a changed fingerprint becomes exit 2 with the rule IDs on stderr, so the agent takes another turn;
    - exit 2, or exit 1 on an unchanged fingerprint, becomes exit 0 with `{"continue": false, "stopReason": ...}`, carrying the status, target, and reason.
  - `SessionStart` with matcher `startup|clear` runs `new-session`.
Options: One shell script per event; why not: more files and Windows quoting issues | `install` merges the hooks into `.claude/settings.json`; why not: JSON merging code and a risk of overwriting the developer's settings, for no R-ID.
Why: R-007 requires ready-to-use bindings that translate exit codes. The observed Claude Code hook semantics (exit 2 feeds stderr back; `continue: false` at exit 0 stops the agent) map exactly onto the R-007 criteria, and the `SessionStart` matcher already tells a fresh start or /clear apart from a resume or compaction (R-004).
Basis: ACTUAL
Traces: R-004, R-007, R-009 | DC-01 | constraint: Claude Code hooks (observed); no configuration file system (non_goal)
Revisit when: SP-002 shows that Antigravity cannot feed text back or stop the agent.
Status: superseded by D-011

### D-005 Command guard by parsed deny rules

Decision: The Bash pre-tool binding splits the command with `shlex`, splitting first on `&&`, `||`, `;`, and `|`. It blocks with exit 2 when either of these appears:
- `git commit` with `--no-verify` or a short-flag cluster containing `n` (such as `-n` or `-an`), or `git -c core.hooksPath=...`;
- a harness invocation whose subcommand is `approve`, `reset`, or `new-session`.
Developers run those three commands through the human channel that SP-001 selects.
Options: A secret token in the developer's environment that the human-only commands require; why not: an extra component and setup step, and an agent that can read the environment defeats it, which the non_goal says is out of scope anyway.
Why: R-006 and R-009 criteria are written as "the runtime shell hook blocks it", and the non_goal excludes resisting deliberate evasion, so deny rules on the parsed command line are enough.
Basis: ACTUAL
Traces: R-006, R-009 | constraint: resisting deliberate evasion (non_goal)
Revisit when: SP-001 shows the human channel also passes through the Bash pre-tool hook.
Status: active

### D-006 One repo-wide pre-commit hook that runs a read-only check per armed project

Decision: The git hook is one repo-wide POSIX `sh` script that runs `check --pre-commit` with no `--repo`.
- **Finding the projects.** The check finds the armed projects from the staged paths: for each path, the nearest ancestor folder holding `.harness/state.json` whose status is not IDLE.
- **Per project.** It runs that project's gates and the `test_cmd` stored in that project's `state.json` (set by `install --test-cmd`) against the project's working tree. It never calls `machine.transition` and never writes state. B12 warns in Stages 5a, 5b, and 6a.
- **No armed project.** A commit whose staged paths reach no armed project passes at once and runs no tests.
- **What `install` does with the hook file:**
  - No hook file: it writes the hook.
  - A hook carrying the harness marker line: it records the project and exits 0.
  - Any other hook: it exits 1 naming the hook, leaves it unchanged, and prints the one-line command for the developer to add to their own hook or hook manager.
Options: Embed one test command in the hook at install time; why not: two projects in one monorepo need different test commands | A separate hidden subcommand; why not: it duplicates `check`'s gate selection.
Why: R-006 requires a commit-time gate that does not mutate strike state and does not overwrite an existing hook. R-003 criterion 5 requires warnings in those stages. The development monorepo already has a pre-commit-framework hook and hosts several projects (observed 2026-12-09).
Basis: ACTUAL
Traces: R-003, R-006 | DC-01, DC-02
Revisit when: the developer needs gates on the staged index instead of the working tree.
Status: active

### D-007 Session identity comes from the runtime

Decision: Every binding passes the runtime's own session ID as `--session <id>`. `start` stores it with `active_stage`, and records HANDOFF_REQUIRED when the stored session ID equals the caller's and the stored stage differs from the requested 5a, 5b, 6a, or 6b. `new-session` runs only from the fresh-start binding and the human channel. With no `--session`, the ID is the literal `local`.
Options: Infer sessions from process IDs or time gaps; why not: guessing, which breaks R-004's resume and compaction criterion.
Why: R-004 needs "the same session" for the cross-stage lock and for `slices_in_session`, and it needs the lock to survive resume and compaction. The runtime's session ID and start source are the only facts that tell these cases apart.
Basis: ACTUAL
Traces: R-004 | DC-01, DC-02
Revisit when: SP-002 shows Antigravity exposes no session ID or start source.
Status: superseded by D-010

### D-008 Tests use stdlib unittest on generated temp repos

Decision: Tests use `unittest` only.
- One helper builds a temp git repo from a dict of `path → text` plus a list of commits.
- Gates and `machine.transition` get table-driven tests, without git where possible.
- A few end-to-end tests run `python -m harness` as a subprocess, including the chuck-norris fixture copied into a temp repo.
Options: pytest; why not: a third-party dependency (B8) | Checked-in fixture repos per case; why not: many `.git` trees, with fixture lines that count toward the harness's own ratio in review.
Why: The success criteria require fixture git repos for pass and fail paths. The harness must also keep its own test lines at or under 35% of implementation lines, which table-driven cases make possible.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-005 | constraint: standard library only (B8); anti-bloat (B12)
Revisit when: test lines pass 30% of implementation lines.
Status: active

### D-009 The target is a project folder, and git queries are limited to it

Decision: `--repo` names the project folder (default: cwd), which may be a subfolder of the git work tree.
- Every git query passes `-- <project>` and turns paths into project-relative ones. This covers status, diff, ls-files, log, and `show HEAD:<project>/<path>`.
- `.harness/` lives in the project folder, and the `.git/info/exclude` line `.harness/` matches it at any depth.
- A close-out commit is detected from the subject of the latest commit that touches the project (`git log -1 -- <project>`).
Options: Treat the git top level as the project; why not: in a monorepo, a second agent's edits and commits would move this project's boundary results, fingerprint, strikes, preflight, B12 counts, and applied IDs | One git worktree per agent; why not: it is heavier for the developer, and the SPEC lists parallel worktrees as later.
Why: The developer runs two agents at once on different projects of one monorepo (user, 2026-12-09). R-001, R-004, R-005, R-010, and R-011 each depend on repo facts that must belong to this project alone.
Basis: ACTUAL
Traces: R-001, R-003, R-004, R-005, R-010, R-011 | DC-01, DC-02, DC-06
Revisit when: two agents must work in the same project at once (one armed stage per project, DC-02).
Status: superseded by D-013

### D-010 The SessionStart hook records the current session for every source

Decision: The SessionStart binding runs for every source (startup, resume, clear, and compact) and writes the runtime's session ID to state `session_id`. For startup and clear it also clears HANDOFF_REQUIRED, resets `slices_in_session`, and sets `stage_session` to null.
- `start` and `check` record `stage_session = session_id` whenever they run in an armed stage.
- `start` for 5a, 5b, 6a, or 6b records HANDOFF_REQUIRED and exits 2 when `active_stage` differs from the requested stage and `stage_session` equals `session_id`.
- No CLI command takes a session argument.
Options: Pass `--session` on every call (D-007); why not: the agent's shell calls carry no session ID, so start compared against `local` and the cross-stage lock never fired | Read a session environment variable in every command; why not: unconfirmed whether agent-run commands can see one (SP-001).
Why: R-004 requires the cross-stage lock to fire when the agent's own shell runs start in the same session. Writing the session ID from the hook, the one place that receives it, puts it in state for every command. Only startup and clear release the lock, so resume and compaction keep it.
Basis: ACTUAL
Traces: R-004 | DC-01, DC-02
Revisit when: SP-001 shows agent-run commands can read their own session ID.
Status: active

### D-011 One Claude Code hook adapter with a single-placeholder template

Decision: The bindings are one static Claude Code template whose only placeholder is the absolute harness path. Every event calls `python "<HARNESS_DIR>" hook <event>`, and the adapter translates DC-01 exit codes.
- The project folder is `CLAUDE_PROJECT_DIR`, falling back to the stdin `cwd`, so each agent is launched in its own project folder (SP-001 confirms).
- The test command comes only from state `test_cmd`, which `install` sets.
- `PreToolUse` on the edit tools runs the DC-05 path check, and on the shell tools it runs the shell guard (D-005).
- `Stop` runs `check`:
  - exit 1 on a changed fingerprint becomes exit 2 with the rule IDs on stderr;
  - exit 2, or exit 1 on an unchanged fingerprint, becomes exit 0 with `{"continue": false, "stopReason": ...}`.
- `SessionStart` runs for every source (D-010).
Options: Keep D-004's `--test-cmd` placeholder; why not: a second source for the test command beside state, which B5 rules out | A placeholder for the project path; why not: one shared root settings file would then serve only one project.
Why: R-007 now targets Claude Code only (SPEC 0.9). One source for the test command and one placeholder keep the template ready to use.
Basis: ACTUAL
Traces: R-004, R-007, R-009 | DC-01 | constraint: Claude Code hooks (observed); project folder in a shared monorepo (given)
Revisit when: SP-001 shows `CLAUDE_PROJECT_DIR` is not the launch folder or the project's settings file is not loaded.
Status: active

### D-012 The test result is reused while the tree fingerprint is unchanged

Decision: `check` stores `last_test` (fingerprint and exit code) in state each time the test command runs. When the current fingerprint equals `last_test.fingerprint`, it reuses that exit code instead of running the command. The pre-commit path never reuses a result, because it writes no state.
Options: Run the test command on every check; why not: every conversational Stop on an unchanged tree reruns the whole suite | Skip the tests without a stored result; why not: a failing suite would then read as passing.
Why: The same tree gives the same test result, and R-005 already treats an unchanged fingerprint as no new work. R-012's test run at close-out is still met, because the reused result came from this same tree.
Basis: ACTUAL
Traces: R-005, R-012 | DC-02
Revisit when: a project's tests depend on state outside the working tree.
Status: superseded by D-014

### D-013 The target is a project folder, and git queries and commits are limited to it

Decision: `--repo` names the project folder (default: cwd), which may sit below the git top level.
- Every git query passes `-- <project>` and returns project-relative paths. This covers status, diff, ls-files, log, and `show HEAD:<project>/<path>`.
- `commit --auto` runs `git add -A -- <project>` and `git commit -m <msg> -- <project>`.
- `.harness/` lives in the project folder, and the `.git/info/exclude` line `.harness/` matches it at any depth.
- A close-out commit is detected from the latest commit that touches the project.
Options: Treat the git top level as the project; why not: a sibling agent's edits and commits would move this project's boundary results, fingerprint, strikes, preflight, B12 counts, and applied IDs | One git worktree per agent; why not: heavier for the developer, and parallel worktrees are later in the SPEC.
Why: SPEC 0.9 gives the target as a project folder in a shared monorepo, with another agent working in sibling folders. It adds sibling-isolation criteria to R-001, R-004, R-005, R-006, and R-010.
Basis: ACTUAL
Traces: R-001, R-003, R-004, R-005, R-006, R-010, R-011 | DC-01, DC-02, DC-06 | constraint: project folder in a shared monorepo (given)
Revisit when: two agents must work in the same project at once (one armed stage per project, DC-02).
Status: active

### D-014 The test result is reused only on routine end-of-turn checks

Decision: `check` stores `last_test` (fingerprint and exit code) in state each time the test command runs. It reuses that exit code instead of running the command only when the check comes from the end-of-turn `Stop` binding, `close_out` is false, and the fingerprint equals `last_test.fingerprint`.
- Every other path always runs the test command: a check with `close_out` true, a direct CLI `check`, `check --pre-commit`, and `commit`.
Options: Reuse on every check with an unchanged fingerprint (D-012); why not: the close-out and commit gates would then rest on an earlier run instead of a fresh one | Run the test command on every check; why not: every conversational Stop on an unchanged tree reruns the whole suite.
Why: R-012 requires the test command to run at close-out and R-006 gates commits on the test suite, so those paths run it fresh. The routine Stop path is where an unchanged tree repeats most, and R-005 already treats it as no new work.
Basis: ACTUAL
Traces: R-005, R-006, R-012 | DC-02
Revisit when: a project's tests depend on state outside the working tree.
Status: active

### D-015 The fingerprint also hashes the contents of untracked files

Decision: `git.fingerprint` hashes the status output, the `diff HEAD` output, and the bytes of each untracked non-ignored project file, read in status order. This replaces the fingerprint line of D-003.
Options: Mark untracked files intent-to-add so `diff HEAD` lists them; why not: it writes to the index, which the developer's `git status` and a sibling agent's commit would see | Hash each file's size and modification time; why not: a touch changes it without a content change, and a same-size edit within one timestamp tick does not change it.
Why: `git status` and `git diff HEAD` list an untracked file by path only, so editing a new file changed neither. R-005 (SPEC 0.11) requires that edit to count as changed work, and greenfield slices mostly create new files.
Basis: ACTUAL
Traces: R-005, R-007 | DC-02 | proposal L-029
Revisit when: a project holds untracked non-ignored files large enough to slow a check.
Status: active

### D-016 The check pipeline moves out of cli, and the hook handlers move into hook

Decision: `checks` holds the pipeline that every check path shares: log lint, boundary, B12 ratio, the test command, the fingerprint and transition call, and the state write. `hook` holds the runtime event handlers and the Stop translation. `cli` keeps the argument parser, the subcommand handlers, and `install`. The package has nine modules, and none passes about 300 lines.
Options: Move only the check pipeline out; why not: `cli` falls to about 270 lines, and S-011 and S-012 add about 130, which passes 300 again | Split each subcommand into its own module; why not: eleven small modules, each with one or two call sites, break B2.
Why: D-001's revisit trigger fired, because `cli` reached 394 lines after S-009 (proposal L-032). D-011 gives the Stop translation to `hook`, and L-020 left it in `cli` only because `hook` could not import `cli`; with the pipeline in `checks`, both import `checks` and the cycle is gone.
Basis: ACTUAL
Traces: D-001, D-011, R-007 | constraint: anti-bloat and readability (CL3)
Revisit when: one module passes about 300 lines.
Status: active

## Spikes

### SP-001 Claude Code human channel and Windows hook execution

Blocks: R-009, D-005, D-010, D-011
Timebox: one session
Exit:
- A table with one row for each of the following:
  - `!` shell mode;
  - a `.claude/commands/` slash command with embedded bash;
  - a separate local terminal;
  - Remote Control from mobile.
- Each row records whether the `PreToolUse` Bash hook fires and whether `python -m harness approve T-001` runs.
- One confirmed channel each for local use and for mobile.
- On Windows, a recorded observation of which shell runs hook commands and that `python` resolves there.
- Whether a command the agent runs through its shell tool can read its own session ID (the variable name, or "no").
- With Claude Code launched in a project subfolder of a git repo: whether `CLAUDE_PROJECT_DIR` names that subfolder and whether the subfolder's `.claude/settings.json` hooks load.
Result (2026-12-09; probe hooks in an uncommitted scratch repo, Claude Code 2.1.114 CLI on Windows 11, launched in the project subfolder `proj/`):

| Channel | `PreToolUse` Bash hook fires | Stand-in `python -c "print('approve…')"` |
| ------- | ---------------------------- | ----------------------------------------- |
| `!` shell mode, local | no | ran |
| `.claude/commands/` slash command with embedded bash, local | no | ran |
| Separate local terminal | no (outside Claude Code) | ran |
| Remote Control from mobile, `!` | yes | passes through the agent's Bash hook, so the D-005 guard would block it |
| Remote Control from mobile, slash command | no | ran |
| Agent's Bash tool | yes | ran |

- **Selected channel.** One channel serves local and mobile: a slash command under `.claude/commands/` with embedded bash, which no `PreToolUse` hook sees on either. `!` is rejected because on mobile it is turned into an agent Bash call. The slash command needs `allowed-tools` frontmatter for its embedded command (S-010).
- **Hook shell on Windows.** Git Bash (bash 5.2.37); `python` resolved to Python 3.10.6; `python3` is the Microsoft Store stub, which the agent's own `python3` calls also hit.
- **Tool names.** `Bash` and `Write` fired. `Edit`, `MultiEdit`, `NotebookEdit`, and the `PowerShell` tool (present in the VS Code extension session) were not probed; S-003 and S-010 matchers list them by name.
- **Hook stdin.** `session_id`, `transcript_path`, `cwd`, and `hook_event_name`; `PreToolUse` adds `tool_name`, `tool_input`, and `tool_use_id`. `tool_input.file_path` uses backslashes (`C:\Users\…\hello.txt`), while `CLAUDE_PROJECT_DIR` uses forward slashes.
- **`SessionStart` sources.** `startup`, `clear` (new `session_id`), and `resume` observed. `/compact` produced no `SessionStart` record.
- **Session ID.** The agent's Bash shell sees `CLAUDE_CODE_SESSION_ID`, equal to the hook's stdin `session_id`. The hook's own environment does not have it. A slash command's embedded bash was not checked.
- **Project subfolder.** `CLAUDE_PROJECT_DIR` named `proj/`, the launch folder, and `proj/.claude/settings.json` hooks loaded.

## Assumptions

- Paths in hook input are made relative to the target repo root before DC-05 checks: Claude Code sends absolute `file_path` values.
- The state `test_cmd` runs through the platform shell (`subprocess` with `shell=True`), and its exit code is the result: the SPEC gives the test command as one string.
- A "Gate report" section is any Markdown heading of level 2 whose text contains "Gate report": the fixture TRIM-REPORT.md uses "## 9. Gate report".
- `install` exits 0 when the existing hook is the harness's own: R-006 criterion 6 is read as protecting a hook the harness did not write (user, 2026-12-09).
- Pre-commit gates read each armed project's working tree, not the staged index: the test command runs on files (user, 2026-12-09).
- `reset` from ESCALATED returns to READY with strikes at 0; from any other status it returns to IDLE (user, 2026-12-09).
- `check --pre-commit` was accepted as a design addition on 2026-12-09 and is part of DC-01 from SPEC 0.9.
- The package is self-contained under `Claude/`. `Claude/SPEC.md` started as a copy of the root SPEC.md v0.8 and is edited here from v0.9 on, per the user's review of 2026-12-09, so log rule 9 resolves trace IDs inside the package.
- During the bake-off neither harness is installed on the monorepo, and every test runs in a temp repo: a pre-commit entry in the monorepo's pre-commit framework is decided after one harness is finished (user, 2026-12-09).
- The shell guard blocks a command that `shlex` cannot parse, so it never fails open on its own parser's rejection (proposal L-037, accepted by the user 2026-12-09).
- Bindings call `python`, not `python3`: on the development machine `python3` is the Microsoft Store stub (observed 2026-12-09).

## Open questions

- Lint rule 10 wording in engineering-log-standard.md (blocks: nothing; the harness reports it as na per R-002).

## Rejected (do not revisit without new evidence)

- A configuration file: T1 non_goal; constants and CLI arguments only.
- A background daemon or file watcher: every R-ID is met by hooks at edit, end of turn, and commit time.
- `install` editing `.claude/settings.json` or the tracked `.gitignore`: no R-ID needs it, and DC-02 requires `.git/info/exclude`.
- Third-party libraries (pytest, GitPython, dulwich): B8.
- A token-based human check: D-005; the deliberate-evasion non_goal makes it unnecessary.
- Antigravity bindings in this folder: a non_goal from SPEC 0.9; SP-002 was removed, and S-002 and S-013 stay in PLAN.md as withdrawn rows.
