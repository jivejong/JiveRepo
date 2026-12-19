<!-- ... existing code ... -->

## Virtual Jaw Harp (`index.html`)

A breath-driven, single-file Web Audio mouth harp (_vargan_) where a metallic drone reed meets a live oral-cavity formant filter for classic _boing-wau-wee-wau_ overtones.

## Quick Start

1. Open `index.html` in a modern browser and click **Power On / Arm Mic** to start audio and request microphone access.
2. Allow microphone access to sustain the reed with your breath. If you deny or skip it, use **Hold to Blow** instead.
3. Tap the reed canvas or press `Space` to twang, then drag horizontally or choose a vowel preset to shape the sound.
4. Optionally enable **Auto-Twang** to pluck a rhythm while you adjust the mouth shape.

### Highlights

- **Metallic Reed Synthesis:** `sawtooth` + `square` + `3.01x` `triangle` ring with pitch-bent pluck snap.
- **Oral Cavity Formant Sweeping:** High-Q (`Q = 8.5`) bandpass resonator (`220–2800 Hz`) controlled by 5 vowel presets (`OOO`, `OHH`, `AHH`, `EEE`, `YEE`), slider, or horizontal canvas drag.
- **Zero-Feedback Mic Breath & Auto-Twang:** `200 Hz` high-pass RMS breath sensor sustains the reed; **Auto-Twang** lets you sculpt vowels hands-free.
- **Selectable Key Tuning:** `C2`, `D2`, `E2`, `F2`, `G2`, `A2`, `Bb2`.

### Controls

| Input                                                  | Function                          |
| :----------------------------------------------------- | :-------------------------------- |
| **Tap/Swipe Reed Canvas / `Spacebar`**                 | Twang the steel reed              |
| **Drag Horizontally / Formant Slider / Vowel Buttons** | Shift mouth shape (`OOO` → `YEE`) |
| **Mic Breath / Hold to Blow**                          | Sustain & boost reed intensity    |
| **Auto-Twang**                                         | Toggle hands-free rhythm plucking |
