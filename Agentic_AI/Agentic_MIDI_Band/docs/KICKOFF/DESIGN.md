# DESIGN: Agentic_MIDI_Band (SPEC version: 0.1)

## Shape

- `HTTP & SSE API` (FastAPI): serves static UI `/`, `GET /api/config`, and stateless `POST /api/cycle` SSE stream.
- `Agent Orchestrator`: runs Stage 1 (`Keys` + `Drums` parallel) then Stage 2 (`Bass`) via `google-genai` structured JSON within D-002 deadlines.
- `Boundary Sanitizer`: Pydantic schemas + deterministic clamping/pitch filtering + R-005 per-instrument fallback isolation.
- `Session Controller` (JS): holds ephemeral blackboard state (DC-01), validates/queues user prompts, tracks Auto-Jam cap, parses `fetch()` SSE stream.
- `Lookahead Scheduler` (JS): `AudioContext.currentTime` 25ms/100ms lookahead clock, atomic Bar 1 Step 0 swap, `rAF` playhead queue.
- `Synth & Mixer` (JS): Web Audio Drums/Bass/Keys synths, built-in starter groove, per-instrument mute + master `GainNode`s.
- `Web MIDI Router` (JS): `navigator.requestMIDIAccess`, timestamped Ch 1/2/10 note dispatch, All Notes Off panic.
- `Tracker UI` (HTML/CSS/JS): 80s hardware tracker layout (16-step/4-bar readout, chord/BPM/key display, controls, Stage Chatter feed).
- Playback flow: `Lookahead Scheduler` -> `Synth & Mixer` + `Web MIDI Router` + `Tracker UI`.
- Generation flow: `Session Controller` -> `HTTP & SSE API` -> `Agent Orchestrator` + `Boundary Sanitizer` -> SSE DC-05/DC-06 -> `Session Controller` -> `pendingPhrase`.

## Decisions

### D-001 Two-stage agent pipeline (Keys + Drums parallel -> Bass)

Decision: Run Keys (producing `bpm`, `key`, `chords[4]`, `keys`) and Drums (`drums`) concurrently in Stage 1, then run Bass in Stage 2 reading Stage 1's new chords and kick hits.
Options: 3-stage `Keys -> Drums -> Bass` (adds a 3rd sequential LLM hop, compressing 160 BPM budget) | 3-stage `Drums -> Bass -> Keys` (shifts harmony/tempo ownership off Keys and adds a 3rd sequential hop)
Why: Satisfies R-006 (Bass aligns to both new chords and kick hits) and SPEC `<actors>` (Keys owns harmony/tempo) in two LLM round-trips, maximizing margin under R-002 and R-004.
Basis: ACTUAL
Traces: R-002, R-004, R-005, R-006, R-012, DC-01, DC-05, DC-06 | constraint: gemini-3.1-flash-lite via google-genai
Revisit when: SP-001 shows 2-stage p95 latency exceeds 5.1s at 160 BPM or user requests Drums reacting to new chord progressions.
Status: active

### D-002 Tempo-relative shared cycle deadline and stage cap

Decision: Set total cycle deadline to `0.85 * (960 / bpm)` seconds and each stage timeout to `min(remaining_deadline, clamp(0.45 * (960 / bpm), 1.5, 6.0))` seconds, triggering per-instrument fallback on timeout.
Options: Rigid equal split `(0.80 * phrase) / 2` (fast Stage 1 cannot lend slack to Stage 2) | Client-sent `remaining_ms` field (adds non-DC-01 payload field and causes aggressive fallbacks on Bar 2 submissions)
Why: Scales automatically across 70–160 BPM (13.7s–6.0s phrases) using only `bpm` in DC-01, preserves 15% network/swap margin (R-003), and isolates slow agents without stopping audio (R-004, R-005).
Basis: ACTUAL
Traces: R-002, R-003, R-004, R-005, R-016, DC-01
Revisit when: SP-001 or live playback shows frequent timeouts at 140–160 BPM.
Status: active

### D-003 General MIDI channel and drum note mapping

Decision: Route external MIDI as Keys = Ch 1, Bass = Ch 2, Drums = Ch 10 (`kick=36`, `snare=38`, `hat=42`, `perc=39`), and transmit explicit Note-Off for active notes plus CC 123 (All Notes Off) and CC 120 (All Sound Off) on Ch 1, 2, 10 on stop or disable.
Options: Sequential Ch 1/2/3 (fails on GM hardware synths expecting Ch 10 drums) | UI channel selectors per instrument (adds controls not required by R-015, fails D3)
Why: Satisfies R-015 with zero extra UI controls and standard GM compatibility across DAWs and hardware modules while preventing hung notes.
Basis: ACTUAL
Traces: R-015, DC-02, DC-03, DC-04 | constraint: Web MIDI API
Revisit when: User requires custom DAW channel routing per instrument.
Status: active

### D-004 Single-server stateless FastAPI hosting and POST SSE streaming

Decision: Serve the static frontend from FastAPI `/`, expose `GET /api/config` (`{auto_jam_cap}`), and stream `agent_update` (DC-05), `cycle_ready` (DC-06), and `cycle_error` SSE frames from stateless `POST /api/cycle` consumed via `fetch()` + `ReadableStream`.
Options: Two-step `POST /api/cycles` + native `EventSource` `GET` (requires server-side job map and TTL cleanup) | WebSocket `/ws/jam` (violates SSE constraint)
Why: Carries the full DC-01 JSON body without server-side session storage, avoids CORS, supports `AbortController` cancellation, and exposes `.env` cap overrides safely without leaking `GEMINI_API_KEY`.
Basis: ACTUAL
Traces: R-002, R-007, R-009, R-012, DC-01, DC-05, DC-06 | constraint: FastAPI + SSE + Vanilla JS, no DB/auth, .env
Revisit when: Multi-client broadcast or server-side session persistence is added to SPEC.
Status: active

### D-005 Web Audio lookahead clock, atomic downbeat swap, and GainNode mixer

Decision: Schedule step audio and timestamped MIDI `100ms` ahead on a `25ms` timer anchored to `AudioContext.currentTime`, swap `pendingPhrase` and `bpm` atomically on Bar 1 Step 0, update UI via a `requestAnimationFrame` timestamp queue, and route Drums/Bass/Keys through per-instrument `GainNode`s into `masterGain`.
Options: Direct `setInterval` step dispatch (timer jitter risks stutter and MIDI drift) | `AudioWorklet` clock (unnecessary module/message-port complexity for 16th-note steps)
Why: Guarantees glitch-free 4-bar playback (R-001), exact downbeat phrase/BPM swap (R-003), seamless fallback repetition (R-004), phase-locked MIDI (`performance.now() + (t - ctx.currentTime)*1000`, R-015), synced 16-step playhead (R-011), and click-free mute/volume (R-013, R-014).
Basis: ACTUAL
Traces: R-001, R-003, R-004, R-011, R-013, R-014, R-015, R-016 | constraint: Web Audio API, Web MIDI API
Revisit when: Audio jitter or sub-step microtiming (swing/humanization) exceeds `25ms` scheduler precision.
Status: active

### D-006 Server-side Pydantic + deterministic musical sanitizer with client guard

Decision: Trigger R-005 per-instrument fallback on structural failure (timeout, API error, invalid JSON, missing required fields, `len(bars) != 4`), while sanitizing in-range tracks by clamping `bpm` `[70, 160]`, `vel` `[0.1, 1.0]`, `dur` `[1, 16]`, dropping `step ∉ 0..15` and pitches not matching `^[A-G](#|b)?[1-7]$`, deduplicating/sorting drum steps, defaulting invalid Keys `style` to `"stabs"`, truncating `band_note` to 160 chars, permitting empty bars `[]` for dropouts, and enforcing `1..200` trimmed chars on user text requests on both client and server.
Options: Strict reject-all on any out-of-range value (contradicts R-010 clamp/drop criterion) | Client-only validation (pushes LLM boundary enforcement into browser code)
Why: Separates real agent failures (R-005) from minor LLM numeric/pitch drift (R-010), preserves intentional dropouts like Bar 4 silence (R-006), and blocks invalid user prompts with zero LLM calls (R-007).
Basis: ACTUAL
Traces: R-005, R-006, R-007, R-010, DC-01, DC-02, DC-03, DC-04
Revisit when: Additional instruments or pitch ranges (below C1 / above B7) are added to SPEC.
Status: active

## Spikes

### SP-001 Verify `gemini-3.1-flash-lite` structured JSON schema support and 2-stage latency

Blocks: R-002, R-004, R-006 / D-001, D-002
Timebox: one session
Exit: A runnable script executes 3 runs of the 2-stage (`Keys + Drums` parallel -> `Bass`) `google-genai` structured JSON calls, confirms valid DC-02–DC-04 output, records the exact working model ID, and logs Stage 1, Stage 2, and total wall-clock latency against the 5.1s (160 BPM) and 6.8s (120 BPM) budgets.
Result: Working model ID `gemini-3.1-flash-lite` confirmed (`google-genai` 1.70.0 `response_schema`); 3/3 runs produced valid DC-02–DC-04 structured JSON. Stage 1 = 2.21s / 1.20s / 5.52s, Stage 2 = 1.72s / 1.51s / 1.41s, Total = 3.92s / 2.71s / 6.94s (avg 4.52s, within 5.1s @ 160 BPM and 6.8s @ 120 BPM budgets; Run 3 tail confirms D-002 stage timeout + R-004/R-005 fallback isolation).

## Assumptions

- `python-dotenv` and `uvicorn` are installed alongside `fastapi` and `google-genai` for local `.env` loading and serving: standard FastAPI local runtime matching SPEC constraints and assumptions.
- Optional `.env` keys `GEMINI_MODEL` (default `gemini-3.1-flash-lite`) and `AUTO_JAM_CAP` (default `8`) satisfy the SPEC `.env` override constraint: keeps configuration minimal and server-side.
- Manual Evolve and Auto-Jam cycles send `user_request: ""` in DC-01 while user text submissions enforce trimmed length `1..200` (R-007): matches DC-01 `0..200` chars and R-007/R-008/R-009.

## Open questions

- None (all 3 SPEC design-blocking open questions resolved by D-001, D-002, D-003; `gemini-3.1-flash-lite` runtime behavior captured in SP-001).

## Rejected (do not revisit without new evidence)

- 3-stage `Drums -> Bass -> Keys` pipeline: shifts harmony/tempo ownership off Keys and adds a 3rd sequential LLM hop.
- Two-step `POST` + `EventSource` job-map SSE: introduces server-side session state and cleanup complexity.
- WebSocket transport: violates SPEC SSE constraint.
- `setInterval` direct audio/MIDI dispatch: JS timer jitter breaks glitch-free playback and MIDI sync.
- Strict reject-all validation: conflicts with R-010 clamping/dropping criterion.
- UI per-instrument MIDI channel selectors: not required by R-015 (fails D3).
