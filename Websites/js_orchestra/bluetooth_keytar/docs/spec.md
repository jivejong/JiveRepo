# Technical Specification: Bluetooth Keytar

> **Note (2026-12-25):** `index.html` is 59,553 bytes (about 60 KB), over the "under 50 KB" footprint target and well past the ~28 KB recorded. The target is unchanged.

## 1. Overview & Product Vision

**Bluetooth Keytar** is a zero-dependency, single-file Single Page Application (SPA) built with Vanilla JavaScript (ES6+), HTML5, and CSS3. It transforms a standard wireless Bluetooth keyboard (ideally a compact 60%–75% form factor with an integrated touchpad) into a hybrid stage instrument combining:

1. **Stradella Accordion:** Left-hand Circle-of-Fifths bass and chord matrix with virtual bellows dynamics.
2. **80s Retro Keytar:** Right-hand chromatic lead keyboard, instant setlist patch switching, and LFO pitch vibrato.
3. **Suzuki Omnichord:** Touchpad "Sonic Strings" strumplate dynamically tuned to the active left-hand harmony.

### Core Constraints

- **Zero Runtime Dependencies:** No frameworks (React/Vue), no audio wrappers (Tone.js), and no build step. Runs directly from `index.html` over `file://` or static HTTP.
- **Footprint Target:** Under 50 KB total (currently ~28 KB uncompressed).
- **Latency & Reliability:** Low-latency note-on response via native Web Audio API nodes; hardware-level rollover mitigation via single-key chord triggers.

---

## 2. System Architecture

The application is decoupled into four logical layers inside `index.html`:

```text
┌─────────────────────────────────────────────────────────────┐
│ 1. Input & Hardware Layer                                   │
│    • Keyboard Listener (event.code, e.repeat ignored)       │
│    • Touchpad Controller (Pointer Events + WheelEvent)      │
│    • Stage Mode Locks (Fullscreen, Keyboard Lock, WakeLock) │
└──────────────────────────────┬──────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. Musical Translation & State Layer                        │
│    • Mode Controller (desktop / performance / easy)         │
│    • Chord Parser + Stradella Voicer (parseRootNote/Chord)  │
│    • Right-Hand C-to-C Mapper (Standard & Diagonal)         │
│    • 15-String Dynamic Chord Harp Generator                 │
└──────────────────────────────┬──────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. Web Audio Polyphonic Engine (KeyaccordionEngine)         │
│    • Voice Pool (Dual-Osc Subtractive + AudioBuffer Sample) │
│    • Global BiquadFilterNode (Bellows + Y-Axis Cutoff)      │
│    • Master FX Chain (Stereo Delay -> Compressor -> Out)    │
└──────────────────────────────┬──────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. Telemetry & Reactive UI Layer                            │
│    • CSS Class Toggling (Zero Virtual DOM overhead)         │
│    • 60fps <canvas> Time-Domain Oscilloscope (AnalyserNode) │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. Audio Engine Specification (`KeyaccordionEngine`)

### Signal Routing Graph

```text
[Voice Osc1 + Osc2 + Sub] ──► [Per-Voice Lowpass Filter] ──► [Per-Voice VCA (ADSR)]
                                                                       │
       ┌───────────────────────────────────────────────────────────────┤
       ▼                                                               │
[Global Bellows Lowpass Filter] ◄── (Spacebar & Touchpad Y-Axis)       │
       │                                                               │
       ├───────────────────────────┐                                   │
       ▼                           ▼                                   │
[DelayNode (0.28s)] ──► [Feedback Gain (0.34)]                         │
       │                                                               │
       ▼                                                               │
[Delay Wet Gain] ──────► [DynamicsCompressorNode] ◄──────────────────────┘
                                   │
                                   ▼
                         [Master Gain (0.72)]
                                   │
                                   ▼
                         [AnalyserNode (fft: 512)]
                                   │
                                   ▼
                         [AudioContext.destination]
```

### Modulation & Voice Rules

- **Lead vs. Accompaniment Split:** Voices spawned with `{ isLead: true }` subscribe to `this.leadVoices` and receive global LFO vibrato (`5.6 Hz`, `±28 cents`) and horizontal pitch-bend updates (`±2 semitones`). Left-hand Stradella chords and bass notes pass `{ isLead: false }` so pitch bends do not detune the accompaniment.
- **Voice Lifecycle:** Because `OscillatorNode` and `AudioBufferSourceNode` are single-use in Web Audio, each `noteOn` spawns fresh nodes, schedules an ADSR envelope via `linearRampToValueAtTime` and `exponentialRampToValueAtTime`, and garbage-collects nodes `(env.r + 0.06)s` after `noteOff`.

---

## 4. Data Schemas

### Synth Patch Schema (`.json`)

Used by `FACTORY_PATCHES` and imported/exported via `handleVoiceFile()`:

```json
{
  "name": "Juno Brass",
  "slotKey": "Digit7",
  "slotNum": "7",
  "type": "synth",
  "osc1": { "wave": "sawtooth", "detune": -8, "oct": 0 },
  "osc2": { "wave": "square", "detune": 9, "oct": 0 },
  "subLevel": 0.35,
  "filter": { "cutoff": 950, "q": 5.5, "env": 2900 },
  "env": { "a": 0.045, "d": 0.28, "s": 0.65, "r": 0.32 },
  "delayMix": 0.22
}
```

### Sample Voice Schema (In-Memory)

Created dynamically when an `audio/*` file is dropped or selected:

```javascript
{
  name: "CustomSample",
  slotKey: "Digit0",
  slotNum: "0",
  type: "sample",
  audioBuffer: AudioBuffer, // Pre-decoded in RAM via ctx.decodeAudioData()
  rootMidi: 60,             // C4 reference pitch; playbackRate = 2^((midi - rootMidi)/12)
  delayMix: 0.2
}
```

---

## 5. Hardware Input & Ergonomic Mapping

- **Physical Key Binding (`event.code`):** All keys bind to physical switch locations rather than `event.key` characters so punctuation keys (`Semicolon`, `Quote`, `BracketLeft`, `BracketRight`, `Comma`, `Period`, `Minus`, `Backslash`) remain invariant under `Shift` or OS locale changes.
- **Three-Mode Layout Architecture:**
  - **Desktop Mode:** 5-column × 4-row Stradella (`1–5` 7th, `Q–T` Min, `A–G` Maj, `Z–B` Bass), standard `C`–`C` right hand (`H`–`\`, `U, I, P, [, ]`), `-`/`=` octave shift, and `6–0` setlist hotkeys.
  - **Performance Mode:** 4-column × 3-row inverted left hand (`Z/X/C`, `A/S/D`, `Q/W/E`, `1/2/3`), diagonal `C`–`C` right hand (`M, J, K, I, O, 0, 9, ,, ., L, ;, P, -`), `[`/`]` octave shift, and `6–0` hotkeys disabled to avoid `9`/`0` note collisions.
  - **Easy Mode:** 8 user-entered chords mapped to `Z, A, Q, 1` and `X, S, W, 2`, paired with the Performance Mode diagonal right hand and `[`/`]` octave shift.
- **Input Focus Isolation:** `keydown` ignores note/modifier triggers while `#chord-input` is focused; `Enter` or `Escape` blurs the input so performance resumes immediately.
- **Rollover Budget (6KRO Safe):** Single-key Stradella/Easy chords require only 1 physical switch per 3-note chord, leaving 3–4 simultaneous switches available on standard Bluetooth keyboards for right-hand polyphony and `Spacebar` bellows control.
- **Touchpad Dual Input:**
  - `PointerEvent` (`pointerdown` / `pointermove` / `pointerup`) supports click-and-drag across the X-Y surface.
  - `WheelEvent` (`e.deltaX` / `e.deltaY` with `{ passive: false }`) supports clickless two-finger touchpad glides with a `180ms` debounce reset timer.

---

## 6. Backlog & Future Enhancements (IDE Roadmap)

1. **Sample Root-Pitch & Loop Controls:** Add UI controls for Slot `0` when a `.wav`/`.mp3` is loaded to set `rootMidi` (`C2`–`C5`) and toggle `AudioBufferSourceNode.loop` (`loopStart` / `loopEnd`) for sustaining sampled reeds/pads.
2. **IndexedDB Stage Persistence:** Persist custom loaded `.json` patches and decoded `AudioBuffer` PCM data in `IndexedDB` so custom setlists survive page reloads without internet access.
3. **Stradella Auto-Accompaniment / Arpeggiator:** Add a BPM-clocked rhythm generator (`Oom-Pah`, `Synthwave 8ths`, `Cumbia`) triggered when holding a Stradella chord.
4. **True Stereo Juno Chorus:** Split the pre-compressor bus into left/right `DelayNode`s (`15ms`–`22ms`) modulated by inverted `0.8 Hz` LFOs.
5. **Web MIDI Input (`navigator.requestMIDIAccess`):** Route external USB/BLE MIDI controllers into `synth.noteOn()` / `synth.setPitchBend()` alongside the QWERTY matrix.
