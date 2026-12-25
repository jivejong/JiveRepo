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

## Entry 006 — Multi-Mode Ergonomic Split (Desktop, Performance, Easy) & C-to-C Keyboard

- **Challenge:** Playtesting on a real wireless keyboard revealed that a single fixed keymap cannot optimize for both flat-desk typing and vertical keytar-grip performance, and users wanted a `C`–`C` (8-white-key) right-hand range plus customizable chord palettes.
- **Resolution:**
  - **C-to-C Right-Hand Range (`C4`–`C5` at octave `0`):** Replaced the `F`–`E` keyboard with a full `C`–`C` octave (`8` white keys, `5` black keys at `8.5%` width).
  - **Three Playable Modes (`setMode`):**
    - **Desktop Mode:** Left hand uses 5 customizable root sets (default `F, C, G, D, A`) across 4 rows ordered bottom-to-top from Bass (`Z–B`), Major (`A–G`), Minor (`Q–T`), to Dominant 7th (`1–5`). Right hand uses `H, J, K, L, ;, ', Enter, \` with `U, I, P, [, ]` for black keys, `-`/`=` for octave, and `6–0` for setlist patches.
    - **Performance Mode (Wireless Grip):** Left hand inverts and narrows to the first 4 chord sets (`Z/X/C`, `A/S/D`, `Q/W/E`, `1/2/3` for Min/Maj/Bass) so fingers wrap naturally around the left edge. Right hand switches to a diagonal `C`–`C` orientation (`M, J, K, I, O, 0, 9, ,, ., L, ;, P, -`) with `[`/`]` for octave shifting and `6–0` hotkeys disabled so `9` (`F#`) and `0` (`F`) never trigger accidental patch switches.
    - **Easy Mode:** Maps 8 user-entered chords (default `C, F, G, Am, Dm, Em, Bb, G7`) to `Z, A, Q, 1` and `X, S, W, 2` for one-finger chord accompaniment while sharing Performance Mode's diagonal right-hand layout and `[`/`]` octave controls.
  - **Live Chord Input & Focus Guard:** Added `#chord-input` with `parseRootNote()` / `parseChordSpec()` (`#`/`b`, `m`, `7`, `m7`, `maj7`, `dim`, `5`), `keydown` input-focus guard, and `Enter`/`Escape` auto-blur so users can edit chords and immediately resume playing.

## Known Quirks & Next Technical Targets

- **Touchpad Edge Clamping on Pointer Drag:** Without `requestPointerLock()`, dragging past the physical edge of `<div id="touchpad">` clamps `normX`/`normY` to `[0, 1]`. Two-finger `wheel` scrolling avoids this, or `requestPointerLock()` can be added when Stage Mode is active.
- **Firefox `Quote` Key:** Handled via `e.preventDefault()` on `keydown` to block Quick Find (`/` and `'`), though behavior with simultaneous modifier keys should be verified on target hardware.
- **Sample Envelope Release:** `_spawnSampleVoice` currently uses a fixed `0.25s` release ramp; exposing configurable ADSR envelopes for loaded `.wav` samples is queued for the next iteration.

## Entry 007 — Footprint Over Target (2026-12-25)
- **Finding:** `index.html` is 59,553 bytes (about 60 KB), over the "under 50 KB" footprint target and well past the ~28 KB recorded. The target is unchanged.
