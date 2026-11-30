# DESIGN: Rap_Battle (SPEC version: 0.2)

## Shape

1. **Browser Client (Vanilla HTML/CSS/JS + Web Audio API)**: Renders start form (subject, Mock TTS toggle), stage visuals (lighting theme/strobe), live transcript, Heat Index badge, Judge verdict, ElevenLabs attribution, and session telemetry panel. Manages background beat loop, 40% vocal auto-ducking, instant vocal stop, and record-scratch SFX.
2. **HTTP / SSE API (FastAPI)**: Serves static client and audio assets; exposes `POST /api/battle/start` (validates `DC-01`, returns `session_id`) and `GET /api/battle/{session_id}/events` (SSE stream of battle, stage, audio, error, and telemetry events).
3. **Battle Orchestrator (Python `asyncio` State Machine)**: Holds ephemeral in-memory session state (`DC-01`–`DC-05`). Runs Moderator intro/coin toss, up to 3 alternating MC rounds, parallel Heat Index evaluation during vocal delivery, Security mid-verse interrupt (`>= 8`), and Judges verdict (decision or DQ).
4. **Agent & Validation Layer (`google-genai` SDK)**: Invokes `gemini-3.1-flash-lite` for MC, Heat Index, Security, Judges, and Moderator roles; enforces 8-bar verse structure, rhyme/no-filler rules, strict schema validation, and stage-catalog boundary checks (`DC-03`).
5. **TTS & Telemetry Service**: Calls ElevenLabs REST TTS (`MP3` -> base64) when `mock_tts=false`, falls back to text + visible error on failure, skips all TTS calls when `mock_tts=true`, and accumulates in-memory LLM tokens, tool calls, and TTS credits (`DC-05`).
6. **Static Audio Assets**: `beats.json` (10 beat slots) + beat audio files + `record_scratch` SFX served statically by FastAPI.

## Decisions

### D-001 Web Stack & Client-Server Transport

Decision: Use a single-process FastAPI backend serving Vanilla HTML/CSS/JS (Web Audio API) with Server-Sent Events (SSE) for live battle updates.
Options: FastAPI + WebSockets + React/Vite SPA (rejected: dual build toolchains and unnecessary bidirectional socket against 8–12h appetite) | FastAPI + HTMX + Vanilla JS (rejected: splits state between HTMX swaps and required custom Web Audio JS)
Why: Satisfies the no-Streamlit constraint with minimal components, gives direct Web Audio control for instant vocal stops (`R-005`) and 40% beat auto-ducking (`R-015`), and streams real-time verse, heat, stage, and telemetry updates (`R-004`, `R-009`–`R-011`) over standard HTTP.
Basis: ACTUAL
Traces: R-001, R-004, R-005, R-007, R-008, R-009, R-010, R-011, R-015 | constraint: no Streamlit, 8-12h appetite
Revisit when: Interactive bidirectional user controls during an active battle are added to SPEC.md.
Status: active

### D-002 Multi-Agent Orchestration & Mid-Verse Interrupt

Decision: Implement orchestration as a direct Python `asyncio` state machine calling the `google-genai` SDK (`gemini-3.1-flash-lite`) with parallel Heat Index evaluation alongside vocal/timed delivery and immediate SSE interrupt signaling at Heat Index >= 8.
Options: LangGraph or Google ADK (rejected: extra dependency and abstraction friction for custom mid-verse playback cancellation and exact per-call telemetry within 8–12h)
Why: Provides deterministic 3-round turn control (`R-002`), native tool/schema validation (`R-003`, `R-009`, `R-010`, `R-012`), exact SDK token/tool accounting (`R-011`), and clean `asyncio` cancellation for mid-verse Security stops (`R-004`–`R-006`).
Basis: ACTUAL
Traces: R-002, R-003, R-004, R-005, R-006, R-009, R-010, R-011, R-012, R-013, R-014 | constraint: gemini-3.1-flash-lite via google-genai, strict rhyme/no filler, 8-12h appetite
Revisit when: Agent workflows require persistent multi-session graphs or human-in-the-loop pause/resume.
Status: active

### D-003 Live Voice Synthesis & Audio Delivery

Decision: Synthesize each agent utterance via the ElevenLabs REST TTS API (`MP3`), embed base64 audio in the SSE utterance event, and play it through the browser Web Audio API with `GainNode` auto-ducking.
Options: ElevenLabs WebSocket streaming + MediaSource/AudioWorklet (rejected: high streaming/teardown complexity not justified given no hard latency SLA and 8–12h appetite)
Why: Keeps credit tracking exact by character count (`R-011`), simplifies error/safety-filter fallback to text-only display (`R-007`), enables zero-call Mock TTS mode (`R-008`), and makes instant vocal cut (`R-005`) and 40% beat ducking (`R-015`) deterministic in Web Audio.
Basis: ACTUAL
Traces: R-005, R-007, R-008, R-011, R-015 | constraint: ElevenLabs Free Tier (10,000 credits/month, attribution required)
Revisit when: Per-utterance synthesis latency becomes unacceptable under a new latency SLA.
Status: active

### D-004 Local-First Execution & Public Deployment Target

Decision: Build and verify all functionality locally via `uvicorn` first, and target Google Cloud Run (Free Tier, containerized via `Dockerfile`) for public deployment as a final deferred step.
Options: Render Free Web Service (rejected by user in favor of Cloud Run) | Railway / Fly.io (rejected: trial/credit-card gated)
Why: Meets the user's local-first workflow while preserving a zero-DB, env-var-configured, SSE-capable path to a publicly deployed URL.
Basis: ACTUAL
Traces: R-001 | constraint: no database and no authentication, free-tier public web host
Revisit when: Public host requirements change or Cloud Run SSE timeout limits are exceeded.
Status: active

### D-005 Stage Control Catalog & Judge Scoring Contract

Decision: Define the 10 beats via a static `beats.json` manifest (`beat_01`–`beat_10` with `id`, `name`, `style`, `file`) plus `record_scratch` under static audio assets (using placeholder audio until user swaps in edited files), define 5 CSS lighting themes (`default`, `east_coast`, `west_coast`, `hype`, `lockdown`) and 3 strobe states (`off`, `slow`, `fast`), and score Judges on a `1–100` integer scale per MC.
Options: Hardcode final beat filenames now (rejected: blocks build until user finishes editing audio) | Judge 1–10 or 1–30 scale (rejected: less granularity across 3 rounds)
Why: Unblocks full end-to-end build and strict boundary rejection (`R-009`, `R-010`, `DC-03`) without waiting for edited audio, and resolves the Judge scoring schema (`R-012`, `DC-04`) with zero extra dependencies.
Basis: ACTUAL
Traces: R-005, R-009, R-010, R-012 | constraint: DC-03, DC-04
Revisit when: Final edited beat metadata requires additional fields beyond `id`, `name`, `style`, and `file`.
Status: active

## Spikes

### SP-001 Verify `gemini-3.1-flash-lite` tool calling, structured output, and token usage metadata

Blocks: D-002 / R-003, R-009, R-010, R-011
Timebox: 0.5 session
Exit: Runnable Python script calling `gemini-3.1-flash-lite` via `google-genai` that confirms (1) exact valid model ID, (2) whether function calling (`change_beat`, `change_lighting`) and structured JSON output (`response_schema`) work in one call or require a two-step / schema-only pattern, and (3) exact response attributes for input/output token counts.
Result: Valid model ID is `gemini-3.1-flash-lite`. API accepts `tools` + `response_schema` in one `GenerateContentConfig`, but when tools are called `response.function_calls` is populated and `response.text` is `None` (requiring a tool-response follow-up turn or two-step pattern for structured JSON). Token counts are `response.usage_metadata.prompt_token_count` and `response.usage_metadata.candidates_token_count` (integers).

## Assumptions

- **Stage lighting presets (P4)**: Selected 5 CSS themes (`default`, `east_coast`, `west_coast`, `hype`, `lockdown`) and 3 strobe states (`off`, `slow`, `fast`) using pure CSS classes/keyframes; user delegated this choice.
- **Placeholder audio files during build**: Short generated/placeholder MP3/WAV files will back `beat_01`–`beat_10` and `record_scratch` during local development until the user drops in edited audio and updates `beats.json`.
- **ElevenLabs voice IDs**: Five speaking roles (East Coast MC, West Coast MC, Security, Judges, Moderator) will map to configurable ElevenLabs voice IDs via environment variables with premade free-tier defaults.
- **ElevenLabs attribution**: Footer displays required non-commercial ElevenLabs attribution text when live TTS is supported.

## Open questions

None blocking design (all resolved or isolated in `SP-001`).

## Rejected (do not revisit without new evidence)

- **Streamlit**: Excluded by SPEC constraint.
- **React/Vite SPA + WebSockets**: Unnecessary dual-toolchain and bidirectional overhead for an 8–12h single-user app.
- **HTMX**: Splits UI state against required custom Web Audio JS.
- **LangGraph / Google ADK**: Adds framework dependency and complicates custom mid-verse `asyncio` playback cancellation and exact telemetry.
- **ElevenLabs WebSocket streaming**: High streaming complexity without a latency SLA.
- **Render / Railway / Fly.io**: User chose Google Cloud Run (deferred after local build).
- **Hardcoded beat filenames**: Would block development on unedited user audio files.
