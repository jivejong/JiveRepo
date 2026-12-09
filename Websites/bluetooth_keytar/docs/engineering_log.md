# Engineering Log: Bluetooth Keytar

## Entry 001 — Core Concept & Ergonomic Pivot

- **Context:** Started with the goal of building a wireless, playable web instrument using a standard Bluetooth keyboard held like a keytar/accordion.
- **Musical Design Decisions:**
  - Pure accordion layouts require too many simultaneous left-hand buttons, which hits the 2-key to 6-key rollover (6KRO) hardware limit on typical non-gaming Bluetooth keyboards.
  - Pure keytar layouts waste the left hand on modifiers when holding a full QWERTY board.
  - **Resolution:** Adopted a three-way hybrid inspired by the **Stradella Accordion** (left-hand Circle-of-Fifths single-key bass & chord matrix), **80s Keytar** (right-hand chromatic lead keys + vibrato + patch switching), and **Suzuki Omnichord** (touchpad "Sonic Strings" strumplate dynamically tuned to the active left-hand chord).

## Entry 002 — Stack Selection (Zero-Dependency Vanilla JS)

- **Decision:** Rejected React/Vite and Tone.js in favor of a single self-contained `index.html` file using native ES6+ and the Web Audio API.
- **Rationale:**
  - Real-time audio triggers require imperative DOM class toggles (`classList.add('active')`) on the exact input frame rather than virtual DOM reconciliation.
  - Native Web Audio nodes (`OscillatorNode`, `BiquadFilterNode`, `DynamicsCompressorNode`, `DelayNode`, `AnalyserNode`) provide sample-accurate parameter ramps (`setTargetAtTime`, `exponentialRampToValueAtTime`) out of the box.
  - Keeping the entire app around ~28 KB allows near-instant offline loading from local disk or unreliable venue Wi-Fi.

## Entry 003 — Keymap Layout & Conflict Resolution

- **Challenge:** Fitting left-hand chords, setlist switching, octave transposition, and right-hand chromatic keys onto a compact 60% Bluetooth keyboard without collisions.
- **Resolution:**
  - **Left Hand (`1–5`, `Q–T`, `A–G`, `Z–B`):** 5 columns along the Circle of Fifths (`F, C, G, D, A` by default, shiftable `Bb–B` via `ArrowLeft`/`ArrowRight`). Dominant 7th voicings omit the 5th (`root, maj3, min7`) to match authentic Stradella accordion mechanics and keep bass registers clean.
  - **Right Hand (`H–Enter` white keys, `U, I, O, [, ]` black keys):** Starts on `F4` rather than `C4` to separate the right hand physically from the left-hand `A–G` minor chord row and align the 3-black-key (`F#, G#, A#`) and 2-black-key (`C#, D#`) clusters naturally.
  - **Setlist Slots (`6–0`):** Placed on the upper-right number row so patch changes do not interrupt left-hand bass/chord playing.
  - **Key Identity:** Standardized on `event.code` across all bindings and called `e.preventDefault()` on `Space`, `Tab`, `ArrowLeft`, `ArrowRight`, and `Quote` to block browser Quick Find or focus traversal mid-performance.

## Entry 004 — Touchpad Dual-Mode Implementation

- **Challenge:** Laptop and wireless keyboard touchpads (such as the Logitech K400) report to the browser as mouse `PointerEvent`s on click-drag or `WheelEvent`s on two-finger glides, rather than raw multi-touch `TouchEvent`s.
- **Resolution:**
  - Built a unified `handlePadXY(normX, normY)` handler fed by both `PointerEvent` (with `setPointerCapture`) and `WheelEvent` (accumulating `deltaX`/`deltaY` with a `180ms` spring-back timeout).
  - Added a `±6%` center deadzone in **Pitch Ribbon Mode** so resting a thumb on the touchpad does not slightly detune lead oscillators.
  - Added `Tab` hot-swapping between **Strumplate Mode** (15 virtual strings across 3 octaves of `state.activeChord.notes`) and **Pitch Ribbon Mode** (X = `±2` semitone bend, Y = global low-pass cutoff).

## Entry 005 — Voice Loader & Stage Hardening

- **Implementation:**
  - Added drag-and-drop and file-picker support into Setlist Slot `0` for both `.json` synth patches and browser-decodable audio files (`decodeAudioData` into `AudioBuffer`, pitch-shifted chromatically via `playbackRate = 2^((midi - 60)/12)`).
  - Implemented **Stage Mode** combining `requestFullscreen()`, `navigator.keyboard.lock(['Tab', 'Escape', 'Space'])` (Chromium), and `navigator.wakeLock.request('screen')`.
  - Added `window.blur` panic hook to prevent stuck notes if the OS steals window focus during a gig.

## Known Quirks & Next Technical Targets

- **Touchpad Edge Clamping on Pointer Drag:** Without `requestPointerLock()`, dragging past the physical edge of `<div id="touchpad">` clamps `normX`/`normY` to `[0, 1]`. Two-finger `wheel` scrolling avoids this, or `requestPointerLock()` can be added when Stage Mode is active.
- **Firefox `Quote` Key:** Handled via `e.preventDefault()` on `keydown` to block Quick Find (`/` and `'`), though behavior with simultaneous modifier keys should be verified on target hardware.
- **Sample Envelope Release:** `_spawnSampleVoice` currently uses a fixed `0.25s` release ramp; exposing configurable ADSR envelopes for loaded `.wav` samples is queued for the next iteration.
