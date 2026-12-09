# Working rules for GI_Joe_Agentic_Poker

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

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- [chosen | technical] Use Python 3.11+ with FastAPI for the backend API, Pydantic v2 for all DC-01 through DC-08 contracts, and Server-Sent Events (SSE) for incremental table streaming (streaming PublicTableEvent during active Play Mode hands and OmniscientAuditEvent in Spectator Mode or post-hand replay).
- [given | technical] Use zero-build vanilla HTML5, CSS3, and vanilla JavaScript served directly as static files by FastAPI—no Node.js build step, React, or bundler.
- [chosen | technical] Implement a pluggable PokerVariant interface behind a shared deterministic TableEngine so Texas Hold'em and 5-Card Draw share one betting, pot/side-pot, blind, isolation, and hand-evaluation core (using a lightweight Python evaluator such as treys or phevaluator).
- [chosen | technical] Use gemini-3.1-flash-lite via the google-genai SDK with native JSON Schema structured outputs, isolated behind a single llm_client.py module for easy model swapping and mocked testing.
- [chosen | technical] Store built-in G.I. Joe character definitions in a declarative JSON file (gi_joe.json) and persist the Easter egg unlock state and user-forged custom characters exclusively in browser localStorage; no backend database.
- [chosen | technical] Include an automated pytest verification suite with a zero-cost MockAgent covering 500-hand chip conservation stress tests across both variants and strict prompt-leak tests asserting no hidden hole cards or private thoughts appear in AgentContextView.
