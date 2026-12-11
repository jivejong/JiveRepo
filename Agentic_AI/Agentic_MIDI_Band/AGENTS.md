# Working rules for Agentic_MIDI_Band

## Lock

tier: T1
situation: greenfield
style: systems_low_level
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

- [chosen | technical] Use Python FastAPI + Server-Sent Events (SSE) + Vanilla HTML/CSS/JS (zero frontend build step).
- [chosen | technical] Do not use Streamlit.
- [chosen | technical] Synthesize all built-in instrument audio using the browser Web Audio API with zero external audio assets (the bundled rickroll.mid score of R-021 is played through that synthesizer).
- [chosen | technical] Use the browser Web MIDI API (navigator.requestMIDIAccess) for optional external MIDI output.
- [chosen | technical] Use gemini-3.1-flash-lite via the google-genai Python SDK with structured JSON outputs.
- [given | technical] Load GEMINI_API_KEY (and optional model/cap overrides) server-side from a local .env file; never expose API keys to the browser.
- [chosen | technical] No database setup and no authentication.
- [chosen | technical] Use an 80s hardware tracker visual aesthetic (e.g., Roland TR-808 / Amiga ProTracker style).
