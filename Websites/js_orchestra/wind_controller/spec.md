# Specification: mighty-wind-breath-synth

Version: 1.1
Date: 2026-12-18
Status: active
Artifact: `index.html`

> **Note (2026-12-25):** The file this spec calls `breath-synth.html` is now `index.html`.

## 1. Overview & Goals

AETHER WIND — Lab Breath Controller is a zero-dependency, single-file Web Audio API wind synthesizer that turns a laptop or headset microphone into an expressive breath controller. Inspired by classic hardware breath controllers (Yamaha WX5 / Akai EWI), it features dual-path acoustic filtering to defeat proximity effect and rumble, four wind instrument voices, a **Chromatic / Microtonal legato pitch-slide engine** ported from the Virtual Washtub Bass, hands-free fallback controls, and a hidden voice-triggered 12-band Channel Vocoder Talk Box Easter egg.

## 2. Requirements

- **R-001 (Safe Activation & Unified Master Bus):**
  - Synth oscillators, noise sources, and the Talk Box carrier must initialize immediately on explicit user gesture (`Power On / Arm Mic` or key/button press) _before_ requesting microphone permission.
  - All audio sources—including the `440 Hz` **Test Tone**, wind voice, and vocoder—route through a single `masterGain -> DynamicsCompressorNode -> outAnalyser -> audioCtx.destination` bus.
- **R-002 (Dual-Path Zero-Feedback Microphone DSP):**
  - Requests raw audio via `getUserMedia` with `echoCancellation: false`, `noiseSuppression: false`, and `autoGainControl: false` so the browser does not suppress sustained blowing.
  - **Path A (Breath Sensor):** `200 Hz` high-pass `BiquadFilterNode` feeds an `AnalyserNode` (`fftSize = 512`) to compute RMS breath pressure free of proximity-effect bass boom and desk thumps.
  - **Path B (Vocoder Modulator):** `80 Hz` high-pass `BiquadFilterNode` preserves full vocal fundamentals and formants for the Talk Box vocoder. Neither mic path connects to `audioCtx.destination`.
- **R-003 (Calibration & Independent Breath Fallbacks):**
  - One-click **Calibrate Noise Floor** samples ambient room RMS for `1000 ms` and sets the trigger threshold dynamically (`avg * 1.35 + 0.003`).
  - Effective breath combines independent sources via `Math.max(micBreath, spacebarBreath, buttonBreath)` with asymmetric smoothing (`0.35` attack / `0.16` release).
- **R-004 (Expressive Wind Synth Engine & Voices):**
  - Four selectable voices: `Bamboo Flute`, `Jazz Tenor Sax`, `Brass Trumpet`, and `Ocarina`.
  - Dual oscillators + vibrato LFO + bandpass-filtered breath/chiff air noise feed a dynamic low-pass filter (`voiceFilter`) whose cutoff opens with breath pressure.
- **R-005 (Keyboard Layout, Scales, Latch & Overblow):**
  - Upper-octave playable buttons mapped to `A S D F J K L ;` (with lower-octave keyboard shortcuts `Z X C V B N M ,` retained in the background), quantized to selectable Keys (`C, G, D, A, E, F, Bb`) and Scales (`Major`, `Natural Minor`, `Pentatonic`, `Dorian`, `Hirajoshi`).
  - **Latch Mode** (ON by default) initializes to the active key's root note so blowing produces sound immediately even without holding a key.
  - **Overblow (`Shift` / `+1 Oct`)** transposes the active pitch up one octave.
- **R-006 (Voice-Triggered Talk Box Easter Egg):**
  - Uses Chromium `SpeechRecognition` / `webkitSpeechRecognition` to listen silently for the spoken phrase _"once upon a time, long ago"_.
  - Triggering switches the UI to neon-magenta Talk Box mode and activates a **12-band Channel Vocoder** (`120 Hz` to `4200 Hz`) modulating a dual-sawtooth carrier with the live microphone vocal envelope.
- **R-007 (Real-Time Diagnostics & Oscilloscope):**
  - Live diagnostic bar displays `AUDIO` context state, `MIC` status, `MODE`, `NOTE`, `BREATH %`, `FLOOR`, and any caught runtime errors.
  - DPR-aware HTML5 Canvas renders live output waveforms via `outAnalyser`.
- **R-008 (Legato Pitch Engine — Chromatic vs. Microtonal Modes):**
  - Includes a **`Chromatic` / `Microtonal`** mode toggle (keyboard shortcut: **`P`**) and a full-width **2-octave (`-12 → +12` semitones) Legato Pitch Slide / Bend** ribbon positioned directly beneath the upper-octave key row.
  - **Chromatic Mode:** Snaps slider to whole semitones (`step = 1`) with a crisp `8 ms` `setTargetAtTime` frequency time constant.
  - **Microtonal Mode:** Continuous pitch resolution (`step = 0.01`) with a silky `45 ms` portamento glide for horn-like legato bends on both wind voices and the Talk Box vocoder carrier.

## 3. Constraints

- **C1 (Single-File Architecture):** All markup, CSS, Web Audio DSP, speech recognition, and oscilloscope rendering must reside in `breath-synth.html`.
- **C2 (Zero Acoustic Feedback):** Raw microphone audio must never be routed to `audioCtx.destination`; only synthesized wind or vocoded carrier signals reach the output bus.
- **C3 (Graceful Fallback & Mobile Ergonomics):** If microphone permission is denied or `SpeechRecognition` is unavailable (non-Chromium browsers), the instrument must remain fully playable via keyboard, `Spacebar`, touch keys, and **Hold to Blow**. Controls wrap cleanly (`flex-wrap: wrap`) for phone and narrow viewports.
- **C4 (Dedicated Spacebar Handling):** Pressing `Spacebar` must intercept default button-click behavior (`e.preventDefault()` before element-focus guards) and blur focused buttons so hands-free breath re-triggers reliably every time.

## 4. Design Decisions

- **DC-01 (Dual High-Pass Split):** Applying a `200 Hz` high-pass filter solely to the breath RMS path eliminates cardioid proximity effect and key-click thumps without starving the 12-band vocoder of human vocal fundamentals (`80 Hz` path).
- **DC-02 (Pre-Initialized Continuous Oscillators):** Starting both wind and vocoder carrier oscillators at `0` gain during `initAudio()` eliminates oscillator-start clicks and guarantees the exact same routing reliability as the `440 Hz` Test Tone.
- **DC-03 (Unified Pitch-Glide Ribbon):** Replacing the on-screen lower-octave button row with a full-width `2-octave` pitch slider yields cleaner mobile playability and expressive single-finger horn bends while keeping `Z–,` hardware key shortcuts active.
