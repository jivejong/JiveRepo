## 1. Virtual Vanilla Axe (`index.html`)

A physical-modeling 6-string virtual guitar with zero samples, a dynamic 12-key diatonic chord matrix, and a tactile rosewood canvas strumplate.

## Quick Start

1. Open `index.html` in a modern browser and click **POWER ON** to start the Web Audio synth.
2. Choose a major key, then press `1`–`7` to select a chord; use `8` or hold `Shift` to add a seventh.
3. Strum by dragging across the strings, using the down/up-strum buttons, or fingerpicking with `H J K L ; '`.
4. Hold `Space` to palm-mute or press `Esc` to silence the strings immediately.

### Highlights

- **Physical Modeling:** Synthesizes realistic plucked steel and nylon strings in real time using shaped-noise excitation bursts and damped feedback delay lines.
- **4 Guitar Rigs:** Hot-swap between _Nylon Classical_, _Steel Acoustic_, _Clean Strat_, and _Tube Overdrive_ (with soft-clipping `WaveShaperNode`, body-formant EQ, cabinet filter, stereo convolver reverb, and feedback delay).
- **12-Key Diatonic Chord Matrix:** Pick any major key (`C`–`B`) to populate all 7 diatonic chords (`I – ii – iii – IV – V – vi – vii°`).
  - **Slot 7 Toggle:** Flip between standard diatonic `vii°` (e.g., `F#dim`) and the lush borrowed `bVII` major 7th chord (e.g., `Fmaj7`).
  - **8th Button (`8` / `Shift`):** Live 7th-chord modifier transforms triads into `7`, `m7`, or `m7♭5` voicings on the fly.
- **Dual-Hand Playability:** Swipe/drag across the 6 rendered vibrating strings (or two-finger scroll on a trackpad) to strum with dynamic velocity.

### Controls

| Input                    | Function                                                 |
| :----------------------- | :------------------------------------------------------- |
| **`1` – `7`**            | Select diatonic chord slot (`I` through `vii°` / `bVII`) |
| **`8` or `Shift`**       | Toggle / hold live 7th-chord modifier                    |
| **`H J K L ; '`**        | Fingerpick individual strings (`6th → 1st`)              |
| **Canvas Drag / Scroll** | Velocity-sensitive downstrums & upstrums                 |
| **`Spacebar` (Hold)**    | Palm Mute (tight physical damping)                       |
| **`Escape`**             | Instant String Kill / Panic Mute                         |
