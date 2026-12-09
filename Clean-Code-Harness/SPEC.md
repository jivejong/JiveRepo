<requirements_spec source="user_chat" version="0.1" project="clean_code_harness">
<goal>
<idea>A lightweight, deterministic local harness that drives Stages 4 through 6 of the clean-code prompt pipeline while enforcing anti-bloat, log-integrity, and session-isolation gates in code.</idea>
<problem>Prompt-only self-checks drift over long autonomous coding runs and require manual babysitting; engineers running Claude Code or Antigravity over mobile Remote Control need deterministic gates that block bad output locally and escalate only real decisions.</problem>
<success>Both pass and fail paths for log linting, write boundaries, test-ratio caps, fresh-session rotation, and the 3-strike circuit breaker are proven by observable tests on a fixture git repository, with zero prompt text duplicated from prompts/.</success>
<actors>
<actor>Developer (local terminal or mobile via Claude Code / Antigravity Remote Control)</actor>
<actor>Coding agent runtime (Claude Code CLI / Antigravity agy CLI)</actor>
</actors>
</goal>

<tier visibility="private">T1; tier rules apply by reference. <deviation>none</deviation></tier>

<requirements>
<requirement id="R-001" priority="must" source="user" status="active">
<title>Stage write-boundary enforcement</title>
<statement>The gatekeeper MUST fail non-zero when uncommitted changes violate the active stage's file write boundaries (Stage 4: SPEC.md and docs/KICKOFF/BRAINSTORM.md untouched; Stage 5a: only docs/trim/ modified; Stage 6a: only docs/followup/ modified).</statement>
<verification>
<criterion>Given a git repository in Stage 5a with a modified source file outside docs/trim/, when the gatekeeper runs for stage 5a, then it exits non-zero and prints the violating path and rule TR1.</criterion>
<criterion>Given a git repository in Stage 4 with a modified SPEC.md or docs/KICKOFF/BRAINSTORM.md, when the gatekeeper runs for stage 4, then it exits non-zero and names the protected file.</criterion>
<criterion>Given a git repository in Stage 6a with changes only inside docs/followup/, when the gatekeeper runs for stage 6a, then the write-boundary check passes.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="user" status="active">
<title>Deterministic engineering log lint</title>
<statement>The gatekeeper MUST validate docs/ENGINEERING_LOG.md against all 10 lint rules in prompts/engineering-log-standard.md and exit non-zero on any violation.</statement>
<verification>
<criterion>Given an engineering log with a missing header line, skipped or repeated L-ID, invalid Stage/Type/Basis/Status, non-ISO or regressive date, SPECULATIVE basis on a non-PROPOSAL, empty/placeholder Evidence, a field exceeding two sentences, or an unresolved Trace ID, when the gatekeeper runs, then it exits non-zero and reports each rule number and offending L-ID.</criterion>
<criterion>Given an engineering log where a past entry committed at git HEAD was edited in any field other than Status, when the gatekeeper runs, then it exits non-zero and reports rule 8 with the altered L-ID.</criterion>
<criterion>Given a valid engineering log whose entries satisfy all 10 lint rules, when the gatekeeper runs, then the log check exits 0.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="user" status="active">
<title>B12 test-to-implementation ratio gate</title>
<statement>The gatekeeper MUST measure non-empty source lines and test lines (skipping vendored, build, git, docs, and harness directories) and exit non-zero when test lines exceed 35% of implementation lines unless an explicit override flag is passed.</statement>
<verification>
<criterion>Given a repository with 100 implementation lines and 40 test lines, when the gatekeeper runs without an override, then it exits non-zero and reports rule B12 with the computed percentage.</criterion>
<criterion>Given a repository with 100 implementation lines and 30 test lines, when the gatekeeper runs, then the ratio check exits 0.</criterion>
<criterion>Given a repository exceeding 35% test ratio, when the gatekeeper runs with its documented deviation override flag, then the ratio check is skipped and exits 0.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="user" status="active">
<title>Disk-backed stage runner and fresh-session isolation</title>
<statement>The harness runner MUST determine the next work unit from repository artifacts (PLAN.md, docs/ENGINEERING_LOG.md, docs/trim/TRIM-REPORT.md, docs/followup/FOLLOWUP-PLAN.md), invoke the coding agent using the verbatim prompt file in prompts/, rotate to a fresh session after every 3 completed slices in Stage 4 (BD10), and launch Stage 5a and Stage 6a in isolated fresh sessions.</statement>
<verification>
<criterion>Given a PLAN.md with 4 undone slices and a mock agent executable, when Stage 4 runs, then the runner invokes a fresh session after slice 3 instead of continuing the same session.</criterion>
<criterion>Given a completed Stage 4 build, when Stage 5a is invoked, then the runner starts a brand-new session reading prompts/05a-trim-review.md with no Stage 4 chat context carried over.</criterion>
<criterion>Given an already-completed slice recorded as an active SLICE entry in docs/ENGINEERING_LOG.md, when Stage 4 resumes, then the runner skips completed slices and starts at the next undone slice.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="user" status="active">
<title>3-strike circuit breaker and escalation pause</title>
<statement>The harness runner MUST halt autonomous execution and exit with a distinct escalation status and summary whenever a slice or item fails gates or tests 3 consecutive times, encounters a dirty working tree at start, hits a blocked/stop condition, or reaches a human approval gate (5a TRIM-REPORT.md or 6a FOLLOWUP-PLAN.md).</statement>
<verification>
<criterion>Given a mock agent whose output fails the gatekeeper on every attempt, when the runner executes a slice, then it retries at most 2 additional times (3 total attempts), halts on the 3rd failure, and prints an escalation summary naming the slice and last failure.</criterion>
<criterion>Given a dirty git working tree prior to starting Stage 4, 5b, or 6b, when the runner starts, then it makes no edits and exits non-zero with a clear dirty-tree error.</criterion>
<criterion>Given Stage 5a completing docs/trim/TRIM-REPORT.md, when the runner finishes the review pass, then it stops and waits for user-approved finding IDs rather than automatically starting Stage 5b.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="user" status="active">
<title>Safe commit boundary</title>
<statement>The harness MUST never create a git commit when the project test suite or deterministic gatekeeper exits non-zero, and MUST default to propose-only mode unless auto-commit is explicitly enabled by flag or config.</statement>
<verification>
<criterion>Given a slice whose gatekeeper or test command exits non-zero, when the runner completes the turn, then git HEAD remains unchanged.</criterion>
<criterion>Given a passing slice with default settings (propose mode), when the runner completes the turn, then changes remain uncommitted and the proposed commit message is printed.</criterion>
<criterion>Given a passing slice with auto-commit explicitly enabled, when the runner completes the turn, then the harness commits the changes using the slice's commit message.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="user" status="active">
<title>Agent runtime bindings without prompt duplication</title>
<statement>The harness MUST provide ready-to-use configuration or hook bindings for its target agent runtime (Claude Code hooks/CLI or Antigravity workflows/CLI) that execute the deterministic gatekeeper and reference prompt files in prompts/ by path without copying prompt text.</statement>
<verification>
<criterion>Given the harness folder, when inspecting all code and config files, then no verbatim prompt blocks from prompts/ are duplicated inside the harness.</criterion>
<criterion>Given the provided agent hook or workflow config, when triggered against a failing fixture repo, then it invokes the gatekeeper command and returns non-zero.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="should" source="user" status="active">
<title>Mobile-readable run status digest</title>
<statement>The harness SHOULD append a concise, single-line structured summary per completed or escalated run to a local status file so a user checking in from mobile Remote Control can inspect progress without reading raw logs.</statement>
<verification>
<criterion>Given a completed slice or circuit-breaker escalation, when the runner exits, then the status file contains one new entry with timestamp, stage, target ID (slice or finding), gate result, and commit hash or escalation reason.</criterion>
</verification>
</requirement>
</requirements>

<data_contracts>
<contract id="DC-01">Gatekeeper CLI contract: accepts stage selector (4, 5a, 5b, 6a, 6b), target repo path (default: current working directory), and optional B12 ratio override flag; exits 0 on pass and non-zero on failure with human-readable rule IDs on stderr.</contract>
<contract id="DC-02">Runner exit codes: 0 = stage/batch completed cleanly; 1 = gate, environment, or runtime error; 2 = paused for human escalation (3-strike circuit breaker, approval gate, or blocked spec question).</contract>
<contract id="DC-03">Prompt reference contract: prompts/ is read-only and referenced by relative or configured path; harness artifacts never mutate files inside prompts/.</contract>
</data_contracts>

<non_goals>
<item>Automating Stages 1a through 3: kickoff, requirements, and design remain human-interactive conversations.</item>
<item>Web UI, dashboard server, or third-party notification SaaS: mobile control uses native Claude Code and Antigravity Remote Control.</item>
<item>Multi-repo orchestration or parallel git worktree scheduling: out of scope for v0.1.</item>
<item>Modifying or re-assembling the pipeline prompts: tools/assemble.py owns prompt maintenance.</item>
</non_goals>

<later>
<item priority="could">Cross-model stage routing (e.g., Claude Code for Stage 4 build and Antigravity for Stage 5a trim review) in one unified runner config.</item>
<item priority="later">Parallel git worktree execution for independent PLAN.md slices.</item>
</later>

<constraints>
<constraint basis="given" area="working">Isolation: Gemini/Antigravity writes exclusively inside gemini/; Claude Code writes exclusively inside claude/. Neither agent reads the sibling folder during build.</constraint>
<constraint basis="given" area="working">Zero prompt duplication: prompts/ is the single source of truth and must not be modified.</constraint>
<constraint basis="given" area="technical">Standard library only (rule B8): prefer Python 3 stdlib and/or POSIX shell with zero third-party runtime dependencies.</constraint>
<constraint basis="given" area="technical">Anti-bloat and readability: the harness itself must obey T1, baseline@3 (B1-B13), and readability@1 (CL1-CL6), including the 35% test-to-implementation line cap.</constraint>
<constraint basis="chosen" area="environment">Runs locally on the developer's workstation alongside git, Python 3, and the installed claude / agy CLIs.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="open">Both Claude Code CLI and Antigravity agy CLI can be invoked non-interactively with a prompt file path or stdin and a working directory; a mock agent script is used for deterministic unit/integration tests.</assumption>
<assumption status="open">Projects using the harness supply their own test command via CLI flag or AGENTS.md/config, or skip test execution at T0.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Should the merged final harness default to cross-model routing (one agent builds Stage 4, the other audits Stage 5a) once both prototypes are reviewed?</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008">Initial T1 specification for the Antigravity vs. Claude Code harness bake-off.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-08">
<check n="1" result="pass">Goal, problem, success, and actors are concrete and observable.</check>
<check n="2" result="pass">Tier T1 is locked with no deviations.</check>
<check n="3" result="pass">Every requirement R-001 through R-008 is solution-neutral and has Given/When/Then criteria.</check>
<check n="4" result="pass">Data contracts DC-01 through DC-03 define CLI, exit-code, and prompt-reference boundaries.</check>
<check n="5" result="pass">Non-goals explicitly exclude Stages 1a-3 automation, web UIs, and prompt mutation.</check>
<check n="6" result="pass">Isolation, stdlib-only (B8), and T1/baseline@3/readability@1 constraints are stated.</check>
<check n="7" result="pass">Open assumptions about CLI invocation and project test commands are recorded rather than guessed.</check>
<check n="8" result="pass">No speculative features are included as Must requirements.</check>
<check n="9" result="na">Single-shot draft for user review before bake-off launch.</check>
<summary>Defined a T1 specification (R-001 to R-008) for a stdlib-only local harness covering write boundaries, 10-rule engineering log linting, B12 test-ratio gating, 3-slice fresh-session rotation, 3-strike escalation, safe commit boundaries, and agent runtime bindings. Deferred cross-model routing and parallel worktrees to later.</summary>
</gate_report>
</requirements_spec>