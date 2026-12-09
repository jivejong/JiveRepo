# Working rules for JOSHUA-83

## Lock

tier: T1
situation: greenfield
style: minimalist_surgeon
Apply the build prompt with this lock. The rules below sit on top of it.

## Sources of truth, in order

SPEC.md, then docs/KICKOFF/DESIGN.md, then docs/KICKOFF/PLAN.md.
Do NOT read docs/KICKOFF/BRAINSTORM.md. It is archived and non-authoritative.
If these conflict and the order does not resolve it, stop and ask.

## Scope discipline

- Build only active requirements in SPEC.md, one slice at a time, in PLAN order.
- Every change traces to a slice and an R-ID.
- Anything in SPEC non_goals and later, and anything in DESIGN Rejected, is off-limits.
- If the spec is ambiguous or silent on something you need, stop and ask. Do not guess.
- All file and folder names are lowercase; import paths match case exactly (D-001).

## Commits

- Do not commit or push. The user runs git.
- At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs. The commit message carries no Co-Authored-By or other AI attribution trailer.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.
- A separate model reviews each slice. Write the end-of-slice report so a reviewer who was not in the session can check it against PLAN.md and the log.

## Project constraints

- (given, technical) Implement the shipped application strictly in zero-dependency vanilla HTML, CSS, and ES2022+ browser JavaScript runnable directly without a build step or Node.js runtime.
- (given, technical) Enforce a total uncompressed source payload ceiling of 130 KB across all shipped HTML, CSS, and JS files (smaller than a baseline React + ReactDOM runtime).
- (given, technical) Render the Phase 2 strategic map using lightweight native SVG or 2D Canvas vector primitives with zero external map tiles or image assets.
- (given, technical) Synthesize all sound effects via the native browser Web Audio API (OscillatorNode, GainNode, BiquadFilterNode) with zero external media assets.
- (given, technical) Prohibit all runtime network calls to LLM APIs, third-party CDNs, analytics scripts, or external fonts.
- (given, environment) Use Node.js built-in test runner (`node --test`) strictly for automated verification tests of Must requirements (R-001 through R-010) at Tier T1, keeping Node completely separate from application code.
- (given, working) Follow the gated clean-code specification workflow (SPEC.md -> DESIGN.md -> PLAN.md -> BUILD -> TRIM) with strict adherence to anti-bloat rules B1–B13 and readability rules CL1–CL6.
- (chosen, working) Execute implementation slices sequentially using a single coding agent (Claude Code), committing after each verified slice gate.
  - Applied as: the agent proposes the commit after each verified slice; the user makes it (user instruction 2026-12-07).
