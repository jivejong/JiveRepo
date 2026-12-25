# Specification: re-rebirth

Version: 1.0
Date: 2026-12-17
Status: active
Artifact: `index.html`

> **Note (2026-12-25):** The file this spec calls `re-rebirth.html` is now `index.html`.

## 1. Overview & Goals

RE-REBIRTH is a zero-dependency, single-file Web Audio API TR-808 Rhythm Composer inspired by the iconic Roland TR-808 hardware drum machine and Propellerhead's classic ReBirth RB-338. It synthesizes eight classic analog drum voices entirely from scratch using Web Audio oscillators, filtered noise, and waveshaping—with zero external audio samples.

## 2. Requirements

- **R-001 (Safe Activation & Analog-Style Master Bus):**
  - Web Audio context initializes on explicit user gesture (`Start [Space]`, channel audition, or keyboard trigger `1–8`).
  - All 8 drum voices sum into a `WaveShaperNode` (adjustable **Drive** soft-clipping curve, `0–40`), a `DynamicsCompressorNode` (`-10 dB` threshold, `4:1` ratio), and a smooth `masterGain` node (`setTargetAtTime`).
- **R-002 (8 Synthesized TR-808 Voices):**
  - **BD (Bass Drum):** Pitch-dropping sine wave (`120–185 Hz` down to `38–56 Hz`) with tunable decay (`0.22–1.0s`).
  - **SD (Snare Drum):** Dual-layer triangle body (`175–235 Hz → 95 Hz`) + high-pass filtered noise snap (`900–2300 Hz`).
  - **LT (Low Tom):** Pitch-dropping sine wave (`95–150 Hz → 52–77 Hz`).
  - **CP (Hand Clap):** Authentic 4-tap staggered bandpass-filtered noise burst (`0, 11, 22, 34 ms`) with sustained reverb-like tail.
  - **RS (Rimshot):** High-Q bandpass-filtered triangle ping (`420–560 Hz` through `1650 Hz`, `Q = 3.0`).
  - **CB (Cowbell):** Classic dual detuned square-wave oscillators (`540 Hz` and `800 Hz`, tone-scaled) summed through a `670 Hz` bandpass filter (`Q = 2.8`).
  - **CH / OH (Closed & Open Hi-Hat):** High-pass filtered noise (`5600–8200 Hz`) with tight closed decay (`0.04–0.13s`) vs. shimmering open decay (`0.18–0.70s`).
- **R-003 (Per-Voice Mixer & Tone Controls):**
  - Dedicated channel strips for all 8 voices with reactive trigger LEDs and live `LVL`, `DEC`, and `TON` sliders.
  - Single-click selects a channel for sequencer editing; double-click (or keys `1–8`) auditions the voice live.
- **R-004 (Classic 16-Step Sequencer & Swing Clock):**
  - Color-coded TR-808 step row (`Red` 1–4, `Orange` 5–8, `Yellow` 9–12, `White` 13–16) with glowing LED indicators and moving playhead highlight.
  - Real-time `BPM` slider (`60–180`) and odd/even step **Swing** slider (`0–45%`).
  - Includes **Clear Track** and **Clear All** pattern controls.
- **R-005 (Instant Pattern Presets):**
  - One-click preset selector ships with four classic grooves: `Planet Rock` (`126 BPM`), `Miami Bass` (`132 BPM`), `Four on Floor` (`120 BPM`), and `Minimal Electro` (`112 BPM`).

## 3. Constraints

- **C1 (Single-File Architecture):** All HTML markup, classic TR-808 dark-anodized CSS, Web Audio DSP synthesis, sequencer clock, and presets must reside in a single `re-rebirth.html` file.
- **C2 (Zero External Samples):** Every percussive transient and metallic overtone must be procedurally generated in JavaScript using Web Audio primitives and a shared 1-second noise buffer.

## 4. Design Decisions

- **DC-01 (Authentic Multi-Tap Clap & Dual-Square Cowbell):** Rather than using simple white-noise envelopes, `CP` recreates the TR-808's 4-pulse staggered burst and `CB` uses the classic `540 Hz` + `800 Hz` detuned square-wave pair for unmistakable analog character.
- **DC-02 (Dynamic Swing Scheduling):** Using recursive `setTimeout` scheduling instead of a fixed `setInterval` allows live `BPM` and `Swing` adjustments mid-bar without stopping playback.
