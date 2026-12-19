## MIGHTY WIND — Breath Controller (`index.html`)

An expressive Web Audio wind synthesizer that turns your microphone into a live breath controller—now upgraded to **v1.1** with a **Chromatic / Microtonal legato pitch ribbon** and mobile-friendly touch layout.

## Quick Start

1. Open `index.html` in a modern browser and click **Power On / Arm Mic** to start audio and request microphone access.
2. Allow mic access and blow into the microphone to play. If mic access is unavailable, hold `Space`, use **Hold to Blow**, or press a note key.
3. Play notes with `A S D F J K L ;` (or the on-screen keys); use `Z` through `,` for the lower octave.
4. Slide the pitch ribbon to bend notes. Press `P` to switch between Chromatic and Microtonal glide.

### Highlights

- **Zero-Feedback Dual-Path Mic DSP:** Raw `getUserMedia` capture split into a `200 Hz` high-pass breath RMS path and an `80 Hz` vocal path.
- **4 Expressive Wind Voices:** _Bamboo Flute_, _Jazz Tenor Sax_, _Brass Trumpet_, and _Ocarina_.
- **Legato Pitch Engine (`v1.1`):** Toggle between **Chromatic** (`8 ms` snapped steps) and **Microtonal** (`45 ms` continuous horn glide) with a full-width **2-octave (`-12 → +12 st`)** pitch ribbon.
- **Hands-Free & Mobile Playability:** Play via mic breath, `Spacebar`, touch keys, or **Hold to Blow**—plus the hidden voice-triggered **12-Band Talk Box Vocoder** (_"once upon a time, long ago"_ in Chromium).

### Controls

| Input                                      | Function                                              |
| :----------------------------------------- | :---------------------------------------------------- |
| **Mic Breath / `Spacebar` / Hold to Blow** | Open VCA & filter cutoff                              |
| **`A S D F J K L ;`** (or touch keys)      | Upper-octave scale notes (`Z–,` desktop lower octave) |
| **Pitch Slide Ribbon**                     | Bend `-12` to `+12` semitones                         |
| **`P`**                                    | Toggle **Chromatic** / **Microtonal** legato glide    |
| **`Shift` / `+1 Oct`**                     | Overblow (+1 octave)                                  |
| **`Esc`**                                  | Panic mute                                            |
