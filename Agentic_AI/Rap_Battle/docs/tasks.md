# SDLC Task List: Agentic Cypher

## Phase 1: Backend Foundation (Python)

- [ ] **Task 1.1:** Initialize Python virtual environment and install dependencies (`langgraph`, `fastapi`, `uvicorn`, `google-genai`, `opentelemetry-sdk`, `httpx`, `python-dotenv`).
- [ ] **Task 1.2:** Implement OpenTelemetry configuration (`backend/core/telemetry.py`) with Tracer, InMemorySpanExporter, and span helpers for LLM, Tool, and TTS calls.
- [ ] **Task 1.3:** Define the `CypherState` TypedDict (including `active_beat` and `stage_lighting`) and basic agent prompts for East MC, West MC, Moderator, Security, and Judges.
- [ ] **Task 1.4:** Create `backend/core/tools.py` defining `select_beat` and `set_stage_lighting` with strict `Literal` enums and OTel span wrapping.
- [ ] **Task 1.5:** Create `backend/core/voices.py` mapping each agent to an ElevenLabs `voice_id` and stability/style settings, plus an ElevenLabs HTTP streaming client (`eleven_flash_v2_5`, `/stream/with-timestamps`) with `MOCK_TTS=true` support and `try/except` moderation fallback.

## Phase 2: LangGraph Orchestration

- [ ] **Task 2.1:** Implement the `generate_verse` worker function connecting to `gemini-3.1-flash-lite` with bound tools (`select_beat`, `set_stage_lighting`), OTel span wrapping, and token counting.
- [ ] **Task 2.2:** Implement the `heat_check` evaluator node (Structured JSON output parsing).
- [ ] **Task 2.3:** Build the LangGraph node routing, including `ToolNode` execution and conditional edges for the circuit breaker (`crossed_the_line`).
- [ ] **Task 2.4:** Wrap the compiled graph in a FastAPI SSE endpoint (`/api/cypher`) that emits `stage_update` events, fires un-gated ElevenLabs TTS streaming immediately after `generate_verse` in parallel with `heat_check`, and emits a high-priority `security_interrupt` event carrying Big Tone's audio if `crossed_the_line` triggers.

## Phase 3: Frontend Foundation (Next.js)

- [ ] **Task 3.1:** Initialize Next.js app with Tailwind CSS. Install `framer-motion` and `gsap`. Add the 10 pre-generated MP3 beats to `frontend/public/beats/` and `record_scratch.mp3` to `frontend/public/sfx/`.
- [ ] **Task 3.2:** Scaffold the `BattleStage` component layout (Split screen, central text prompter, ElevenLabs Free Tier attribution footer).
- [ ] **Task 3.3:** Implement frontend SSE state management to connect to `/api/cypher` and handle `verse_chunk`, `stage_update`, `heat_update`, and `security_interrupt` events.

## Phase 4: Animation & Audio Sync

- [ ] **Task 4.1:** Hook up GSAP text-slam animations synced to ElevenLabs word/character timestamps so bars hit the screen in time with vocal delivery.
- [ ] **Task 4.2:** Implement Framer Motion stage lighting variants driven by `set_stage_lighting` tool events (`nyc_amber`, `la_purple_gold`, `spotlight_white`, `strobe_red`, `blackout`) and `heatScore`.
- [ ] **Task 4.3:** Build a `useCypherAudio` hook using the Web Audio API (`AudioContext`) with separate `beatGain`, `vocalGain`, and `sfxGain` nodes, beat crossfading on `select_beat`, and auto-ducking (`0.8` -> `0.35`) when vocals play.
- [ ] **Task 4.4:** Implement the **Mid-Verse Mic Cut** handler: on `security_interrupt`, wait for the current bar's timestamp boundary (minimum 3 seconds of MC playback), call `.stop()` on active vocal and beat nodes, play `record_scratch.mp3` on `sfxGain`, and immediately play Big Tone's audio buffer.

## Phase 5: Testing & QA

- [ ] **Task 5.1:** Execute TC-01 (Standard loop) with `MOCK_TTS=true`. Verify tool calls (`select_beat`, `set_stage_lighting`) fire cleanly and transcript completes without crashing.
- [ ] **Task 5.2:** Execute TC-04 (Circuit Breaker). Hardcode a toxic prompt and verify Big Tone's `security_interrupt` cuts the MC's mic mid-verse, fires `record_scratch.mp3`, flashes `strobe_red`, and terminates the run.
- [ ] **Task 5.3:** Verify OTel spans capture and sum LLM tokens, tool call arguments, and TTS character counts (`tts.characters` + `tts.ttfa_ms`) across the entire session.
- [ ] **Task 5.4:** Flip `MOCK_TTS=false` for final live ElevenLabs integration test and portfolio demo capture.
