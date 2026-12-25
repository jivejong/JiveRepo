# Specification: beatbox-lab

Version: 1.0
Date: 2026-12-17
Status: active
Artifact: `index.html`

> **Note (2026-12-25):** The file this spec calls `beatbox-synth.html` is now `index.html`.

## 1. Overview & Goals

BEATBOX LAB — Voice-to-Drum Synthesizer is a zero-dependency, single-file Web Audio API instrument that transforms live microphone beatboxing into velocity-sensitive synthesized TR-808/909 drum hits and records grooves directly into a 4×16 step sequencer. Designed for zero acoustic feedback, it splits raw microphone input into three tuned spectral bands with dedicated anti-double-trigger and anti-bleed gates.

## 2. Requirements

- **R-001 (Safe Activation & Zero-Feedback Audio Graph):**
  - Audio synthesis initializes on explicit user gesture (`Power On / Arm Mic` or manual pad/key press).
  - Requests raw microphone input via `getUserMedia` with `echoCancellation: false`, `noiseSuppression: false`, and `autoGainControl: false`.
  - Microphone paths route exclusively into `BiquadFilterNode -> AnalyserNode` taps and are **never** connected to `audioCtx.destination`.
- **R-002 (3-Band Spectral Transient Classifier & Vocal Map):**
  - **LOW Band → Kick (`"boots"`):** `180 Hz` low-pass filter (`Q = 0.9`), default threshold `0.34`, `160 ms` cooldown, and a `62%` drop-back re-arm gate to eliminate proximity-effect double triggers.
  - **MID Band → Snare (`"kuh"` / `"t"`):** `1100 Hz` band-pass filter (`Q = 1.2`), default threshold `0.13`, `110 ms` cooldown, with dominance check (`rawSnare > rawKick * 0.72`).
  - **HIGH Band → Hi-Hat (`"chh"` Closed / `"chhhh"` Open):** `6200 Hz` high-pass filter (`Q = 0.8`), default threshold `0.19`, `1.4x` input gain, `65 ms` cooldown.
- **R-003 (Anti-Bleed Isolation & Sustain-Duration Detection):**
  - **Spectral Ratio Gate:** Hi-hat requires the high band to clearly dominate the mid band (`rawHat > rawSnare * 1.15`).
  - **Snare-to-Hat Blanking Window:** Firing a snare locks out hi-hat triggers for `120 ms` and cancels any pending hi-hat onset so percussive consonant tails do not double-trigger hats.
  - **Closed vs. Open Hi-Hat Classifier:** Tracks sustain duration after onset (`hatOpenAfterMs = 68 ms`). Short bursts (`"chh"`) fire Closed Hat; sustained hisses (`"chhhh"`) fire Open Hat.
- **R-004 (Synthesized 808/909 Drum Engine):**
  - **Kick:** Pitch-dropping sine oscillator (`155 Hz → 44 Hz`) with exponential decay (`0.34s`).
  - **Snare:** Dual-layer triangle body (`210 Hz → 110 Hz`) + band-pass filtered noise snap (`1800 Hz`, `Q = 0.9`).
  - **Closed / Open Hi-Hat:** High-pass filtered white noise (`7200 Hz` / `0.075s` for Closed; `5800 Hz` / `0.36s` for Open).
  - All voices route through `masterGain (0.88) -> DynamicsCompressorNode (-10 dB, 4:1) -> audioCtx.destination`.
- **R-005 (Calibration, Manual Pads & 4×16 Step Sequencer):**
  - One-click **Calibrate Noise Floor** samples ambient room RMS for `1000 ms` and dynamically sets `noiseFloor`.
  - Manual clickable pads and keyboard triggers: `B`/`1` (Kick), `P`/`2` (Snare), `T`/`3` (Closed Hat), `Y`/`4` (Open Hat), `Space` (Play/Stop).
  - Interactive 4×16 step grid with BPM slider (`70–165 BPM`), **Clear Grid**, and **Arm Rec** mode to quantize live mic hits directly onto the active playhead step.

## 3. Constraints

- **C1 (Single-File Architecture):** All HTML markup, CSS, 3-band spectral DSP, drum synthesis, and sequencer UI must reside in a single `beatbox-synth.html` file.
- **C2 (Live Tunability):** Threshold sliders for all three bands plus the dedicated `HAT GAIN` preamp slider must update classifier parameters and meter marker lines in real time without restarting audio.

## 4. Design Decisions

- **DC-01 (Separate Vocal Roles for Snare vs. Hi-Hat):** Assigning sharp percussive `"kuh"` / `"t"` transients to Snare and airy sibilant `"chh"` / `"chhhh"` hisses to Hi-Hat provides natural spectral separation that minimizes cross-channel bleed on laptop microphones.
- **DC-02 (Re-Arm Gate on Low Band):** A cooldown alone is insufficient when beatboxing close to a cardioid or laptop mic because plosive tails keep the `180 Hz` band elevated. Requiring `rawKick` to drop below `62%` of the threshold before re-arming guarantees one clean kick per `"boots"`.
