# Working rules for clean_code_harness

## Lock

tier: T1
situation: greenfield
style: minimalist_surgeon
Apply the build prompt with this lock. The rules below sit on top of it.

## Sources of truth, in order

`SPEC.md` (`Gemini/SPEC.md`), then `docs/KICKOFF/DESIGN.md`, then `docs/KICKOFF/PLAN.md`.
Do NOT read `docs/KICKOFF/BRAINSTORM.md`. It is archived and non-authoritative.
If these conflict and the order does not resolve it, stop and ask.

## Scope discipline

- Build only active requirements in SPEC.md, one slice at a time, in PLAN order.
- Every change traces to a slice and an R-ID.
- Anything in SPEC non_goals and later, and anything in DESIGN Rejected, is off-limits.
- If the spec is ambiguous or silent on something you need, stop and ask. Do not guess.
- Existing situation: preserve every ID in invariants_to_preserve. Delete only what to_delete lists.

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, running B12 test-to-implementation ratio, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- [given / working] Isolation: Gemini/Antigravity writes exclusively inside Gemini/; Claude Code writes exclusively inside Claude/. Neither agent reads the sibling folder during build; shared golden test fixtures live read-only under fixtures/.
- [given / working] Zero prompt duplication: the prompt directory is the single source of truth and must not be modified.
- [given / technical] Standard library only (rule B8): prefer Python 3 stdlib and/or POSIX shell with zero third-party runtime dependencies.
- [given / technical] Anti-bloat and readability: the harness itself must obey T1, baseline@3 (B1-B13), and readability@1 (CL1-CL6), including the 35% test-to-implementation line cap.
- [given / working] SPEC.md and other XML artifacts are excluded from Markdown auto-formatters (for example, listed in .prettierignore), because formatting rewrites underscores and breaks the XML.
- [given / environment] Monorepo layout: projects may live in subdirectories of a shared git repository with concurrent agents working in sibling projects, and the repository root may contain an unrelated prompts/ directory that the harness must ignore.
- [given / environment] Shared-checkout branch boundary: concurrent sibling agents in a single checkout share the active git branch; Stage 5b/6b branch switches (trim/{date}, followup/{date}) must run solo or in a manual git worktree.
- [chosen / environment] Runs locally inside an active Antigravity session alongside git and Python 3.
- [observed / technical] Antigravity hooks (.agents/hooks.json): user/workspace hooks fail open on non-zero exit; PreToolUse blocks at exit 0 with {"decision":"deny","reason":"..."}; Stop re-enters the loop on {"decision":"continue","reason":"..."} and allows stop on any other decision; PreInvocation supports terminationBehavior "terminate" with injectSteps.
- [observed / technical] The chuck-norris-vs-the-world log uses Stage "followup" (L-054 to L-067), written by an earlier Stage 6 prompt; the current 06a and 06b templates log stages build, design, and close, so the fixture is an intended rule 3 failure, not a standard gap.
- [observed / technical] The 05b and 06b templates name one finding per commit ("trim: T-00X", "followup: FU-00X"), but a code finding's orphan tests ship in its commit, and the fixture log (L-027) shows T-012 and TT-007 applied in one commit.
