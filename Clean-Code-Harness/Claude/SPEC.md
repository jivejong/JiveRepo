<requirements_spec source="user_chat" version="0.12" project="clean_code_harness">
<goal>
<idea>A lightweight, deterministic local inner-loop harness that runs inside Claude Code to drive Stages 4 through 6 of the clean-code prompt pipeline while enforcing anti-bloat, log-integrity, write-boundary, human-approval, and hard-stop session-handoff gates in code.</idea>
<problem>Prompt-only self-checks drift over long autonomous coding runs and require manual babysitting; engineers steering Claude Code over mobile Remote Control need deterministic local hooks and state-backed gates that block bad output in-turn and pause cleanly for human handoffs, approvals, or real escalations.</problem>
<success>Both pass and fail paths for log linting, write boundaries (tracked and untracked across review, execute, and close-out modes), test-ratio caps, work resolution with dependencies and blocked items, 3-slice and batch hard-stop handoffs, approval gating, human-only commands, safe commit gating, and the 3-strike circuit breaker are proven by observable tests on fixture git repositories, with zero prompt text duplicated from the prompt directory.</success>
<actors>
<actor>Developer (local terminal or mobile via Claude Code Remote Control)</actor>
<actor>Inner-loop coding agent runtime (active Claude Code session)</actor>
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
<criterion>Given Stage 4 with a modified SPEC.md or docs/KICKOFF/BRAINSTORM.md, when the gatekeeper runs, then it exits non-zero and names the protected file; in Stage 6b, edits to SPEC.md pass while edits to the prompt directory, docs/KICKOFF/BRAINSTORM.md, or docs/KICKOFF/HANDOFF.md fail.</criterion>
<criterion>Given Stage 4 with a modified docs/KICKOFF/PLAN.md or docs/KICKOFF/DESIGN.md and no PLAN_CHANGE, DEVIATION, or SPIKE entry added to docs/ENGINEERING_LOG.md since HEAD, when the gatekeeper runs, then it exits non-zero and names the file; with such an entry added (including a SPIKE entry for a spike Result line under BD7), the check passes.</criterion>
<criterion>Given any active stage with a change under the prompt directory, when the gatekeeper runs, then it exits non-zero and names the path.</criterion>
<criterion>Given a project folder below the git top level whose only changes are in a sibling project folder, when the gatekeeper runs, then the write-boundary check passes.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="user" status="active">
<title>Deterministic engineering log lint</title>
<statement>The gatekeeper MUST validate docs/ENGINEERING_LOG.md against lint rules 1 through 9 of engineering-log-standard.md in the prompt directory, parsed as DC-04 defines, exit non-zero on any violation, and report rule 10 as not applicable because PLAN.md carries no completion state and the log alone defines completion (DC-06).</statement>
<verification>
<criterion>Given an engineering log with a missing header line, skipped or repeated L-ID, invalid Stage/Type/Basis/Status for the entry type, non-ISO or regressive date, SPECULATIVE basis on a non-PROPOSAL, empty or placeholder Evidence, a field exceeding two sentences, or an unresolved Trace ID, when the gatekeeper runs, then it exits non-zero and reports each rule number and offending L-ID.</criterion>
<criterion>Given an engineering log where a past entry committed at git HEAD was edited in any field other than Status, when the gatekeeper runs, then it exits non-zero and reports rule 8 with the altered L-ID.</criterion>
<criterion>Given a valid engineering log whose entries satisfy lint rules 1 through 9, including an RD-NNN trace resolved in docs/trim/REQUIREMENTS-DERIVED.md or a first entry of Type CLOSE with "Traces: none", when the gatekeeper runs, then the log check exits 0 and reports rule 10 as na.</criterion>
<criterion>Given a field reading "Commit `dea52ac`, 13 test lines removed; 53 tests pass (54 before). The threshold stays 0.68 in `Matcher.cs`." when the gatekeeper runs, then it counts two sentences and passes rule 7; with a third sentence appended, then it reports rule 7.</criterion>
<criterion>Given a copy of engineering-log-standard.md whose entry_schema Stage line gains a new value, when the gatekeeper lints a log using that value, then it passes rule 3 with no harness code change.</criterion>
<criterion>Given the read-only fixture fixtures/chuck-norris-vs-the-world/ (SPEC.md v0.3, docs/KICKOFF/DESIGN.md, docs/KICKOFF/PLAN.md, and docs/ENGINEERING_LOG.md L-001 to L-067) committed into a temporary git repository, and the current engineering-log-standard.md, when the gatekeeper runs, then it exits non-zero reporting rule 3 for L-054 to L-067 (Stage followup) and no other rule.</criterion>
<criterion>Given an armed stage in a project with no docs/ENGINEERING_LOG.md, when the gatekeeper runs, then it exits non-zero and reports rule 1 naming docs/ENGINEERING_LOG.md as not found.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="user" status="active">
<title>B12 test-to-implementation ratio gate</title>
<statement>The gatekeeper MUST count non-empty lines across recognized source-code extensions, classify each file as test or implementation and skip excluded paths as DC-07 defines, and, in Stages 4 and 6b, exit non-zero when test lines exceed 35% of implementation lines, or exceed 0 when implementation lines equal 0, unless docs/ENGINEERING_LOG.md holds an active DEVIATION entry naming B12 in its What or Why, in which case it MUST pass and print the ratio as a warning. In Stages 5a, 5b, and 6a, where the ratio is audited or rises temporarily while code findings precede test findings, it MUST print the ratio as a warning and never fail.</statement>
<verification>
<criterion>Given a repository with 100 implementation lines and 40 test lines and no B12 DEVIATION entry, when the gatekeeper runs, then it exits non-zero and reports rule B12 with the computed percentage.</criterion>
<criterion>Given a repository with 100 implementation lines, 30 test lines, and a 500-line JSON fixture or lockfile, when the gatekeeper runs, then non-code assets are ignored and the ratio check exits 0.</criterion>
<criterion>Given a repository with 0 implementation lines and 0 test lines, when the gatekeeper runs, then it exits 0 without a division-by-zero error; with 0 implementation lines and 10 test lines and no B12 DEVIATION entry, it exits non-zero and reports rule B12.</criterion>
<criterion>Given a repository exceeding the 35% ratio whose log holds an active DEVIATION entry naming B12, when the gatekeeper runs, then the ratio check exits 0 and prints the ratio as a warning.</criterion>
<criterion>Given a repository with 100 implementation lines and 40 test lines and no B12 DEVIATION entry, when the gatekeeper runs in Stage 5a, 5b, or 6a, or the pre-commit hook runs while one of those stages is armed, then the ratio check exits 0 and prints the ratio as a warning.</criterion>
<criterion>Given tests/App.Tests/RebuildTests.cs, src/__tests__/parse.js, and src/App/Pages/Lore.razor, when the gatekeeper classifies files, then the first two count as test lines and the third as implementation lines.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="user" status="active">
<title>Disk-backed work resolver, stage arming, and hard-stop session handoff</title>
<statement>The harness MUST resolve the next work unit and its prompt path from repository artifacts as DC-06 defines, distinguish IDLE from armed stages so conversational turns are not treated as work-unit runs, and set a persisted HANDOFF_REQUIRED lock in .harness/state.json (cleared only by new-session on fresh session start or /clear, never on resume or compaction) after every 3 completed Stage 4 slices (BD10), before entering Stage 5a, 5b, 6a, or 6b from a session that ran another stage, and when every approved ID of a 5b or 6b batch is applied or blocked and docs/ENGINEERING_LOG.md has no uncommitted changes. The next command MUST be read-only; check records the 3-slice and batch-end locks, and start records the cross-stage lock. HANDOFF_REQUIRED and APPROVAL_REQUIRED MUST block only start and next (exit 2), so check and commit still run on finished work.</statement>
<verification>
<criterion>Given a slice with an active SLICE or SPIKE entry tracing its S-ID in docs/ENGINEERING_LOG.md, when the work resolver runs, then it skips that slice and outputs the first incomplete slice in docs/KICKOFF/PLAN.md table order whose Depends are all complete, with the path 04-build.md in the prompt directory.</criterion>
<criterion>Given a Stage 4 session with 2 completed slices, when check passes on a third slice that gains its active SLICE entry, then check records HANDOFF_REQUIRED; when start or next then runs in the same session, it exits with pause code 2, leaves .harness/state.json unchanged, and instructs the user to /clear or start a new session.</criterion>
<criterion>Given a HANDOFF_REQUIRED lock, when new-session runs, then the lock clears, the session slice counter resets to 0, and work resumes cleanly; when the session-start binding fires for a resumed or compacted session, the lock remains.</criterion>
<criterion>Given a completed Stage 4 build, when Stage 5a is requested from the same session, then the harness blocks with exit code 2 until a fresh session is started.</criterion>
<criterion>Given Stage 5b with approved IDs T-001, T-012, and TT-007, where git log holds commits whose subjects are "trim: T-001 drop wrapper" and "trim: T-012 drop checks" and TRIM-REPORT.md shows TT-007 "Tied to: T-012", when check runs while docs/ENGINEERING_LOG.md has uncommitted entries, then it treats all three as applied and leaves status READY; when check runs after the "trim: log L-xxx to L-yyy" commit lands, it records HANDOFF_REQUIRED.</criterion>
<criterion>Given Stage 4 with HANDOFF_REQUIRED set after a third slice whose changes are still uncommitted, when check runs and the developer or the commit command commits the slice, then both succeed; when start or next runs, it exits 2.</criterion>
<criterion>Given Stage 6b with approved FU-001 and FU-002 and a commit "followup: FU-001 route to 2a", when the work resolver runs, then it treats FU-001 as applied and outputs FU-002.</criterion>
<criterion>Given Stage 5b with approved T-003 unapplied and a clean working tree, when next runs twice, then both calls output T-003 and .harness/state.json is unchanged.</criterion>
<criterion>Given Stage 5b after the agent reverted T-003 under TE7, when the agent runs block T-003 -m "R005_ExactMatch failed" on a working tree clean outside the DC-05 preflight exemptions, then blocked_ids holds T-003 with that reason, status.log gains a line naming T-003 and the reason, and next outputs the following approved ID; with uncommitted changes outside the exemptions, or for an ID not in approved_ids, block exits 1 and state is unchanged.</criterion>
<criterion>Given Stage 5b with approved T-001 and a commit "trim: T-001 drop wrapper" that touches only a sibling project folder, when the work resolver runs, then T-001 is not applied and next outputs T-001.</criterion>
<criterion>Given a session that ran Stage 4, when the agent's shell tool runs start 5a in that same session with no session ID on the command, then start exits 2 and records HANDOFF_REQUIRED.</criterion>
<criterion>Given a docs/KICKOFF/PLAN.md row marked "Withdrawn (L-010)" with no SLICE entry, when next runs, then it skips that slice and outputs the next incomplete one.</criterion>
<criterion>Given status IDLE, when next runs, then it prints IDLE, exits 0, and leaves .harness/state.json unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="user" status="active">
<title>Disk-backed 3-strike circuit breaker</title>
<statement>The harness MUST track consecutive failed checks per (stage, target_id) in .harness/state.json, reset the count on a passing check or a target_id change, add no strike when status is IDLE or tree_fingerprint (DC-02) is unchanged since the previous check, and halt with exit code 2 in status ESCALATED on the 3rd consecutive failure until cleared by a human-only command (R-009).</statement>
<verification>
<criterion>Given a fixture repository that fails the gatekeeper on 3 consecutive checks with working-tree edits for the same slice, when the 3rd check fails, then .harness/state.json transitions to ESCALATED, the command exits with code 2, prints an escalation summary naming the slice and last failure, and blocks a 4th attempt until reset.</criterion>
<criterion>Given a repo in IDLE status, or an armed turn whose tree_fingerprint is unchanged since the previous check (e.g., a conversational Q&amp;A turn), when the stop check runs, then consecutive_failures does not increment.</criterion>
<criterion>Given a passing check on attempt 2 for a slice with 1 prior failure, or a check whose target_id changes from S-004 to S-005 after 2 failures, when the check runs, then consecutive_failures resets to 0.</criterion>
<criterion>Given a stored tree_fingerprint, when the next check runs after edits only in a sibling project folder, then tree_fingerprint is unchanged.</criterion>
<criterion>Given a failing check on a tree whose changes are untracked files, when one of those files is edited and the next check fails, then tree_fingerprint differs from the previous check and consecutive_failures increments.</criterion>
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
<criterion>Given a passing check and a dirty file in a sibling project folder, when commit -m with a message and --auto runs, then the commit holds only this project's paths and the sibling file stays dirty.</criterion>
<criterion>Given an agent shell command that the harness cannot parse, such as one with an unclosed quote, when the runtime shell hook intercepts it, then it blocks execution non-zero.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="user" status="active">
<title>Inner-loop agent runtime bindings without prompt duplication</title>
<statement>The harness MUST provide ready-to-use Claude Code runtime bindings (Antigravity bindings are out of scope for this folder) that invoke the deterministic CLI without duplicating prompt text from the prompt directory, check DC-05 write boundaries before file-edit tools execute, and translate internal CLI exit codes (DC-01) so gate failures feed rule IDs back for in-turn fixes while pause states (HANDOFF_REQUIRED, APPROVAL_REQUIRED, ESCALATED) or unchanged-fingerprint failures stop the agent and return control to the developer.</statement>
<verification>
<criterion>Given the harness folder, when inspecting all code and config files, then no verbatim prompt blocks from the prompt directory are duplicated inside the harness.</criterion>
<criterion>Given the provided agent hook or workflow config, when triggered against a failing fixture repo, then it invokes the gatekeeper command and returns a blocking status with rule IDs.</criterion>
<criterion>Given a check that fails with strike 1 of 3 on a changed working tree, when the end-of-turn binding runs, then the agent receives the rule IDs as feedback and continues working.</criterion>
<criterion>Given status ESCALATED, HANDOFF_REQUIRED, or APPROVAL_REQUIRED, or a failing check whose tree_fingerprint is unchanged since the previous check, when the end-of-turn binding runs, then the agent gets no further turn and the developer sees the state, target ID, and failure or pause reason.</criterion>
<criterion>Given Stage 4, when the agent's file-edit tool targets SPEC.md, then the pre-edit binding blocks the edit before it runs and names the protected file.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="should" source="user" status="active">
<title>Mobile-readable run status digest</title>
<statement>The harness SHOULD append a concise, single-line structured summary to .harness/status.log on every completed slice or finding, blocked finding, handoff pause, approval pause, or circuit-breaker escalation so a developer checking in from mobile Remote Control can inspect progress without reading raw logs.</statement>
<verification>
<criterion>Given a completed slice, blocked finding, handoff pause, approval pause, or circuit-breaker escalation, when the gatekeeper, resolver, or commit command finishes, then .harness/status.log contains one new line with ISO timestamp, stage, target ID, state or gate result, and commit hash or pause/escalation/blocked reason.</criterion>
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

<requirement id="R-010" priority="must" source="user" status="active">
<title>Clean-tree preflight</title>
<statement>The start command MUST refuse to arm a Stage 4, 5b, or 6b work unit, exiting 1 with no edits and no change to status, when the working tree has tracked or untracked non-ignored changes outside the DC-05 preflight exemptions.</statement>
<verification>
<criterion>Given a dirty source file prior to starting a Stage 4, 5b, or 6b work unit, when start runs, then it makes no edits, leaves status unchanged (not ESCALATED), and exits 1 with a clear dirty-tree error.</criterion>
<criterion>Given uncommitted edits only in docs/trim/ and docs/ENGINEERING_LOG.md during Stage 5b, or only in docs/followup/ and docs/ENGINEERING_LOG.md during Stage 6b, when start or item preflight runs, then it passes.</criterion>
<criterion>Given a clean project folder and a dirty file in a sibling project folder, when start runs for Stage 4, 5b, or 6b, then preflight passes.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="user" status="active">
<title>Review approval pause</title>
<statement>The harness MUST set APPROVAL_REQUIRED and exit 2 when a Stage 5a or 6a review gate passes, keep Stage 5b or 6b blocked until the developer approves finding IDs that exist in the review's report, and return status to IDLE when a close-out commit lands.</statement>
<verification>
<criterion>Given Stage 5a where docs/trim/TRIM-REPORT.md has a "Gate report" section, or Stage 6a where docs/followup/FOLLOWUP-PLAN.md has one, when the check passes, then the harness sets APPROVAL_REQUIRED and exits 2; while the report lacks that section (for example, 5a stopped after writing REQUIREMENTS-DERIVED.md), status stays READY.</criterion>
<criterion>Given APPROVAL_REQUIRED, when Stage 5b or 6b start runs before approve, then it exits 2; passing an ID absent from the report headings (e.g., T-099 or FU-099) to approve exits non-zero naming the ID with state unchanged.</criterion>
<criterion>Given status APPROVAL_REQUIRED in Stage 5a or 6a, or HANDOFF_REQUIRED or READY in Stage 5b or 6b, when the developer runs approve --close-out, then close_out becomes true, status becomes READY for the active stage, and the stage's close-out paths pass DC-05.</criterion>
<criterion>Given close_out recorded in state, when HEAD gains a commit whose subject is "trim: close-out" or "followup: close-out", then the next check sets status to IDLE and clears close_out and approved_ids.</criterion>
<criterion>Given Stage 5a or 6a where approve has recorded approved_ids and the report still has its Gate report section, when check passes, then status stays READY and no further pause is set.</criterion>
<criterion>Given recorded approved_ids from an earlier batch, when start 5a or 6a arms a new review, then approved_ids is empty and the review pauses for approval again when its Gate report section appears.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="must" source="user" status="active">
<title>Read-only review passes run no tests</title>
<statement>The check command MUST NOT execute the project test command during Stage 5a or 6a review passes (TR1, FR1), and MUST execute it when close_out is recorded for those stages.</statement>
<verification>
<criterion>Given Stage 5a or 6a with close_out false and a test command recorded by install, when check runs, then the test command does not run; with close_out true, it runs.</criterion>
</verification>
</requirement>
</requirements>

<data_contracts>
<contract id="DC-01">Harness CLI contract: deterministic subcommands: install --test-cmd &lt;cmd&gt; (record the test command in state, ensure .harness/ in .git/info/exclude and write the pre-commit hook without overwriting an existing one), start &lt;stage&gt; (preflight dirty-tree/prerequisite check and arm stage; arming 5a or 6a clears approved_ids), next (read-only; resolve next work unit and prompt path), block &lt;id&gt; -m &lt;reason&gt; (agent-callable; record a reverted 5b/6b finding as blocked, refused unless the ID is approved and the working tree is clean outside the DC-05 preflight exemptions), check (run active-stage gates and the recorded test command and update state/strikes, including the HANDOFF_REQUIRED, APPROVAL_REQUIRED, ESCALATED, and IDLE transitions that follow from repository state), check --pre-commit (read-only; run the gates and recorded test command of each armed project that the staged paths reach, writing no state), commit -m &lt;message&gt; [--auto] (enforce propose vs. auto-commit boundary), approve &lt;id...&gt; (human-only; record approved 5b/6b IDs and clear APPROVAL_REQUIRED) or approve --close-out (human-only; valid from APPROVAL_REQUIRED in 5a/6a and from HANDOFF_REQUIRED or READY in 5b/6b; sets close_out true and status READY), new-session (human-only; clear HANDOFF_REQUIRED and reset session slice counter), and reset (human-only; clear ESCALATED or return to IDLE). Accepts stage selector (4, 5a, 5b, 6a, 6b), target project folder (default: cwd), which may sit below the git top level, with every git query and commit limited to it, and prompt directory path (default: prompts/; every prompt file this spec names is read from it); no subcommand takes a session ID, because the runtime's SessionStart binding records it in state. Exits 0 on pass/allow, 1 on gate/environment error (human-readable rule IDs on stderr), and 2 on hard-stop human pause (HANDOFF_REQUIRED, APPROVAL_REQUIRED, or ESCALATED); these codes are internal and translated by runtime bindings (R-007).</contract>
<contract id="DC-02">Persisted state contract: .harness/state.json and .harness/status.log live in .harness/, which the harness MUST ensure is listed in .git/info/exclude (local-only, never mutating tracked .gitignore) and exempt from R-001, R-003, and R-010 checks. state.json stores at minimum: active_stage, target_id, session_id, slices_in_session, consecutive_failures, tree_fingerprint (hash of git status --porcelain output, git diff output, and the contents of every untracked non-ignored file in the project at the last check), approved_ids, blocked_ids (each with its reason), close_out (boolean), test_cmd (the install test command, empty for none), status (IDLE | READY | HANDOFF_REQUIRED | APPROVAL_REQUIRED | ESCALATED), and last_error.</contract>
<contract id="DC-03">Prompt reference contract: the prompt directory is read-only and referenced by relative or configured path; harness artifacts never mutate files inside it.</contract>
<contract id="DC-04">Log parsing contract: an entry starts at a line matching "## L-NNN title"; blank lines between heading and fields are allowed; each field is one "Name: value" line. Valid Stage, Type, and Basis values are read at run time from the matching {a, b, or c} line in the entry_schema of engineering-log-standard.md in the prompt directory; if a line cannot be parsed, the check exits 1 naming that line. Status is "open", "accepted", or "rejected" for PROPOSAL and "active" or "superseded by L-NNN" for every other type. Rule 6 placeholders are an empty value, TBD, TODO, N/A, none, a lone dash, an ellipsis, or text in braces. Rule 7 counts sentences after removing backtick code spans, ending a sentence at . ! or ? followed by whitespace and an uppercase letter, digit, quote, backtick, or opening parenthesis, or by the end of the field. Rule 9 trace IDs match (R|RD|D|SP|S|L)-NNN as whole words and resolve against id attributes in SPEC.md (or RD-NNN rows in docs/trim/REQUIREMENTS-DERIVED.md when SPEC.md is absent), "### D-NNN" and "### SP-NNN" headings in docs/KICKOFF/DESIGN.md, the first table column or "## S-NNN" headings in docs/KICKOFF/PLAN.md, and the log's own headings; when the log's first entry is Type CLOSE, it may carry "Traces: none". Rule 8 compares each entry, by L-ID, with git show HEAD:docs/ENGINEERING_LOG.md, ignoring the Status line; an entry absent at HEAD is new, and an entry present at HEAD but missing now is a violation. When docs/ENGINEERING_LOG.md does not exist in an armed stage, the check reports rule 1 naming that file as not found.</contract>
<contract id="DC-05">Write-boundary table (.harness/ always exempt; the prompt directory, docs/KICKOFF/BRAINSTORM.md, and docs/KICKOFF/HANDOFF.md protected in every stage). Stage 4: any path except SPEC.md; docs/KICKOFF/DESIGN.md and docs/KICKOFF/PLAN.md only when docs/ENGINEERING_LOG.md gains a PLAN_CHANGE, DEVIATION, or SPIKE entry since HEAD. Stage 5a: docs/trim/ only (TR1); with close_out true, also docs/ENGINEERING_LOG.md, docs/CLOSE-OUT.md, and README.md. Stage 5b: any path except SPEC.md, docs/KICKOFF/DESIGN.md, and docs/KICKOFF/PLAN.md. Stage 6a: docs/followup/ only (FR1); with close_out true, also docs/ENGINEERING_LOG.md and docs/CLOSE-OUT.md. Stage 6b: any path not protected. Preflight exemptions (R-010, and the clean-tree test in DC-06): .harness/ always; docs/trim/ and docs/ENGINEERING_LOG.md in Stage 5b; docs/followup/ and docs/ENGINEERING_LOG.md in Stage 6b.</contract>
<contract id="DC-06">Work-unit resolution contract. Stage 4: a slice is complete when docs/ENGINEERING_LOG.md holds an active SLICE or SPIKE entry whose Traces include its S-ID; a slice whose docs/KICKOFF/PLAN.md table row is marked "Withdrawn" is skipped and counts as complete for Depends; the next unit is the first incomplete slice in docs/KICKOFF/PLAN.md table order whose Depends are all complete; prompt 04-build.md. Stage 5a: one review unit; prompt 05a-trim-review.md. Stage 6a: one review unit; prompt 06a-followup-review.md. Stage 5b (prompt 05b-trim-execute.md) and Stage 6b (prompt 06b-followup-execute.md): the units are approved_ids that are neither applied nor blocked, in report order. An ID is applied when git log holds a commit whose subject starts with "trim:" (5b) or "followup:" (6b) and contains the ID as a whole word, or, for a TT finding, when the T-ID named on its "Tied to:" line is applied. An ID is blocked when the block command recorded it. next derives the current target from these rules on every call and writes no state; under status IDLE it prints IDLE and exits 0. Finding IDs (T-NNN, TT-NNN, TC-NNN, FU-NNN) exist when a "### ID" heading appears in docs/trim/TRIM-REPORT.md or docs/followup/FOLLOWUP-PLAN.md; the prompts never reuse an ID across reports, so all of git history is searched.</contract>
<contract id="DC-07">B12 line-count contract: recognized source extensions are a constant list in the harness, including .py, .js, .ts, .cs, .razor, .java, .go, .rs, and .sh. A file is a test when any directory in its path is named tests, test, or __tests__, or ends in .Tests or .Test, or when its file name matches one of these globs: test_*, *_test.*, *Tests.*, *Test.*, *.spec.*, *.test.*. Excluded: vendored and build output (node_modules, vendor, bin, obj, dist, build, target), .git, .harness, docs, the harness's own directory, lockfiles, and non-code assets.</contract>
</data_contracts>

<non_goals>
<item>Automating Stages 1a through 3: kickoff, requirements, and design remain human-interactive conversations.</item>
<item>Outer-loop headless CLI orchestration or autonomous subagent spawning: session isolation is enforced via hard-stop handoffs (/clear or new session) inside the active Remote Control runtime.</item>
<item>Web UI, dashboard server, or third-party notification SaaS: mobile control uses native Claude Code Remote Control.</item>
<item>Multi-repo orchestration or parallel git worktree scheduling: out of scope for this version.</item>
<item>Modifying or re-assembling the pipeline prompts: tools/assemble.py owns prompt maintenance.</item>
<item>Resisting deliberate evasion by the agent: the commit and command guards stop drift and accidental bypasses, not an agent working to defeat them; the agent-callable block command is trusted the same way the 05b and 06b templates trust the agent to mark BLOCKED, and every use is visible in status.log.</item>
<item>Approval selectors such as "all Low risk", test classes, "all doc", or per-item overrides: the developer expands them to explicit IDs for approve, and a deferred item is simply not approved.</item>
<item>Antigravity runtime bindings: this folder targets Claude Code; gemini/ builds its own.</item>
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
<constraint basis="given" area="working">Zero prompt duplication: the prompt directory is the single source of truth and must not be modified.</constraint>
<constraint basis="given" area="technical">Standard library only (rule B8): prefer Python 3 stdlib and/or POSIX shell with zero third-party runtime dependencies.</constraint>
<constraint basis="given" area="technical">Anti-bloat and readability: the harness itself must obey T1, baseline@3 (B1-B13), and readability@1 (CL1-CL6), including the 35% test-to-implementation line cap.</constraint>
<constraint basis="given" area="working">SPEC.md and other XML artifacts are excluded from Markdown auto-formatters (for example, listed in .prettierignore), because formatting rewrites underscores and breaks the XML.</constraint>
<constraint basis="given" area="environment">The target is a project folder that may sit below the git top level of a shared monorepo; another agent may edit and commit concurrently in sibling project folders.</constraint>
<constraint basis="chosen" area="environment">Runs locally inside an active Claude Code session alongside git and Python 3.</constraint>
<constraint basis="observed" area="technical">Claude Code hooks: exit code 2 feeds stderr back to the agent (on Stop, the agent takes another turn); a JSON reply with continue set to false at exit 0 stops the agent and shows stopReason to the developer; JSON is read only at exit 0.</constraint>
<constraint basis="observed" area="technical">The chuck-norris-vs-the-world log uses Stage "followup" (L-054 to L-067), written by an earlier Stage 6 prompt; the current 06a and 06b templates log stages build, design, and close, so the fixture is an intended rule 3 failure, not a standard gap.</constraint>
<constraint basis="observed" area="technical">The 05b and 06b templates name one finding per commit ("trim: T-00X", "followup: FU-00X"), but a code finding's orphan tests ship in its commit, and the fixture log (L-027) shows T-012 and TT-007 applied in one commit.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Projects supply their test command through install --test-cmd, or skip test execution at T0.</assumption>
<assumption status="confirmed">docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, docs/trim/TRIM-REPORT.md, and docs/followup/FOLLOWUP-PLAN.md follow the schemas in 03-design-planner.md, kernel.md, and engineering-log-standard.md; verified against the chuck-norris-vs-the-world fixture and the 04, 05a, 05b, 06a, and 06b templates on 2026-12-09.</assumption>
<assumption status="confirmed">In propose mode the developer commits with the agent's proposed message unchanged, so commit subjects carry the stage prefix and finding ID that DC-06 reads.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Lint rule 10 cannot be checked because PLAN.md has no completion marker. Reword it in engineering-log-standard.md (for example, "every S-ID in a SLICE entry's Traces names a slice in PLAN.md") or remove it.</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008">Initial T1 specification for the Antigravity vs. Claude Code harness bake-off.</entry>
<entry version="0.2" date="2026-12-09" r_ids="R-001, R-003, R-004, R-005, R-006, R-007, R-008">Pivoted from outer-loop CLI wrapper to inner-loop hook/workflow harness with persisted .harness/state.json, Option B hard-stop session handoffs (/clear or new session), and git pre-commit / --no-verify bypass guards.</entry>
<entry version="0.3" date="2026-12-09" r_ids="R-001, R-003, R-004, R-005">Added IDLE/armed state, start and approve CLI subcommands, tracked+untracked git checks with .git/info/exclude self-registration, and B12 code/test file classification with zero-source handling.</entry>
<entry version="0.4" date="2026-12-09" r_ids="R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-009">Separated internal CLI exit codes from runtime hook translation; added DC-04 through DC-07 (log parsing, per-stage write boundaries, work resolution, B12 line counting); added tree_fingerprint, target-change strike reset, logged B12 DEVIATION, fresh-start-only session unlock, hardened commit guards, and R-009 human-only commands.</entry>
<entry version="0.5" date="2026-12-09" r_ids="R-001, R-002, R-004, R-005">Reconciled v0.4 against Stage 5a/5b/6a/6b templates: restricted non-close-out 5a/6a write boundaries to docs/trim/ and docs/followup/ and skipped --test-cmd during read-only review passes (TR1, FR1); exempted docs/trim/ or docs/followup/ plus docs/ENGINEERING_LOG.md from 5b/6b preflight dirty-tree checks; changed 5b/6b applied-ID resolution in DC-06 to git log commit prefixes (trim: / followup:) so spec and route_to_2a items complete cleanly; stopped dirty-tree start failures from locking into ESCALATED; scoped the golden log fixture under read-only fixtures/ and added RD-NNN / standalone L-001 trace support.</entry>
<entry version="0.6" date="2026-12-09" r_ids="R-001, R-002, R-003, R-004, R-005, R-008, R-010, R-011, R-012">Repaired XML and DC-07 globs damaged by a Markdown formatter and added a formatter-exclusion constraint; split R-005 into R-005 (strikes), R-010 (clean-tree preflight), R-011 (review approval pause, report Gate report section as the review gate, IDLE on close-out commit), and R-012 (no tests in review passes); matched applied IDs as whole words in trim:/followup: subjects and through TT "Tied to:" lines; defined blocked findings through attempted_ids and blocked_ids so batches end, replacing the open "blocked/stop condition" question; allowed Stage 4 DESIGN.md edits with a SPIKE entry (BD7); required SPEC.md and DESIGN.md in the golden fixture; read every prompt file from the prompt directory; defined "standalone close-out" as a first entry of Type CLOSE; withdrew the log_standard@3 question, since the current 06a/06b templates log no "followup" stage.</entry>
<entry version="0.7" date="2026-12-09" r_ids="R-003, R-004, R-008, R-011">Fixed three deadlocks and a lifecycle gap found in review: B12 fails only in Stages 4 and 6b and warns in 5a, 5b, and 6a, where the ratio is audited or rises while code findings precede test findings; next is read-only and an agent-callable block command with a clean-tree precondition replaces attempted_ids, so repeated next calls cannot skip an approved finding and status.log gets the real blocked reason; batch-end HANDOFF_REQUIRED waits for the batch log commit, and handoff and approval pauses block only start and next so finished work can still be committed; approve --close-out is valid after a 5b or 6b batch.</entry>
<entry version="0.8" date="2026-12-09" r_ids="R-004">Resolved a contradiction between a read-only next and criteria that had the resolver record HANDOFF_REQUIRED: check now records the 3-slice and batch-end locks and start records the cross-stage lock, while next and start exit 2 under a pause and leave state unchanged.</entry>
<entry version="0.9" date="2026-12-09" r_ids="R-001, R-004, R-005, R-006, R-007, R-010, R-012">Scoped the harness to one project folder inside a shared monorepo where another agent may work in sibling folders: DC-01 limits every git query and commit to the project folder and adds check --pre-commit; added sibling-isolation criteria to R-001, R-004, R-005, R-006, and R-010, and a same-session cross-stage criterion to R-004 for agent shell calls that carry no session ID. R-007 now targets Claude Code bindings only, with Antigravity a non_goal for this folder. The test command is recorded by install in state (DC-01, DC-02), so R-012 no longer names a --test-cmd flag on check.</entry>
<entry version="0.10" date="2026-12-09" r_ids="R-004">DC-06 Stage 4 now skips a slice whose PLAN.md table row is marked "Withdrawn" and counts it as complete for Depends; added an R-004 criterion for a withdrawn row with no SLICE entry.</entry>
<entry version="0.11" date="2026-12-09" r_ids="R-002, R-004, R-005, R-006">Wrote four accepted build proposals into the spec: a missing docs/ENGINEERING_LOG.md is a rule 1 violation (R-002, DC-04); next under IDLE prints IDLE and exits 0 (R-004, DC-06); tree_fingerprint also hashes untracked file contents, so edits to new files count as changed work (R-005, DC-02); and the shell hook blocks a command it cannot parse (R-006). Also removed leftovers that contradicted 0.9 and the SP-001 result: Antigravity mentions in the goal, actors, a non_goal, and a constraint; the open Antigravity assumption; the answered human-channel open question; and the optional session ID in DC-01, which D-010 replaced with the SessionStart write.</entry>
<entry version="0.12" date="2026-12-09" r_ids="R-011">Approving findings no longer re-triggers the approval pause: while approved_ids is non-empty a passing review check stays READY, and arming 5a or 6a clears approved_ids so the next review pauses again.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-09">
<check n="1" result="pass">Goal, problem, success, and actors are concrete, observable, and aligned to inner-loop Remote Control usage.</check>
<check n="2" result="pass">Tier T1 is locked with no deviations and excludes custom config systems per tiers@1.</check>
<check n="3" result="fixed">R-005 was split into R-005, R-010, R-011, and R-012 so each new requirement states one behavior; R-004, R-006, and R-007 still bundle related behaviors under one title.</check>
<check n="4" result="fixed">DC-01 through DC-07 were re-checked against the 04, 05a, 05b, 06a, and 06b execution loops; B12 stage scoping, read-only next with an explicit block command, log-commit-gated batch handoff, and close-out after 5b/6b remove the deadlocks found in v0.6.</check>
<check n="5" result="pass">Non-goals carry one-line reasons and exclude Stages 1a-3, outer-loop orchestration, web UIs, prompt mutation, adversarial evasion, approval selectors and overrides, and config files.</check>
<check n="6" result="pass">Isolation (including read-only fixtures/), stdlib-only (B8), T1/baseline@3/readability@1, formatter exclusion, and observed runtime and template constraints are recorded.</check>
<check n="7" result="pass">Artifact schemas, test-command flags, and propose-mode commit subjects are confirmed; the Claude Code hook semantics are recorded as an observed constraint.</check>
<check n="8" result="pass">No speculative features are included as Must requirements.</check>
<check n="9" result="pass">One open question remains: lint rule 10 wording (blocks nothing). The human-only command channel was answered by SP-001.</check>
<summary>SPEC v0.12 is the lock for the Claude Code half of the inner-loop harness bake-off. Each gate is scoped to the stages where it can be met: B12 blocks only where tests are written (4, 6b), write boundaries follow TR1 and FR1, and review passes run no tests. Batch work resolves from git history: an ID is applied by a whole-word trim: or followup: commit or a tied T finding, and blocked only through the agent's explicit block command after a revert, so next stays read-only, check alone records the batch-end lock, and every batch ends after its log commit. Pauses block only new work, never committing finished work, and close-out is reachable from every review and execute stage. Deferred: the lint rule 10 wording.</summary>
</gate_report>
</requirements_spec>
