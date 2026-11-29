# East Coast vs. West Coast Cypher - Architecture Document

## 1. System Overview

The application is a multi-agent, turn-based hip-hop cypher driven by a graph-based state machine. It features distinct LLM personas battling each other, agentic tool calling for live stage and beat control, a real-time "Heat Index" circuit breaker with mid-verse mic-cut interrupts, ElevenLabs voice synthesis, and full-stack OpenTelemetry instrumentation.

## 2. Technology Stack

- **Backend / Orchestration:** Python, LangGraph (State Machine & `ToolNode`), FastAPI (API & SSE Streaming)
- **LLM Engine:** Google Gemini 3.1 Flash Lite (`gemini-3.1-flash-lite` via `google-genai` SDK)
- **Voice Synthesis (TTS):** ElevenLabs HTTP Streaming (`/v1/text-to-speech/{voice_id}/stream/with-timestamps`) using `eleven_flash_v2_5` (0.5 credits/char, 4 concurrent requests on Free Tier) + `MOCK_TTS` dev mode
- **Frontend:** Next.js, React, Tailwind CSS, Framer Motion, GSAP
- **Client Audio Engine:** Browser Web Audio API (`AudioContext`) with 3 dedicated `GainNode` channels (`beatGain`, `vocalGain`, `sfxGain`)
- **Static Audio Assets:** 10 pre-generated MP3 beats (5 East Coast, 5 West Coast) in `frontend/public/beats/` + `record_scratch.mp3` in `frontend/public/sfx/`
- **Observability:** OpenTelemetry (OTel) Python SDK (Meters and Traces across LLM, Tool, and TTS spans)

## 3. Agent Topology

1. **Moderator (Flavor Flav):** Initializes the battle, announces the subject, sets initial stage lighting.
2. **East Coast MC:** Boom-bap style, dense multisyllabic rhymes (temperature: 0.4). Bound to `select_beat` and `set_stage_lighting`.
3. **West Coast MC:** G-Funk style, smooth conversational flow (temperature: 0.7). Bound to `select_beat` and `set_stage_lighting`.
4. **Heat Evaluator (Hidden):** Runs in parallel with TTS on every verse. Evaluates aggression/threats (1–10) and returns structured JSON.
5. **Security (Big Tone):** Triggered if Heat Evaluator returns `crossed_the_line == true`. Calls `set_stage_lighting("strobe_red", 1.0, strobe=True)` and terminates the cypher via mid-verse interrupt.
6. **Judges (Run-DMC):** Evaluates the final transcript if max rounds are reached without a security breach.

## 4. Agentic Tool Calling (`backend/core/tools.py`)

Tools use strict `Literal` enums to prevent hallucinated filenames or UI states:

- **`select_beat(beat_id)`**: Switches the active background track on the frontend.
  - Allowed values: `east_01_gritty_boombap`, `east_02_jazz_rap`, `east_03_dark_subway`, `east_04_chopped_soul`, `east_05_hardcore_90s`, `west_01_gfunk_whine`, `west_02_lowrider_bounce`, `west_03_hyphy_slap`, `west_04_sunset_funk`, `west_05_menace_bass`.
- **`set_stage_lighting(theme, intensity, strobe)`**: Updates Framer Motion background lighting and strobe effects.
  - `theme`: `nyc_amber` | `la_purple_gold` | `spotlight_white` | `strobe_red` | `blackout`
  - `intensity`: `float` (`0.0` to `1.0`)
  - `strobe`: `bool` (default `False`)

## 5. State Machine (LangGraph) Definition

**State Object (`CypherState`):**

- `subject`: string
- `east_mc`: string
- `west_mc`: string
- `round_count`: int
- `max_rounds`: int
- `transcript`: list of strings
- `active_beat`: string
- `stage_lighting`: dict (`theme`, `intensity`, `strobe`)
- `heat_score`: int
- `crossed_the_line`: boolean
- `status`: string (`"active"`, `"security_shutdown"`, `"finished"`)

_(Note: Raw audio bytes are never stored in `CypherState`; TTS streaming is handled at the FastAPI SSE layer.)_

**Node Flow:**

```text
[Start] -> [Moderator Intro] -> [Coin Toss] -> [MC 1 Turn + ToolNode]
[MC 1 Turn] -> (Parallel: Stream Un-Gated TTS to Client) + [Heat Check]
[Heat Check] -> (If Crossed Line) -> [Security + ToolNode] -> [Emit security_interrupt] -> [END]
[Heat Check] -> (If Safe) -> [MC 2 Turn + ToolNode]
[MC 2 Turn] -> (Parallel: Stream Un-Gated TTS to Client) + [Heat Check]
[Heat Check] -> (If Crossed Line) -> [Security + ToolNode] -> [Emit security_interrupt] -> [END]
[Heat Check] -> (If Safe & Max Rounds Reached) -> [Judges] -> [END]
[Heat Check] -> (If Safe & Rounds < Max) -> [MC 1 Turn + ToolNode]
```
