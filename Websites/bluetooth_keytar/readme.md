# Bluetooth Keytar

A zero-dependency, single-file Web Audio synthesizer and performance instrument that turns any wireless Bluetooth keyboard (and touchpad) into a hybrid **Stradella Accordion**, **80s Retro Keytar**, and **Omnichord Strumplate**.

Built entirely in Vanilla JavaScript, HTML5, and CSS—weighing under **30 KB** with no frameworks, build steps, or external audio samples required.

---

## Features

- **Polyphonic Web Audio Synth Engine:** Dual-oscillator subtractive synthesis with sub-oscillator, resonant low-pass filter envelopes, stereo delay, LFO vibrato, and dynamic range compression.
- **Three Playable Modes:** Switch between **Desktop**, **Performance** (wireless keytar grip), and **Easy** (8 custom one-key chords) from the top bar, with a live chord-set input box.
- **Left-Hand Stradella Bass & Chord Matrix:** Customizable Circle-of-Fifths layout (default `F – C – G – D – A`) with single-button bass notes, Major triads, Minor triads, and Dominant 7th voicings—plus live key-center shifting.
- **Right-Hand Lead Keyboard:** Chromatic 1-octave layout (`C` to `C`) mapped to physical `event.code` positions (standard home-row in Desktop Mode, diagonal keytar orientation in Performance and Easy Modes) with real-time octave transposition.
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
4. Choose **Desktop**, **Performance**, or **Easy** mode in the top bar, customize your chord sets in the input box if desired, and play!

---

## Controls & Keymap

### 1. Desktop Mode (Default)

#### Left Hand: Stradella Bass & Chord Matrix (5 Chord Sets)

Enter 5 root notes in the **Chord Sets** input box (default `F, C, G, D, A`). Pressing one chord key triggers a full polyphonic voicing and sets the active harmony for the Omnichord Strumplate.

| Row / Function   | Col 1 (`F`) | Col 2 (`C`) | Col 3 (`G`) | Col 4 (`D`) | Col 5 (`A`) |
| :--------------- | :---------: | :---------: | :---------: | :---------: | :---------: |
| **Dominant 7th** |     `1`     |     `2`     |     `3`     |     `4`     |     `5`     |
| **Minor Triad**  |     `Q`     |     `W`     |     `E`     |     `R`     |     `T`     |
| **Major Triad**  |     `A`     |     `S`     |     `D`     |     `F`     |     `G`     |
| **Bass Note**    |     `Z`     |     `X`     |     `C`     |     `V`     |     `B`     |

- **`Left Arrow` / `Right Arrow`:** Shift the 5-column window along the Circle of Fifths (`Bb` through `B`).

#### Right Hand: Lead Synth Keyboard (`C` – `C`)

- **White Keys (`C` – `C`):** `H` `J` `K` `L` `;` `'` `Enter` `\`
- **Black Keys (`C#` – `A#`):** `U` `I` `P` `[` `]`
- **`-` / `=`:** Shift lead keyboard down or up by octaves (`-2` to `+2`).
- **`6` – `0`:** Instant setlist patch switching (_Musette Reed_, _Juno Brass_, _Keytar Lead_, _DX E-Piano_, and _Custom Slot_).

---

### 2. Performance Mode (Wireless Keytar Grip)

#### Left Hand: Inverted 4-Set Stradella

Uses the first 4 roots from the **Chord Sets** input box (default `F, C, G, D`), inverted for vertical wireless play:

| Chord Set | Minor | Major | Bass |
| :-------- | :---: | :---: | :--: |
| **Col 1 (`F`)** |  `Z`  |  `X`  | `C`  |
| **Col 2 (`C`)** |  `A`  |  `S`  | `D`  |
| **Col 3 (`G`)** |  `Q`  |  `W`  | `E`  |
| **Col 4 (`D`)** |  `1`  |  `2`  | `3`  |

- **`Left Arrow` / `Right Arrow`:** Shift the chord sets along the Circle of Fifths.

#### Right Hand: Diagonal Lead Orientation (`C` – `C`)

- **Notes (`C` – `C`):** `M` (C), `J` (C#), `K` (D), `I` (D#), `O` (E), `0` (F), `9` (F#), `,` (G), `.` (G#), `L` (A), `;` (A#), `P` (B), `-` (high C)
- **`[` / `]`:** Shift lead keyboard down or up by octaves (`-2` to `+2`).
- **Setlist Switching:** Click any patch button in the top bar (`6`–`0` hotkeys are disabled so `9` and `0` play `F#` and `F`).

---

### 3. Easy Mode (8 Custom Chords)

- **Left Hand (`ZAQ1` & `XSW2`):** Enter up to 8 chords (default `C, F, G, Am, Dm, Em, Bb, G7`, supporting major, `m`, `7`, `m7`, `maj7`, `dim`, `5`) in the **Easy Chords** input box:
  - **Chords 1–4:** `Z`, `A`, `Q`, `1`
  - **Chords 5–8:** `X`, `S`, `W`, `2`
- **Right Hand, Octave & Setlist:** Uses the same diagonal `C`–`C` layout (`M`–`-`), `[` / `]` octave shift, and top-bar patch buttons as **Performance Mode**.

---

### Expression & Stage Controls (All Modes)

- **`Spacebar` (Hold):** Virtual Bellows Swell—opens the master low-pass filter and boosts output volume.
- **`Shift` (Hold):** Engages LFO pitch vibrato on right-hand lead notes.
- **`Tab`:** Toggles the Touchpad between **Strumplate Mode** and **Pitch/Filter Ribbon Mode**.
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
