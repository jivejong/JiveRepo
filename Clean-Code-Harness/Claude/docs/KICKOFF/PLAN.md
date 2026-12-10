# PLAN: clean_code_harness (SPEC version: 0.12)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| S-001 | Spike SP-001: Claude Code human channel and Windows hook shell | SP-001, R-009, R-007 | Channel table and Windows hook shell recorded in DESIGN.md SP-001 Result | SP-001 Result names one local and one mobile human channel, the hook shell on Windows, the edit and shell tool names, whether agent-run commands see a session ID, and whether `CLAUDE_PROJECT_DIR` names a project subfolder; SPIKE entry logged | S | none |
| S-002 | Withdrawn (L-010): spike SP-002 on Antigravity capabilities | SP-002, R-007, R-009 | none; withdrawn | none; withdrawn | — | — |
| S-003 | Walking skeleton: install, start 4, check, Stop and pre-edit bindings on one rule | R-001, R-007, R-010 | In a temp repo, Claude Code blocks an edit to SPEC.md in Stage 4, and `check` exits 1 naming SPEC.md | `python -m unittest tests.test_skeleton` passes; RATIO ≤ 0.35 | M | S-001 |
| S-004 | Engineering log lint, rules 1 to 9 plus rule 10 na | R-002 | `check` reports each lint rule and L-ID; the chuck-norris fixture fails only rule 3 for L-054 to L-067 | `python -m unittest tests.test_loglint` passes; RATIO ≤ 0.35 | M | S-003 |
| S-005 | Full DC-05 write boundary for every stage, in check and pre-edit | R-001, R-007 | `check` and the pre-edit hook enforce TR1, FR1, close-out paths, and the Stage 4 DESIGN/PLAN log condition | `python -m unittest tests.test_boundary` passes; RATIO ≤ 0.45 | M | S-004 |
| S-006 | B12 ratio gate | R-003 | `check` fails over 35% in Stages 4 and 6b, warns in 5a, 5b, and 6a, and passes with a B12 DEVIATION | `python -m unittest tests.test_ratio` passes; RATIO ≤ 0.45 | S | S-004 |
| S-007 | Stage 4 resolver, next, 3-slice handoff, new-session, SessionStart binding | R-004, R-008 | `next` prints the next slice and 04-build.md; a third completed slice locks start and next until new-session | `python -m unittest tests.test_stage4` passes; RATIO ≤ 0.45 | M | S-004 |
| S-008 | Fingerprint, 3-strike breaker, reset, and the full Stop translation | R-005, R-007, R-008 | Three failing checks on changed trees escalate; an unchanged tree or a pause stops the agent | `python -m unittest tests.test_strikes` passes; RATIO ≤ 0.55 | M | S-005, S-007 |
| S-009 | Test command, commit command, pre-commit hook install | R-006, R-012, R-003, R-008, R-005 | Failing gates or tests block harness and git commits; propose mode prints the message; `--auto` commits only this project; IDLE hand commits pass | `python -m unittest tests.test_commit` passes; RATIO ≤ 0.55 | M | S-006, S-008 |
| S-010 | Shell guard and human-only command channel | R-006, R-009 | The agent's shell cannot bypass hooks or run approve, reset, or new-session; the developer can, through the SP-001 channel | `python -m unittest tests.test_guard` passes; manual SP-001-channel reset run recorded; RATIO ≤ 0.55 | S | S-001, S-009 |
| S-011 | Review stages 5a and 6a: cross-stage lock, approval pause, approve, close-out to IDLE | R-004, R-011, R-012, R-008 | A Gate report section pauses for approval; approve unlocks 5b or 6b; a close-out commit returns to IDLE | `python -m unittest tests.test_review` passes; manual SP-001-channel approve run recorded; RATIO ≤ 0.60 | M | S-007, S-009, S-014 |
| S-012 | Execute stages 5b and 6b: batch resolver, block, batch-end handoff | R-004, R-010, R-008 | `next` walks approved IDs in report order, skipping applied and blocked ones; the batch ends after the log commit | `python -m unittest tests.test_execute` passes; RATIO ≤ 0.60 | M | S-011 |
| S-013 | Withdrawn (L-010): Antigravity bindings | R-007, R-009 | none; withdrawn | none; withdrawn | — | — |
| S-014 | SPEC 0.11 catch-up: tests for L-023, L-028, and L-037, and the fingerprint fix for L-029 | R-002, R-004, R-005, R-006 | A missing log, `next` under IDLE, and an unparseable shell command each have a test; editing an untracked file changes the fingerprint and adds a strike | `python -m unittest discover -s tests` passes; RATIO ≤ 0.60 | S | S-010 |

Notes:

- Sizes: 3 S (1.5) + 8 M (8) = 9.5 sessions. The SPEC sets no appetite constraint.
- S-002 and S-013 are withdrawn (L-010, L-016): SPEC 0.9 puts Antigravity out of scope. They stay in the table so no slice is removed or renumbered, they are never built, and the sizes above exclude them.
- When README.md is written, its setup section includes the step "launch Claude Code from the project folder" (D-011).
- During the bake-off neither harness is installed on the monorepo; every done check runs in temp repos (DESIGN.md Assumptions).
- Working directory: all done-check commands run from `Claude/`. The package is `Claude/harness/`, the tests are `Claude/tests/`, and the bindings are `Claude/bindings/claude/`.
- RATIO: the harness's own B12 check (constraint: anti-bloat). It is defined as `python -c "import pathlib as p;n=lambda d:sum(1 for f in p.Path(d).rglob('*.py') for l in f.read_text(encoding='utf-8').splitlines() if l.strip());print(round(n('tests')/n('harness'),3))"`, and it must print ≤ 0.35 for S-003 and S-004 and ≤ 0.45 for S-005 to S-007 (L-024), and ≤ 0.55 for S-008 to S-010 (L-030), and ≤ 0.60 for S-011, S-012, and S-014 (L-046).
- Every later slice's done check includes all earlier test modules: `python -m unittest discover -s tests` passes.
- The S-004 fixture test checks the SPEC's claim that only rule 3 fails. If it reports any other rule, stop and ask; do not change the lint rules to fit the fixture.
- Confirmed by the user, 2026-12-09:
  - `reset` from ESCALATED returns to READY with strikes at 0, and from any other status it returns to IDLE.
  - A close-out commit is detected from the latest commit that touches the project (D-013).
  - The pre-commit path reads each armed project's working tree (D-006).
- Project scope (D-013): "repo" in the slices below means the project folder given by `--repo`. Every git query and commit is limited to it, and every path is project-relative. Each sibling-isolation criterion in SPEC 0.9 has a test in the slice that owns the behavior.
- SPEC 0.11 (L-041) wrote four accepted proposals into the spec, and S-014 (L-044) covers them. S-014 sits ahead of S-011 because S-011's Depends cell names it (developer choice, 2026-12-09), so `next` offers S-014 first.
- S-014 is size S (0.5), so the total above becomes 4 S (2) + 8 M (8) = 10 sessions. The line above is left as written.
- The cli.py split (D-016, L-043) is a CHANGE outside any slice (L-045): `checks` and `hook` take over the pipeline and the hook handlers, and behavior is unchanged.

## S-001 Spike SP-001: Claude Code human channel and Windows hook shell

Builds: The SP-001 answer that R-009, D-005, D-010, and D-011 depend on.
- In a scratch temp repo, register a probe `PreToolUse` hook for the shell tools and a probe `SessionStart` hook. Each probe appends its stdin JSON to a file.
- Record for each channel whether the shell hook fires and whether a stand-in command (`python -c "print('approve')"`) runs. The channels are:
  - `!` shell mode;
  - a `.claude/commands/` slash command with embedded bash;
  - a separate local terminal;
  - mobile Remote Control, through each of the above it supports.
- Record:
  - the shell that runs hook commands on Windows, and that `python` resolves there;
  - the shell tool names the hook matcher must cover (for example Bash and PowerShell);
  - the `source` values that SessionStart sends;
  - whether a command the agent runs through its shell tool can read its own session ID (the variable name, or "no");
  - with Claude Code launched in a project subfolder of a git repo, whether `CLAUDE_PROJECT_DIR` names that subfolder and whether the subfolder's `.claude/settings.json` hooks load.

Touches: DESIGN.md (SP-001 Result line only, allowed under BD7 with the SPIKE entry), docs/ENGINEERING_LOG.md. The probe stays in the scratch repo and is not committed.
Interfaces: DESIGN.md SP-001 Result: one row for each channel plus a Windows row; one SPIKE entry tracing SP-001, R-009 (DC-04).
Not in this slice: any harness code (S-003); Antigravity (non_goal, SPEC 0.9).

## S-002 Spike SP-002: Antigravity bindings (withdrawn)

Builds: nothing. Withdrawn by L-010 because SPEC 0.9 makes Antigravity bindings a non_goal for this folder.
Interfaces: none (R-007 non_goal for Antigravity, SPEC 0.9).
Not in this slice: everything; Antigravity belongs to gemini/.

## S-003 Walking skeleton

Builds:
- The thinnest end-to-end path. `install` adds `.harness/` to `.git/info/exclude`. `start 4` arms Stage 4 after the R-010 clean-tree preflight. `check` runs one rule, SPEC.md protected in Stage 4 (R-001 criterion 4, first half).
- The Claude Code `Stop` and `PreToolUse` edit bindings call `hook` (R-007 criteria 2 and 5).
- A test that no prompt text is duplicated (R-007 criterion 1).

Touches: cli, git, state, gates (boundary stub: SPEC.md in Stage 4 only), machine (READY and IDLE only), hook, bindings/claude.
Interfaces:
- **Invocation (D-001).**
  - `python -m harness <subcommand> [options]` from `Claude/`, or `python <abs>/Claude/harness <subcommand> [options]` from anywhere.
  - `harness/__main__.py` inserts its parent directory into `sys.path` and calls `harness.cli.main()`.
  - The subcommand is always the first argument, and options are defined on the subparsers only (D-005 relies on this).
  - Common options: `--repo <path>` (default cwd; the project folder, which must lie inside a git work tree), and `--prompts <path>` (default `<repo>/prompts`). No command takes a session argument (D-010).
- **git module (D-003, D-013).**
  - Every call is `git -C <toplevel> <args> -- <project path relative to toplevel>`, where the toplevel comes from `git -C <repo> rev-parse --show-toplevel`.
  - Returned paths have the project prefix stripped. HEAD files are read with `show HEAD:<project prefix><path>`.
  - When the project folder is the toplevel, the pathspec is `.`.
- **install --test-cmd <cmd> (DC-01).** Appends the line `.harness/` to `<git common dir>/info/exclude` if it is absent, creates `<repo>/.harness/`, and stores `test_cmd` in state.json. The pre-commit hook comes in S-009. Exit 0.
- **start <stage> (DC-01, R-010).** The stage is one of 4, 5a, 5b, 6a, or 6b.
  - Preflight for 4, 5b, and 6b: list changed paths (D-003). Any path not under `.harness/` (the S-012 exemptions are added later) gives exit 1 with `PREFLIGHT <path>: working tree not clean` and no state write.
  - On pass: `status=READY`, `active_stage=<stage>`, `stage_session=session_id`, `consecutive_failures=0`, `tree_fingerprint=null`. `target_id` stays null until S-007. Exit 0.
- **check (DC-01).**
  - Status IDLE: print `IDLE` and exit 0.
  - Otherwise run the gates for `active_stage` and set `stage_session=session_id` (D-010).
  - Each violation is one stderr line, `<RULE> <subject>: <message>`. Here RULE is `BOUNDARY` in this slice; the full set is `TR1`, `FR1`, `BOUNDARY`, `LOG-n`, `B12`, `TEST`, `PREFLIGHT`, and `PREREQ`. Exit 1 on any violation, otherwise exit 0.
- **state.json (DC-02).**
  - Fields: `active_stage` (null or stage), `target_id` (null or ID), `session_id` (null or string), `slices_in_session` (int), `consecutive_failures` (int), `tree_fingerprint` (null or hex), `approved_ids` (list), `blocked_ids` (object, ID to reason), `close_out` (bool), `status` (IDLE, READY, HANDOFF_REQUIRED, APPROVAL_REQUIRED, or ESCALATED), `last_error` (null or string), `test_cmd` (string, empty for none; D-006), `stage_session` (null or string; D-010), and `last_test` (null or object with `fingerprint` and `exit`; D-014).
  - A missing file means all defaults with `status=IDLE`.
  - Writes go to `state.json.tmp`, then `os.replace`.
- **status.log line (R-008).** One line per event, never more: `<UTC YYYY-MM-DDTHH:MM:SSZ> | stage=<stage> | target=<id or -> | result=<RESULT> | <detail>`.
- **hook (D-011).** `hook <event> [--prompts <path>]`, which reads the Claude Code JSON on stdin. The repo is the `CLAUDE_PROJECT_DIR` environment variable, or the stdin `cwd` when that variable is unset.
  - Event `pre-edit` takes the path from `tool_input.file_path` or `tool_input.notebook_path`, made relative to the repo. A boundary violation exits 2 with the rule line on stderr; otherwise exit 0.
  - Event `stop` calls the check logic in-process. Check exit 1 becomes hook exit 2 with the stderr lines; exit 0 stays 0. S-008 completes this translation.
- **bindings/claude/settings.json (D-011).** A template with `PreToolUse` (matcher from the SP-001 edit tool names) to `hook pre-edit`, and `Stop` to `hook stop`. The command is `python "<HARNESS_DIR>" hook <event>`, with the shell form that SP-001 recorded for Windows. `<HARNESS_DIR>` is the only edit a developer makes; the test command comes from state (`install --test-cmd`).
- **Tests (D-008).**
  - `tests/repo.py` provides `make_repo(files: dict, commits: list[dict]) -> Path`. It creates a temp dir, runs `git init`, sets a local `user.name` and `user.email`, and commits each dict in order.
  - `tests/test_skeleton.py` covers:
    - install puts `.harness/` in the exclude file;
    - a dirty `src/a.py` blocks `start 4` with exit 1 and no state.json;
    - with the project at `proj/` inside the temp repo, a dirty `other/x.py` does not block `start 4 --repo proj` (D-013, R-010);
    - a clean start gives READY;
    - a modified SPEC.md makes check exit 1 naming SPEC.md;
    - `hook pre-edit` with `{"tool_input":{"file_path":"<repo>/SPEC.md"},"cwd":"<repo>"}` and `CLAUDE_PROJECT_DIR` unset exits 2;
    - no line of 60 or more characters from any `../prompts/**/*.md` file appears in any `harness/` or `bindings/` file.

Not in this slice: other boundary rules (S-005); lint (S-004); strikes and fingerprint (S-008); pre-commit hook (S-009); resolver and target_id (S-007).

## S-004 Engineering log lint

Builds: R-002 criteria 1 to 6. `check` lints `docs/ENGINEERING_LOG.md` in every armed stage.
Touches: gates (log parse and lint), git (`show HEAD:docs/ENGINEERING_LOG.md`), cli (check runs lint).
Interfaces:
- **Schema (DC-04).**
  - Read `<prompts>/engineering-log-standard.md`.
  - Header prefixes: each non-empty line of the `<header_schema>` block, cut before the first `{`.
  - Valid values: the `Stage:`, `Type:`, and `Basis:` lines of the `<entry_schema>` block. Take the text inside `{}` and split it on `,` and the word `or`, trimming whitespace and dropping empty items.
  - A missing block or line gives exit 1 with `LOG-SCHEMA <line>: cannot parse`.
- **Entry parse (DC-04).**
  - An entry starts at `^## L-(\d{3}) `. Blank lines are skipped, and each `Name: value` line is a field.
  - The header is the text before the first entry. The required fields are Date, Stage, Type, What, Why, Basis, Evidence, Traces, and Status.
- **Rules (DC-04, R-002).** Each violation prints `LOG-<n> <L-ID or header>: <message>`, one line per rule and entry.
  - 1: every header prefix starts some header line.
  - 2: L-IDs run from 001 with no gap or repeat.
  - 3: each field is present; Stage, Type, and Basis are in the schema; Status is `open`, `accepted`, or `rejected` for PROPOSAL, and `active` or `superseded by L-\d{3}` otherwise.
  - 4: `\d{4}-\d{2}-\d{2}` parses as a date and is ≥ the previous entry's date.
  - 5: SPECULATIVE only on PROPOSAL.
  - 6: Evidence is not, case-insensitively after trimming, empty, `TBD`, `TODO`, `N/A`, `none`, `-`, `...`, `…`, or `^\{.*\}$`.
  - 7: for each field, remove `` `[^`]*` ``, then count matches of `[.!?](?=\s+[A-Z0-9"'`(]|\s*$)`. More than 2 is a violation.
  - 8: each entry present at HEAD must exist now with every field except Status unchanged. A HEAD entry missing now is a violation. If there is no HEAD or no file at HEAD, skip.
  - 9: every `\b(R|RD|D|SP|S|L)-\d{3}\b` in Traces resolves against:
    - `id="..."` attributes in SPEC.md, or, if SPEC.md is absent, `RD-\d{3}` table rows in `docs/trim/REQUIREMENTS-DERIVED.md`;
    - `### D-` and `### SP-` headings in DESIGN.md;
    - the first table column and `## S-` headings in PLAN.md;
    - the log's own L-IDs.
    - `Traces: none` is valid only on entry 1 when its Type is CLOSE.
  - 10: always print `LOG-10 na: PLAN.md carries no completion state (DC-06)` to stdout. It is never a violation.

Tests: `tests/test_loglint.py`, table-driven:
- one valid log;
- one mutation per rule from R-002 criterion 1;
- a HEAD-committed entry edited in What (rule 8);
- the criterion 4 sentence pair;
- a copy of the standard with `Stage:` gaining `deploy`;
- `../fixtures/chuck-norris-vs-the-world` copied into a `make_repo` and committed, run with `--prompts ../prompts`. It expects exit 1 and exactly the LOG-3 lines for L-054 to L-067.

Not in this slice: using the log for boundary conditions (S-005) or slice completion (S-007); lint rule 10 rewording (open question, SPEC).

## S-005 Full DC-05 write boundary

Builds: R-001 criteria 1 to 6 and R-007 criterion 5, through one function `gates.boundary(stage, close_out, rel_paths, log_gained_entry, prompts_rel) -> list[violation]`. `check` and `hook pre-edit` share it.
Touches: gates, cli (check), hook (pre-edit).
Interfaces:
- **Rules (DC-05).**
  - Always exempt: `.harness/`.
  - Protected in every stage: the prompt directory (only if it lies inside the repo), `docs/KICKOFF/BRAINSTORM.md`, and `docs/KICKOFF/HANDOFF.md`. Rule `BOUNDARY`.
  - Stage 4: SPEC.md is protected. DESIGN.md and PLAN.md are allowed only if `log_gained_entry`. Rule `BOUNDARY`.
  - 5a: only `docs/trim/`. With close_out, also `docs/ENGINEERING_LOG.md`, `docs/CLOSE-OUT.md`, and `README.md`. Rule `TR1`.
  - 5b: anything except SPEC.md, DESIGN.md, and PLAN.md. Rule `BOUNDARY`.
  - 6a: only `docs/followup/`. With close_out, also `docs/ENGINEERING_LOG.md` and `docs/CLOSE-OUT.md`. Rule `FR1`.
  - 6b: anything not protected. Rule `BOUNDARY`.
- **log_gained_entry (DC-05).** True when the working log holds an entry of Type PLAN_CHANGE, DEVIATION, or SPIKE whose L-ID is absent from the HEAD log (S-004 parser).
- **pre-edit (D-011, R-007).**
  - Takes the one target path. Status IDLE allows everything.
  - The protected files are those of the current stage, given that a pre-edit file does not exist yet as a change.

Tests: `tests/test_boundary.py`, table-driven over (stage, close_out, paths, log_gained_entry) → expected rule and path, covering each R-001 criterion. Add one git-backed case where an untracked file outside `docs/trim/` is reported in 5a, one where changes only in a sibling folder `other/` pass in Stage 4 with `--repo proj` (D-013), and one `hook pre-edit` case.
Not in this slice: preflight exemptions (S-012); setting close_out through approve (S-011). Tests set close_out by writing state.json directly.

## S-006 B12 ratio gate

Builds: R-003 criteria 1 to 6.
Touches: gates (ratio), git (`ls-files` plus `ls-files --others --exclude-standard`), cli (check).
Interfaces:
- **Extensions (DC-07).** `.py .js .jsx .ts .tsx .cs .razor .java .go .rs .sh .rb .php .kt .swift .c .h .cpp .hpp .m .scala .ps1`, as a module constant.
- **Excluded path parts (DC-07):** `node_modules vendor bin obj dist build target .git .harness docs`, plus the harness's own directory when it is inside the repo. Lockfiles are already out because of the extension list.
- **Test file (DC-07).** Any directory part is `tests`, `test`, or `__tests__`, or ends with `.Tests` or `.Test`; or the file name fnmatches `test_*`, `*_test.*`, `*Tests.*`, `*Test.*`, `*.spec.*`, or `*.test.*`.
- **Lines (R-003).** Count non-empty lines. With impl = 0: test = 0 passes, and test > 0 is a violation. Otherwise the violation is test/impl > 0.35.
- **Message (R-003).** `B12 ratio: <test> test / <impl> impl = <pct>%`.
- **Stages (R-003).** In 4 and 6b, a violation fails unless an active DEVIATION entry has `\bB12\b` in What or Why. In that case, and always in 5a, 5b, and 6a, print the same text to stderr as `WARN B12 ...`, which does not fail.

Tests: `tests/test_ratio.py`, table-driven over the classification, plus git-backed cases for 100/40, 100/30 plus a 500-line .json, 0/0, 0/10, the DEVIATION override, and 5a, 5b, and 6a warnings.
Not in this slice: the pre-commit hook's use of this check (S-009).

## S-007 Stage 4 resolver, handoff, and new-session

Builds: R-004 criteria 1, 2, 3, 6, and 12 (withdrawn rows, SPEC 0.10), and the R-008 lines for a completed slice and a handoff. `next` is read-only.
Touches: resolver, machine, cli (start, next, check, new-session), hook (`session-start`), bindings/claude.
Interfaces:
- **Resolver (DC-06).**
  - Parse the first Markdown table in PLAN.md whose header has `Slice` and `Depends`. A Depends cell is `none` or comma-separated S-IDs.
  - A slice is complete when an entry of Type SLICE or SPIKE with Status `active` has its S-ID as a whole word in Traces.
  - A row whose title cell starts with `Withdrawn` is skipped and counts as complete for Depends (DC-06, SPEC 0.10).
  - `next_unit(stage)` returns (ID, prompt path), or None when every slice is complete.
- **next (DC-06, R-004).** Exit 2 with `PAUSED <status>: run /clear or start a new session` under HANDOFF_REQUIRED, and a matching message under APPROVAL_REQUIRED or ESCALATED. Otherwise print `<ID> <prompts>/04-build.md`, or `DONE` when nothing is left. It never writes state.
- **start 4 (R-004).** Under a pause, exit 2 with state unchanged. Otherwise sets `target_id` from the resolver.
- **check in Stage 4 (D-002, R-004).** When gates pass, the target is now complete, and status is READY:
  - `slices_in_session += 1`;
  - status.log `result=SLICE_DONE | head=<short HEAD>`;
  - `target_id` = the next unit.
  - If `slices_in_session == 3`, status becomes HANDOFF_REQUIRED, with status.log `result=HANDOFF | 3 slices in session`, and check exits 2.
  - Under a pause, check still runs the gates and exits 0 or 1. It never changes the status.
- **new-session (R-004, R-009).**
  - Clears HANDOFF_REQUIRED to READY (or to IDLE if `active_stage` is null).
  - Sets `slices_in_session=0` and `stage_session=null`; leaves `session_id` as the SessionStart hook wrote it. Exit 0.
- **hook session-start (D-010).** The template registers `SessionStart` with no matcher, so it runs for every source.
  - Every source: write the stdin `session_id` to state `session_id`.
  - Sources `startup` and `clear` (the values SP-001 recorded): also apply new-session.
  - Sources `resume` and `compact`: nothing else, so a lock stays.

Tests: `tests/test_stage4.py`:
- dependency order and skipping completed slices;
- a row marked `Withdrawn (L-010)` with no SLICE entry is skipped, and `next` prints the next incomplete slice (R-004, SPEC 0.10);
- two `next` calls with byte-identical state.json;
- a third slice completion locks;
- start and next exit 2 while check still runs and `git commit` still succeeds;
- new-session clears the lock and resets the counter;
- `hook session-start` with source `resume` or `compact` keeps the lock and updates `session_id`, and with `startup` or `clear` clears it.

Not in this slice: strike counting (S-008); cross-stage lock (S-011).

## S-008 Fingerprint, strikes, reset, Stop translation

Builds: R-005 criteria 1 to 3, R-007 criteria 3 and 4, and the R-008 escalation line.
Touches: git (fingerprint), machine, cli (check, reset), hook (stop).
Interfaces:
- **Fingerprint (D-003, D-013).** SHA-256 hex of the bytes of `git status --porcelain=v1 -z --untracked-files=all -- <project>` plus the bytes of `git diff HEAD -- <project>`, with `.harness/` excluded by the exclude file. Changes outside the project never alter it.
- **machine.transition on check, status READY only (D-002, R-005).**
  - If `target_id` changed since the last check: set `consecutive_failures=0`.
  - Pass: set `consecutive_failures=0`.
  - Fail with the fingerprint equal to `tree_fingerprint`: no strike, `strike_added=False`.
  - Fail with a changed fingerprint: `+1`, `strike_added=True`, `last_error` = the first stderr line.
  - At 3: status ESCALATED, status.log `result=ESCALATED | <last_error>`, exit 2.
  - Every check stores the new fingerprint.
- **ESCALATED behaviour (R-005).** Under ESCALATED, check, start, next, and commit exit 2 at once and print `ESCALATED <stage> <target_id>: <last_error>; run reset`.
- **reset (DC-01, R-009).** ESCALATED goes to READY with `consecutive_failures=0` and `last_error=null`. Any other status goes to IDLE, with `close_out=false`, `approved_ids=[]`, and `target_id=null`.
- **hook stop translation (D-011).**
  - Status is a pause (before or after check), or check exit 2: hook exit 0 with stdout `{"continue": false, "stopReason": "<status> <stage> <target_id>: <reason>"}`.
  - Check exit 1 with `strike_added`: hook exit 2 with the rule lines on stderr.
  - Check exit 1 without a strike (fingerprint unchanged): hook exit 0 with `continue: false` and the rule lines as the reason.
  - Check exit 0: hook exit 0 with no output.

Tests: `tests/test_strikes.py`:
- table-driven `transition` cases for IDLE, unchanged fingerprint, target change, pass reset, and the third strike;
- one git-backed escalation that blocks a 4th check;
- with `--repo proj`, an edit only in sibling `other/` leaves `tree_fingerprint` unchanged (R-005);
- hook stop output for each branch.

Not in this slice: strike handling in the pre-commit path (S-009 never calls transition).

## S-009 Test command, commit, pre-commit hook

Builds: R-006 criteria 1 to 3, 5, 6, and 7; R-012; R-003 criterion 5 (the pre-commit half); D-014 test-result reuse; the R-008 commit line.
Touches: cli (check test run and `--pre-commit`, commit, install), state (`last_test`), gates.
Interfaces:
- **check test run (R-006, R-012, D-012).** `check` has no test flag; the command is state `test_cmd`. It runs after the gates pass, through `subprocess.run(cmd, shell=True, cwd=repo)`. A non-zero exit gives `TEST <cmd>: exit <n>` and exit 1.
  - Skipped in 5a and 6a when `close_out` is false (R-012).
  - Skipped when the command is empty.
  - Reuse (D-014): only when the check comes from `hook stop`, `close_out` is false, and the current fingerprint equals `last_test.fingerprint`, use `last_test.exit` instead of running the command. A direct CLI `check`, any check with `close_out` true, `--pre-commit`, and `commit` always run it. After each real run, store `last_test = {fingerprint, exit}`.
- **check --pre-commit (D-006).** It takes no `--repo`.
  - Read the staged paths from `git diff --cached --name-only -z` at the toplevel.
  - For each staged path, find the nearest ancestor folder that holds `.harness/state.json` with a status other than IDLE. Collect each such project once.
  - No project found: exit 0, with no tests and no other reads.
  - For each project: run its gates and its state `test_cmd` as above, always running the command (no `last_test` reuse), without calling transition and without writing state or status.log.
  - Exit 1 if any project fails, otherwise exit 0.
- **install --test-cmd <cmd> (D-006, R-006).** The hook path is `git rev-parse --git-path hooks/pre-commit`. State `test_cmd` is recorded first in every case.
  - Hook absent: write `#!/bin/sh`, then the marker line `# clean-code-harness pre-commit`, then `exec "<sys.executable>" "<abs harness dir>" check --pre-commit`. Then chmod 0o755 and exit 0.
  - Hook present with the marker line: leave it, and exit 0.
  - Any other hook: exit 1 with `PREREQ <hook path>: existing hook left unchanged`. Print to stdout the line to add, `"<sys.executable>" "<abs harness dir>" check --pre-commit || exit 1`, and leave the hook byte-identical.
- **commit -m <message> [--auto] (DC-01).**
  - ESCALATED gives exit 2. IDLE skips the gates.
  - Otherwise run the gates and tests as in `--pre-commit`. On failure: exit 1, with HEAD unchanged.
  - With no `--auto`: print `PROPOSED COMMIT: <message>`, exit 0, and change nothing.
  - With `--auto` (D-013): run `git add -A -- <project>` and `git commit -m <message> -- <project>`, then add status.log `result=COMMIT | <short hash>`, and exit with git's code.

Tests: `tests/test_commit.py` covers:
- a failing gate blocks `commit --auto` and a plain `git commit` (HEAD unchanged);
- propose mode prints the message and leaves the tree dirty;
- `--auto` commits;
- with `--repo proj` and a dirty `other/x.py`, `commit --auto` commits only `proj/` paths and `other/x.py` stays dirty (R-006);
- with a test command that appends to a counter file: two `hook stop` checks on an unchanged tree show one run; a CLI `check`, a check with close_out true, `--pre-commit`, and `commit` on that same tree each add a run;
- in IDLE, a hand commit passes, the test command (`exit 1`) does not run, and state.json is byte-identical;
- an existing foreign hook is refused, and stays byte-identical;
- a second project's install over the marker hook exits 0;
- with projects `a/` (armed, failing) and `b/` (IDLE): staging only `b/` files commits, and staging an `a/` file is rejected;
- in 5a, the recorded test command runs only with close_out;
- in 5b, the pre-commit path warns on B12.

Not in this slice: blocking `--no-verify` in the agent's shell (S-010).

## S-010 Shell guard and human channel

Builds: R-006 criterion 4 and R-009 criteria 1 and 2. Criterion 3 and the manual `approve` run move to S-011 (L-035), because `approve` is built there.
Touches: gates (shell guard), hook (`pre-bash`), bindings/claude (shell-tool matcher, human-channel files per SP-001).
Interfaces:
- **Shell guard (D-005).** `gates.shell_guard(command: str) -> list[violation]`.
  - Split the command with `shlex.shlex(command, posix=True, punctuation_chars=True)`, then cut it into segments at `&&`, `||`, `;`, `|`, and newline.
  - For each segment whose first token is `git`, scan git options up to the subcommand. A `-c` whose value starts with `core.hooksPath` (case-insensitive) gives `GUARD`.
  - If the subcommand is `commit`:
    - `--no-verify` gives `GUARD`.
    - A short-flag cluster (`-x...`, not `--`) containing `n` gives `GUARD`.
    - Skip the token after a cluster that ends in `m`, `F`, `C`, or `c`.
  - A harness invocation followed by `approve`, `reset`, or `new-session` gives `GUARD <subcommand>: human-only command`. A harness invocation is `-m harness`, or a token whose path basename is `harness` or `__main__.py` under a `harness` directory.
- **hook pre-bash (D-005).** Reads `tool_input.command`. Any violation gives exit 2 with the lines on stderr. The matcher covers every shell tool name that SP-001 recorded.
- **Human channel (R-009).** Exactly the channel that SP-001 Result selects for local use and for mobile. If that is a slash command, add one file per human-only command under `bindings/claude/commands/`, each running the harness subcommand with `$ARGUMENTS`.

Tests: `tests/test_guard.py`, table-driven. Blocked:
- `git commit --no-verify -m x`;
- `git commit -n`;
- `git commit -an -m x`;
- `git -c core.hooksPath=/dev/null commit`;
- `python -m harness approve T-001`;
- `python /x/harness reset`;
- `cd r && python -m harness new-session`.

Allowed:
- `git commit -m "-n fix"`;
- `git commit -am "msg"`;
- `python -m harness commit -m x`;
- `python -m harness next`.

Also check that state.json is unchanged after a blocked hook. Record a manual run of `reset` through the SP-001 channel in the SLICE entry's Evidence. The `approve` command file is written here, and its manual run is recorded by S-011.
Not in this slice: Antigravity bindings (non_goal, SPEC 0.9).

## S-011 Review stages and approval

Builds: R-004 criteria 4 and 11 (cross-stage lock, including a start from the agent's shell with no session ID), R-009 criterion 3 (the developer's approve through the SP-001 channel, with the manual run recorded in the SLICE entry's Evidence), R-011 criteria 1 to 4, and the R-008 approval line.
Touches: machine, cli (start, check, approve), resolver (review unit, report IDs).
Interfaces:
- **start 5a, 5b, 6a, or 6b (R-004, R-011).**
  - If `stage_session` is not null and equals `session_id`, and `active_stage` is not null and differs from the requested stage (D-010): status HANDOFF_REQUIRED, status.log `result=HANDOFF | cross-stage <old> to <new>`, exit 2.
  - Under any pause: exit 2, unchanged.
  - 5b and 6b with an empty `approved_ids`: exit 1 with `PREREQ approved_ids: none approved`.
  - Review stages: `target_id` is `TRIM-REVIEW` or `FOLLOWUP-REVIEW`, and `next` prints it with `05a-trim-review.md` or `06a-followup-review.md`.
- **Report (DC-06, R-011).** 5a/5b: `docs/trim/TRIM-REPORT.md`. 6a/6b: `docs/followup/FOLLOWUP-PLAN.md`.
  - Finding IDs come from `^### ((T|TT|TC|FU)-\d{3})\b`, in file order.
  - A Gate report section is `^## .*Gate report`.
- **check in 5a or 6a (R-011).** When gates pass, status is READY, close_out is false, and the report has a Gate report section: status APPROVAL_REQUIRED, status.log `result=APPROVAL | <n> findings`, exit 2.
- **approve <id...> (R-011, R-009).** Valid only under APPROVAL_REQUIRED. Each ID must be among the report's IDs, otherwise exit 1 with `PREREQ <id>: not in <report>` and state unchanged. On success, set `approved_ids` to the IDs and status to READY.
- **approve --close-out (R-011, R-009).** Valid under APPROVAL_REQUIRED in 5a/6a, and under HANDOFF_REQUIRED or READY in 5b/6b. Sets `close_out=true` and status READY. Otherwise exit 1.
- **Close-out commit (D-013, R-011).** On check with `close_out` true, if the subject of `git log -1 --format=%s -- <project>` starts with `trim: close-out` (5a/5b) or `followup: close-out` (6a/6b): status IDLE, `close_out=false`, `approved_ids=[]`, exit 0, before any gate runs.

Tests: `tests/test_review.py` covers:
- a report without and with a Gate report section;
- start 5b under APPROVAL_REQUIRED;
- approve T-099 and FU-099;
- approve T-001;
- --close-out from each valid status;
- the close-out commit to IDLE;
- `hook session-start` (source `startup`, session `s1`), then Stage 4 start and check, then a plain `start 5a` with no session argument: exit 2 and HANDOFF_REQUIRED;
- the same after `hook session-start` with source `startup` and session `s2`: exit 0.

Not in this slice: the execute-stage resolver (S-012).

## S-012 Execute stages: batch resolver, block, batch end

Builds: R-004 criteria 5, 7, 8, 9, and 10; R-010 criteria 2 and 3; the R-008 lines for a completed finding and a blocked finding.
Touches: resolver, machine, cli (next, check, block, start preflight), git (`log --format=%h %s -- <project>`, so a sibling project's `trim:` commits never count, D-013).
Interfaces:
- **Preflight exemptions (DC-05).** `.harness/` always. In 5b also `docs/trim/` and `docs/ENGINEERING_LOG.md`; in 6b also `docs/followup/` and `docs/ENGINEERING_LOG.md`. These are used by `start` and `block`.
- **Applied (DC-06).** A commit subject starts with `trim:` (5b) or `followup:` (6b) and matches `\b<ID>\b`. A TT ID is also applied when the first `Tied to:` line in its report section names a T-ID that is applied.
- **Units (DC-06).** `approved_ids` that are neither applied nor in `blocked_ids`, in report order. `next` prints `<ID> <prompts>/05b-trim-execute.md` or `06b-followup-execute.md`, or `DONE`.
- **block <id> -m <reason> (DC-01, R-004).** The ID must be in `approved_ids`, and the tree must be clean outside the exemptions. Otherwise exit 1, with state unchanged. Records `blocked_ids[id]=reason` and status.log `result=BLOCKED | <id>: <reason>`. Exit 0.
- **check in 5b or 6b, status READY (R-004, R-008).**
  - When `target_id` is applied: status.log `result=FINDING_DONE | <hash of matching commit>`, then `target_id` = the next unit.
  - When no unit is left, `close_out` is false, and `docs/ENGINEERING_LOG.md` is not among the changed paths: HANDOFF_REQUIRED, status.log `result=HANDOFF | batch end`, exit 2.

Tests: `tests/test_execute.py` covers:
- T-001, T-012, and TT-007 applied through the two subjects and the Tied to line, with the log uncommitted (READY) and then committed (HANDOFF);
- FU-001 applied so that FU-002 is next;
- two `next` calls with state unchanged;
- block on a clean tree, on a dirty tree, and on an unapproved ID;
- start 5b with dirty `docs/trim/` passing, and with a dirty sibling `other/x.py` passing (R-010);
- with `--repo proj` and approved T-001, a commit `trim: T-001 drop wrapper` touching only `other/` leaves T-001 unapplied, and `next` prints T-001 (R-004).

Not in this slice: close-out (S-011).

## S-013 Antigravity bindings (withdrawn)

Builds: nothing. Withdrawn by L-010 because SPEC 0.9 makes Antigravity bindings a non_goal for this folder.
Interfaces: none (R-007 non_goal for Antigravity, SPEC 0.9).
Not in this slice: everything; Antigravity belongs to gemini/.

## S-014 SPEC 0.11 catch-up

Builds: the four SPEC 0.11 criteria that the accepted proposals added, and the one defect among them.
- R-002 criterion 7 (L-023): `check` in an armed stage with no `docs/ENGINEERING_LOG.md` exits 1 with `LOG-1 docs/ENGINEERING_LOG.md: file not found`. The code exists; this adds its test.
- R-004 criterion 13 (L-028): `next` under IDLE prints `IDLE`, exits 0, and leaves state.json unchanged. The code exists; this adds its test.
- R-006 criterion 8 (L-037): the shell guard blocks a command that `shlex` cannot parse with `GUARD command: cannot parse it`. The code exists; this adds one row to the S-010 table.
- R-005 criterion 5 (L-029): a defect (BD9). The failing test comes first, then `git.fingerprint` also hashes the bytes of each untracked non-ignored project file (D-015).

Touches: git (fingerprint), tests (test_loglint, test_stage4, test_guard, test_strikes).
Interfaces:
- **Fingerprint (D-015, DC-02).** SHA-256 hex over the `status --porcelain=v1 -z --untracked-files=all` output, a NUL, the `diff HEAD` output, and then, for each `?? ` entry of that status output in order, a NUL and the file's bytes. Every query stays limited to the project folder (D-013).
- No other command, option, or output line changes.

Tests: one case for each criterion, added as a row to an existing table-driven test where one fits:
- `tests/test_loglint.py`: an armed repo with no log exits 1 with the LOG-1 line.
- `tests/test_stage4.py`: `next` under IDLE prints IDLE, exits 0, and leaves state.json byte-identical.
- `tests/test_guard.py`: a command with an unclosed quote is blocked.
- `tests/test_strikes.py`: two failing checks with an untracked file edited between them give different fingerprints and 2 strikes.
Not in this slice: the shell guard's PowerShell path parsing (L-036, open); the review-stage resolver for `next` (S-011); any change to the lint rules.

## Gate report (2026-12-09, re-run for SPEC 0.9)

1. pass: All 12 active R-IDs appear in at least one active slice; R-007 maps to S-001, S-003, S-005, and S-008 for Claude Code only.
2. pass: Every slice traces to R-IDs, including the withdrawn S-002 and S-013 rows; S-001 also traces SP-001.
3. pass: D-010, D-011, D-013, and D-014 are active with Basis ACTUAL and traces; D-004, D-007, D-009, and D-012 are superseded, not rewritten.
4. pass: SP-001 gained the session-ID and project-folder exit items; SP-002 left with Antigravity (non_goal); lint rule 10 wording blocks nothing.
5. fixed: The new given environment constraint (project folder in a shared monorepo) was added verbatim to CLAUDE.md, making 10 constraints.
6. pass: 3 S and 8 M active slices; no L; S-002 and S-013 are withdrawn.
7. na: Greenfield; no to_delete or invariants_to_preserve.
8. pass: The log gained L-010 and L-016 (PLAN_CHANGE) and L-011 to L-015 (DECISION for D-010, D-011, D-012, D-013, D-014); superseded entries are marked by Status only.
9. pass: Every slice, including the two withdrawn ones, has a detail block; every new or changed Interfaces bullet names a D-ID, R-ID, or DC-ID; every new SPEC 0.9 criterion has a test in S-003, S-005, S-008, S-009, S-011, or S-012.
Summary: SPEC 0.9 scopes the harness to one project folder in a shared monorepo and to Claude Code only. Every git query and commit is limited to the project folder (D-013). The SessionStart hook records the session for every source, so a start from the agent's shell still meets the cross-stage lock (D-010). The template has one placeholder and takes the test command from state (D-011). Only routine end-of-turn checks reuse a cached test result (D-014). Eleven active slices total 9.5 sessions, and S-002 and S-013 are withdrawn. Deferred: two agents in one project, the lint rule 10 rewording, and the monorepo pre-commit entry, since no harness is installed there during the bake-off.

## Gate report (2026-12-09, change mode for SPEC 0.11)

1. pass: R-002, R-004, R-005, and R-006 each gain a SPEC 0.11 criterion, and S-014 builds or tests each one.
2. pass: S-014 traces R-002, R-004, R-005, and R-006.
3. pass: D-015 and D-016 are active with Basis ACTUAL and traces; D-001 is superseded by D-016, and D-003 stays active with its fingerprint line replaced by D-015.
4. pass: no open question blocks design.
5. na: SPEC 0.11 changed no constraint.
6. pass: S-014 is size S.
7. na: Greenfield; no to_delete or invariants_to_preserve.
8. pass: The log gained L-041 to L-045 for the SPEC bump, D-015, D-016, S-014, and the cli.py split.
9. pass: S-014 has a detail block, and its Interfaces line names D-015 and DC-02.
Summary: SPEC 0.11 writes four accepted proposals into the spec. S-014 adds their tests and fixes the fingerprint defect, and runs before S-011. D-015 makes the fingerprint hash untracked file contents, and D-016 splits cli.py into cli, checks, and hook so the review and execute slices have room. Deferred: the L-036 PowerShell guard parse, and the stale human-channel open question in the SPEC.
