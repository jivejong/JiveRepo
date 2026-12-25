# Specification: Virtual-Vanilla-Guitar

Version: 1.0
Date: 2026-12-17
Status: active
Artifact: `index.html`

> **Note (2026-12-25):** The file this spec calls `virtual-guitar.html` is now `index.html`.

## 1. Overview & Goals

Karplus-Strong Lab Axe is a zero-dependency, single-file Web Audio API virtual guitar synthesizer and performance instrument. Built without external samples or frameworks, it uses real-time Karplus-Strong physical modeling paired with a 12-key diatonic chord matrix, a live 7th-chord modifier, and an interactive 6-string rosewood canvas strumplate.

## 2. Requirements

- **R-001 (Web Audio Engine & Safe Activation):** Audio synthesis must initialize on explicit user gesture (`POWER ON` button or first canvas pointer interaction) and support clean power toggling and an instant `KILL [Esc]` panic mute without clicks or pops.
- **R-002 (Karplus-Strong Physical Modeling Engine):**
  - Each plucked string is synthesized into a pre-rendered mono `AudioBuffer` using a shaped-noise excitation burst fed through a circular delay buffer (`period = round(sampleRate / frequency)`).
  - A one-pole low-pass damping filter inside the feedback loop models natural high-frequency harmonic decay faster than the fundamental.
  - Supports dynamic **Palm Mute (`Spacebar`)**, dramatically reducing feedback decay (`0.962` vs `0.992–0.9975`) and buffer duration (`0.55s` vs `2.6–3.2s`).
- **R-003 (Rig Presets & Effects Bus):**
  - Four hot-swappable rig presets: `Nylon Classical`, `Steel Acoustic`, `Clean Strat`, and `Tube Overdrive`.
  - Signal chain routes through a `WaveShaperNode` (2x oversampled soft-clipping curve), body-formant peaking `BiquadFilterNode`, cabinet low-pass `BiquadFilterNode`, parallel `2.2s` stereo convolver reverb, `0.28s` feedback delay, and a master `DynamicsCompressorNode`.
- **R-004 (12-Key Diatonic Chord Matrix & 7th Modifier):**
  - Key selector covers all 12 major keys (`C` through `B`), dynamically generating the 7 diatonic chords (`I, ii, iii, IV, V, vi, vii°`).
  - **Slot 7 Toggle:** Switches slot 7 between the standard diatonic diminished triad (`vii°`) and the borrowed `bVII` major 7th chord (e.g., `F#dim` ↔ `Fmaj7` in `G Major`).
  - **8th Button (`8` / `Shift`):** Live 7th modifier transforms triads on the fly (`maj → dom7`, `min → min7`, `dim → m7b5`, `maj7 → dom7`).
- **R-005 (Dual-Hand Controls & Interactive Strumplate):**
  - Pointer drag across the 6-string rosewood canvas triggers realistic downstrums and upstrums with velocity scaled to pointer speed.
  - Two-finger trackpad scroll (`wheel` events) triggers velocity-scaled full-chord strums with a `95 ms` cooldown.
  - Keyboard shortcuts map `1–7` to chords, `8`/`Shift` to the 7th modifier, and `H J K L ; '` to individual fingerpicking (`6th → 1st` string).
- **R-006 (Real-Time Canvas Fretboard Telemetry):**
  - DPR-aware HTML5 Canvas renders a rosewood neck with nut, frets `1–5`, inlay dots, soundhole rosette, active fret finger markers, muted string (`×`) indicators, and decaying sine-wave string vibrations with warm brass glow.

## 3. Constraints

- **C1 (Single-File Architecture):** All HTML markup, walnut/anodized-aluminum CSS, music theory voicing tables, Karplus-Strong DSP, and Canvas rendering must reside in a single `virtual-guitar.html` file.
- **C2 (Zero-CORS Local Execution):** Physical modeling uses pre-rendered `AudioBuffer` generation rather than `AudioWorklet` external files so the instrument runs directly from `file://` without a local server.
- **C3 (Touch & Stage Ergonomics):** Canvas uses `touch-action: none` and `user-select: none` to prevent accidental scrolling or text selection during live strumming.

## 4. Design Decisions

- **DC-01 (Hybrid Open + Barre Voicing Engine):** Common open-position guitar shapes (`C, D, E, F, G, A` families) are hardcoded for authentic open-string resonance, with automatic E-shape/A-shape movable barre chords and an algorithmic nearest-chord-tone fallback covering all remaining roots and qualities.
- **DC-02 (Per-String Decay Scaling):** Higher-pitched strings decay slightly faster (`decayBase - stringIdx * 0.00045`) to replicate the physical energy loss difference between wound bass strings and plain treble strings.
