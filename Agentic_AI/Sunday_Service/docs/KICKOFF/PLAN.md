# PLAN: Sunday_Service (SPEC version: 0.1)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| --- | --- | --- | --- | --- | --- | --- |
| SP-001 | Verify Gemini LLM tools, structured output, TTS WAV, voices, and token metadata | R-008, R-009, R-011 | Throwaway script succeeds against `.env` and logs verified model/voice/token fields | `python scripts/spike_gemini.py`: exits 0, prints non-zero LLM tokens, valid tool call, 3 WAV byte lengths > 0, and non-zero TTS audio tokens | S | none |
| S-001 | Walking skeleton: FastAPI + SSE + subject validation + locked Mock TTS toggle | R-001, R-010 | Browser loads start screen, validates subject, locks Mock TTS, streams a 1-turn stub SSE sequence | Start `uvicorn app.main:app`; submit `""` and 101-char string -> validation error without starting; submit `"Walking by faith in hard seasons"` with Mock TTS on -> toggle locks disabled, stub turn streams on timed pacing, `pytest tests/test_validation.py` passes | M | SP-001 |
| S-002 | Hidden Seeder, 7-turn Preacher/Congregation loop, and deterministic Heat/substance gating | R-002, R-003, R-004, R-005 | Full 7-turn service runs in Mock TTS with hidden seed withheld, real-time tone adaptation, and gated Heat Index updates | `pytest tests/test_orchestrator.py` passes (seed bounds, substance<=2 blocks Heat increase, 7-turn normal `completed`, Preacher context excludes secret reason); run Mock TTS service in browser -> 7 movements render with cues, callouts, Heat Index, and no secret reason shown during service | M | S-001 |
| S-003 | Dual-bound circuit breakers (quenched & Shout climax) and post-service reveal | R-006, R-007, R-012 | Services ending at Heat <= 2, >= 9, or turn 7 emit closing movement (when triggered) and validated backstory reveal | `pytest tests/test_breakers_reveal.py` passes (Heat<=2 triggers 1 benediction + `quenched`; Heat>=9 triggers Shout event + 1 climax + `shout`; incomplete reveal payload rejected with error); browser displays outcome, mood, secret reason, turn scores, and closing summary | M | S-002 |
| S-004 | Agentic organ catalog playback (beds, stabs, Shout) and dynamic sanctuary visuals | R-008, R-014 | Browser plays validated looping organ beds, end-of-phrase stabs, and `shout.mp3` while shifting sanctuary visual bands | `pytest tests/test_organ_catalog.py` passes (unknown cue rejected, state preserved); run browser service -> active organ cue name displays, bed loops / stab fires on phrase end, sanctuary CSS theme visibly shifts across cold/warming/heightened/shout bands | M | S-003 |
| S-005 | Live Gemini TTS sequential playback, 40% auto-ducking, and session telemetry panel | R-009, R-010, R-011, R-013 | Live synthesized Preacher + Male/Female Congregation voices play sequentially without overlap, ducking organ/Shout to 40%, with live telemetry | `pytest tests/test_tts_telemetry.py` passes (TTS error emits visible error + text fallback; Mock TTS keeps `tts_audio_tokens == 0`); run live TTS service in browser -> distinct voices play sequentially to completion, organ/Shout gain drops to 40% during speech and restores after, telemetry panel shows non-zero LLM tokens, tool calls, and TTS audio tokens | M | S-004 |
| S-006 | Containerize for Google Cloud Run Free Tier and run local container smoke test | R-001, R-003, R-009, R-010, R-011, R-012 | Docker image builds and serves the full app on `$PORT` via `uvicorn` | `docker build -t sunday-service .` and `docker run -p 8080:8080 --env-file .env sunday-service`: `GET http://localhost:8080/` returns 200 and one full Mock TTS service completes with reveal and telemetry | S | S-005 |

Notes:
- Total effort: `2 S + 5 M = 6.0 sessions` (~9–12 hours), within the 8–12 hour target (24 hour max) appetite.
- If `SP-001` discovers any model ID or `google-genai` parameter mismatch, log the result in `docs/ENGINEERING_LOG.md` and stop for SPEC constraint update before starting `S-001`.

## SP-001 Verify Gemini LLM tools, structured output, TTS WAV, voices, and token metadata

Builds: A timeboxed verification script exercising `gemini-3.1-flash-lite` (function calling + `response_schema` + `usage_metadata`) and `gemini-3.8-flash-lite-tts` (native WAV output for 3 prebuilt voices + `usage_metadata` audio token counts).
Touches: Gemini Agent & TTS Adapters (throwaway spike script only; no production app files).
Interfaces: `google-genai` client using `GEMINI_API_KEY` from `.env` (constraint: `gemini-3.1-flash-lite`, `gemini-3.8-flash-lite-tts`; `D-003`, `R-008`, `R-009`, `R-011`).
Not in this slice: FastAPI server or browser UI (`S-001`); production prompt wording or orchestrator loop (`S-002`).

## S-001 Walking skeleton: FastAPI + SSE + subject validation + locked Mock TTS toggle

Builds: FastAPI server serving static UI + `static/audio/`; Pydantic models for `DC-01`–`DC-07`; subject length validation (trimmed 1..100 chars, visible error on invalid input per `R-001`); pre-service Mock TTS toggle locked during active service (`R-010`); end-to-end SSE stream emitting a stubbed 1-turn sequence rendered with timed pacing in the browser.
Touches: API & SSE Layer, Browser Stage UI & Web Audio Engine.
Interfaces: `GET /` (stage UI), `GET /api/service/stream?subject=...&mock_tts=...` (SSE stream validating `ServiceInput` `DC-01`, `D-001`, `D-003`, `R-001`, `R-010`), `ServiceInput` (`DC-01`), `SessionTelemetry` (`DC-07`).
Not in this slice: Real Gemini LLM calls (`S-002`), circuit breakers or reveal (`S-003`), organ Web Audio (`S-004`), live Gemini TTS (`S-005`), auth/DB (`non_goals`).

## S-002 Hidden Seeder, 7-turn Preacher/Congregation loop, and deterministic Heat/substance gating

Builds: Pre-Service Seeder (`DC-02`, Heat 3..7, secret reason and mood withheld from Preacher and UI; error on invalid seed per `R-002`); 7-turn alternating Preacher/Congregation orchestrator (`R-003`, final-movement signal on turn 7, normal `completed` when Heat stays 3..8); Preacher 3–5 sentence movements adapting tone from pushed `implicit_cues` and `explicit_call` (`R-004`); Congregation tool calls (`submit_feedback`, optional `emit_callout` max 5 words with male/female voice, 1–3 cues from closed `DC-04` catalog, `substance_score` 1..5, `resonance_score` 1..5) with validation errors on invalid args and deterministic orchestrator Heat Index update blocking increases when `substance_score <= 2` (`R-005`).
Touches: Service Orchestrator, Gemini Agent & TTS Adapters, API & SSE Layer, Browser Stage UI.
Interfaces: `HiddenCongregationSeed` (`DC-02`, `R-002`), `PreacherMovementRecord` (`DC-03`, `R-004`), `CongregationToolFeedback` (`DC-04`, `R-005`), `compute_heat_index(current_heat, substance_score, resonance_score) -> int` (`D-002`, `R-005`), Gemini tools `submit_feedback` / `emit_callout` (`D-003`, `R-005`), SSE events `service_started`, `preacher_movement`, `congregation_feedback`, `error` (`D-001`).
Not in this slice: Low-spirit benediction / Shout eruption breakers and reveal (`S-003`), organ playback (`S-004`), live TTS (`S-005`), configurable movement count (`later`).

## S-003 Dual-bound circuit breakers (quenched & Shout climax) and post-service reveal

Builds: Circuit breaker on `heat_index <= 2` halting remaining regular turns and directing one 3–5 sentence closing benediction (`closing_mode="benediction"`, outcome `"quenched"`, `R-006`); circuit breaker on `heat_index >= 9` emitting Shout trigger + eruption state and directing one 3–5 sentence celebratory climax movement (`closing_mode="shout_climax"`, outcome `"shout"`, `R-007`); Congregation closing summary + validated `ServiceReveal` (`DC-06`) rendering outcome, hidden mood, secret reason, turn-by-turn Heat/substance/resonance progression, and summary, or visible error if required fields are missing (`R-012`).
Touches: Service Orchestrator, Gemini Agent & TTS Adapters, API & SSE Layer, Browser Stage UI.
Interfaces: `ServiceReveal` (`DC-06`, `R-012`), `PreacherMovementRecord.closing_mode` (`DC-03`, `R-003`, `R-006`, `R-007`), SSE events `shout_triggered`, `service_reveal`, `service_ended` (`D-001`, `D-002`, `D-003`).
Not in this slice: Actual `shout.mp3` and organ audio playback (`S-004`), live voice synthesis (`S-005`), selectable church archetypes (`later`).

## S-004 Agentic organ catalog playback (beds, stabs, Shout) and dynamic sanctuary visuals

Builds: Preacher `select_organ_cue` tool validated strictly against `DC-05` catalog (rejecting unknown IDs with visible error while preserving active organ state per `R-008`); browser Web Audio organ controller playing looping beds under speech, one-shot stabs at phrase end, and `shout.mp3` on Shout trigger while displaying the active organ sound name (`R-008`, `R-007`); dynamic sanctuary CSS mood bands (`cold` <= 2, `warming` 3–5, `heightened` 6–8, `shout` >= 9) updating visibly as Heat Index changes (`R-014`).
Touches: Gemini Agent & TTS Adapters, Service Orchestrator, Browser Stage UI & Web Audio Engine.
Interfaces: Gemini tool `select_organ_cue(cue)` validated against `DC-05` (`D-003`, `R-008`), SSE event `organ_cue` + `PreacherMovementRecord.organ_cue` (`DC-03`, `DC-05`, `D-001`), static assets `/static/audio/*.mp3` (`DC-05`), sanctuary theme band state (`R-014`).
Not in this slice: Live Gemini TTS voice synthesis or 40% auto-ducking (`S-005`), manual user organ overrides (`non_goals`).

## S-005 Live Gemini TTS sequential playback, 40% auto-ducking, and session telemetry panel

Builds: Gemini TTS adapter (`gemini-3.8-flash-lite-tts`, native WAV) synthesizing every Preacher movement (passing `vocal_direction`) and non-silent Congregation explicit callout (male/female voices) when Mock TTS is disabled, encoded inline as base64 WAV in SSE (`R-009`, `D-001`); visible error + text-only fallback on TTS failure/safety rejection (`R-009`); browser Web Audio sequential playback queue preventing overlapping voices and ducking active organ bed / `shout.mp3` gain to 40% baseline during vocal playback, restoring afterward (`R-009`, `R-013`); Mock TTS bypass keeping `tts_audio_tokens == 0` (`R-010`); live cumulative telemetry panel displaying `llm_tokens`, `tool_calls`, and `tts_audio_tokens` (`R-011`, `DC-07`).
Touches: Gemini Agent & TTS Adapters, Service Orchestrator, API & SSE Layer, Browser Stage UI & Web Audio Engine.
Interfaces: `synthesize_speech(text, voice, vocal_direction) -> (wav_bytes, audio_tokens)` (`R-009`, `R-011`, `D-001`), `SessionTelemetry` (`DC-07`, `R-011`), SSE fields `audio_wav_b64` / `audio_error` and event `telemetry_update` (`D-001`, `R-009`, `R-011`), Web Audio `GainNode` ducking ratio `0.4` (`R-013`).
Not in this slice: Cloud Run container packaging (`S-006`), live user microphone input (`non_goals`).

## S-006 Containerize for Google Cloud Run Free Tier and run local container smoke test

Builds: Minimal Python 3.11+ `Dockerfile` and `.dockerignore` packaging the FastAPI app and `static/audio/` for Google Cloud Run Free Tier, binding `uvicorn` to `0.0.0.0:${PORT:-8080}` and reading `GEMINI_API_KEY` from environment.
Touches: API & SSE Layer (deployment packaging only).
Interfaces: `Dockerfile` entrypoint `uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}`, env var `GEMINI_API_KEY` (constraint: local `uvicorn` + Cloud Run Free Tier containerized; `R-001`, `R-003`, `R-009`, `R-010`, `R-011`, `R-012`).
Not in this slice: CI/CD pipelines, custom domains, or persistent databases (`non_goals`).

## Gate report (2026-12-01)

1. pass: All 14 active R-IDs (`R-001`–`R-014`) appear in at least one slice.
2. pass: All 7 slices (`SP-001`, `S-001`–`S-006`) trace to active R-IDs.
3. pass: `D-001`, `D-002`, and `D-003` all carry `Basis: ACTUAL` and explicit Traces.
4. pass: The sole design-blocking unknown (Gemini LLM tools/schema and TTS WAV/voices/token metadata) is converted to `SP-001`.
5. pass: All 9 constraints from `SPEC.md` appear verbatim with their basis in `AGENTS.md`.
6. pass: No slice is size `L` (`2 S + 5 M = 6.0 sessions`).
7. na: Greenfield situation; no `to_delete` or `invariants_to_preserve` directives.
8. pass: `docs/ENGINEERING_LOG.md` created with `log_standard@2` header and `L-001`–`L-003` for `D-001`–`D-003`.
9. pass: Every slice includes a full detail block and names D-IDs, R-IDs, or DC-IDs in `Interfaces`.
Summary: Locked T1 greenfield design and 6.0-session vertical-slice plan for `Sunday_Service` (`SPEC.md` v0.1). Decided on inline base64 WAV over SSE with a client sequential Web Audio queue (`D-001`), deterministic orchestrator Heat Index & substance gating (`D-002`), and Pydantic boundary contracts with hybrid Gemini native tool calling and structured output (`D-003`), preceded by a timeboxed Gemini API spike (`SP-001`). Deferred items remain in `SPEC.md` `later` (configurable movement count/thresholds and selectable church archetypes); `non_goals` (auth/DB, manual overrides, live mic) remain excluded.
