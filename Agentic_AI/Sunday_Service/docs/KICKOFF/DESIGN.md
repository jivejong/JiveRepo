# DESIGN: Sunday_Service (SPEC version: 0.1)

## Shape

Single stateless FastAPI process (run locally via `uvicorn`; packaged in one container for Cloud Run) serving:
1. **API & SSE Layer**: Validates `ServiceInput` (`DC-01`), starts an ephemeral in-memory service session, and streams typed SSE events to the browser.
2. **Service Orchestrator**: Runs Seeder -> up to 7 alternating Preacher/Congregation turns -> closing movement (if triggered) -> Reveal. Holds `Hidden Congregation Seed` (`DC-02`) and session telemetry (`DC-07`) in memory; pushes only observable feedback (`implicit_cues`, `explicit_call`) to Preacher; computes `heat_index` and checks circuit breakers (`<= 2` quenched, `>= 9` shout).
3. **Gemini Agent & TTS Adapters**: Wraps `google-genai` for `gemini-3.1-flash-lite` (tools + structured output) and `gemini-3.8-flash-lite-tts` (native WAV, 3 prebuilt voices), returning validated Pydantic records and token usage.
4. **Browser Stage UI & Web Audio Engine** (Vanilla HTML/CSS/JS + `static/audio/*.mp3`): Locks Mock TTS toggle while running, queues SSE events for sequential voice playback (or timed text in Mock TTS), manages looping organ beds / one-shot stabs / `shout.mp3` with 40% auto-ducking, updates sanctuary visual bands, telemetry panel, and post-service reveal.

## Decisions

### D-001 SSE inline base64 WAV with client sequential playback queue

Decision: Stream SSE events containing inline base64-encoded WAV audio (when Mock TTS is off) and drive strict sequential playback, organ audio, and 40% auto-ducking from a browser Web Audio queue.
Options: B (SSE + `/api/audio/{session}/{clip}` fetch endpoint, adds a second route and memory cleanup lifecycle) | C (client-ACK turn stepping, adds bidirectional state sync and dead-air latency between turns)
Why: Satisfies non-overlapping voice playback (`R-009`), Mock TTS timed pacing (`R-010`), organ playback (`R-008`), and auto-ducking (`R-013`) with one unidirectional SSE endpoint and zero extra server state.
Basis: ACTUAL
Traces: R-008, R-009, R-010, R-013, R-014 | constraint: FastAPI + SSE + Vanilla HTML/CSS/JS (Web Audio API)
Revisit when: Single WAV clip base64 payloads exceed 2 MB or cause SSE proxy buffering failures on Cloud Run.
Status: active

### D-002 Deterministic orchestrator Heat Index calculation and substance gate

Decision: Compute `heat_index` (integer 1..10) deterministically in the orchestrator from Congregation tool-submitted `substance_score` (1..5) and `resonance_score` (1..5), enforcing `delta <= 0` whenever `substance_score <= 2`.
Options: B (Congregation LLM proposes `heat_delta` or target `heat_index` and orchestrator clamps, reduces predictability for threshold verification and leaves step sizing to LLM variance)
Why: Guarantees the `R-005` low-substance gate and `1..10` bounds in pure Python and makes `R-003`, `R-006`, and `R-007` threshold paths deterministically testable.
Basis: ACTUAL
Traces: R-002, R-003, R-005, R-006, R-007 | DC-04
Revisit when: Playtesting shows fixed score-to-delta mapping produces flat or overly repetitive Heat trajectories across moods.
Status: active

### D-003 Pydantic boundary contracts with hybrid Gemini tool calling and structured output

Decision: Define Pydantic models for `DC-01`–`DC-07`, use Gemini native function calling for Preacher (`select_organ_cue`) and Congregation (`submit_feedback`, optional `emit_callout`), and use Gemini `response_schema` structured JSON for Seeder (`DC-02`), Preacher movement (`DC-03`), and closing summary (`DC-06`).
Options: B (force every agent output including Seeder and closing summary through tool calls, mixes non-tool steps into tool-call telemetry and adds tool-loop boilerplate)
Why: Uses Pydantic already bundled with FastAPI for strict boundary validation (`R-001`, `R-002`, `R-005`, `R-008`, `R-012`) while keeping `tool_calls` telemetry (`R-011`) strictly aligned to actual agent tool invocations.
Basis: ACTUAL
Traces: R-001, R-002, R-004, R-005, R-008, R-011, R-012 | DC-01..DC-07 | constraint: gemini-3.1-flash-lite via google-genai SDK
Revisit when: `SP-001` reveals `gemini-3.1-flash-lite` cannot reliably combine tool calls and `response_schema` in the Preacher turn.
Status: active

## Spikes

### SP-001 Verify Gemini LLM tool calling, TTS WAV output, voices, and token metadata

Blocks: D-003 / R-008, R-009, R-011
Timebox: one session (target <= 30 min)
Exit: A throwaway script run against `.env` confirms (1) `gemini-3.1-flash-lite` executes tool calls and `response_schema` returning `usage_metadata` token counts, and (2) `gemini-3.8-flash-lite-tts` returns playable WAV bytes for 3 distinct prebuilt voices (Preacher, Male Congregation, Female Congregation) with non-zero audio token counts in `usage_metadata`.
Result: Verified 2026-12-01 via `python scripts/spike_gemini.py` (exit 0). `gemini-3.1-flash-lite` supports `response_schema` JSON (`total_token_count=35`), native `function_calls` (`select_organ_cue`, `total_token_count=84`), and accepts `tools` + `response_schema` in one config (returning `function_calls` with `text=None` before tool response). `gemini-3.8-flash-lite-tts` returns `audio/wav` (`RIFF`/`WAVE` bytes: Charon 146428, Puck 102748, Kore 108988) with non-zero `MediaModality.AUDIO` `candidates_tokens_details` token counts (73, 50, 53).

## Assumptions

- Single-container deployment: FastAPI serves both SSE routes and `static/` (UI + `static/audio/*.mp3`) in one Cloud Run container; avoids CORS and multi-service hosting overhead.
- Deterministic delta table (`D-002`): `avg = (substance_score + resonance_score) / 2` maps `>= 4.5 -> +2`, `>= 3.5 -> +1`, `>= 2.5 -> 0`, `>= 1.5 -> -1`, `< 1.5 -> -2`, clamped to `<= 0` when `substance_score <= 2`, then `heat_index = clamp(heat_index + delta, 1, 10)`.
- `GEMINI_API_KEY` is provided via `.env` locally and environment variable on Cloud Run.

## Open questions

- None blocking beyond `SP-001` (blocks: D-003, R-008, R-009, R-011).

## Rejected (do not revisit without new evidence)

- Separate `/api/audio` fetch endpoint or client-ACK turn stepping: unnecessary endpoints/state for a 7-turn stateless app (`D-001`).
- LLM-computed `heat_index`: weaker enforcement and testability of the `R-005` substance gate (`D-002`).
- Tool-calls-only for Seeder and closing summary: distorts `R-011` tool-call counts (`D-003`).
