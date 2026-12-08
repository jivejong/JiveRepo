# Bluetooth Keytar

A zero-dependency, single-file Web Audio synthesizer and performance instrument that turns any wireless Bluetooth keyboard (and touchpad) into a hybrid **Stradella Accordion**, **80s Retro Keytar**, and **Omnichord Strumplate**.

Built entirely in Vanilla JavaScript, HTML5, and CSS—weighing under **30 KB** with no frameworks, build steps, or external audio samples required.

---

## Features

- **Polyphonic Web Audio Synth Engine:** Dual-oscillator subtractive synthesis with sub-oscillator, resonant low-pass filter envelopes, stereo delay, LFO vibrato, and dynamic range compression.
- **Left-Hand Stradella Bass & Chord Matrix:** Circle-of-Fifths layout (`F – C – G – D – A`) with single-button bass notes, Major triads, Minor triads, and Dominant 7th voicings—plus live key-center shifting.
- **Right-Hand Lead Keyboard:** Chromatic 1.5-octave layout (`F` to `E`) mapped to physical `event.code` positions with real-time octave transposition.
- **Dual-Mode 2D Touchpad Controller:**
  - **Omnichord Strumplate Mode:** Swipe or two-finger scroll across 15 virtual harp strings tuned dynamically across 3 octaves to whatever chord your left hand is holding.
  - **Keytar Ribbon Mode:** Horizontal spring-loaded pitch bend (`±2` semitones with center deadzone) and vertical resonant filter sweeps.
- **Hot-Swappable Voices & Custom Sample Loader:** Switch between 5 built-in retro patches on the fly, export patches as `.json`, or drag-and-drop custom `.json` synth patches and `.wav`/`.mp3`/`.ogg` audio samples directly onto the window.
- **Stage Mode:** One-click Fullscreen with browser `Keyboard Lock` (prevents `Tab`, `Space`, and `Escape` from hijacking focus) and `Wake Lock` (keeps your screen awake during live sets).

---

## Quick Start

1. Download or clone `index.html`.
2. Open `index.html` in any modern Chromium, Firefox, or Safari browser (or serve locally via `npx serve .` / VS Code Live Server).
3. Click **POWER ON SYNTH ENGINE** to unlock the browser's `AudioContext`.
4. Hold your wireless Bluetooth keyboard like a keytar—left hand anchoring the left edge for bass/chords, left thumb on `Spacebar`/touchpad, and right hand on the home row (`H`–`'`).

---

## Controls & Keymap

### Left Hand: Stradella Bass & Chord Matrix

Each column follows the Circle of Fifths. Pressing one chord key triggers a full polyphonic voicing and sets the active harmony for the Omnichord Strumplate.

| Row / Function   | Col 1 (`F`) | Col 2 (`C`) | Col 3 (`G`) | Col 4 (`D`) | Col 5 (`A`) |
| :--------------- | :---------: | :---------: | :---------: | :---------: | :---------: |
| **Bass Note**    |     `1`     |     `2`     |     `3`     |     `4`     |     `5`     |
| **Major Triad**  |     `Q`     |     `W`     |     `E`     |     `R`     |     `T`     |
| **Minor Triad**  |     `A`     |     `S`     |     `D`     |     `F`     |     `G`     |
| **Dominant 7th** |     `Z`     |     `X`     |     `C`     |     `V`     |     `B`     |

- **`Left Arrow` / `Right Arrow`:** Shift the 5-column window along the Circle of Fifths (`Bb` through `B`).

### Right Hand: Lead Synth Keyboard

- **White Keys (`F` – `E`):** `H` `J` `K` `L` `;` `'` `Enter`
- **Black Keys (`F#` – `D#`):** `U` `I` `O` `[` `]`
- **`-` / `=`:** Shift lead keyboard down or up by octaves (`-2` to `+2`).

### Expression, Setlist & Stage Controls

- **`Spacebar` (Hold):** Virtual Bellows Swell—opens the master low-pass filter and boosts output volume.
- **`Shift` (Hold):** Engages LFO pitch vibrato on right-hand lead notes.
- **`Tab`:** Toggles the Touchpad between **Strumplate Mode** and **Pitch/Filter Ribbon Mode**.
- **`6` – `0`:** Instant setlist patch switching (_Musette Reed_, _Juno Brass_, _Keytar Lead_, _DX E-Piano_, and _Custom Slot_).
- **`Escape`:** MIDI/Audio Panic—immediately silences all active voices and resets pitch bend.

---

## Touchpad Usage

The center X-Y pad responds to both **click-and-drag** pointer events and **two-finger touchpad scrolling** (`wheel` events), making it playable with a left thumb or right-hand trackpad:

1. **Strumplate Mode (Default):** Vertical position plucks 15 virtual strings built from the most recently pressed Stradella chord.
2. **Pitch Ribbon Mode:**
   - **X-Axis (Left/Right):** Smoothly bends right-hand lead voices by `±2` semitones and snaps back to center on release.
   - **Y-Axis (Up/Down):** Sweeps the master low-pass filter cutoff.

---

## Loading Custom Voices

Drag and drop a file anywhere onto the app window—or click **Load Voice (.json / audio)** in the top bar—to load a custom instrument into **Slot `0`**:

- **Audio Samples (`.wav`, `.mp3`, `.ogg`):** Automatically decoded into RAM via `decodeAudioData` and mapped chromatically across the keyboard (default root pitch: `C4` / MIDI `60`).
- **Synth Patches (`.json`):** Click **Export Patch** on any built-in sound to download a template JSON file:

```json
{
  "name": "Juno Brass",
  "type": "synth",
  "osc1": { "wave": "sawtooth", "detune": -8, "oct": 0 },
  "osc2": { "wave": "square", "detune": 9, "oct": 0 },
  "subLevel": 0.35,
  "filter": { "cutoff": 950, "q": 5.5, "env": 2900 },
  "env": { "a": 0.045, "d": 0.28, "s": 0.65, "r": 0.32 },
  "delayMix": 0.22
}
```
