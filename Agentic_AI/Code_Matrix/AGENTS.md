# Working rules for Code_Matrix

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

- [chosen | technical] Use Python 3.11+ with Streamlit as the host shell for access gating, session state, LLM batch orchestration, telemetry, and post-run audit views.
- [chosen | technical] Embed a self-contained vanilla HTML5/JS <canvas> component (via st.components.v1.html) for the 60 FPS falling-card arcade loop, touch-action: none mobile flick handling, and client-side 1200×675 PNG badge compositing (navigator.share with desktop download and clipboard fallback).
- [chosen | technical] Prototype LLM batch generation with gemini-3.1-flash-lite via the google-genai SDK using native JSON Schema structured outputs, isolated behind llm_client.py for single-file model swapping.
- [chosen | technical] No database setup; manage API keys and optional access-gate rules via .streamlit/secrets.toml and store offline fallback snippets in fallback_snippets.json.
- [chosen | technical] Pre-generate the six 1200×675 base badge PNGs ahead of time and serve them same-origin from assets/badges/ to avoid runtime image-generation costs and browser canvas tainting.
- [given | environment] Deploy free on Streamlit Community Cloud and prototype LLM calls against the user's Gemini cloud promotional credits.
- [chosen | technical] Use zero-build st.components.v1.declare_component (vanilla HTML5/JS postMessage bridge) for bidirectional Python-to-canvas communication (superseding one-way st.components.v1.html where return events or mid-run batch refills are required) and Pydantic v2 for strict DC-02 snippet batch validation.
