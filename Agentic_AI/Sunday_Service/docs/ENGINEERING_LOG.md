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


## L-013 Trim T-002: remove redundant client-side reveal validation

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Removed duplicate `ServiceReveal` payload validation in `static/app.js` `renderReveal`.
Why: Removed redundant internal validation violating `B4` and `T1`; the backend already validates `ServiceReveal` via Pydantic before streaming `service_reveal`.
Basis: ACTUAL
Evidence: Commit `5b4fc18`; 8 lines removed; `pytest` 43 passed, 0 failed, 0 skipped.
Traces: T-002, L-007, R-012
Status: active


## L-014 Trim T-003: remove redundant _normalize_int helper

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Deleted the single-call-site `_normalize_int` helper and score normalization loop in `app/gemini_agents.py`.
Why: Removed redundant coercion violating `B4` and `B2`; Pydantic v2 `CongregationToolFeedback` already coerces whole floats to `int` and rejects fractional floats.
Basis: ACTUAL
Evidence: Commit `a631815`; 9 lines removed; `pytest` 43 passed, 0 failed, 0 skipped.
Traces: T-003, L-006, R-005
Status: active


## L-015 Trim T-005: remove redundant .stage.eruption class and selector

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Removed the redundant `.eruption` class toggle in `static/app.js` and duplicate `.stage.eruption` CSS selector in `static/styles.css`.
Why: Removed dead code violating `B7` and `B1`; `stage.dataset.band = "shout"` and `.stage[data-band="shout"]` already apply the identical styling.
Basis: ACTUAL
Evidence: Commit `2efbaa5`; 3 lines removed; `pytest` 43 passed, 0 failed, 0 skipped.
Traces: T-005, L-007, L-008, R-007, R-014
Status: active


## L-016 Trim T-004: inline pass-through handleQueuedEvent wrapper

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Inlined single-call-site `handleQueuedEvent` directly into `drainQueue` in `static/app.js`.
Why: Removed pass-through wrapper violating `B3` and `B2` with no other callers.
Basis: ACTUAL
Evidence: Commit `7df440f`; 3 lines removed net; `pytest` 43 passed, 0 failed, 0 skipped.
Traces: T-004, L-005, R-009, R-010
Status: active


## L-017 Trim T-006: remove unused client parameter from GeminiAgentAdapter

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Removed the unused `client` constructor parameter from `GeminiAgentAdapter.__init__` in `app/gemini_agents.py`.
Why: Removed a parameter violating `B5` whose value never varied across production or test callers.
Basis: ACTUAL
Evidence: Commit `6d739ba`; 1 parameter simplified; `pytest` 43 passed, 0 failed, 0 skipped.
Traces: T-006, L-006
Status: active


## L-018 Trim T-007: remove unused env_path parameter from load_api_key

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Removed the unused `env_path` parameter from `load_api_key` in `app/gemini_agents.py` and referenced `ENV_PATH` directly.
Why: Removed a parameter violating `B5` whose value never varied across callers.
Basis: ACTUAL
Evidence: Commit `ddd4ca0`; 1 parameter simplified; `pytest` 43 passed, 0 failed, 0 skipped.
Traces: T-007, L-006
Status: active


## L-019 Trim TT-001: drop source-grepping JS test covering Should item R-013

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Dropped `test_r004_r007_r013_ui_hides_preacher_notes_and_sets_shout_full_volume` and unused `Path` import from `tests/test_tts_telemetry.py`.
Why: Removed a coupled source-grepping test violating `B10` and `T1` test scope (`R-013` is a `Should` item).
Basis: ACTUAL
Evidence: Commit `054d519`; 8 lines removed; `pytest` 42 passed, 0 failed, 0 skipped.
Traces: TT-001, L-010, R-004, R-007, R-013
Status: active


## L-020 Trim TT-002: rewrite coupled constant and model test for observable behavior

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Replaced internal `TTS_VOICES` dict and direct `PreacherMovementRecord` validator checks in `tests/test_tts_telemetry.py` with `test_r009_stage_notes_stripped_from_spoken_output_and_tts` exercising `run_service`.
Why: Fixed `B10` and `B11` coupling by asserting stage-note stripping through observable service events and TTS input instead of internal constants and direct validator calls.
Basis: ACTUAL
Evidence: Commit `12f9390`; 1 net test line removed; `pytest` 42 passed, 0 failed, 0 skipped.
Traces: TT-002, L-010, R-009
Status: active


## L-021 Trim TC-001: split _run_regular_turns in orchestrator

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Extracted `_emit_congregation_feedback` from `_run_regular_turns` in `app/orchestrator.py` so each function stays under 40 lines with a single responsibility.
Why: Resolved `CL3` and `CL2` readability issues without altering external behavior or SSE event ordering.
Basis: ACTUAL
Evidence: Commit `63c8b91`; `_run_regular_turns` reduced from 47 to 30 lines; `pytest` 42 passed, 0 failed, 0 skipped.
Traces: TC-001, R-003, R-004, R-005, R-006, R-007, R-009, R-011
Status: active


## L-022 Trim TC-002: split generate_preacher_movement in gemini_agents

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Extracted `_build_preacher_prompt` from `generate_preacher_movement` in `app/gemini_agents.py` so prompt assembly and Gemini tool dispatch are separate functions under 40 lines.
Why: Resolved `CL3` and `CL2` readability issues without changing prompt wording or API behavior.
Basis: ACTUAL
Evidence: Commit `46374e1`; `generate_preacher_movement` reduced from 45 to 24 lines; `pytest` 42 passed, 0 failed, 0 skipped.
Traces: TC-002, R-003, R-004, R-008
Status: active


## L-023 Trim TC-003: simplify run_service and _finish_service state threading

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Grouped per-session mutable state in `app/orchestrator.py` into a private `_ServiceState` dataclass, reducing `run_service` from 44 to 26 lines and `_finish_service` from 13 to 5 parameters.
Why: Resolved `CL3` length and parameter-threading complexity while keeping the public `run_service` contract and SSE events identical.
Basis: ACTUAL
Evidence: Commit `60ef6fc`; 75 lines removed net from `app/orchestrator.py`; `pytest` 42 passed, 0 failed, 0 skipped.
Traces: TC-003, R-002, R-003, R-006, R-007, R-012
Status: active


## L-024 Trim TC-004: split startStream in static/app.js

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Extracted `bindStreamListeners` from `startStream` in `static/app.js` so stream creation and `EventSource` listener wiring sit in separate functions under 40 lines.
Why: Resolved `CL3` and `CL2` readability issues without changing SSE event handling.
Basis: ACTUAL
Evidence: Commit `4aee15f`; `startStream` reduced from 41 to 10 lines; `pytest` 42 passed, 0 failed, 0 skipped.
Traces: TC-004, R-001, R-009, R-010
Status: active


## L-025 Trim TC-005: deduplicate repeated fake Gemini adapters in tests

Date: 2026-12-01
Stage: trim
Type: CHANGE
What: Consolidated five duplicated fake Gemini adapter classes across `tests/test_*.py` into one configurable `FakeGeminiAdapter` in `tests/conftest.py`.
Why: Resolved `CL5` duplication across the test suite while preserving every test assertion unchanged.
Basis: ACTUAL
Evidence: Commit `e8d790e`; 49 net test lines removed across `tests/`; `pytest` 42 passed, 0 failed, 0 skipped.
Traces: TC-005, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011, R-012
Status: active

## L-026 Proposal: stop active Web Audio on EventSource network error

Date: 2026-12-01
Stage: trim
Type: PROPOSAL
What: Call `stopAllAudio()` inside `source.onerror` in `static/app.js` so an unexpected SSE disconnect stops looping organ or Shout audio just as `EVENT_HANDLERS.service_error` does.
Why: Noticed while applying `TC-004`; not modified because fixing behavior outside an approved finding is forbidden (`TE6`).
Basis: SPECULATIVE
Evidence: `static/app.js:389-396` (`source.onerror`) omits `stopAllAudio()`, whereas `static/app.js:319-324` (`service_error`) calls `stopAllAudio()`.
Traces: TC-004, R-008, R-009
Status: accepted


## L-027 Close out Sunday_Service trim stage (SPEC v0.1)

Date: 2026-12-01
Stage: close
Type: CLOSE
What: Closed out `Sunday_Service` `SPEC.md` v0.1 after applying 14 of 14 trim findings (`T-001`–`T-007`, `TT-001`–`TT-002`, `TC-001`–`TC-005`) and recording final metrics in `docs/CLOSE-OUT.md`.
Why: Confirms all 12 Must requirements pass at `T1` depth with zero regressions and documents remaining open items (`L-026`, promotion candidates, doc drift).
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`; `pytest` 42 passed, 0 failed, 0 skipped in 1.92s at `06fde2f`; source 1714 lines (-242), tests 347 lines (-58, 20.2% ratio).
Traces: L-026
Status: active


## L-028 Post-trim fixes: mute TTS speaker notes, stabs-only organ catalog, and banner UI theme

Date: 2026-12-01
Stage: build
Type: CHANGE
What: Removed `vocal_direction` text from Gemini TTS input (plus `<...>` tag stripping) while keeping it in Congregation LLM evaluation, narrowed `ORGAN_CATALOG` to stabs and `building` (removing `*_bed`), and placed `static/images/sunday_service.jpg` centered at the top with a matching navy-and-gold palette.
Why: Prevents Gemini TTS from speaking delivery notes aloud, removes distracting background organ loops, and aligns the UI with the sanctuary title banner per user request.
Basis: ACTUAL
Evidence: User instruction (2026-12-01); `pytest` 44 passed, 0 failed, 0 skipped.
Traces: R-004, R-008, R-009, L-010
Status: active


## L-029 Fix organ stab turn timing and add Gemini TTS 10-RPM pacing/retry

Date: 2026-12-01
Stage: build
Type: CHANGE
What: Played queued organ stabs concurrently with Preacher voice playback and awaited completion before advancing to Congregation feedback (`static/app.js`), and added a 10-RPM sliding-window pacer plus bounded `429 RESOURCE_EXHAUSTED` retry in `synthesize_speech` (`app/gemini_agents.py`).
Why: Prevents organ cues from playing during Congregation responses and prevents `gemini-3.8-flash-lite-tts` Tier 1 10-RPM quota failures while leaving non-429 errors unretried.
Basis: ACTUAL
Evidence: User bug report (2026-12-01); `pytest` 45 passed, 0 failed, 0 skipped.
Traces: R-008, R-009
Status: active


## L-030 Smooth TTS pacing (6.2s interval) and escalating 429 backoff

Date: 2026-12-01
Stage: build
Type: CHANGE
What: Replaced the bursty 10-call/61s TTS window with a smooth 6.2s minimum-interval slot reservation and escalating 429 backoff (`2.0s`, `6.5s`, `15.0s`, `30.0s`) without double-counting retries in `app/gemini_agents.py`.
Why: Eliminates both multi-second burst stalls and token-bucket `429 RESOURCE_EXHAUSTED` bursts on `gemini-3.8-flash-lite-tts`.
Basis: ACTUAL
Evidence: User bug report (2026-12-01); `pytest` 45 passed, 0 failed, 0 skipped.
Traces: R-009, L-029
Status: active


## L-031 Fail fast on daily TTS quota and remove blocking 6.2s per-call pacer

Date: 2026-12-01
Stage: build
Type: CHANGE
What: Removed the 6.2s per-call TTS pacer and long 53.5s backoff in `app/gemini_agents.py`, keeping up to 2 short retries (`<= 10s`) only for transient per-minute `429` errors while failing immediately on daily quota (`PerDay`) and non-429 errors.
Why: Prevents startup/turn stalls when `GenerateRequestsPerDayPerProjectPerModel` (100 RPD on `gemini-3.8-flash-lite-tts` Tier 1) is exhausted so text fallback renders immediately.
Basis: ACTUAL
Evidence: User bug report showing `GenerateRequestsPerDayPerProjectPerModel` limit 100 (`retryDelay: 13107s`); `pytest` 45 passed, 0 failed, 0 skipped.
Traces: R-009, L-030
Status: active


## L-032 Update SPEC.md to v0.2 and remove unused sound bed MP3s

Date: 2026-12-01
Stage: build
Type: PLAN_CHANGE
What: Bumped `SPEC.md` to `version="0.2"` (aligning `R-008`, `R-009`, `R-013`, `DC-03`, `DC-05`, TTS voice constraint, and `<change_log>` with stabs-only Preacher-turn organ playback, silent TTS speaker notes, Shout baseline gain 1.0, and fail-fast daily TTS quota handling) and deleted the 4 unused sound bed files (`solemn_bed.mp3`, `reflective_bed.mp3`, `urgent_bed.mp3`, `joyful_bed.mp3`) from `static/audio/`.
Why: Keeps `SPEC.md` and `static/audio/` synchronized with the implemented behavior after dropping organ beds.
Basis: ACTUAL
Evidence: User instruction (2026-12-01); `git grep "_bed"` shows only the negative test in `tests/test_organ_catalog.py`; `pytest` 45 passed, 0 failed, 0 skipped.
Traces: R-008, R-009, R-013, L-028, L-029, L-031
Status: active

## L-033 Stop audio when the event stream fails

Date: 2026-12-25
Stage: build
Type: CHANGE
What: `source.onerror` in `static/app.js` now calls `stopAllAudio()` (accepts L-026).
Why: A dropped connection left organ or Shout audio looping.
Basis: ACTUAL
Evidence: User instruction on 2026-12-25; `node --check static/app.js` exited 0; not tried in a browser.
Traces: L-026, R-008, R-009
Status: active
