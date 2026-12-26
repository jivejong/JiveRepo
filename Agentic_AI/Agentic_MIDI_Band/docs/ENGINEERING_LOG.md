# Engineering log: Agentic_MIDI_Band

Opened: 2026-12-08
SPEC version: 0.1; amended to 0.2 on 2026-12-10 (see L-037)
Lock: tier T1; situation greenfield; style systems_low_level
Standard: engineering-log-standard 2

## L-001 Two-stage agent pipeline (Keys + Drums parallel -> Bass)

Date: 2026-12-08
Stage: design
Type: DECISION
What: Run Keys (producing bpm, key, chords[4], keys) and Drums concurrently in Stage 1, then run Bass in Stage 2 reading Stage 1's new chords and kick hits.
Why: Satisfies R-006 chord-and-kick alignment and Keys harmony ownership in two LLM round-trips instead of three, improving lookahead margin under R-002 and R-004.
Basis: ACTUAL
Evidence: SPEC.md R-002, R-004, R-005, R-006, R-012, DC-01, DC-05, DC-06; constraint gemini-3.1-flash-lite via google-genai; user selection 2026-12-08.
Traces: D-001, R-002, R-004, R-005, R-006, R-012, DC-01, DC-05, DC-06
Status: active

## L-002 Tempo-relative shared cycle deadline and stage cap

Date: 2026-12-08
Stage: design
Type: DECISION
What: Set total cycle deadline to 0.85 * (960 / bpm) seconds and per-stage timeout to min(remaining_deadline, clamp(0.45 * (960 / bpm), 1.5, 6.0)) seconds with per-instrument fallback on timeout.
Why: Scales automatically across 70-160 BPM using only DC-01 bpm while preserving 15% network/swap margin for R-003 and fault isolation for R-004 and R-005.
Basis: ACTUAL
Evidence: SPEC.md R-002, R-003, R-004, R-005, R-016, DC-01; user selection 2026-12-08.
Traces: D-002, R-002, R-003, R-004, R-005, R-016, DC-01
Status: active

## L-003 General MIDI channel and drum note mapping

Date: 2026-12-08
Stage: design
Type: DECISION
What: Map external MIDI to Keys Ch 1, Bass Ch 2, and Drums Ch 10 (kick=36, snare=38, hat=42, perc=39), sending active Note-Off plus CC 123 and CC 120 on Ch 1, 2, 10 on stop or disable.
Why: Meets R-015 with standard GM compatibility and zero extra UI controls while preventing hung notes on external gear.
Basis: ACTUAL
Evidence: SPEC.md R-015, DC-02, DC-03, DC-04; constraint Web MIDI API; user selection 2026-12-08.
Traces: D-003, R-015, DC-02, DC-03, DC-04
Status: active

## L-004 Single-server stateless FastAPI hosting and POST SSE streaming

Date: 2026-12-08
Stage: design
Type: DECISION
What: Serve static UI at /, expose GET /api/config ({auto_jam_cap}), and stream DC-05/DC-06/cycle_error SSE frames from stateless POST /api/cycle consumed via fetch() and ReadableStream.
Why: Transports full DC-01 JSON without server-side session storage or CORS, supports AbortController cancellation, and keeps GEMINI_API_KEY server-side.
Basis: ACTUAL
Evidence: SPEC.md R-002, R-007, R-009, R-012, DC-01, DC-05, DC-06; constraints FastAPI + SSE + Vanilla JS, no DB/auth, .env; user selection 2026-12-08.
Traces: D-004, R-002, R-007, R-009, R-012, DC-01, DC-05, DC-06
Status: active

## L-005 Web Audio lookahead clock, atomic downbeat swap, and GainNode mixer

Date: 2026-12-08
Stage: design
Type: DECISION
What: Drive playback from AudioContext.currentTime with a 25ms/100ms lookahead scheduler, swap pendingPhrase and bpm atomically on Bar 1 Step 0, sync UI via requestAnimationFrame, phase-lock MIDI via performance.now() offset, and route mute/volume through GainNodes.
Why: Ensures glitch-free looping (R-001), exact downbeat swaps (R-003), seamless fallback repetition (R-004), synced playhead/MIDI (R-011, R-015), and click-free mixer controls (R-013, R-014).
Basis: ACTUAL
Evidence: SPEC.md R-001, R-003, R-004, R-011, R-013, R-014, R-015, R-016; constraints Web Audio API, Web MIDI API; user selection 2026-12-08.
Traces: D-005, R-001, R-003, R-004, R-011, R-013, R-014, R-015, R-016
Status: active

## L-006 Server-side Pydantic + deterministic musical sanitizer with client guard

Date: 2026-12-08
Stage: design
Type: DECISION
What: Trigger R-005 fallback on structural failures (timeout, API/JSON error, missing fields, len(bars) != 4), sanitize values (clamp bpm 70-160, vel 0.1-1.0, dur 1-16; drop invalid steps/pitches; keep empty bars []), and validate user text prompts (1-200 trimmed chars) on client and server.
Why: Distinguishes real agent failures (R-005) from numeric/pitch drift (R-010), preserves intentional dropouts like Bar 4 silence (R-006), and blocks invalid prompts with zero LLM calls (R-007).
Basis: ACTUAL
Evidence: SPEC.md R-005, R-006, R-007, R-010, DC-01, DC-02, DC-03, DC-04; user selection 2026-12-08.
Traces: D-006, R-005, R-006, R-007, R-010, DC-01, DC-02, DC-03, DC-04
Status: active

## L-007 SP-001 Gemini structured JSON and 2-stage latency spike

Date: 2026-12-08
Stage: build
Type: SPIKE
What: Verified `gemini-3.1-flash-lite` structured JSON output and 2-stage latency: 3/3 valid DC-02–DC-04 runs averaging 4.52s total (3.92s, 2.71s, 6.94s).
Why: Confirms D-001 2-stage schema compatibility and avg latency inside 5.1s/6.8s budgets while Run 3's 5.52s Stage 1 tail justifies D-002 timeout and R-004/R-005 fallback.
Basis: ACTUAL
Evidence: `python scripts/spike_gemini_latency.py` exited 0 (3/3 valid); `docs/KICKOFF/DESIGN.md` SP-001 Result.
Traces: SP-001, D-001, D-002, R-002, R-004, R-006
Status: active

## L-008 S-001 Walking skeleton: FastAPI host, starter groove synth, and tracker UI

Date: 2026-12-08
Stage: build
Type: SLICE
What: Built FastAPI host (/ and GET /api/config), built-in 4-bar starter groove with Web Audio synth, 25ms/100ms lookahead scheduler, and synced 16-step TR-808 tracker UI.
Why: Satisfies R-001 continuous zero-LLM playback, R-008 request-driven idle default, and R-011 synchronized bar/step/BPM/key/chord display.
Basis: ACTUAL
Evidence: `python -m pytest` (2 passed), `node --check` on synth.js/scheduler.js/main.js (exit 0), and live browser playback confirmed by user on 2026-12-08.
Traces: S-001, R-001, R-008, R-011, D-004, D-005
Status: active

## L-009 S-002 Server boundary sanitizer, musical validation, and fallback isolation

Date: 2026-12-08
Stage: build
Type: SLICE
What: Implemented DC-01..DC-06 Pydantic schemas and deterministic musical sanitizers in app/sanitizer.py with table-driven tests in tests/test_sanitizer.py.
Why: Enforces R-010 value clamping/pitch filtering, R-005 per-instrument structural fallback, and R-007 trimmed prompt bounds per D-006.
Basis: ACTUAL
Evidence: `python -m pytest tests/test_sanitizer.py` (18 passed) and `python -m pytest` (20 passed).
Traces: S-002, R-005, R-007, R-010, DC-01, DC-02, DC-03, DC-04, DC-05, DC-06, D-006
Status: active

## L-010 S-003 2-stage LLM agent orchestrator and POST /api/cycle SSE stream

Date: 2026-12-08
Stage: build
Type: SLICE
What: Implemented the 2-stage Gemini orchestrator (`app/orchestrator.py`) and stateless `POST /api/cycle` SSE endpoint (`app/main.py`) with D-002 tempo-relative deadlines and per-instrument fallback isolation.
Why: Satisfies R-002 background composition, R-004/R-005 fault isolation, R-006 Keys+Drums-to-Bass musical coordination, and R-012 live agent chatter streaming.
Basis: ACTUAL
Evidence: `python -m pytest -v` (25 passed, including 5 in `tests/test_orchestrator_sse.py`) and live `curl.exe -sS -N -X POST http://127.0.0.1:8000/api/cycle` streaming 3 `agent_update` frames and 1 `cycle_ready` frame with C minor chords and empty Bar 4 keys.
Traces: S-003, R-002, R-004, R-005, R-006, R-012, D-001, D-002, D-004, D-006, DC-01, DC-05, DC-06
Status: active

## L-011 S-004 Browser SSE lookahead, atomic downbeat swap, Evolve, and Stage Chatter

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added `static/js/session.js` SSE consumer, `stagePendingPhrase`/`onBarOneStepZero` atomic swap in `static/js/scheduler.js`, and the Evolve button plus live Stage Chatter feed in the tracker UI, fixing a synchronous `stop()` interval leak in `scheduler.js`.
Why: Enables R-002 background composition, R-003 Bar 1 Step 0 phrase/BPM swap, R-004 offline/late repetition, R-008 manual Evolve, and R-012 attributed chatter streaming.
Basis: ACTUAL
Evidence: `node --check` on 4 JS files (exit 0), `node --test tests/test_session_scheduler.mjs` (3 passed), `python -m pytest -v` (25 passed), and live browser verification of Cycle 2 swap with 3 chatter notes and uninterrupted offline EVOLVE fallback.
Traces: S-004, R-002, R-003, R-004, R-005, R-006, R-008, R-012, D-004, D-005, DC-05, DC-06
Status: active

## L-012 S-005 Bandleader prompt, Bar 3-4 queuing, and capped Auto-Jam

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added client prompt validation (1-200 trimmed chars), Bar 3-4 request queuing on Bar 1 Step 0, and Auto-Jam toggle initialized from `/api/config` (`auto_jam_cap`) across `static/js/session.js`, `static/js/scheduler.js`, `static/js/main.js`, and the UI.
Why: Implements R-007 live bandleader steering, R-016 mid-cycle prompt queuing, and R-009 capped Auto-Jam auto-stop.
Basis: ACTUAL
Evidence: `node --check` on 4 JS files (exit 0), `node --test tests/test_session_scheduler.mjs` (6 passed), `python -m pytest -v` (25 passed), and live Chrome verification with `AUTO_JAM_CAP=2` covering invalid prompts, C minor Bar 4 dropout, Bar 3 queuing, and 2->1->0 Auto-Jam stop.
Traces: S-005, R-006, R-007, R-009, R-016, D-004, D-005, D-006, DC-01
Status: active

## L-013 S-006 Per-instrument mute toggles and master volume control

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added per-instrument GainNodes (`drums`, `bass`, `keys`) feeding `masterGain` with smooth ramping in `static/js/synth.js`, plus mute buttons and Master Volume slider in `static/index.html`, `static/style.css`, and `static/js/main.js`.
Why: Satisfies R-013 immediate instrument muting/unmuting, R-014 non-disruptive master volume scaling per D-005, and exposes `isInstrumentMuted` for S-007.
Basis: ACTUAL
Evidence: `node --check` on 4 JS files (exit 0), `node --test tests/test_synth_mixer.mjs tests/test_session_scheduler.mjs` (8 passed), `python -m pytest -v` (25 passed), and live Chrome verification on `http://127.0.0.1:8000` confirming mute/unmute and 0%->100% volume updates without interrupting playback.
Traces: S-006, R-013, R-014, D-005
Status: active

## L-014 S-007 External Web MIDI output router, port selector, and All Notes Off panic

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added `static/js/midi.js` Web MIDI router (Ch 1 Keys, Ch 2 Bass, Ch 10 Drums 36/38/42/39, phase-locked timestamps, active Note-Off + CC 123/120 panic) wired into `static/js/scheduler.js` and the Tracker UI.
Why: Implements R-015 external MIDI output routing, mute gating with R-013, clean panic on stop/disable per D-003/D-005, and graceful disabled state when Web MIDI is unavailable.
Basis: ACTUAL
Evidence: `node --check` on 5 JS files (exit 0), `node --test` on 3 JS test files (11 passed), `python -m pytest -v` (25 passed), and Chrome verification of live MIDI-pending disabled state and unsupported-browser fallback with Web Audio running.
Traces: S-007, R-015, R-013, D-003, D-005
Status: active


## L-015 T-001 delete completed SP-001 spike script

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted `scripts/spike_gemini_latency.py` (207 lines) from the finished codebase.
Why: Completed SP-001 spike script duplicated production schemas/prompts and had zero callers (B1, B7).
Basis: ACTUAL
Evidence: Commit `a149111`; 207 source lines removed; `pytest` (25 passed) and `node --test` (11 passed) green.
Traces: T-001, SP-001, L-007
Status: active


## L-016 T-006 remove unused BassTrack import

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed the unused `BassTrack` import from `app/orchestrator.py`.
Why: Unused import violated B7 with zero references in `app/orchestrator.py`.
Basis: ACTUAL
Evidence: Commit `e4c1a60`; 1 source line removed; `pytest` (25 passed) and `node --test` (11 passed) green.
Traces: T-006, L-010
Status: active


## L-017 T-002 inline dead validate_user_request helper

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted `validate_user_request` from `app/sanitizer.py`, replaced its sole call with `req.user_request.strip()` in `app/orchestrator.py`, and removed its orphan tests (`TT-004`) in `tests/test_sanitizer.py`.
Why: `allow_empty=False` had zero production callers and `BlackboardRequest` already validates `str` and `max_length=200` at the boundary (B4, B5, B7, B11).
Basis: ACTUAL
Evidence: Commit `e94189e`; 12 source lines and 9 test lines removed net; `pytest` (22 passed) and `node --test` (11 passed) green.
Traces: T-002, TT-004, R-007, L-009
Status: active


## L-018 T-003 inline _close_client teardown helper

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Inlined `await client.aio.aclose()` and `client.close()` into `stream_cycle_events` and removed `_close_client` from `app/orchestrator.py`.
Why: Single-call-site reflection helper violated B2 and B4 when `genai.Client` always provides both close methods.
Basis: ACTUAL
Evidence: Commit `8a0a585`; 9 source lines removed net; `pytest` (22 passed) and `node --test` (11 passed) green.
Traces: T-003, R-002, L-010
Status: active


## L-019 T-004 simplify _read_field and drop _MISSING sentinel

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed the `BaseModel` branch and `_MISSING` sentinel from `_read_field` in `app/sanitizer.py`.
Why: All callers pass JSON `dict`s or `None` and reject `None` via explicit type or membership checks (B4, B7).
Basis: ACTUAL
Evidence: Commit `fb5a4ea`; 5 source lines removed net; `pytest` (22 passed) and `node --test` (11 passed) green.
Traces: T-004, R-005, R-010, L-009
Status: active


## L-020 T-005 simplify autoJamCap and getCurrentBar in session.js

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed the unused `autoJamCap` constructor option, emitted field, internal cap check, and `getCurrentBar` guard in `static/js/session.js`, updating `tests/test_session_scheduler.mjs` to call `session.setAutoJamCap(2)`.
Why: Production always validates `/api/config` at the boundary in `main.js` and passes `createScheduler()` with `getCurrentBar` (B4, B5, T1).
Basis: ACTUAL
Evidence: Commit `6f1f1a8`; 3 source lines removed net; `node --check`, `pytest` (22 passed), and `node --test` (11 passed) green.
Traces: T-005, R-009, R-016, L-012
Status: active


## L-021 T-007 drop unused export keywords on internal JS helpers

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed `export` from `pitchToHz`, `pitchToMidi`, `MAX_REQUEST_LEN`, and `extractSseEvents` across `static/js/synth.js`, `midi.js`, and `session.js`.
Why: Internal helpers had zero production importers (B7; `validateUserRequest` export drops with `TT-006`).
Basis: ACTUAL
Evidence: Commit `d3c03ad`; 0 net lines removed; `node --check`, `pytest` (22 passed), and `node --test` (11 passed) green.
Traces: T-007, L-008, L-011, L-012, L-014
Status: active


## L-022 TT-001 drop Should-item R-015 MIDI router tests

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted `tests/test_midi_router.mjs` (98 lines) covering Should requirement R-015.
Why: T1 tests only the acceptance criteria of Must requirements.
Basis: ACTUAL
Evidence: Commit `4f41e3b`; 98 test lines removed; `pytest` (22 passed) and `node --test` (8 passed) green.
Traces: TT-001, R-015, L-014
Status: active


## L-023 TT-002 drop coupled Should-item R-013/R-014 mixer tests

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted `tests/test_synth_mixer.mjs` (92 lines) asserting internal `GainNode` wiring for Should requirements R-013 and R-014.
Why: Tests asserted internal audio-graph wiring and covered Should items rather than Must acceptance criteria (B10, T1).
Basis: ACTUAL
Evidence: Commit `bb2c40d`; 92 test lines removed; `pytest` (22 passed) and `node --test` (6 passed) green.
Traces: TT-002, R-013, R-014, L-013
Status: active


## L-024 TT-003 drop Should-item R-016 queuing test

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed the R-016 mid-cycle queuing test from `tests/test_session_scheduler.mjs`.
Why: T1 tests only the acceptance criteria of Must requirements.
Basis: ACTUAL
Evidence: Commit `56f92a5`; 25 test lines removed; `pytest` (22 passed) and `node --test` (5 passed) green.
Traces: TT-003, R-016, L-012
Status: active


## L-025 TT-005 drop T1 config failure-mode test

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted `test_r004_missing_api_key_emits_cycle_error` from `tests/test_orchestrator_sse.py`.
Why: T1 does not require server-config failure-mode tests beyond Must acceptance criteria.
Basis: ACTUAL
Evidence: Commit `2f8f934`; 8 test lines removed; `pytest` (21 passed) and `node --test` (5 passed) green.
Traces: TT-005, R-004, L-010
Status: active


## L-026 TT-006 drop redundant validateUserRequest test loop

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed the duplicated `validateUserRequest` loop from `tests/test_session_scheduler.mjs` and dropped the final `export` on `validateUserRequest` in `static/js/session.js`.
Why: Assertions duplicated `session.submitUserRequest` coverage in the same R-007 test and left `validateUserRequest` unnecessarily exported (B11, B7).
Basis: ACTUAL
Evidence: Commit `6155b19`; 3 test lines removed net; `node --check`, `pytest` (21 passed), and `node --test` (5 passed) green.
Traces: TT-006, T-007, R-007, L-012
Status: active


## L-027 TC-001 replace nested ternary for Evolve button label

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Replaced the nested ternary in `renderCycleState` (`static/js/main.js`) with plain `if`/`else if`/`else` branches.
Why: Nested ternary violated CL6 readability with no behavioral need.
Basis: ACTUAL
Evidence: Commit `2be75a5`; 2 source lines added for clarity; `node --check`, `pytest` (21 passed), and `node --test` (5 passed) green.
Traces: TC-001, R-008, L-011
Status: active


## L-028 TC-002 catch Exception plainly in _run_stage_two

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Simplified `except (asyncio.TimeoutError, Exception):` to `except Exception:` in `app/orchestrator.py`.
Why: `asyncio.TimeoutError` is a subclass of `Exception`, so listing both was redundant under CL6.
Basis: ACTUAL
Evidence: Commit `4fa90fd`; 0 net lines removed; `pytest` (21 passed) and `node --test` (5 passed) green.
Traces: TC-002, R-004, R-005, L-010
Status: active


## L-029 TC-003 rename generic info and data identifiers

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Renamed `info` to `downbeat` in `static/js/main.js` and `data` to `samples` in `static/js/synth.js`.
Why: Generic `info` and `data` names violated CL1 readability.
Basis: ACTUAL
Evidence: Commit `d32aa4f`; 0 net lines removed; `node --check`, `pytest` (21 passed), and `node --test` (5 passed) green.
Traces: TC-003, R-001, R-003, L-008, L-011
Status: active


## L-030 Add R-011 playhead telemetry acceptance test

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Added an automated `R-011` playhead telemetry acceptance test in `tests/test_session_scheduler.mjs` verifying steps `0..15`, bars `1..4`, BPM, key, and active chord sync with scheduled audio.
Why: Closes the T1 Must verification gap identified at close-out so all 12 Must requirements have passing automated tests.
Basis: ACTUAL
Evidence: 54 test lines added to `tests/test_session_scheduler.mjs`; `pytest` (21 passed) and `node --test` (6 passed) green.
Traces: R-011, S-001, D-005, L-008
Status: active


## L-031 Close out Agentic_MIDI_Band SPEC v0.1

Date: 2026-12-09
Stage: close
Type: CLOSE
What: Closed out `Agentic_MIDI_Band` SPEC v0.1 after applying 16 of 16 trim findings from `docs/trim/TRIM-REPORT.md`, closing the `R-011` test gap, and generating `README.md` and `docs/CLOSE-OUT.md`.
Why: All approved trim changes and all 12 Must verification tests are green on `main` (12/12 Must requirements verified).
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`, `README.md`, and final suite run (21 pytest + 6 node:test passed, 0 failed, 0 skipped).
Traces: L-030
Status: active

## L-032 Add "more cowbell" and "rickroll" prompt easter eggs

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Added two client-side easter eggs in the Bandleader prompt: exact prompt "more cowbell" adds a synthesized Cowbell voice (fixed groove, own mute button, GM note 56 on MIDI Ch 10) layered over every phrase; "rick roll", "rickroll" or "rick astley" stops the band and plays `static/rickroll.mid` through a new Web Audio Standard MIDI File player. New files `static/js/easter.js`, `static/js/midifile.js`, `tests/test_easter_eggs.mjs`; touched `synth.js`, `scheduler.js`, `midi.js`, `main.js`, `index.html`, `style.css`.
Why: User request on 2026-12-10. Neither egg calls the LLM, so R-002/R-007 cycle behavior is unchanged; cowbell is kept outside DC-01..DC-06 tracks so agent cycles cannot overwrite it.
Basis: ACTUAL
Evidence: `node --test tests/test_easter_eggs.mjs tests/test_session_scheduler.mjs` (14 passed), `python -m pytest -q` (21 passed), fake-AudioContext smoke run of all 4433 notes in `static/rickroll.mid` plus GM drum notes 0..127 with no errors. Not yet heard in a real browser.
Traces: R-007, R-013, R-015, L-013, L-014
Deviation: Outside SPEC v0.1 active requirements. Playing `static/rickroll.mid` is an external audio asset, which conflicts with the non-goal "Sample packs or external audio asset downloads" and the zero-external-audio-assets constraint; it was added at the user's explicit direction. Cowbell is a fourth voice outside the Drums/Bass/Keys agent set; it is not an LLM agent.
Status: active


## L-033 Editable BPM / key / chords, Guitar agent, per-instrument volume and sound patches

Date: 2026-12-10
Stage: build
Type: CHANGE
What: (1) BPM, KEY and the four chord slots are now editable (BPM number field, 24-key dropdown, per-bar chord dropdowns limited to the key's diatonic triads/sevenths plus I7 in major and V/V7 in minor); changing the key loads a default progression; `static/js/theory.js` retargets Bass, Keys and Guitar notes onto any changed bar chord; live edits swap the playing phrase via `scheduler.replaceActivePhrase` and `session.notifyPhraseEdited` (discarding any in-flight or staged cycle). (2) Added a fourth LLM agent, Guitar (melody), generated in Stage 2 in parallel with Bass: `GuitarTrack`/`sanitize_guitar` in `app/sanitizer.py`, `GuitarAgentSchema`/`_build_guitar_prompt` in `app/orchestrator.py`, optional `tracks.guitar` in requests (defaults to 4 empty bars), a starter-groove guitar line, MIDI Ch 3. (3) Mixer strips with a volume slider per instrument and sound patches: Bass synth/electric, Keys synth/piano/organ, Guitar clean/distorted; MIDI out sends a GM Program Change per patch.
Why: User request on 2026-12-10. Guitar runs beside Bass in Stage 2 so a cycle still costs two LLM round-trips (D-001, D-002 budgets unchanged). Edits discard stale cycles because those cycles were composed from the pre-edit key, chords and tempo.
Basis: ACTUAL
Evidence: `python -m pytest -q` (23 passed; 4 existing SSE tests updated from 3 to 4 agent updates, 2 added), `node --test tests/test_editing_and_instruments.mjs tests/test_easter_eggs.mjs tests/test_session_scheduler.mjs` (27 passed), headless Chrome run against a local server covering key/BPM/chord edits while stopped and playing, patch changes, per-instrument volume/mute and Stop reset (all checks passed, no page errors), fake-AudioContext run of every patch. Not yet heard by ear; no live Gemini call was made for the Guitar agent.
Traces: R-002, R-003, R-004, R-005, R-006, R-013, R-014, R-015, DC-01, DC-05, DC-06, D-001, D-002, L-010, L-013, L-014
Deviation: Outside SPEC v0.1 active requirements. The SPEC lists "Additional musician agents" under `later`, and manual editing of notes is a non-goal (this edits only BPM, key and chords, not notes). DC-01, DC-03 (shape reused for guitar), DC-05 (`instrument` adds "guitar") and DC-06 gain a `guitar` track; R-005 fallback isolation now covers four agents and the all-fail `cycle_error` needs all four to fail. A user edit during a cycle discards that cycle, which differs from R-003's "swap at Bar 1" for that one cycle. SPEC.md and DESIGN.md were not edited.
Status: active


## L-034 Guitar agent: compact note output, request-following prompt, silence guard, held-line retarget

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Fixed the Guitar agent going silent or ignoring prompts. (1) The agent now returns notes as compact `"step:pitch:dur[:vel]"` strings (`GuitarAgentSchema.bars: list[list[str]]`), expanded by `_expand_compact_note` in `app/sanitizer.py` into the DC-03 event form. (2) Rewrote `_build_guitar_prompt` in `app/orchestrator.py`: it now puts the bandleader request first, defines solo (11-16 notes per bar), drop-out (empty bars) and default (4-8 notes per bar, never empty) behavior, and shows the agent its previous line. (3) `_hold_if_silent`: an all-empty Guitar result holds the previous line unless the request contains a silence word. (4) `static/js/session.js` moves a held (fallback) Bass, Keys or Guitar line onto the new chords with `retargetTracks` in `static/js/theory.js`, and keeps the previous guitar line when a server sends no guitar track.
Why: Live calls showed Guitar taking 3.2 to 14.0 s against the 3.86 s stage-2 cap at 112 BPM (Bass about 2 s), so 2 of 9 and then 2 of 8 live cycles fell back, worst on "play a guitar solo", the request that asks for the most notes. Answers were also sparse (2 to 3 notes per bar) because the old prompt said to leave space and never showed the agent its own line. After a fallback the held line stayed in the old key.
Basis: ACTUAL
Evidence: Before: guitar latency 14.0 s / 4.2 s / 3.2 s for "solo" / "" / "funky". After the compact format: 2.2 / 2.1 / 2.2 s and 1.7 to 2.2 s on repeat. Live `/api/cycle` after the prompt rewrite: 8 of 8 cycles ok, notes per bar 16 for "play a guitar solo", 12 for "make it funky", 12 for "more guitar, bluesy licks", 7 to 8 by default and for "slow and dreamy", 7,7,0,0 for "drop the guitar out for bar 3 and 4". Headless Chrome with real Gemini: "play a guitar solo" swapped in Cycle 2 with a non-fallback GUITAR chatter line. `python -m pytest -q` (27 passed, including compact-note expansion, the prompt contents, the silence guard and its dropout exception) and `node --test` for the held-line retarget.
Traces: R-005, R-006, R-010, R-012, R-020, DC-03, DC-05, D-002, L-010, L-033
Deviation: none against SPEC v0.2. The per-stage timeout numbers in D-002 were not changed; keeping the Guitar call inside them was done by shrinking its output.
Status: active

## L-035 Guitar voices rebuilt as a plucked-string model, plus mixer levels and master limiter

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Replaced the oscillator guitar (which read as a synth when distorted and a piano when clean) with `static/js/guitar.js`: a Karplus-Strong string rendered into an audio buffer per note and patch (cached), played through an amp chain. Clean: the string through a tone filter with a slightly detuned double and fading-in vibrato on held notes. Distorted: the string into an asymmetric tanh clipper, a low cut and a speaker-cabinet low-pass. Rebalanced voice levels (distorted guitar, electric bass) and added a master `DynamicsCompressor` limiter in `static/js/synth.js`.
Why: User reported the guitar patches sounded like a synth and a piano. The cause was the voice design, not the MIDI Program Changes, which only reach an external synth. Offline renders showed the distorted guitar at about 4 times the clean guitar's RMS and the electric bass at about 2.4 times the synth bass; the default mix and the acoustic kit also clipped.
Basis: ACTUAL
Evidence: `node --test tests/test_guitar_voice.mjs` (tuning within 12 cents from 82 Hz to 1318 Hz for both patches, damping of highs, determinism, caching). Real Web Audio offline renders of every patch in headless Chrome: no errors, no NaN. After rebalancing and the limiter, RMS: guitar clean 0.052, distorted 0.060, bass synth 0.046, electric 0.064, 808 kit 0.118, acoustic kit 0.096; default mix peak 0.91 with 0 clipped samples. Not auditioned by ear.
Traces: R-001, R-013, R-014, R-017, R-019, L-033
Deviation: none against SPEC v0.2. Sound quality is unverified by ear and the voice parameters in `GUITAR_VOICES` (decay, brightness, pick position, drive) are expected to need tuning.
Status: active

## L-036 Acoustic drum kit option

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Added a Drums sound choice, 808 or acoustic kit. Drum voices now go through a `KITS` table in `static/js/synth.js` used by both the step sequencer and the General MIDI drum mapper that plays rickroll.mid. The acoustic kit has a pitched-body kick with a beater click, a snare with shell tones and noise wires, a noise-based hat with accented downbeats, and a side-stick for the perc lane, with small random level variation and a random noise start point per hit. MIDI out sends Program Change 25 (808) or 0 (standard kit) on Ch 10, `GM_PROGRAMS.drums` in `static/js/midi.js`.
Why: User request on 2026-12-10.
Basis: ACTUAL
Evidence: `node --test` (34 passed including the Program Change on Ch 10), real Web Audio offline render of both kits (acoustic RMS 0.096, no clipping), headless Chrome UI run switching the kit during playback with no page errors. Not auditioned by ear.
Traces: R-013, R-019, L-033
Deviation: none against SPEC v0.2.
Status: active

## L-037 SPEC v0.2 and README brought in line with the code

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Amended `SPEC.md` to v0.2 with the user's go-ahead. New requirements: R-017 per-instrument volume, R-018 editable BPM, key and chords, R-019 instrument sound choices, R-020 Guitar melody agent, R-021 prompt easter eggs. Amended R-001, R-006, R-013 and R-015 to name Guitar; DC-01, DC-03, DC-05 and DC-06 for the guitar track and compact note text; the sample-asset non-goal and the zero-external-audio-assets constraint now state the bundled rickroll.mid score as the one exception; the note-editing non-goal clarifies that tempo, key and chord edits are allowed; the Percussionist remains under `later`. Updated `README.md`.
Why: The code had moved ahead of the spec; L-032 and L-033 recorded the deviations this entry resolves.
Basis: ACTUAL
Evidence: `SPEC.md` change_log entry 0.2. DESIGN.md and PLAN.md were not edited, so DESIGN D-001 still describes a three-agent, two-stage pipeline; the Guitar agent runs beside Bass in stage 2 (L-033).
Traces: R-001, R-006, R-013, R-015, R-017, R-018, R-019, R-020, R-021, DC-01, DC-03, DC-05, DC-06, L-032, L-033
Deviation: SPEC `gate_report` counts (16 requirements) describe v0.1 and were left as the historical record of that gate.
Status: active

## L-038 DESIGN and PLAN brought to SPEC v0.2

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Updated `docs/KICKOFF/DESIGN.md` and `docs/KICKOFF/PLAN.md` to SPEC v0.2. DESIGN: new components (Music Theory), new decisions D-007 to D-011, amendments to D-001, D-003, D-005 and D-006, spike SP-002, new assumptions and rejected options. PLAN: slices S-008 to S-013 recorded as built (traced to L-032 to L-036), SP-002 added as not yet run, S-003 amended for 4 agent updates, a new gate report dated 2026-12-10.
Why: User request on 2026-12-10, after SPEC v0.2 (L-037) made DESIGN and PLAN stale.
Basis: ACTUAL
Evidence: `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`.
Traces: L-032, L-033, L-034, L-035, L-036, L-037
Deviation: PLAN gate check 5 fails: SPEC constraint 3 gained a parenthetical but AGENTS.md Project constraints still has the v0.1 wording; AGENTS.md was not edited.
Status: active

## L-039 AGENTS.md constraint wording matched to SPEC v0.2

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Updated the zero-external-audio-assets line in `AGENTS.md` Project constraints to the SPEC v0.2 wording, and changed PLAN gate check 5 from fail to pass.
Why: Resolves the deviation recorded in L-038; the user approved the AGENTS.md edit.
Basis: ACTUAL
Evidence: `AGENTS.md` constraint line now equals SPEC.md constraint 3 character for character.
Traces: L-037, L-038
Status: active

## L-040 User confirms new sounds and Guitar latency

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Recorded the user's hands-on check: the sounds (string-model guitar, piano, organ, electric bass, acoustic kit) are good, and the Guitar latency problem appears fixed. Marked S-011 and S-012 done in PLAN and updated the matching assumptions in DESIGN.
Why: Closes the listening pass left open in L-035 and L-036.
Basis: ACTUAL
Evidence: User report on 2026-12-10. This is an observation, not a measurement: SP-002 (Guitar latency at 140 to 160 BPM) has not been run, and no per-cycle fallback rate was logged from the user's session.
Traces: L-034, L-035, L-036, SP-002
Status: active

## L-041 User confirms Guitar responds above 140 BPM

Date: 2026-12-10
Stage: build
Type: CHANGE
What: Recorded the user's report that the Guitar changes with the prompt as it should at tempos above 140 BPM. Updated SP-002's result text and the matching assumption in DESIGN, and the SP-002 note in PLAN. SP-002 stays optional and its exit criteria stay open.
Why: 140 to 160 BPM is where the Guitar stage cap is tightest (3.1 s at 140 BPM, 2.7 s at 160 BPM), so this is the case L-040 left unconfirmed.
Basis: ACTUAL
Evidence: User report on 2026-12-10, exact BPM not stated. This is an observation, not a measurement: no call times or fallback rate were logged, and 160 BPM specifically is not confirmed.
Traces: L-040, SP-002, D-007
Status: active

## L-042 Add requirements.txt and exclude rickroll.mid from the license

Date: 2026-12-25
Stage: build
Type: CHANGE
What: Added `requirements.txt` with pinned versions, and an exception in `license` for `static/rickroll.mid`.
Why: The project had no dependency manifest, and the MIT text read as covering a third-party song.
Basis: ACTUAL
Evidence: User instruction on 2026-12-25; `pytest tests` with these versions: 27 passed.
Traces: L-032
Status: active
