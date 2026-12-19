## Entry 1: Virtual Vanilla Axe (`index.html`)

### Objective

Build a zero-dependency, single-file virtual guitar in Vanilla JS matching the physical-first ergonomics of the existing **Bluetooth Keytar** and **Virtual Theremin** suite—with a 12-key diatonic chord matrix and live 7th-chord modifier.

### Key Engineering Choices

- **Karplus-Strong without `AudioWorklet`:** Used pre-rendered `AudioBuffer` synthesis with a circular delay line (`period = Math.round(sr / freq)`) and one-pole low-pass damping. This delivers realistic plucked-string physics while remaining 100% runnable via `file://` without CORS issues.
- **Harmonic Matrix & Music Theory:** Mapped 7 diatonic chord slots (`I–vii°`) dynamically across all 12 major keys. Added a **Slot 7 toggle** to swap between standard diatonic `vii°` (e.g., `F#dim` in G Major) and borrowed `bVII` (`Fmaj7`), plus an **8th button (`8` / `Shift`)** that converts active triads to 7th voicings on the fly.
- **Hybrid Voicing Solver:** Combined classic open-string shapes for maximum resonance with movable E-shape/A-shape barre templates and an algorithmic nearest-chord-tone fallback.
- **Tactile Strumplate:** Pointer drag speed scales pick velocity and string-to-string strum spread; two-finger trackpad scroll (`wheel`) provides rapid laptop strumming with a `95 ms` debounce.

---

## Verification Status

- **Karplus-Strong Lab Axe:** Complete, single-file, zero-dependency, playable via mouse/touch strum, trackpad scroll, and keyboard.
