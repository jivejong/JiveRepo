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

## L-005 Walking skeleton: FastAPI + SSE + subject validation + locked Mock TTS toggle

Date: 2026-12-01
Stage: build
Type: SLICE
What: Built the `S-001` FastAPI walking skeleton (`app/models.py`, `app/main.py`), Vanilla HTML/CSS/JS stage UI (`static/index.html`, `static/styles.css`, `static/app.js`), and `tests/test_validation.py` with 1-turn stub SSE streaming, 1–100 char subject validation, and pre-service Mock TTS toggle locking.
Why: Establishes `DC-01`–`DC-07` boundary contracts, `R-001` input validation, and `R-010` Mock TTS locking and timed pacing before integrating Gemini agents in `S-002`.
Basis: ACTUAL
Evidence: `pytest tests/test_validation.py -v` (5 passed), local `uvicorn` HTTP/SSE smoke test (200/`422`/SSE), and Chrome verification on `http://127.0.0.1:8000` (empty/101-char error, locked toggle while active, 0 `tts_audio_tokens`, 0 console errors).
Traces: S-001, R-001, R-010, D-001, D-003
Status: active

## L-006 Hidden Seeder, 7-turn Preacher/Congregation loop, and deterministic Heat/substance gating

Date: 2026-12-01
Stage: build
Type: SLICE
What: Implemented `S-002` hidden Congregation Seeder, 7-turn Preacher/Congregation orchestrator (`app/orchestrator.py`), `gemini-3.1-flash-lite` adapter with `submit_feedback` and `emit_callout` tools (`app/gemini_agents.py`), deterministic Heat Index gating, and SSE/UI wiring.
Why: Enables closed-loop affective sermon adaptation while withholding hidden mood/secret reason from Preacher and UI and enforcing `substance_score <= 2` Heat gating deterministically.
Basis: ACTUAL
Evidence: `pytest tests/test_orchestrator.py -v` (15 passed), `pytest -v` (20 passed), and live 7-turn Mock TTS Gemini service in Chrome at `http://127.0.0.1:8000` (7 Preacher + 7 Congregation cards, `Final Movement`, 0 console errors).
Traces: S-002, R-002, R-003, R-004, R-005, D-001, D-002, D-003
Status: active

## L-007 Dual-bound circuit breakers (quenched & Shout climax) and post-service reveal

Date: 2026-12-01
Stage: build
Type: SLICE
What: Implemented `S-003` low-spirit (`<= 2` -> `"quenched"` + `"benediction"`) and high-spirit (`>= 9` -> `"shout"` + `shout_triggered` + `"shout_climax"`) circuit breakers in `app/orchestrator.py` and `app/gemini_agents.py`, validated `ServiceReveal` (`DC-06`), and added eruption state plus the post-service reveal panel in `static/`.
Why: Satisfies `R-006`, `R-007`, and `R-012` by enforcing early closing thresholds deterministically and revealing the hidden mood, secret reason, turn scores, and closing summary only at service completion.
Basis: ACTUAL
Evidence: `pytest tests/test_breakers_reveal.py -v` (9 passed), `pytest -v` (29 passed), and Chrome verification on `http://127.0.0.1:8000` (Mock TTS live service completed with `Ended (quenched)` on movement 6, unlocking controls and rendering reveal outcome, mood, secret reason, 6-turn scores, and closing summary with 0 JS errors).
Traces: S-003, R-006, R-007, R-012, D-001, D-002, D-003
Status: active

## L-008 Agentic organ catalog playback and dynamic sanctuary visuals

Date: 2026-12-01
Stage: build
Type: SLICE
What: Added the `DC-05` `ORGAN_CATALOG` (`app/models.py`), Preacher `select_organ_cue` tool (`app/gemini_agents.py`), orchestrator `resolve_organ_cue` boundary validation + `shout.mp3` trigger payload (`app/orchestrator.py`), Web Audio bed/stab/Shout controller, and 4-band sanctuary CSS themes (`static/`).
Why: Satisfies `R-008` and `R-014` (plus `R-007` Shout music) by playing Preacher-selected looping organ beds and phrase-end stabs, rejecting unknown cues while preserving active organ state, and shifting sanctuary ambience across Heat bands.
Basis: ACTUAL
Evidence: `pytest tests/test_organ_catalog.py -v` (8 passed), `pytest -v` (37 passed), and Chrome verification on `http://127.0.0.1:8000` (Mock TTS live service shifted `#organ-cue-value` across `reflective_bed`, `urgent_bed`, `building`, and `solemn_bed` with HTTP 200 MP3 loads, shifted `#stage` from `warming` to `cold`, and all 4 CSS bands confirmed distinct with 0 JS errors).
Traces: S-004, R-008, R-014, R-007, D-001, D-003
Status: active

## L-009 Live Gemini TTS sequential playback, 40% auto-ducking, and session telemetry panel

Date: 2026-12-01
Stage: build
Type: SLICE
What: Added `gemini-3.8-flash-lite-tts` synthesis (`app/gemini_agents.py`), inline base64 WAV + `audio_error` fallback in `app/orchestrator.py`, sequential Web Audio voice playback with `0.4` organ/Shout auto-ducking, and the `#telemetry-panel` (`llm_tokens`, `tool_calls`, `tts_audio_tokens`) in `static/`.
Why: Satisfies `R-009`, `R-010`, `R-011`, and `R-013` by playing distinct Preacher/Male/Female voices sequentially without overlap, ducking background music to 40%, preserving text on TTS failure, and tracking cumulative session telemetry.
Basis: ACTUAL
Evidence: `pytest tests/test_tts_telemetry.py -v` (4 passed), `pytest -v` (41 passed), and live Chrome TTS run on `http://127.0.0.1:8000` (Mock TTS unchecked, `"Walking by faith in hard seasons"` -> `Ended (shout)`, `llm_tokens=7997`, `tool_calls=12`, `tts_audio_tokens=5134`, 0 JS errors).
Traces: S-005, R-009, R-010, R-011, R-013, D-001, D-003
Status: active

## L-010 Strip preacher stage notes, raise Shout to full volume, and update TTS voices

Date: 2026-12-01
Stage: build
Type: CHANGE
What: Stripped parenthetical/bracketed/asterisked stage notes from `PreacherMovementRecord.spoken_text` (`app/models.py`) and hid `vocal_direction` from UI cards (`static/app.js`), raised `shout.mp3` baseline gain to `1.0` (`SHOUT_BASELINE_GAIN`), and updated `TTS_VOICES` to `Sadachbia`, `Charon`, and `Vindemiatrix` (`app/gemini_agents.py`).
Why: Prevents TTS from reading inline stage directions aloud or exposing delivery notes in the UI, plays the Shout eruption track at full volume, and applies the user-requested voice assignments.
Basis: ACTUAL
Evidence: User instruction (2026-12-01); `pytest -v` (43 passed, including `test_r009_tts_voices_and_stage_notes_stripped` and `test_r004_r007_r013_ui_hides_preacher_notes_and_sets_shout_full_volume`); pre-quota Gemini TTS probe confirmed `Sadachbia`/`Charon`/`Vindemiatrix` WAV generation and verbatim transcription of `Speak in a ... tone:\n...` without reading the cue.
Traces: R-004, R-007, R-009, R-013, L-009
Status: active

## L-011 Containerize for Google Cloud Run Free Tier and local smoke test

Date: 2026-12-01
Stage: build
Type: SLICE
What: Added `requirements.txt`, `Dockerfile` (`python:3.11-slim` binding `uvicorn` to `0.0.0.0:${PORT:-8080}`), and `.dockerignore` excluding `.env`, tests, scripts, and docs.
Why: Satisfies the Cloud Run Free Tier containerization constraint while keeping runtime secrets out of the image and packaging `app/` plus `static/audio/`.
Basis: ACTUAL
Evidence: `docker build -t sunday-service .` exited 0; container smoke test on `http://localhost:8080` verified `GET /` (200), `GET /static/audio/shout.mp3` (200), `/app/.env` absent, and a 7-turn Mock TTS SSE service (`outcome=completed`, `llm_tokens=12750`, `tool_calls=21`, `tts_audio_tokens=0`); `pytest -v` (43 passed).
Traces: S-006, R-001, R-003, R-009, R-010, R-011, R-012
Status: active


## L-012 Trim T-001: delete throwaway SP-001 spike script

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Deleted the unreferenced 180-line throwaway script `scripts/spike_gemini.py` left over from `SP-001`.
Why: Removed dead code violating `B1` and `B7`; spike verification results remain recorded in `DESIGN.md` and `L-004`.
Basis: ACTUAL
Evidence: Commit `5e8d4b3`; 180 lines removed; `pytest` 43 passed, 0 failed, 0 skipped.
Traces: T-001, SP-001, L-004, R-008, R-009, R-011
Status: active
