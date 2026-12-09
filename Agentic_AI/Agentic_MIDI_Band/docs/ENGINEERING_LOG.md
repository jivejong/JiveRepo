# Engineering log: Agentic_MIDI_Band

Opened: 2026-12-08
SPEC version: 0.1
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
