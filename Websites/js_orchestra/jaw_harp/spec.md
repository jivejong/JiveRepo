# Specification: jaw-harp

Version: 1.0
Date: 2026-12-18
Status: active
Artifact: `index.html`

> **Note (2026-12-25):** The file this spec calls `jaw-harp.html` is now `index.html`. The page loads Tailwind CSS from a CDN, so it needs a connection despite "zero-dependency" above.

## 1. Overview & Goals

Virtual Jaw Harp is a zero-dependency, single-file Web Audio API breath-driven formant reed synthesizer built for the JS Orchestra. Inspired by the traditional mouth harp (_vargan_ / Jew's harp), it models a fixed-pitch metallic drone reed whose overtones are sculpted in real time by a high-Q oral-cavity formant bandpass filter controlled by microphone breath, touch/pointer gestures, and vowel presets.

## 2. Requirements

- **R-001 (Safe Activation & Metallic Reed Synthesis):**
  - Web Audio context and continuous reed oscillators initialize on explicit user gesture (`Power On / Arm Mic`, canvas tap, `Twang [Space]`, or **Hold to Blow**).
  - The reed blends a `sawtooth` fundamental (`0.65`), a `square` harmonic layer (`0.25`), and a `triangle` metallic ring (`3.01x` frequency, `0.14`) summed into `reedGain`.
  - Each pluck triggers a fast pitch-bent snap (`1.08x → 1.0x` over `45 ms`) and sharp attack envelope (`8 ms`).

- **R-002 (Oral Cavity Formant Resonator):**
  - `reedGain` splits into a subtle `dryGain` (`0.16`) fundamental path and a high-Q `bandpass` `BiquadFilterNode` (`Q = 8.5`, `220 Hz – 2800 Hz`) simulating the shifting human mouth cavity.
  - Includes five one-click vowel presets (`OOO` `280 Hz`, `OHH` `620 Hz`, `AHH` `1050 Hz`, `EEE` `1680 Hz`, `YEE` `2450 Hz`) plus a continuous slider and horizontal canvas drag control.

- **R-003 (Zero-Feedback Breath Control & Auto-Twang):**
  - Requests raw microphone input (`echoCancellation: false`, `noiseSuppression: false`, `autoGainControl: false`) routed through a `200 Hz` high-pass `BiquadFilterNode` into an `AnalyserNode` (`fftSize = 512`).
  - Mic audio is never routed to `audioCtx.destination`.
  - Sustained breath (via mic or **Hold to Blow**) gently keeps the reed vibrating and boosts pluck velocity.
  - Includes an **Auto-Twang** rhythm toggle (`340 ms` interval) for hands-free vowel shaping.

- **R-004 (Key Tuning & Interactive Canvas):**
  - Selectable reed drone key tuning across seven low bass keys: `C2`, `D2`, `E2` (default), `F2`, `G2`, `A2`, `Bb2`.
  - DPR-aware HTML5 Canvas renders a brass teardrop frame, a vibrating steel reed tongue with amber glow, and a moving orange formant resonance indicator bar.

## 3. Constraints

- **C1 (Single-File Architecture):** All HTML markup, CSS, Web Audio DSP, and Canvas physics must reside in a single `jaw-harp.html` file.
- **C2 (Zero External Samples):** All metallic twang, overtone sweeps, and breath sustain effects must be synthesized procedurally in real time.

## 4. Design Decisions

- **DC-01 (High-Q Bandpass Overtone Sweeping):** Using a `Q = 8.5` bandpass filter swept across `220 Hz – 2800 Hz` produces the unmistakable _boing-wau-wee-wau_ harmonic isolation of an acoustic jaw harp without requiring additive sine banks.
- **DC-02 (Horizontal Canvas X-to-Formant Mapping):** Mapping pointer X position directly to formant frequency while firing a pluck on `pointerdown` lets mobile and desktop players twang and sweep vowels in a single gesture.
