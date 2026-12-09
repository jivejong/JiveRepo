<requirements_spec source="user_chat" version="0.5" project="clean_code_harness">
<goal>
<idea>A lightweight, deterministic local inner-loop harness that runs inside Claude Code or Antigravity to drive Stages 4 through 6 of the clean-code prompt pipeline while enforcing anti-bloat, log-integrity, write-boundary, human-approval, and hard-stop session-handoff gates in code.</idea>
<problem>Prompt-only self-checks drift over long autonomous coding runs and require manual babysitting; engineers steering Claude Code or Antigravity over mobile Remote Control need deterministic local hooks and state-backed gates that block bad output in-turn and pause cleanly for human handoffs, approvals, or real escalations.</problem>
<success>Both pass and fail paths for log linting, write boundaries (tracked and untracked across review, execute, and close-out modes), test-ratio caps, work resolution with dependencies, 3-slice and batch hard-stop handoffs, approval gating, human-only commands, safe commit gating, and the 3-strike circuit breaker are proven by observable tests on fixture git repositories, with zero prompt text duplicated from prompts/.</success>
<actors>
<actor>Developer (local terminal or mobile via Claude Code / Antigravity Remote Control)</actor>
<actor>Inner-loop coding agent runtime (Claude Code or Antigravity active session)</actor>
</actors>
</goal>

<tier visibility="private">T1; tier rules apply by reference. <deviation>none</deviation></tier>

<requirements>
<requirement id="R-001" priority="must" source="user" status="active">
<title>Stage write-boundary enforcement</title>
<statement>The gatekeeper MUST inspect both tracked modifications and untracked non-ignored files and fail non-zero when any changed path falls outside the active stage's write boundary in DC-05, exempting the harness's own locally excluded state directory (.harness/).</statement>
<verification>
<criterion>Given a git repository in Stage 5a review mode with a modified tracked source file, an untracked file outside docs/trim/, or an edit to docs/ENGINEERING_LOG.md, when the gatekeeper runs for stage 5a, then it exits non-zero and prints the violating path and rule TR1.</criterion>
<criterion>Given Stage 5a with close_out recorded in state and changes only to docs/trim/, docs/ENGINEERING_LOG.md, docs/CLOSE-OUT.md, and README.md, when the gatekeeper runs, then the write-boundary check passes; if any source or test file changes, or if close_out is false, then it exits non-zero citing TR1 and the violating path.</criterion>
<criterion>Given Stage 6a review mode with changes only inside docs/followup/ and .harness/, when the gatekeeper runs, then it passes; with any change outside docs/followup/ (including docs/ENGINEERING_LOG.md), it exits non-zero citing FR1; in Stage 6a close_out mode, docs/followup/, docs/CLOSE-OUT.md, and docs/ENGINEERING_LOG.md pass while SPEC.md, source, or tests exit non-zero citing FR1.</criterion>
<criterion>Given Stage 4 with a modified SPEC.md or docs/KICKOFF/BRAINSTORM.md, when the gatekeeper runs, then it exits non-zero and names the protected file; in Stage 6b, edits to SPEC.md pass while edits to prompts/, docs/KICKOFF/BRAINSTORM.md, or docs/KICKOFF/HANDOFF.md fail.</criterion>
<criterion>Given Stage 4 with a modified docs/KICKOFF/PLAN.md or docs/KICKOFF/DESIGN.md and no PLAN_CHANGE or DEVIATION entry added to docs/ENGINEERING_LOG.md since HEAD, when the gatekeeper runs, then it exits non-zero and names the file; with such an entry added, the check passes.</criterion>
<criterion>Given any active stage with a change under prompts/, when the gatekeeper runs, then it exits non-zero and names the path.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="user" status="active">
<title>Deterministic engineering log lint</title>
<statement>The gatekeeper MUST validate docs/ENGINEERING_LOG.md against lint rules 1 through 9 of prompts/engineering-log-standard.md, parsed as DC-04 defines, exit non-zero on any violation, and report rule 10 as not applicable because PLAN.md carries no completion state and the log alone defines completion (DC-06).</statement>
<verification>
<criterion>Given an engineering log with a missing header line, skipped or repeated L-ID, invalid Stage/Type/Basis/Status for the entry type, non-ISO or regressive date, SPECULATIVE basis on a non-PROPOSAL, empty or placeholder Evidence, a field exceeding two sentences, or an unresolved Trace ID, when the gatekeeper runs, then it exits non-zero and reports each rule number and offending L-ID.</criterion>
<criterion>Given an engineering log where a past entry committed at git HEAD was edited in any field other than Status, when the gatekeeper runs, then it exits non-zero and reports rule 8 with the altered L-ID.</criterion>
<criterion>Given a valid engineering log whose entries satisfy lint rules 1 through 9—including an RD-NNN trace resolved in docs/trim/REQUIREMENTS-DERIVED.md or a standalone close-out L-001 with Traces: none—when the gatekeeper runs, then the log check exits 0 and reports rule 10 as na.</criterion>
<criterion>Given a field reading "Commit `dea52ac`, 13 test lines removed; 53 tests pass (54 before). The threshold stays 0.68 in `Matcher.cs`." when the gatekeeper runs, then it counts two sentences and passes rule 7; with a third sentence appended, then it reports rule 7.</criterion>
<criterion>Given a copy of prompts/engineering-log-standard.md whose entry_schema Stage line gains a new value, when the gatekeeper lints a log using that value, then it passes rule 3 with no harness code change.</criterion>
<criterion>Given the shared read-only fixture fixtures/chuck-norris-vs-the-world/ log (L-001 to L-067) and the current prompts/engineering-log-standard.md, when the gatekeeper runs, then it exits non-zero reporting rule 3 for L-054 to L-067 (Stage followup) and no other rule.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="user" status="active">
<title>B12 test-to-implementation ratio gate</title>
<statement>The gatekeeper MUST count non-empty lines across recognized source-code extensions, classify each file as test or implementation and skip excluded paths as DC-07 defines, and exit non-zero when test lines exceed 35% of implementation lines—or exceed 0 when implementation lines equal 0—unless docs/ENGINEERING_LOG.md holds an active DEVIATION entry naming B12 in its What or Why, in which case it MUST pass and print the ratio as a warning.</statement>
<verification>
<criterion>Given a repository with 100 implementation lines and 40 test lines and no B12 DEVIATION entry, when the gatekeeper runs, then it exits non-zero and reports rule B12 with the computed percentage.</criterion>
<criterion>Given a repository with 100 implementation lines, 30 test lines, and a 500-line JSON fixture or lockfile, when the gatekeeper runs, then non-code assets are ignored and the ratio check exits 0.</criterion>
<criterion>Given a repository with 0 implementation lines and 0 test lines, when the gatekeeper runs, then it exits 0 without a division-by-zero error; with 0 implementation lines and 10 test lines and no B12 DEVIATION entry, it exits non-zero and reports rule B12.</criterion>
<criterion>Given a repository exceeding the 35% ratio whose log holds an active DEVIATION entry naming B12, when the gatekeeper runs, then the ratio check exits 0 and prints the ratio as a warning.</criterion>
<criterion>Given tests/App.Tests/RebuildTests.cs and src/App/Pages/Lore.razor, when the gatekeeper classifies files, then the first counts as test lines and the second as implementation lines.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="user" status="active">
<title>Disk-backed work resolver, stage arming, and hard-stop session handoff</title>
<statement>The harness MUST resolve the next work unit and its prompts/ path from repository artifacts as DC-06 defines, distinguish IDLE from armed stages so conversational turns are not treated as work-unit runs, and set a persisted HANDOFF_REQUIRED lock in .harness/state.json—cleared only by new-session on fresh session start or /clear and never on resume or compaction—after every 3 completed Stage 4 slices (BD10), before entering Stage 5a, 5b, 6a, or 6b from a session that ran another stage, and after the last approved ID of a 5b or 6b batch is applied.</statement>
<verification>
<criterion>Given a slice with an active SLICE or SPIKE entry tracing its S-ID in docs/ENGINEERING_LOG.md, when the work resolver runs, then it skips that slice and outputs the first incomplete slice in docs/KICKOFF/PLAN.md table order whose Depends are all complete, with the path prompts/04-build.md.</criterion>
<criterion>Given 3 completed slices in the current Stage 4 session tracked in .harness/state.json, when the agent attempts to start slice 4 in the same session, then the harness exits with pause code 2, records HANDOFF_REQUIRED, and instructs the user to /clear or start a new session.</criterion>
<criterion>Given a HANDOFF_REQUIRED lock, when new-session runs, then the lock clears, the session slice counter resets to 0, and work resumes cleanly; when the session-start binding fires for a resumed or compacted session, the lock remains.</criterion>
<criterion>Given a completed Stage 4 build, when Stage 5a is requested from the same session, then the harness blocks with exit code 2 until a fresh session is started.</criterion>
<criterion>Given Stage 5b with approved IDs T-001 and T-003 where git log contains commits prefixed "trim: T-001" and "trim: T-003" (or Stage 6b with "followup: FU-001" including spec or route_to_2a dispositions), when the work resolver runs, then it skips applied IDs and records HANDOFF_REQUIRED once the last approved ID is applied.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="user" status="active">
<title>Disk-backed 3-strike circuit breaker, preflight hygiene, and approval pause</title>
<statement>The harness MUST track consecutive failed checks per (stage, target_id) in .harness/state.json—resetting on pass or target_id change, adding no strike when status is IDLE or tree_fingerprint (DC-02) is unchanged, and skipping project test execution during non-close-out Stage 5a and 6a review passes (TR1, FR1)—MUST refuse start with exit code 1 and no state lockout on a dirty working tree outside stage exemptions (.harness/, plus docs/trim/ and docs/ENGINEERING_LOG.md in 5b or 5a close-out, and docs/followup/ and docs/ENGINEERING_LOG.md in 6b or 6a close-out), and MUST halt with exit code 2 on the 3rd consecutive failure (ESCALATED) or upon Stage 5a or 6a review gate pass (APPROVAL_REQUIRED) until cleared by a human-only command (R-009).</statement>
<verification>
<criterion>Given a fixture repository that fails the gatekeeper on 3 consecutive checks with working-tree edits for the same slice, when the 3rd check fails, then .harness/state.json transitions to ESCALATED, the command exits with code 2, prints an escalation summary naming the slice and last failure, and blocks a 4th attempt until reset.</criterion>
<criterion>Given a repo in IDLE status, or an armed turn whose tree_fingerprint is unchanged since the previous check (e.g., a conversational Q&amp;A turn), when the stop check runs, then consecutive_failures does not increment.</criterion>
<criterion>Given a passing check on attempt 2 for a slice with 1 prior failure, or a check whose target_id changes from S-004 to S-005 after 2 failures, when the check runs, then consecutive_failures resets to 0.</criterion>
<criterion>Given Stage 5a or 6a in normal review mode (close_out false) with --test-cmd supplied, when check runs, then it does not execute the test command (honoring TR1 and FR1); in close_out mode, it executes the test command.</criterion>
<criterion>Given a dirty source file prior to starting a Stage 4, 5b, or 6b work unit, when start runs, then it makes no edits, leaves status unchanged (not ESCALATED), and exits 1 with a clear dirty-tree error; given uncommitted edits only in docs/trim/ and docs/ENGINEERING_LOG.md during Stage 5b (or docs/followup/ and docs/ENGINEERING_LOG.md during Stage 6b), start and item preflight pass.</criterion>
<criterion>Given Stage 5a completing docs/trim/TRIM-REPORT.md or Stage 6a completing docs/followup/FOLLOWUP-PLAN.md, when the review gate passes, then the harness sets APPROVAL_REQUIRED and blocks Stage 5b or 6b until the user runs approve with valid finding IDs; passing an ID absent from the report headings (e.g., T-099 or FU-099) exits non-zero naming the ID with state unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="user" status="active">
<title>Safe commit boundary</title>
<statement>The harness MUST prevent git commits whenever the deterministic gatekeeper or required test suite exits non-zero while a stage is armed, default to propose-only mode unless auto-commit is explicitly enabled by flag, take the commit message from the agent through the commit command, and guard against shell commit bypasses via a git pre-commit hook (which MUST NOT mutate strike state and MUST NOT overwrite an existing pre-commit hook on install) and a runtime shell hook.</statement>
<verification>
<criterion>Given a slice whose gatekeeper or test command exits non-zero, when a commit is attempted via the harness or git pre-commit hook, then the commit is rejected and git HEAD remains unchanged.</criterion>
<criterion>Given a passing slice with default settings (propose mode), when the commit command runs with a message, then changes remain uncommitted and the proposed commit message is printed.</criterion>
<criterion>Given a passing slice with auto-commit explicitly enabled by flag, when the harness commit command runs with a message, then it commits the changes using that message.</criterion>
<criterion>Given an agent shell command of git commit --no-verify, git commit -n, git commit -an, or git -c core.hooksPath=/dev/null commit, when the runtime shell hook intercepts it, then it blocks execution non-zero.</criterion>
<criterion>Given status IDLE, when the developer commits by hand, then the pre-commit hook passes without running the test suite or modifying .harness/state.json.</criterion>
<criterion>Given a repository with an existing .git/hooks/pre-commit, when install runs, then it exits non-zero, names the existing hook, and leaves it unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="user" status="active">
<title>Inner-loop agent runtime bindings without prompt duplication</title>
<statement>The harness MUST provide ready-to-use inner-loop runtime bindings that invoke the deterministic CLI without duplicating prompt text from prompts/, check DC-05 write boundaries before file-edit tools execute, and translate internal CLI exit codes (DC-01) so gate failures feed rule IDs back for in-turn fixes while pause states (HANDOFF_REQUIRED, APPROVAL_REQUIRED, ESCALATED) or unchanged-fingerprint failures stop the agent and return control to the developer.</statement>
<verification>
<criterion>Given the harness folder, when inspecting all code and config files, then no verbatim prompt blocks from prompts/ are duplicated inside the harness.</criterion>
<criterion>Given the provided agent hook or workflow config, when triggered against a failing fixture repo, then it invokes the gatekeeper command and returns a blocking status with rule IDs.</criterion>
<criterion>Given a check that fails with strike 1 of 3 on a changed working tree, when the end-of-turn binding runs, then the agent receives the rule IDs as feedback and continues working.</criterion>
<criterion>Given status ESCALATED, HANDOFF_REQUIRED, or APPROVAL_REQUIRED, or a failing check whose tree_fingerprint is unchanged since the previous check, when the end-of-turn binding runs, then the agent gets no further turn and the developer sees the state, target ID, and failure or pause reason.</criterion>
<criterion>Given Stage 4, when the agent's file-edit tool targets SPEC.md, then the pre-edit binding blocks the edit before it runs and names the protected file.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="should" source="user" status="active">
<title>Mobile-readable run status digest</title>
<statement>The harness SHOULD append a concise, single-line structured summary to .harness/status.log on every completed slice or finding, handoff pause, approval pause, or circuit-breaker escalation so a developer checking in from mobile Remote Control can inspect progress without reading raw logs.</statement>
<verification>
<criterion>Given a completed slice, handoff pause, approval pause, or circuit-breaker escalation, when the gatekeeper or commit command finishes, then .harness/status.log contains one new line with ISO timestamp, stage, target ID, state or gate result, and commit hash or pause/escalation reason.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="user" status="active">
<title>Human-only commands</title>
<statement>The approve, reset, and new-session commands MUST be refused when invoked through the agent's own tool calls, and MUST be runnable by the developer from a local terminal and from the runtime's mobile Remote Control channel.</statement>
<verification>
<criterion>Given status APPROVAL_REQUIRED, when the agent's shell tool runs the harness approve command with T-001, then the runtime shell hook blocks it non-zero and .harness/state.json is unchanged.</criterion>
<criterion>Given status ESCALATED, when the agent's shell tool runs the harness reset command, then the runtime shell hook blocks it non-zero and status stays ESCALATED.</criterion>
<criterion>Given status APPROVAL_REQUIRED, when the developer runs approve T-001 through the human channel chosen in design, then approved_ids holds T-001 and the status changes.</criterion>
</verification>
</requirement>
</requirements>

<data>
<contract id="DC-01">Harness CLI contract: deterministic subcommands: install --test-cmd &lt;cmd&gt; (ensure .harness/ in .git/info/exclude and write the pre-commit hook without overwriting an existing one), start &lt;stage&gt; (preflight dirty-tree/prerequisite check and arm stage), next (resolve next work unit and prompt path), check [--test-cmd &lt;cmd&gt;] (run active-stage gates—skipping tests during non-close-out 5a/6a review passes—and update state/strikes), commit -m &lt;message&gt; [--auto] (enforce propose vs. auto-commit boundary), approve &lt;id...&gt; or approve --close-out (human-only; record approved 5b/6b IDs or close_out mode and clear APPROVAL_REQUIRED), new-session (human-only; clear HANDOFF_REQUIRED and reset session slice counter), and reset (human-only; clear ESCALATED or return to IDLE). Accepts stage selector (4, 5a, 5b, 6a, 6b), target repo path (default: cwd), prompt directory path (default: prompts/), and optional session ID. Exits 0 on pass/allow, 1 on gate/environment error (human-readable rule IDs on stderr), and 2 on hard-stop human pause (HANDOFF_REQUIRED, APPROVAL_REQUIRED, or ESCALATED); these codes are internal and translated by runtime bindings (R-007).</contract>
<contract id="DC-02">Persisted state contract: .harness/state.json and .harness/status.log live in .harness/, which the harness MUST ensure is listed in .git/info/exclude (local-only, never mutating tracked .gitignore) and exempt from R-001, R-003, and R-005 dirty-tree checks. state.json stores at minimum: active_stage, target_id, session_id, slices_in_session, consecutive_failures, tree_fingerprint (hash of git status --porcelain output plus git diff output at the last check), approved_ids, close_out (boolean), status (IDLE | READY | HANDOFF_REQUIRED | APPROVAL_REQUIRED | ESCALATED), and last_error.</contract>
<contract id="DC-03">Prompt reference contract: prompts/ (or the configured prompt directory path) is read-only and referenced by relative or configured path; harness artifacts never mutate files inside it.</contract>
<contract id="DC-04">Log parsing contract: an entry starts at a line matching "## L-NNN title"; blank lines between heading and fields are allowed; each field is one "Name: value" line. Valid Stage, Type, and Basis values are read at run time from the matching {a, b, or c} line in the entry_schema of prompts/engineering-log-standard.md; if a line cannot be parsed, the check exits 1 naming that line. Status is "open", "accepted", or "rejected" for PROPOSAL and "active" or "superseded by L-NNN" for every other type. Rule 6 placeholders are an empty value, TBD, TODO, N/A, none, a lone dash, an ellipsis, or text in braces. Rule 7 counts sentences after removing backtick code spans, ending a sentence at . ! or ? followed by whitespace and an uppercase letter, digit, quote, backtick, or opening parenthesis, or by the end of the field. Rule 9 trace IDs match (R|RD|D|SP|S|L)-NNN and resolve against id attributes in SPEC.md (or RD-NNN rows in docs/trim/REQUIREMENTS-DERIVED.md when SPEC.md is absent), "### D-NNN" and "### SP-NNN" headings in docs/KICKOFF/DESIGN.md, the first table column or "## S-NNN" headings in docs/KICKOFF/PLAN.md, and the log's own headings; an initial standalone close-out L-001 may carry "Traces: none". Rule 8 compares each entry, by L-ID, with git show HEAD:docs/ENGINEERING_LOG.md, ignoring the Status line; an entry absent at HEAD is new, and an entry present at HEAD but missing now is a violation.</contract>
<contract id="DC-05">Write-boundary table (.harness/ always exempt; prompts/, docs/KICKOFF/BRAINSTORM.md, and docs/KICKOFF/HANDOFF.md protected in every stage). Stage 4: any path except SPEC.md; docs/KICKOFF/DESIGN.md and docs/KICKOFF/PLAN.md only when docs/ENGINEERING_LOG.md gains a PLAN_CHANGE or DEVIATION entry since HEAD. Stage 5a: docs/trim/ only (TR1); with close_out true, also docs/ENGINEERING_LOG.md, docs/CLOSE-OUT.md, and README.md. Stage 5b: any path except SPEC.md, docs/KICKOFF/DESIGN.md, and docs/KICKOFF/PLAN.md. Stage 6a: docs/followup/ only (FR1); with close_out true, also docs/ENGINEERING_LOG.md and docs/CLOSE-OUT.md. Stage 6b: any path not protected.</contract>
<contract id="DC-06">Work-unit resolution contract. Stage 4: a slice is complete when docs/ENGINEERING_LOG.md holds an active SLICE or SPIKE entry whose Traces include its S-ID; the next unit is the first incomplete slice in docs/KICKOFF/PLAN.md table order whose Depends are all complete; prompt prompts/04-build.md. Stage 5a: one review unit; prompt prompts/05a-trim-review.md. Stage 5b: approved_ids not yet applied, in docs/trim/TRIM-REPORT.md order; an ID is applied when git log contains a commit whose subject starts with "trim: {ID}"; prompt prompts/05b-trim-execute.md. Stage 6a: one review unit; prompt prompts/06a-followup-review.md. Stage 6b: approved FU-IDs not yet applied, in docs/followup/FOLLOWUP-PLAN.md order; an ID is applied when git log contains a commit whose subject starts with "followup: {ID}"; prompt prompts/06b-followup-execute.md. Finding IDs (T-NNN, TT-NNN, TC-NNN, FU-NNN) exist when a "### ID" heading appears in docs/trim/TRIM-REPORT.md or docs/followup/FOLLOWUP-PLAN.md.</contract>
<contract id="DC-07">B12 line-count contract: recognized source extensions are a constant list in the harness, including .py, .js, .ts, .cs, .razor, .java, .go, .rs, and .sh. A file is a test when any directory in its path is tests, test, or **tests**, or ends in .Tests or .Test, or when its file name matches test*_, _\_test.*, *Tests.*, *Test._, _.spec._, or _.test.\*. Excluded: vendored and build output (node_modules, vendor, bin, obj, dist, build, target), .git, .harness, docs, the harness's own directory, lockfiles, and non-code assets.</contract>
</data\*contracts>

<non_goals>
<item>Automating Stages 1a through 3: kickoff, requirements, and design remain human-interactive conversations.</item>
<item>Outer-loop headless CLI orchestration or autonomous subagent spawning: session isolation is enforced via hard-stop handoffs (/clear or new session) inside the active Remote Control runtime.</item>
<item>Web UI, dashboard server, or third-party notification SaaS: mobile control uses native Claude Code and Antigravity Remote Control.</item>
<item>Multi-repo orchestration or parallel git worktree scheduling: out of scope for v0.5.</item>
<item>Modifying or re-assembling the pipeline prompts: tools/assemble.py owns prompt maintenance.</item>
<item>Resisting deliberate evasion by the agent: the commit and command guards stop drift and accidental bypasses, not an agent working to defeat them.</item>
<item>Approval selectors such as "all Low risk", test classes, or "all doc": the developer expands them to explicit IDs for approve.</item>
<item>A configuration file system: T1 limits configuration to module constants and CLI arguments passed by the runtime binding.</item>
</non_goals>

<later>
<item priority="could">Optional subagent delegation for unattended multi-batch Stage 4 runs without manual /clear handoffs.</item>
<item priority="could">Cross-model stage routing (e.g., Claude Code for Stage 4 build and Antigravity for Stage 5a trim review) in one unified workflow.</item>
<item priority="could">One shared stdlib core with thin per-runtime adapters for claude/ and gemini/, decided after both bake-off prototypes are reviewed.</item>
<item priority="later">Parallel git worktree execution for independent docs/KICKOFF/PLAN.md slices.</item>
</later>

<constraints>
<constraint basis="given" area="working">Isolation: Gemini/Antigravity writes exclusively inside gemini/; Claude Code writes exclusively inside claude/. Neither agent reads the sibling folder during build; shared golden test fixtures live read-only under fixtures/.</constraint>
<constraint basis="given" area="working">Zero prompt duplication: prompts/ is the single source of truth and must not be modified.</constraint>
<constraint basis="given" area="technical">Standard library only (rule B8): prefer Python 3 stdlib and/or POSIX shell with zero third-party runtime dependencies.</constraint>
<constraint basis="given" area="technical">Anti-bloat and readability: the harness itself must obey T1, baseline@3 (B1-B13), and readability@1 (CL1-CL6), including the 35% test-to-implementation line cap.</constraint>
<constraint basis="chosen" area="environment">Runs locally inside an active Claude Code or Antigravity session alongside git and Python 3.</constraint>
<constraint basis="observed" area="technical">Claude Code hooks: exit code 2 feeds stderr back to the agent (on Stop, the agent takes another turn); a JSON reply with continue set to false at exit 0 stops the agent and shows stopReason to the developer; JSON is read only at exit 0.</constraint>
<constraint basis="observed" area="technical">The chuck-norris-vs-the-world log uses Stage "followup" (L-054 to L-067), a value absent from log_standard@2.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="open">Antigravity supports local hook execution and/or workflows capable of invoking a local Python/shell CLI, with a way to stop the agent and return control to the developer.</assumption>
<assumption status="confirmed">Projects supply their test command as a flag in the runtime binding, or skip test execution at T0.</assumption>
<assumption status="confirmed">docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, docs/trim/TRIM-REPORT.md, and docs/followup/FOLLOWUP-PLAN.md follow the schemas in prompts/03-design-planner.md, prompts/kernel.md, and prompts/engineering-log-standard.md; verified against the chuck-norris-vs-the-world fixture on 2026-12-09.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="R-009">Which developer channel runs human-only commands outside the agent's tool calls on each runtime (a custom slash command, the runtime's shell mode, or a separate terminal), and does it work from mobile Remote Control? Resolve with a spike.</question>
<question blocks="R-002">log_standard@2 has no "followup" Stage value, but Stage 6 writes it. Bump the kernel to log_standard@3 through tools/assemble.py (prompt maintenance, outside the harness) so the fixture log can pass.</question>
<question blocks="nothing">Lint rule 10 cannot be checked because PLAN.md has no completion marker. Reword it in engineering-log-standard.md (for example, "every S-ID in a SLICE entry's Traces names a slice in PLAN.md") or remove it.</question>
<question blocks="R-005">v0.3 also escalated on a "blocked/stop condition". What observable artifact signals it (for example, a BLOCKED line in a 5b/6b batch report or a log entry)? Until answered, it stays out of R-005.</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008">Initial T1 specification for the Antigravity vs. Claude Code harness bake-off.</entry>
<entry version="0.2" date="2026-12-09" r_ids="R-001, R-003, R-004, R-005, R-006, R-007, R-008">Pivoted from outer-loop CLI wrapper to inner-loop hook/workflow harness with persisted .harness/state.json, Option B hard-stop session handoffs (/clear or new session), and git pre-commit / --no-verify bypass guards.</entry>
<entry version="0.3" date="2026-12-09" r_ids="R-001, R-003, R-004, R-005">Added IDLE/armed state, start and approve CLI subcommands, tracked+untracked git checks with .git/info/exclude self-registration, and B12 code/test file classification with zero-source handling.</entry>
<entry version="0.4" date="2026-12-09" r_ids="R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-009">Separated internal CLI exit codes from runtime hook translation; added DC-04 through DC-07 (log parsing, per-stage write boundaries, work resolution, B12 line counting); added tree_fingerprint, target-change strike reset, logged B12 DEVIATION, fresh-start-only session unlock, hardened commit guards, and R-009 human-only commands.</entry>
<entry version="0.5" date="2026-12-09" r_ids="R-001, R-002, R-004, R-005">Reconciled v0.4 against Stage 5a/5b/6a/6b templates: restricted non-close-out 5a/6a write boundaries to docs/trim/ and docs/followup/ and skipped --test-cmd during read-only review passes (TR1, FR1); exempted docs/trim/ or docs/followup/ plus docs/ENGINEERING_LOG.md from 5b/6b preflight dirty-tree checks; changed 5b/6b applied-ID resolution in DC-06 to git log commit prefixes (trim: / followup:) so spec and route_to_2a items complete cleanly; stopped dirty-tree start failures from locking into ESCALATED; scoped the golden log fixture under read-only fixtures/ and added RD-NNN / standalone L-001 trace support.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-09">
<check n="1" result="pass">Goal, problem, success, and actors are concrete, observable, and aligned to inner-loop Remote Control usage.</check>
<check n="2" result="pass">Tier T1 is locked with no deviations and excludes custom config systems per tiers@1.</check>
<check n="3" result="pass">Every requirement R-001 through R-009 is a single solution-neutral sentence with observable Given/When/Then criteria reconciled against all Stage 4-6b templates.</check>
<check n="4" result="pass">Data contracts DC-01 through DC-07 completely define CLI subcommands, persisted state, prompt boundaries, log parsing, stage write boundaries, git-backed work resolution, and B12 line counting.</check>
<check n="5" result="pass">Non-goals carry one-line reasons and exclude Stages 1a-3, outer-loop orchestration, web UIs, prompt mutation, adversarial evasion, approval selectors, and config files.</check>
<check n="6" result="pass">Isolation (including read-only fixtures/), stdlib-only (B8), T1/baseline@3/readability@1, and observed runtime constraints are recorded.</check>
<check n="7" result="pass">Artifact schemas and test-command flags are confirmed; Antigravity hook stop semantics remain open for a Stage 3 spike.</check>
<check n="8" result="pass">No speculative features are included as Must requirements.</check>
<check n="9" result="fixed">Merged inner-loop hook semantics, human-only commands, and Stage 5a/5b/6a/6b template mechanics (TR1, FR1, mid-batch log edits, git-log completion) into one canonical bake-off spec.</check>

<summary>Finalized canonical T1 specification v0.5 for the Claude Code vs. Antigravity inner-loop harness bake-off. Preserves R-009 human-only commands, internal-to-runtime hook exit translation, working-tree fingerprinting, dynamic log-enum parsing, and logged B12 deviations while correcting five template conflicts around 5a/6a read-only review passes (TR1/FR1), 5b/6b dirty-tree exemptions, git-log applied-ID tracking, non-locking start preflight errors, and shared golden fixture portability.</summary>
</gate_report>
</requirements_spec>
