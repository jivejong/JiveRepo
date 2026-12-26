# Engineering log: Rap_Battle

Opened: 2026-11-29
SPEC version: 0.2
Lock: tier T1; situation greenfield; style idiomatic_pragmatist
Standard: engineering-log-standard 2

## L-001 Select FastAPI, SSE, and Vanilla HTML/CSS/JS web stack

Date: 2026-11-29
Stage: design
Type: DECISION
What: Selected a single-process FastAPI backend serving Vanilla HTML/CSS/JS (Web Audio API) with Server-Sent Events (SSE) for live battle streaming.
Why: Satisfies the no-Streamlit constraint with minimal components and gives direct Web Audio control for instant vocal stops and 40% beat auto-ducking within the 8-12h appetite.
Basis: ACTUAL
Evidence: User selected Option A on 2026-11-29; traces to R-001, R-004, R-005, R-007-R-011, R-015, and no-Streamlit/appetite constraints.
Traces: D-001, R-001, R-004, R-005, R-007, R-008, R-009, R-010, R-011, R-015
Status: active

## L-002 Use direct Python asyncio state machine with google-genai SDK

Date: 2026-11-29
Stage: design
Type: DECISION
What: Selected a direct Python asyncio state machine calling google-genai (gemini-3.1-flash-lite) with parallel Heat Index evaluation and immediate SSE interrupt signaling at Heat Index >= 8.
Why: Avoids framework overhead while providing deterministic turn control, strict validation, exact SDK token/tool accounting, and clean mid-verse playback cancellation.
Basis: ACTUAL
Evidence: User selected Option A on 2026-11-29; traces to R-002-R-006, R-009-R-014, and gemini-3.1-flash-lite/appetite constraints.
Traces: D-002, R-002, R-003, R-004, R-005, R-006, R-009, R-010, R-011, R-012, R-013, R-014
Status: active

## L-003 Use ElevenLabs REST TTS with base64 SSE delivery and Web Audio playback

Date: 2026-11-29
Stage: design
Type: DECISION
What: Selected ElevenLabs REST TTS (MP3) per utterance embedded as base64 in SSE events and played via browser Web Audio API with GainNode auto-ducking.
Why: Enables exact character-based TTS credit tracking, clean text-only error fallback, zero-call Mock TTS mode, and deterministic vocal cut and 40% beat ducking.
Basis: ACTUAL
Evidence: User selected Option A on 2026-11-29; traces to R-005, R-007, R-008, R-011, R-015, and ElevenLabs Free Tier constraint.
Traces: D-003, R-005, R-007, R-008, R-011, R-015
Status: active

## L-004 Target local uvicorn execution first with deferred Google Cloud Run deployment

Date: 2026-11-29
Stage: design
Type: DECISION
What: Build and verify all features locally via uvicorn first, and containerize for Google Cloud Run (Free Tier) as a deferred final slice.
Why: Aligns with the user's local-first workflow while preserving a stateless, env-var-configured, SSE-capable path to a public URL.
Basis: ACTUAL
Evidence: User selected Option B (deferred after local) on 2026-11-29; traces to R-001 and no-DB/no-auth/free-tier-host constraints.
Traces: D-004, R-001
Status: active

## L-005 Define static beats.json manifest, CSS lighting presets, and 1-100 Judge scoring scale

Date: 2026-11-29
Stage: design
Type: DECISION
What: Defined a 10-slot static beats.json manifest (placeholder audio until edited files are swapped in), 5 CSS lighting themes with 3 strobe states, and a 1-100 integer Judge scoring scale per MC.
Why: Unblocks end-to-end build and boundary rejection without waiting for edited audio files, and finalizes the Judge verdict schema with zero extra dependencies.
Basis: ACTUAL
Evidence: User selected Option A for beat manifest and Judge scale on 2026-11-29 and delegated lighting presets under P4; traces to R-005, R-009, R-010, R-012, DC-03, DC-04.
Traces: D-005, R-005, R-009, R-010, R-012
Status: active

## L-006 Verify gemini-3.1-flash-lite SDK behavior (SP-001)

Date: 2026-11-29
Stage: build
Type: SPIKE
What: Confirmed valid model ID `gemini-3.1-flash-lite`, simultaneous `tools` + `response_schema` behavior (returns `function_calls` with `text=None`, requiring a follow-up turn for JSON), and integer `prompt_token_count` / `candidates_token_count` on `usage_metadata`.
Why: Resolves the `google-genai` call contract and token accounting attributes before building `S-002`–`S-005`.
Basis: ACTUAL
Evidence: `python scripts/spike_gemini.py` exited 0 (`prompt_token_count=160, candidates_token_count=46`); `docs/KICKOFF/DESIGN.md` `SP-001` Result line.
Traces: S-001, SP-001, D-002, R-003, R-009, R-010, R-011
Status: active

## L-007 Complete walking skeleton (S-002)

Date: 2026-11-29
Stage: build
Type: SLICE
What: Built FastAPI battle API, Gemini 3.1 Flash Lite verse generator with 8-bar and no-filler validation, asyncio 3-round SSE orchestrator, and Vanilla HTML/CSS/JS UI with locked Mock TTS toggle.
Why: Delivers the end-to-end walking skeleton for subject validation, alternating 8-bar rounds, and Mock TTS timed playback.
Basis: ACTUAL
Evidence: `python -m pytest tests\test_s002.py -v` (6 passed) and live uvicorn SSE check (`VERSE_COMPLETE_COUNT: 6`, `tts_credits: 0`).
Traces: S-002, D-001, D-002, R-001, R-002, R-003, R-008, DC-01, DC-02
Status: active

## L-008 Add parallel Heat Index, Security interrupt, and DQ verdict (S-003)

Date: 2026-11-29
Stage: build
Type: SLICE
What: Added parallel Gemini Heat Index evaluation (1-10 validation), mid-verse Security mic-cut with Web Audio /static/audio/scratch3.wav SFX at Heat Index >= 8, and immediate disqualification verdict for the opposing MC.
Why: Completes mid-verse moderation and instant DQ termination before round-3 judging and stage controls.
Basis: ACTUAL
Evidence: `python -m pytest tests\test_s003.py -v` (11 passed), `python -m pytest tests\ -v` (17 passed), and live uvicorn check (`SFX: 200 172164`, `HEAT_UPDATES: 3`).
Traces: S-003, D-002, R-004, R-005, R-006, DC-02, DC-04
Status: active

## L-009 Add Moderator intro, coin toss, and safe-completion Judge verdict (S-004)

Date: 2026-11-29
Stage: build
Type: SLICE
What: Added Moderator pre-round-1 subject introduction and coin toss (defaulting to East Coast if omitted) plus 1-100 Judge scoring and rationale on safe 3-round completion with missing-field error handling.
Why: Completes the full battle lifecycle from opening coin toss to Judge decision.
Basis: ACTUAL
Evidence: `python -m pytest tests\test_s004.py -v` (6 passed), `python -m pytest tests\ -v` (23 passed), and live uvicorn check (`INTRO` + `VERDICT`).
Traces: S-004, D-002, D-005, R-012, R-013, R-014, DC-04
Status: active

## L-010 Add dynamic beats, CSS stage lighting, and session telemetry (S-005)

Date: 2026-11-29
Stage: build
Type: SLICE
What: Added 10-track beats.json manifest, Web Audio looping beat player, 5 CSS lighting themes + 3 strobe states, boundary-validated change_beat/change_lighting tool calls, and live Session Telemetry panel.
Why: Enables agent-controlled stage atmosphere and real-time token/tool/TTS credit observability.
Basis: ACTUAL
Evidence: `python -m pytest tests\test_s005.py -v` (6 passed), `python -m pytest tests\ -v` (29 passed), and live uvicorn check (`MANIFEST: 200 10`, `BEATS: 5`, `LIGHTS: 6`, `llm_tokens: 6810`, `tool_calls: 9`).
Traces: S-005, D-001, D-002, D-005, R-009, R-010, R-011, DC-03, DC-05
Status: active

## L-011 Add live ElevenLabs TTS, error fallback, and 40% beat auto-ducking (S-006)

Date: 2026-11-29
Stage: build
Type: SLICE
What: Added ElevenLabs REST TTS client with role voice IDs and character credit tracking, SSE base64 MP3 delivery with text-only tts_error fallback, Web Audio 40% beat auto-ducking, and ElevenLabs footer attribution.
Why: Completes live voice playback with graceful error handling and automatic beat ducking.
Basis: ACTUAL
Evidence: `python -m pytest tests\test_s006.py -v` (6 passed) and `python -m pytest tests\ -v` (35 passed).
Traces: S-006, D-003, R-007, R-008, R-011, R-015, DC-05
Status: active

## L-012 Add Docker containerization and Cloud Run deploy readiness (S-007)

Date: 2026-11-29
Stage: build
Type: SLICE
What: Added Dockerfile, .dockerignore, requirements.txt, and Cloud Run deploy checklist (docs/CLOUD_RUN_DEPLOY.md) running uvicorn on 0.0.0.0:$PORT with SSE-safe headers.
Why: Completes stateless containerized packaging ready for Google Cloud Run deployment.
Basis: ACTUAL
Evidence: `docker build -t rap-battle .` (exit 0), containerized `GET /` (200) + Mock TTS battle (`event: verdict`), and `python -m pytest tests\ -v` (35 passed).
Traces: S-007, D-001, D-004, R-001
Status: active

## L-013 Delete completed spike_gemini.py script (T-007)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Deleted the unreferenced `scripts/spike_gemini.py` exploration script after user approval of `T-007`.
Why: Breaks B7 (unused code); SP-001 findings are already recorded in `docs/kickoff/DESIGN.md` and `L-006`.
Basis: ACTUAL
Evidence: Commit `402bb42`; 111 lines removed; `python -m pytest tests/ -v` (35 passed, 0 failed, 0 skipped).
Traces: SP-001, L-006
Status: active

## L-014 Delete unreachable battle_complete SSE listener (T-002)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Deleted the unreachable `battle_complete` EventSource listener in `static/app.js` per `T-002`.
Why: Breaks B7 (dead code) because the `verdict` listener always fires first and closes `activeSource`.
Basis: ACTUAL
Evidence: Commit `ceb94d2`; 9 lines removed; `python -m pytest tests/ -v` (35 passed, 0 failed, 0 skipped).
Traces: R-002, L-007, L-008
Status: active

## L-015 Delete unused _noop_tts default callback (T-005)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Deleted unused `_noop_tts` function and default parameter binding in `app/orchestrator.py` per `T-005`.
Why: Breaks B7 (unused code); the sole caller `app/main.py` always passes `synthesize_speech`.
Basis: ACTUAL
Evidence: Commit `b0c282d`; 4 lines removed; `python -m pytest tests/ -v` (35 passed, 0 failed, 0 skipped).
Traces: R-008, L-011
Status: active

## L-016 Delete write-only BattleSession.active field (T-006)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Deleted the write-only `BattleSession.active` field in `app/models.py` and its `finally` assignment in `app/orchestrator.py` per `T-006`.
Why: Breaks B7 (unused variable); nothing in code or tests reads `session.active`.
Basis: ACTUAL
Evidence: Commit `82efcb6`; 3 lines removed; `python -m pytest tests/ -v` (35 passed, 0 failed, 0 skipped).
Traces: L-007
Status: active

## L-017 Inline pass-through agent factories and callback DI (T-001)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Inlined the five `get_*` pass-through factories in `app/main.py` and removed the six single-implementation `Callable` aliases in `app/orchestrator.py` per `T-001`.
Why: Breaks B2, B3, and B5; `stream_battle_events` has one caller and can invoke `app.agents.*` and `app.tts.synthesize_speech` directly with `_get_client()`.
Basis: ACTUAL
Evidence: Commit `40d9c59`; 106 lines removed net; `python -m pytest tests/ -v` (35 passed, 0 failed, 0 skipped).
Traces: R-002, R-003, R-004, R-005, R-006, R-007, R-012, R-013, R-014, L-007, L-008, L-009, L-011
Status: active

## L-018 Inline single-call-site resolve_voice_id helper (T-003)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Inlined single-call-site `resolve_voice_id` into `synthesize_speech` in `app/tts.py` per `T-003`.
Why: Breaks B2 (helper with fewer than two call sites not named in DESIGN.md).
Basis: ACTUAL
Evidence: Commit `3feff92`; 5 lines removed net; `python -m pytest tests/ -v` (35 passed, 0 failed, 0 skipped).
Traces: R-007, L-011
Status: active

## L-019 Remove unused /assets/audio mount and exists guards (T-004)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Removed the unused `/assets/audio` static mount and redundant `STATIC_DIR.exists()` guard in `app/main.py` per `T-004`.
Why: Breaks B7 (unreferenced route) and B4 (defensive guard ruled out by app layout).
Basis: ACTUAL
Evidence: Commit `8d81663`; 4 lines removed net; `python -m pytest tests/ -v` (35 passed, 0 failed, 0 skipped).
Traces: R-009, L-007, L-010
Status: active

## L-020 Drop Should-item test for R-013 and R-014 (TT-002)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Dropped `test_r013_r014_moderator_intro_and_coin_toss_order` in `tests/test_s004.py` per `TT-002`.
Why: Exceeds Tier T1 test depth (tests Should items R-013 and R-014 rather than Must items).
Basis: ACTUAL
Evidence: Commit `ea6ab36`; 11 lines removed; `python -m pytest tests/ -v` (33 passed, 0 failed, 0 skipped).
Traces: R-013, R-014, L-009
Status: active

## L-021 Drop coupled Should-item test for R-015 (TT-003)

Date: 2026-11-29
Stage: trim
Type: CHANGE
What: Dropped `test_r015_ui_has_40_percent_ducking_and_elevenlabs_attribution` and its unused `Path` import in `tests/test_s006.py` per `TT-003`.
Why: Breaks B10 (source-string assertions) and exceeds Tier T1 test depth (Should item R-015).
Basis: ACTUAL
Evidence: Commit `addf712`; 10 lines removed; `python -m pytest tests/ -v` (32 passed, 0 failed, 0 skipped).
Traces: R-015, L-011
Status: active

## L-022 Close out Rap_Battle trim stage

Date: 2026-11-29
Stage: close
Type: CLOSE
What: Closed out Rap_Battle (`SPEC.md` v0.2, Tier T1) after applying 9 of 17 trim findings (`T-001`–`T-007`, `TT-002`, `TT-003`), removing 242 source lines and 21 test lines.
Why: Completes the trim stage with all Must-level acceptance tests green and deferred clarity/rewrite items documented.
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`; `python -m pytest tests/ -v` at `7709453` (32 passed, 0 failed, 0 skipped in 2.03s).
Traces: L-021
Status: active


## L-023 Add sequential client playback director and beat caching

Date: 2026-11-30
Stage: fix
Type: CHANGE
What: Replaced immediate SSE DOM/audio handlers in `static/app.js` with a sequential event/playback queue (`processQueue`, `playVerse`, `playVocalToEnd`, `beatBufferCache`, and `lastBeatUrl` guard) that plays each speaker to `onended`, paces bars across decoded audio duration, awaits record-scratch SFX before Security speaks, and caches/restarts looping beats.
Why: Eliminates the SSE-vs-playback race condition where the server outran live audio and rendered MC 1 bars/beat changes while the Moderator was still speaking, and prevents dropped backing tracks between MCs.
Basis: ACTUAL
Evidence: `node --check static/app.js` (exit 0); simulated rapid-SSE timeline check verified strict turn ordering; `python -m pytest tests/ -v` (38 passed).
Traces: D-001, R-002, R-005, R-007, R-009, R-015, L-007, L-011
Status: active

## L-024 Add configurable bars, rounds, heat trigger, and 50% beat ducking

Date: 2026-11-30
Stage: fix
Type: CHANGE
What: Added pre-battle UI and API options for `bars_per_verse` (`2, 4, 6, 8`; default `8`), `max_rounds` (`1-3`; default `3`), and `heat_threshold` (`7-10`; default `9`), raised beat auto-ducking (`DUCK_RATIO`) from `0.4` to `0.5`, removed the hardcoded `8-bar` docstring from `VerseOutput`, and trimmed overshoot bars in `validate_verse_bars`.
Why: Gives the user direct control over battle length and moderation sensitivity while preventing Gemini from returning 8 bars when fewer bars are requested and making background beats more audible during vocals.
Basis: ACTUAL
Evidence: Added `tests/test_options.py` (8 tests); `python -m pytest tests/ -v` (38 passed).
Traces: R-001, R-002, R-003, R-005, R-015, DC-01, L-007, L-008, L-011
Status: active

## L-025 Migrate live TTS from ElevenLabs to Google Gemini native TTS

Date: 2026-11-30
Stage: fix
Type: DECISION
What: Replaced ElevenLabs REST TTS in `app/tts.py` with Google Gemini `gemini-3.8-flash-lite-tts` (`response_modalities=["AUDIO"]`, verbatim `contents=text`, per-role prebuilt voices `Fenrir`/`Charon`/`Orus`/`Alnilam`/`Puck` overridable via `GEMINI_VOICE_*`, native `audio/wav` SSE payload, and audio token tracking) and updated UI attribution and `tests/test_s006.py`.
Why: ElevenLabs Free Tier exhausted its 10,000-character monthly quota rapidly and returned HTTP 402 on legacy premade voices; Gemini TTS uses the existing `GEMINI_API_KEY`, includes a Free Tier, and removes the second external API key requirement.
Basis: ACTUAL
Evidence: Live smoke test against `gemini-3.8-flash-lite-tts` returned `audio/wav` (277,468 bytes, 141 audio tokens); `python -m pytest tests/ -v` (38 passed).
Traces: D-003, R-007, R-008, R-011, DC-05, L-003, L-011
Status: active

## L-026 Enforce strict Literal tool schemas and add root README

Date: 2026-11-30
Stage: fix
Type: CHANGE
What: Typed `change_beat` and `change_lighting` in `app/agents.py` with strict `Literal` enums (`BeatId`, `LightingTheme`, `StrobeState`), prompted MCs to select a beat matching their coast, and created `README.md` at the app root.
Why: Prevents Gemini function calling from emitting malformed lighting strings (e.g., `'off, theme:'`) and documents the v1.0 architecture, setup, and test workflow.
Basis: ACTUAL
Evidence: `python -m pytest tests/ -v` (38 passed in 1.98s); `README.md` created and aligned with Gemini TTS and configurable battle options.
Traces: R-009, R-010, DC-03, L-010
Status: active

## L-027 Polish stage UI with banner, MC backdrops, 2s turn pause, and 60% beat mix

Date: 2026-12-01
Stage: fix
Type: CHANGE
What: Replaced the text title with `/static/images/Banner.jpg`, updated `static/styles.css` to match the banner's cyan/gold/magenta night palette with frosted cards, added a full-viewport faded `#mc-backdrop` (`EastCoast.jpg` / `WestCoast.jpg`) during each MC's verse, increased `TURN_PAUSE_MS` to `2000`, raised `BASE_BEAT_GAIN` to `0.8` and `DUCK_RATIO` to `0.6` with smooth gain ramps, added `beatSource.onended` recovery, and turned off stage lighting (`default` / `off`) and music at the start of `verdict`.
Why: Improves visual polish and stage atmosphere, gives smoother pacing between MCs, ensures louder/more reliable backing tracks, and keeps the judging round clean without leftover strobe lights or looping music.
Basis: ACTUAL
Evidence: `node --check static/app.js` (exit 0); `python -m pytest tests/ -v` (38 passed in 2.12s); user verified live UI.
Traces: D-001, R-009, R-010, R-012, R-015, L-023, L-024
Status: active

## L-028 Update default Gemini TTS role voices

Date: 2026-12-01
Stage: fix
Type: CHANGE
What: Updated `ROLE_VOICE_CONFIG` in `app/tts.py` (and matching defaults in `README.md`) to `Sadachbia` (East Coast MC), `Zubenelgenubi` (West Coast MC), `Charon` (Judges), and `Vindemiatrix` (Moderator/Announcer), keeping `Orus` for Security.
Why: User requested these voices; verified `Sadachbia` (correct Gemini API spelling vs. `Sadachiba`), `Zubenelgenubi`, `Charon`, and `Vindemiatrix` against `gemini-3.8-flash-lite-tts`.
Basis: ACTUAL
Evidence: Live `gemini-3.8-flash-lite-tts` check returned OK for all four voices; `python -m pytest tests/ -v` (38 passed).
Traces: D-003, R-007, L-025
Status: active

## L-029 Switch Moderator host voice to Autonoe

Date: 2026-12-01
Stage: fix
Type: CHANGE
What: Updated the `Moderator` default voice in `app/tts.py` (and `README.md`) from `Vindemiatrix` to `Autonoe`.
Why: User requested `Autonoe` for the host's voice.
Basis: ACTUAL
Evidence: Live `gemini-3.8-flash-lite-tts` check returned `Autonoe OK`; `python -m pytest tests/ -v` (38 passed).
Traces: D-003, R-007, L-028
Status: active

## L-030 Delete stale pre-kickoff docs and the ElevenLabs key

Date: 2026-12-25
Stage: build
Type: CHANGE
What: Deleted `docs/architecture.md`, `docs/tasks.md` and `docs/handoff.md`, and removed `ELEVENLABS_API_KEY` from `docs/CLOUD_RUN_DEPLOY.md`.
Why: The three docs described a stack that was never built, and voices now use Gemini TTS.
Basis: ACTUAL
Evidence: User instruction on 2026-12-25; no other file depends on them (`git grep`; CLOSE-OUT.md and TRIM-REPORT.md mention them as history).
Traces: R-012
Status: active
