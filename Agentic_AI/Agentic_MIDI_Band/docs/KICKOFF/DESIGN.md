# DESIGN: Agentic_MIDI_Band (SPEC version: 0.2)

## Shape

- `HTTP & SSE API` (FastAPI): serves static UI `/`, `GET /api/config`, and stateless `POST /api/cycle` SSE stream.
- `Agent Orchestrator`: runs Stage 1 (`Keys` + `Drums` parallel) then Stage 2 (`Bass` + `Guitar` parallel) via `google-genai` structured JSON within D-002 deadlines (D-001, D-007).
- `Boundary Sanitizer`: Pydantic schemas + deterministic clamping/pitch filtering + R-005 per-instrument fallback isolation, compact note-string expansion, and the silent-Guitar guard (D-007, D-008).
- `Session Controller` (JS): holds ephemeral blackboard state (DC-01), validates/queues user prompts, tracks Auto-Jam cap, parses `fetch()` SSE stream, retargets held tracks onto new chords, and discards stale cycles on user edits (D-008, D-009).
- `Music Theory` (JS, pure functions): key parsing, in-key chord lists, default progressions, and chord-tone retargeting of Bass/Keys/Guitar notes (D-009).
- `Lookahead Scheduler` (JS): `AudioContext.currentTime` 25ms/100ms lookahead clock, atomic Bar 1 Step 0 swap, `rAF` playhead queue.
- `Synth & Mixer` (JS): Web Audio Drums (808 and acoustic kits), Bass, Keys, Guitar (plucked-string model) and Cowbell voices, built-in starter groove, per-instrument volume + mute `GainNode`s into a master `GainNode` and limiter, sound-patch table, and a General MIDI `.mid` file player on an aux bus (D-010, D-011).
- `Web MIDI Router` (JS): `navigator.requestMIDIAccess`, timestamped Ch 1/2/3/10 note dispatch, Program Change per sound patch, All Notes Off panic.
- `Tracker UI` (HTML/CSS/JS): 80s hardware tracker layout (16-step/4-bar readout, editable BPM/key/chord controls, per-instrument mixer strips, Stage Chatter feed).
- Playback flow: `Lookahead Scheduler` -> `Synth & Mixer` + `Web MIDI Router` + `Tracker UI`.
- Generation flow: `Session Controller` -> `HTTP & SSE API` -> `Agent Orchestrator` + `Boundary Sanitizer` -> SSE DC-05/DC-06 -> `Session Controller` (retarget held tracks) -> `pendingPhrase`.
- Edit flow: `Tracker UI` -> `Music Theory.editPhrase` -> `Lookahead Scheduler.replaceActivePhrase` + `Session Controller.notifyPhraseEdited` (aborts any in-flight cycle, clears the staged phrase).

## Decisions

### D-001 Two-stage agent pipeline (Keys + Drums parallel -> Bass)

Decision: Run Keys (producing `bpm`, `key`, `chords[4]`, `keys`) and Drums (`drums`) concurrently in Stage 1, then run Bass in Stage 2 reading Stage 1's new chords and kick hits.
Options: 3-stage `Keys -> Drums -> Bass` (adds a 3rd sequential LLM hop, compressing 160 BPM budget) | 3-stage `Drums -> Bass -> Keys` (shifts harmony/tempo ownership off Keys and adds a 3rd sequential hop)
Why: Satisfies R-006 (Bass aligns to both new chords and kick hits) and SPEC `<actors>` (Keys owns harmony/tempo) in two LLM round-trips, maximizing margin under R-002 and R-004.
Basis: ACTUAL
Traces: R-002, R-004, R-005, R-006, R-012, DC-01, DC-05, DC-06 | constraint: gemini-3.1-flash-lite via google-genai
Revisit when: SP-001 shows 2-stage p95 latency exceeds 5.1s at 160 BPM or user requests Drums reacting to new chord progressions.
Amended: 2026-12-10 by D-007: Stage 2 now runs Bass and Guitar in parallel; a cycle is still two LLM round-trips.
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
Amended: 2026-12-10 by D-010: Guitar = Ch 3; Cowbell = note 56 on Ch 10; the panic covers Ch 1, 2, 3, 10; a Program Change is sent per sound patch when MIDI is enabled or a patch changes (Drums on Ch 10: 808 kit 25, acoustic kit 0; Keys: synth 80, piano 0, organ 16; Bass: synth 38, electric 33; Guitar: clean 27, distorted 30).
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
Amended: 2026-12-10 by D-010: each instrument `GainNode` carries volume x mute, and `masterGain` feeds a master limiter before the destination. `Lookahead Scheduler` also gains `replaceActivePhrase` for live edits (D-009).
Status: active

### D-006 Server-side Pydantic + deterministic musical sanitizer with client guard

Decision: Trigger R-005 per-instrument fallback on structural failure (timeout, API error, invalid JSON, missing required fields, `len(bars) != 4`), while sanitizing in-range tracks by clamping `bpm` `[70, 160]`, `vel` `[0.1, 1.0]`, `dur` `[1, 16]`, dropping `step ∉ 0..15` and pitches not matching `^[A-G](#|b)?[1-7]$`, deduplicating/sorting drum steps, defaulting invalid Keys `style` to `"stabs"`, truncating `band_note` to 160 chars, permitting empty bars `[]` for dropouts, and enforcing `1..200` trimmed chars on user text requests on both client and server.
Options: Strict reject-all on any out-of-range value (contradicts R-010 clamp/drop criterion) | Client-only validation (pushes LLM boundary enforcement into browser code)
Why: Separates real agent failures (R-005) from minor LLM numeric/pitch drift (R-010), preserves intentional dropouts like Bar 4 silence (R-006), and blocks invalid user prompts with zero LLM calls (R-007).
Basis: ACTUAL
Traces: R-005, R-006, R-007, R-010, DC-01, DC-02, DC-03, DC-04
Revisit when: Additional instruments or pitch ranges (below C1 / above B7) are added to SPEC.
Amended: 2026-12-10 by D-007 and D-008: the Guitar track follows the DC-03 rules, a note may arrive as compact `"step:pitch:dur[:vel]"` text (malformed text is dropped like any invalid note), and an all-empty Guitar result without a silence request is treated as a failure.
Status: active

### D-007 Guitar agent in Stage 2 beside Bass, with compact note strings

Decision: Add a Guitar agent that runs in Stage 2 in parallel with Bass, reading Stage 1's new `key`, `chords[4]`, and kick hits plus its own previous line, and have it return each note as a compact `"step:pitch:dur[:vel]"` string that the `Boundary Sanitizer` expands to a DC-03 event (the wire contract to the browser is unchanged).
Options: Guitar in Stage 1 with Keys and Drums (cannot see the chords it must play over) | Guitar as a third sequential stage (adds a hop, see D-001) | Guitar returning event objects like Bass (measured 3.2 to 14.0 s per call against a 3.86 s stage cap at 112 BPM; 2 of 9 and then 2 of 8 live cycles fell back, worst on "play a guitar solo")
Why: Keeps a cycle at two LLM round-trips (R-002, R-004) and gives the melody the same harmonic input as Bass (R-006, R-020). Compact strings cut output tokens to about a third: Guitar calls measured 1.7 to 2.2 s (6 calls) against Bass about 2 s, and 8 of 8 live cycles succeeded with note density following the request (16 notes per bar for a solo, 12 for funky, 7 to 8 by default, 7,7,0,0 for a bar 3 to 4 drop-out).
Basis: ACTUAL
Traces: R-002, R-004, R-005, R-006, R-010, R-012, R-020, DC-01, DC-03, DC-05, DC-06 | constraint: gemini-3.1-flash-lite via google-genai
Revisit when: SP-002 shows Guitar missing the stage cap at 140 to 160 BPM (the cap is 2.7 s at 160 BPM) or a Percussionist agent is added.
Status: active

### D-008 Silent-Guitar guard and held-line retarget

Decision: On the server, treat an all-empty Guitar result as a failure (hold the previous line, `fallback: true`) unless `user_request` contains a silence word (drop, mute, silence, rest, out, quiet, breakdown, without, stop, space, minimal, empty, nothing). In the browser, when Bass, Keys, or Guitar falls back, move that held line from the chords it was written for onto the cycle's new chords before staging it, and when a `cycle_ready` carries no guitar track keep the previous one (retargeted the same way).
Options: Trust the model (a melody instrument can vanish with no request to do so) | Port the retarget to Python so the server fixes held lines (duplicates the music-theory code in two languages) | Leave held lines alone (the old key plays over the new chords after any fallback)
Why: R-005 keeps an instrument playing when its agent fails, R-006 and R-020 need it to stay coordinated with the new chords, and the silence-word escape keeps genuine drop-out requests working.
Basis: ACTUAL
Traces: R-005, R-006, R-020, DC-03, DC-06
Revisit when: The silence-word list wrongly accepts or rejects a real request (for example "spacey" matches "space"), or an agent is added that needs different handling.
Status: active

### D-009 Browser-side editing of BPM, key, and chords

Decision: Apply BPM, key, and per-bar chord edits in the browser with pure `Music Theory` functions. A key change loads that key's default progression (major `I maj7 - vi7 - IV maj7 - V7`, minor `i7 - VI maj7 - iv7 - V7`); each chord dropdown lists the key's diatonic triads and sevenths plus `I7` in major and `V` and `V7` in minor; notes of a changed bar move by chord-tone mapping (root to root, third to third, other notes keep their distance from the root, nearest octave). Live edits replace the playing phrase immediately and discard any in-flight or staged cycle; edits while stopped go into the next Play; Stop returns to the starter groove.
Options: Send the edit to the LLM as a text request (a call and several seconds per tweak, nondeterministic) | Queue edits to the next Bar 1 (consistent with R-003, but an in-flight cycle would still overwrite them and BPM changes would feel sluggish) | Keep edits across Stop (needs the starter tracks retargeted on every Play; expectation unclear)
Why: R-018 needs immediate audible feedback with no LLM call, and the logic is deterministic and unit-testable. Generated phrases still swap on Bar 1 Step 0 (R-003); only the user's own edit is immediate.
Basis: ACTUAL
Traces: R-003, R-018, DC-01
Revisit when: Users expect edits to survive Stop, or modes beyond major and minor are needed (an unparseable key is shown and keeps its chords, but its dropdown lists only the current chord).
Status: active

### D-010 Instrument sound patches, plucked-string guitar, per-instrument volume, and master limiter

Decision: Give every instrument a volume and mute `GainNode` feeding `masterGain` and then a master limiter, and select sounds through a patch table (Drums 808 or acoustic kit, Bass synth or electric, Keys synth, piano, or organ, Guitar clean or distorted) that can change during playback. Render Guitar as a Karplus-Strong string into an `AudioBuffer` per note and patch (cached), then play it through an amp chain: clean = tone filter with a slightly detuned double and fading-in vibrato; distorted = asymmetric tanh clipper, low cut, and speaker-cabinet low-pass. Send a General MIDI Program Change per patch (D-003).
Options: Oscillator-only guitar (built first; the user heard a synth when distorted and a piano when clean, so rejected) | Karplus-Strong inside an `AudioWorklet` (message-port and module complexity with no benefit at this note rate; the Web Audio delay-loop minimum of 128 samples also caps the pitch) | Soundfonts or samples (violates the zero-external-audio-assets constraint)
Why: R-017 and R-019 need per-instrument level and sound control without stopping playback. The string model is the closest zero-asset route to a guitar-like attack and decay. Offline renders of every patch in a real browser had no errors or NaNs; after rebalancing, RMS was clean guitar 0.052, distorted 0.060, synth bass 0.046, electric bass 0.064, 808 kit 0.118, acoustic kit 0.096, and the default mix peaked at 0.91 with no clipped samples (the limiter was added because the mix had already clipped).
Basis: ACTUAL
Traces: R-001, R-013, R-014, R-015, R-017, R-019 | constraint: Web Audio API, zero external audio assets
Revisit when: Voices need different parameters (decay, brightness, pick position, drive; the user's listening pass on 2026-12-10 found the sounds good as they are), or the cached buffers (about 1.6 s per note and patch) become a memory problem.
Status: active

### D-011 Exact-match prompt easter eggs handled in the browser

Decision: Before a bandleader prompt reaches the `Session Controller`, compare its lowercased, punctuation-stripped text to the whole phrases "more cowbell" and "rick roll" / "rickroll" / "rick astley". The first enables a fixed-groove Cowbell voice (own volume and mute, GM note 56 on Ch 10); the second stops the band, fetches `/static/rickroll.mid`, parses the Standard MIDI File in the browser, and plays it on an aux bus through the General MIDI voice mapper. Neither makes an LLM call.
Options: Substring matching (would hijack real requests such as "a rick astley style bassline") | Sending the phrase to the LLM (a call and a nondeterministic result) | A recorded audio file (violates the zero-external-audio-assets constraint) | Routing the file to external MIDI (not requested)
Why: R-021. The bundled file is a MIDI score rendered by the built-in synthesizer, which SPEC v0.2 records as the one exception to the no-asset rule.
Basis: ACTUAL
Traces: R-021, R-013, R-017 | constraint: zero external audio assets (SPEC v0.2 exception)
Revisit when: The user wants the file sent to an external MIDI port, or more eggs are added.
Status: active

## Spikes

### SP-001 Verify `gemini-3.1-flash-lite` structured JSON schema support and 2-stage latency

Blocks: R-002, R-004, R-006 / D-001, D-002
Timebox: one session
Exit: A runnable script executes 3 runs of the 2-stage (`Keys + Drums` parallel -> `Bass`) `google-genai` structured JSON calls, confirms valid DC-02–DC-04 output, records the exact working model ID, and logs Stage 1, Stage 2, and total wall-clock latency against the 5.1s (160 BPM) and 6.8s (120 BPM) budgets.
Result: Working model ID `gemini-3.1-flash-lite` confirmed (`google-genai` 1.70.0 `response_schema`); 3/3 runs produced valid DC-02–DC-04 structured JSON. Stage 1 = 2.21s / 1.20s / 5.52s, Stage 2 = 1.72s / 1.51s / 1.41s, Total = 3.92s / 2.71s / 6.94s (avg 4.52s, within 5.1s @ 160 BPM and 6.8s @ 120 BPM budgets; Run 3 tail confirms D-002 stage timeout + R-004/R-005 fallback isolation).

### SP-002 Measure Guitar latency against the stage cap at 140 to 160 BPM

Blocks: D-007
Timebox: one session
Exit: At least 10 live cycles each at 140 BPM and 160 BPM (stage cap 3.1 s and 2.7 s) with Bass and Guitar call times and the Guitar fallback rate logged, ending in one of: keep D-007 as is, shorten the Guitar output further, or propose a D-002 change for the user to approve.
Result: Not run. Guitar calls were measured only at 112 BPM (cap 3.86 s): 1.7 to 2.2 s over 6 calls, and 8 of 8 live cycles without fallback. On 2026-12-10 the user reported in hands-on use that the latency problem appears fixed; that is an observation, not a measured result at 140 to 160 BPM, so the exit criteria are still open and the spike is optional. The user then reported that the Guitar changes with the prompt as it should above 140 BPM (observed, not logged); no fallback was reported at those tempos, and the exit criteria still need a logged run to close.

## Assumptions

- `python-dotenv` and `uvicorn` are installed alongside `fastapi` and `google-genai` for local `.env` loading and serving: standard FastAPI local runtime matching SPEC constraints and assumptions.
- Optional `.env` keys `GEMINI_MODEL` (default `gemini-3.1-flash-lite`) and `AUTO_JAM_CAP` (default `8`) satisfy the SPEC `.env` override constraint: keeps configuration minimal and server-side.
- Manual Evolve and Auto-Jam cycles send `user_request: ""` in DC-01 while user text submissions enforce trimmed length `1..200` (R-007): matches DC-01 `0..200` chars and R-007/R-008/R-009.
- Guitar latency at 140 to 160 BPM is unmeasured: only 112 BPM was tested live (see SP-002); the user reports no latency problem in use and that the Guitar follows the prompt above 140 BPM.
- The new sound patches (string-model guitar, piano, organ, electric bass, acoustic kit) were checked by automated tuning and level tests and offline renders, and the user auditioned them on 2026-12-10 and found the sounds good.
- A browser, not the server, owns the music theory (D-009): the server never sees which chords belong to a key.

## Open questions

- None blocking (all 3 SPEC design-blocking open questions resolved by D-001, D-002, D-003; `gemini-3.1-flash-lite` runtime behavior captured in SP-001).
- Non-blocking: Guitar latency at 140 to 160 BPM has not been measured (SP-002, optional; the user reports it appears fixed in use).

## Rejected (do not revisit without new evidence)

- 3-stage `Drums -> Bass -> Keys` pipeline: shifts harmony/tempo ownership off Keys and adds a 3rd sequential LLM hop.
- Two-step `POST` + `EventSource` job-map SSE: introduces server-side session state and cleanup complexity.
- WebSocket transport: violates SPEC SSE constraint.
- `setInterval` direct audio/MIDI dispatch: JS timer jitter breaks glitch-free playback and MIDI sync.
- Strict reject-all validation: conflicts with R-010 clamping/dropping criterion.
- UI per-instrument MIDI channel selectors: not required by R-015 (fails D3).
- Guitar returning event objects or running in Stage 1: measured too slow against the stage cap, or blind to the new chords (D-007).
- Oscillator-only guitar voices: the user heard a synth and a piano (D-010).
- Soundfont or sample-based instruments: violate the zero-external-audio-assets constraint.
- Sending BPM, key, or chord edits to the LLM, or queueing them to the next Bar 1 (D-009).
- Substring matching for easter-egg prompts: hijacks real requests (D-011).
