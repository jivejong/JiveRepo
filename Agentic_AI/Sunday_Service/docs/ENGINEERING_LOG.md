# Engineering log: Sunday_Service

Opened: 2026-12-01
SPEC version: 0.1
Lock: tier T1; situation greenfield; style idiomatic_pragmatist
Standard: engineering-log-standard 2

## L-001 SSE inline base64 WAV with client sequential playback queue

Date: 2026-12-01
Stage: design
Type: DECISION
What: Stream SSE events with inline base64 WAV audio (when Mock TTS is off) into a browser Web Audio sequential playback queue handling voice non-overlap, organ playback, and 40% auto-ducking.
Why: Satisfies sequential voice playback, Mock TTS pacing, and organ auto-ducking with one unidirectional SSE endpoint and no extra audio-fetch lifecycle.
Basis: ACTUAL
Evidence: R-008, R-009, R-010, R-013, R-014; constraint FastAPI + SSE + Vanilla HTML/CSS/JS (Web Audio API); user choice 1A (2026-12-01).
Traces: R-008, R-009, R-010, R-013, R-014, D-001
Status: active

## L-002 Deterministic orchestrator Heat Index calculation and substance gate

Date: 2026-12-01
Stage: design
Type: DECISION
What: Compute integer `heat_index` (1..10) deterministically in the orchestrator from Congregation tool-submitted `substance_score` (1..5) and `resonance_score` (1..5), blocking any increase when `substance_score <= 2`.
Why: Enforces the low-substance gate and bounds strictly in code and makes normal, quenched, and Shout threshold paths deterministically testable.
Basis: ACTUAL
Evidence: R-002, R-003, R-005, R-006, R-007; DC-04; user choice 2A (2026-12-01).
Traces: R-002, R-003, R-005, R-006, R-007, D-002
Status: active

## L-003 Pydantic boundary contracts with hybrid Gemini tool calling and structured output

Date: 2026-12-01
Stage: design
Type: DECISION
What: Use Pydantic models for `DC-01`–`DC-07`, Gemini native function calling for Preacher organ cues and Congregation feedback/callouts, and Gemini `response_schema` structured JSON for Seeder, Preacher movement text, and closing summary.
Why: Validates all contracts at boundaries with zero extra dependencies while keeping `tool_calls` telemetry strictly scoped to agent tool calls.
Basis: ACTUAL
Evidence: R-001, R-002, R-004, R-005, R-008, R-011, R-012; DC-01..DC-07; constraint gemini-3.1-flash-lite via google-genai SDK; user choice 3A (2026-12-01).
Traces: R-001, R-002, R-004, R-005, R-008, R-011, R-012, D-003
Status: active

## L-004 Verify Gemini LLM tools, structured output, TTS WAV, voices, and token metadata

Date: 2026-12-01
Stage: build
Type: SPIKE
What: Verified `gemini-3.1-flash-lite` structured JSON, tool calling, and combined `tools` + `response_schema` config, plus `gemini-3.8-flash-lite-tts` native `audio/wav` output across Charon, Puck, and Kore voices with non-zero audio token counts.
Why: Resolved the sole design blocker (`SP-001`) confirming `D-003` compatibility and exact `usage_metadata` audio token reporting before starting `S-001`.
Basis: ACTUAL
Evidence: `python scripts/spike_gemini.py` exited 0 (`STRUCTURED_OK total_tokens=35`, `TOOL_OK`, `COMBINED_OK`, `TTS_OK` `is_wav=True` `audio_tokens` 73/50/53); `docs/KICKOFF/DESIGN.md` `SP-001` Result line.
Traces: SP-001, D-003, R-008, R-009, R-011
Status: active
