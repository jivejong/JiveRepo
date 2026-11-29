# Working rules for Rap_Battle

## Lock

tier: T1
situation: greenfield
style: idiomatic_pragmatist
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
- Existing situation: preserve every ID in invariants_to_preserve. Delete only what to_delete lists.

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- [chosen | technical] Exclusively use gemini-3.1-flash-lite via the google-genai SDK.
- [chosen | technical] Use ElevenLabs Free Tier (10,000 credits/month, non-commercial, attribution required).
- [chosen | technical] No database setup and no authentication.
- [chosen | technical] Enforce strict rhyme schemes and reject standard AI filler words.
- [chosen | technical] Do not use Streamlit; select the web frontend framework in Design.
- [chosen | technical] Use FastAPI + Server-Sent Events (SSE) + Vanilla HTML/CSS/JS (Web Audio API) as the web stack (D-001).
- [chosen | technical] Run locally via uvicorn first; target Google Cloud Run (Free Tier, containerized) for public deployment (D-004).
- [given | environment] Appetite: 8-12 hours target (24 hours max).
- [given | environment] Default to Gemini free-tier compatibility, with user's paid Gemini API credits available if latency or usage limits are reached.
- [given | working] User runs all git commits manually; agent only drafts the git add command and commit message.
