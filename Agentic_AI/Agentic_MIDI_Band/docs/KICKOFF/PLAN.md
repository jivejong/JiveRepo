# PLAN: Agentic_MIDI_Band (SPEC version: 0.1)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| SP-001 | Verify `gemini-3.1-flash-lite` structured JSON & 2-stage latency | R-002, R-004, R-006 | CLI script runs 3× 2-stage (`Keys + Drums -> Bass`) calls and logs valid JSON + timing | `python scripts/spike_gemini_latency.py`: 3/3 valid DC-02–DC-04 outputs; prints Stage 1, Stage 2, and total seconds vs. 5.1s (160 BPM) / 6.8s (120 BPM) budgets | S | none |
| S-001 | Walking skeleton: FastAPI host, starter groove synth & 16-step tracker UI | R-001, R-008, R-011 | App serves `/` + `/api/config`; Play loops 4-bar Drums/Bass/Keys with synced tracker display and 0 LLM calls | Start `uvicorn app.main:app`, open `/`, click Play, let 3 full 4-bar loops run: continuous synth audio, synced step 0–15 / bar 1–4 / BPM / key / active chord, 0 `/api/cycle` calls | M | SP-001 |
| S-002 | Server boundary sanitizer, musical validation & fallback isolation | R-005, R-007, R-010 | Tested Pydantic models and deterministic sanitizer clamping/dropping bad values and isolating broken tracks | `pytest tests/test_sanitizer.py`: all cases pass (`bpm=240->160`, `step=16` dropped, `vel=1.5->1.0`, bad pitch dropped, empty Bar 4 `[]` kept, bad bar count triggers fallback, >200 char prompt rejected) | S | S-001 |
| S-003 | 2-stage LLM agent orchestrator & stateless `POST /api/cycle` SSE stream | R-002, R-004, R-005, R-006, R-012 | `POST /api/cycle` streams 3 `agent_update` events + 1 `cycle_ready` event with D-002 deadlines and fallback | `pytest tests/test_orchestrator_sse.py` passes (normal, single-agent timeout, full timeout, C-minor/Bar-4 dropout); live `curl -N -X POST http://127.0.0.1:8000/api/cycle` streams 3 `agent_update` + 1 `cycle_ready` frame | M | SP-001, S-002 |
| S-004 | Browser SSE lookahead, atomic downbeat swap, Evolve & Stage Chatter | R-002, R-003, R-004, R-005, R-006, R-008, R-012 | Manual Evolve triggers background cycle, streams chatter live, swaps cleanly on Bar 1 Step 0, or repeats seamlessly on error | In browser: click Evolve on Bar 1 -> audio uninterrupted, 3 chatter notes stream in, new groove swaps on Bar 1 Step 0; stop server + click Evolve -> current loop repeats with non-blocking notice | M | S-001, S-003 |
| S-005 | Bandleader live text prompt, Bar 3–4 queuing & capped Auto-Jam | R-006, R-007, R-009, R-016 | Validated prompt steers next phrase, Bar 3–4 prompts queue for next Bar 1, Auto-Jam decrements to 0 and stops | In browser: `""`/`"   "`/201 chars -> inline error, 0 requests; Bar 1 `"switch to C minor, drop keys on bar 4"` -> C minor chords + silent Bar 4 Keys; Bar 3 prompt -> queued badge fires on next Bar 1; `AUTO_JAM_CAP=2` -> decrements 2→1→0, toggles off, no 3rd cycle | S | S-004 |
| S-006 | Per-instrument mute toggles and master volume control | R-013, R-014 | Drums/Bass/Keys mute buttons and Master Volume slider adjust audio immediately without stopping the loop | During playback: mute Keys -> Keys silences immediately while Drums/Bass stay in time; unmute -> resumes in sync; move Master Volume 0%→100% -> loudness scales without resetting bar/step | S | S-001 |
| S-007 | External Web MIDI output router, port selector & All Notes Off panic | R-015 | Supported browsers route synced Ch 1/2/10 MIDI with clean panic on Stop/disable; unsupported browsers show disabled control | On Chromium + MIDI monitor: synced Note-On/Off on Ch 1 (Keys), Ch 2 (Bass), Ch 10 (Drums 36/38/42/39); Stop & MIDI disable send Note-Off + CC 123 + CC 120 with 0 hung notes; without Web MIDI API -> disabled control + label, Web Audio still works | S | S-006 |

Notes: Total size is 5.5 sessions (5 S + 3 M, 0 L); no appetite constraint is defined in SPEC.md.
Notes: `S-006` and `S-007` depend only on `S-001`/`S-006` and can execute in order shown; `S-006` exposes mute state consumed by `S-007`.

## SP-001 Verify `gemini-3.1-flash-lite` structured JSON & 2-stage latency

Builds: Standalone verification script invoking Stage 1 (`Keys` + `Drums` parallel) and Stage 2 (`Bass`) via `google-genai` structured JSON output, validating schemas and recording latency against D-002 budgets (`<= 5.1s` @ 160 BPM, `<= 6.8s` @ 120 BPM) to close `SP-001` in `DESIGN.md` and log a `SPIKE` entry.
Touches: `Agent Orchestrator` (standalone spike script only).
Interfaces: CLI command `python scripts/spike_gemini_latency.py` (D-001, D-002, R-002); `.env` keys `GEMINI_API_KEY` and optional `GEMINI_MODEL` (R-002, SPEC `.env` constraint); `google-genai` response schemas matching `DC-02`, `DC-03`, `DC-04` (R-006).
Not in this slice: FastAPI endpoints (`S-001`, `S-003`), production sanitizer (`S-002`), frontend UI (`S-001`).

## S-001 Walking skeleton: FastAPI host, starter groove synth & 16-step tracker UI

Builds: FastAPI app serving the 80s hardware tracker page (`/`) and config endpoint (`GET /api/config`), built-in 4-bar Drums/Bass/Keys starter groove, Web Audio `AudioContext.currentTime` lookahead scheduler (`25ms` tick / `100ms` ahead) with Web Audio synth voices (zero external assets), Play/Stop transport, and `rAF`-synced 16-step playhead, Bar 1–4 counter, BPM, key, and 4-bar chord progression display in request-driven idle mode (0 LLM calls).
Touches: `HTTP & SSE API`, `Lookahead Scheduler`, `Synth & Mixer`, `Tracker UI`.
Interfaces: `GET /` static tracker page and `GET /api/config -> {auto_jam_cap: int}` (D-004, R-009); starter groove state conforming to `DC-01`, `DC-02`, `DC-03`, `DC-04` (R-001); `Lookahead Scheduler` `start()`, `stop()`, and `rAF` playhead queue (D-005, R-001, R-011); idle request-driven default with 0 LLM requests (R-008).
Not in this slice: Server sanitizer (`S-002`), `POST /api/cycle` and LLM calls (`S-003`), SSE consumption / Evolve / Stage Chatter (`S-004`), prompt input / Auto-Jam (`S-005`), mute & master volume (`S-006`), Web MIDI (`S-007`).

## S-002 Server boundary sanitizer, musical validation & fallback isolation

Builds: Server-side Pydantic schemas for `DC-01`–`DC-06` and deterministic musical sanitizer enforcing D-006: clamp `bpm` `[70, 160]`, `vel` `[0.1, 1.0]`, `dur` `[1, 16]`; drop `step ∉ 0..15` and invalid pitches not matching `^[A-G](#|b)?[1-7]$`; deduplicate/sort drum step arrays; default invalid Keys `style` to `"stabs"`; preserve intentional empty bars `[]`; truncate `band_note` to 160 chars; isolate structural failures (`len(bars) != 4` or missing fields) via per-instrument fallback returning prior track with `fallback: true`; validate `user_request` length (`0..200` on DC-01, `1..200` trimmed for text submit).
Touches: `Boundary Sanitizer`.
Interfaces: Pydantic models `BlackboardRequest` (DC-01), `DrumsTrack` (DC-02), `BassTrack` (DC-03), `KeysTrack` (DC-04), `AgentUpdateEvent` (DC-05), `CycleReadyEvent` (DC-06); functions `sanitize_drums`, `sanitize_bass`, `sanitize_keys`, `sanitize_bpm`, `validate_user_request`, `fallback_track` (D-006, R-005, R-007, R-010).
Not in this slice: Live Gemini orchestration and SSE route (`S-003`), client-side prompt validation UI (`S-005`).

## S-003 2-stage LLM agent orchestrator & stateless `POST /api/cycle` SSE stream

Builds: Stateless `POST /api/cycle` SSE endpoint and 2-stage `Agent Orchestrator` running `Keys` (`bpm`, `key`, `chords[4]`, `keys`) + `Drums` (`drums`) concurrently in Stage 1, then `Bass` (`bass`) in Stage 2 reading Stage 1's sanitized `key`, `chords[4]`, and `drums` kick hits. Applies D-002 tempo-relative deadlines (`0.85 * 960/bpm` total, `clamp(0.45 * 960/bpm, 1.5, 6.0)` per stage), isolates any timed-out/failed/malformed agent to its previous 4-bar track while keeping valid sibling tracks, and yields `agent_update` (DC-05) immediately as each agent finishes followed by `cycle_ready` (DC-06) or `cycle_error`.
Touches: `HTTP & SSE API`, `Agent Orchestrator`, `Boundary Sanitizer`.
Interfaces: `POST /api/cycle` accepting `DC-01` JSON and streaming SSE events `agent_update` (DC-05), `cycle_ready` (DC-06), `cycle_error` (D-004, R-012); 2-stage pipeline `Keys + Drums -> Bass` (D-001, R-006); deadline budget `0.85 * 960/bpm` / `clamp(0.45 * 960/bpm, 1.5, 6.0)` (D-002, R-002, R-004, R-005).
Not in this slice: Browser SSE client, downbeat swap, Evolve button, Stage Chatter UI (`S-004`), prompt input & Auto-Jam (`S-005`).

## S-004 Browser SSE lookahead, atomic downbeat swap, Evolve & Stage Chatter

Builds: Browser `Session Controller` wired to `POST /api/cycle` via `fetch()` + `ReadableStream` (with `AbortController` on Stop), manual Evolve button (triggers exactly 1 cycle with `user_request: ""` in request-driven mode), live Stage Chatter feed appending attributed Drums/Keys/Bass notes (including fallback notices) as `agent_update` arrives, `Lookahead Scheduler` `stagePendingPhrase()` performing atomic phrase + `bpm` swap on Bar 1 Step 0, and zero-glitch current-phrase repetition with non-blocking status notice on network/server failure, timeout, or post-Bar-4 arrival.
Touches: `Session Controller`, `Lookahead Scheduler`, `Tracker UI`.
Interfaces: `fetch('/api/cycle')` SSE consumer parsing `agent_update` (DC-05), `cycle_ready` (DC-06), `cycle_error` (D-004, R-002, R-004, R-012); `Lookahead Scheduler.stagePendingPhrase(phrase)` and `onBarOneStepZero` callback (D-005, R-003, R-004); manual Evolve trigger sending `DC-01` with `user_request: ""` (R-005, R-006, R-008).
Not in this slice: Bandleader live text input, Bar 3–4 queuing, Auto-Jam toggle (`S-005`), mixer controls (`S-006`), Web MIDI (`S-007`).

## S-005 Bandleader live text prompt, Bar 3–4 queuing & capped Auto-Jam

Builds: Bandleader text prompt form with client-side validation rejecting empty, whitespace-only, or >200-char trimmed inputs with a visible error and 0 LLM calls; immediate cycle dispatch during Bar 1–2 and queued-status indicator + automatic Bar 1 Step 0 dispatch when submitted during Bar 3–4; Auto-Jam toggle initialized from `GET /api/config` (`auto_jam_cap`, default 8) displaying remaining cycles, firing consecutive 4-bar cycles automatically, decrementing on each completed cycle, and switching off at 0 so no extra cycle runs.
Touches: `Session Controller`, `Lookahead Scheduler`, `Tracker UI`.
Interfaces: Client prompt validator `1..200` trimmed chars (D-006, R-007); Bar 3–4 request queue attached to `Lookahead Scheduler.onBarOneStepZero` (D-005, R-016); Auto-Jam toggle & counter bound to `GET /api/config` `{auto_jam_cap}` (D-004, R-009) driving `POST /api/cycle` (`DC-01`, R-006).
Not in this slice: Per-instrument mute & master volume (`S-006`), Web MIDI (`S-007`), persistent jam history (`non_goals`).

## S-006 Per-instrument mute toggles and master volume control

Builds: Independent Drums, Bass, and Keys mute toggles wired to dedicated Web Audio `GainNode`s (`drumsGain`, `bassGain`, `keysGain`) feeding `masterGain`, plus a Master Volume slider scaling `masterGain` smoothly without interrupting or restarting the loop, while exposing per-instrument mute state for external MIDI gating.
Touches: `Synth & Mixer`, `Tracker UI`.
Interfaces: `Synth & Mixer.setInstrumentMute(instrument, muted)` and `isInstrumentMuted(instrument)` (D-005, R-013); `Synth & Mixer.setMasterVolume(level0to1)` on `masterGain` (D-005, R-014).
Not in this slice: Web MIDI output gating (`S-007`), per-instrument volume faders or audio effects (`non_goals` / `later`).

## S-007 External Web MIDI output router, port selector & All Notes Off panic

Builds: Browser Web MIDI integration (`navigator.requestMIDIAccess`) with MIDI output toggle and port dropdown (disabled with explanatory label when unsupported, keeping Web Audio functional), phase-locked MIDI timestamp conversion (`performance.now() + (audioTime - ctx.currentTime)*1000`), channel routing (Keys Ch 1, Bass Ch 2, Drums Ch 10 with GM notes 36/38/42/39) respecting `isInstrumentMuted`, and explicit active Note-Off plus CC 123 (All Notes Off) and CC 120 (All Sound Off) on Ch 1, 2, 10 whenever playback stops or MIDI output is disabled.
Touches: `Web MIDI Router`, `Lookahead Scheduler`, `Tracker UI`.
Interfaces: `Web MIDI Router` `initMidi()`, `setEnabled(bool)`, `selectPort(id)`, `scheduleStep(events, audioTime, stepDurSec, ctxNow)`, `allNotesOff()` implementing D-003 & D-005 channel/note/panic contract (D-003, D-005, R-015) and querying `Synth & Mixer.isInstrumentMuted` (R-013, R-015).
Not in this slice: Downloadable `.mid` file export (`later`), additional agents (`later`), MIDI clock slave/input (`non_goals`).

## Gate report (2026-12-08)

1. pass: All 16 active R-IDs (R-001–R-016) appear in at least one slice.
2. pass: All 8 slices (SP-001, S-001–S-007) trace to active R-IDs.
3. pass: All 6 design decisions (D-001–D-006) have Basis ACTUAL and explicit Traces.
4. pass: All 3 SPEC design-blocking open questions are resolved (D-001, D-002, D-003); runtime Gemini schema/latency verification is captured in SP-001.
5. pass: All 8 SPEC.md constraints appear verbatim with basis in AGENTS.md Project constraints.
6. pass: No slice is size L (5 S + 3 M = 5.5 sessions total).
7. na: Greenfield situation; no to_delete or invariants_to_preserve items.
8. pass: docs/ENGINEERING_LOG.md created with log_standard@2 header and DECISION entries L-001–L-006 (SP-001 SPIKE entry deferred until SP-001 executes).
9. pass: All 8 slices have detail blocks and every Interfaces line names a D-ID, R-ID, or DC-ID.
Summary: Finalized T1 greenfield design and delivery plan for Agentic_MIDI_Band (SPEC v0.1, style systems_low_level). Locked 6 decisions: 2-stage Keys+Drums -> Bass pipeline (D-001), tempo-relative 0.85x/0.45x deadline budget (D-002), GM Ch 1/2/10 MIDI mapping with All Notes Off panic (D-003), single-server FastAPI + stateless POST /api/cycle SSE + /api/config (D-004), AudioContext.currentTime 25ms/100ms lookahead scheduler with atomic Bar 1 Step 0 swap and GainNode mixer (D-005), and server-side structural fallback vs. musical value sanitization preserving empty dropout bars (D-006). Planned 1 latency spike (SP-001) and 7 runnable vertical slices (S-001–S-007, 5.5 sessions). Deferred MIDI file export and extra agents per SPEC later; kept SPEC v0.1 unchanged.
