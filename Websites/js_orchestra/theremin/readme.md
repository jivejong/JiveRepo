# Virtual Theremin (`index.html`)

A single-file, browser-based virtual theremin synthesizer powered by the Web Audio API and an HTML5 Canvas oscilloscope. Move your mouse or touch pointer across the electromagnetic performance field to control pitch horizontally and volume vertically—complete with selectable waveforms (Sine, Triangle, Saw, Square), musical scale quantization, LFO vibrato, and cosmic delay/reverb effects.

## Quick Start

1. Open `index.html` in any modern desktop or mobile web browser (Chrome, Firefox, Safari, Edge).
2. Click **ENERGIZE THEREMIN** (or the top-left **POWER** toggle) to initialize the Web Audio API context.
3. Move your cursor or finger inside the performance field:
   - **Horizontal (X-axis):** Controls pitch across 3 octaves (low pitch on the left, high pitch approaching the right vertical rod antenna).
   - **Vertical (Y-axis):** Controls amplitude/volume (silent at the bottom, loudest toward the top/left loop antenna).

## Controls & Synthesizer Modules

| Module             | Control                                        | Function                                                                                                                                         |
| :----------------- | :--------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------- |
| **Header**         | `POWER ON/OFF`                                 | Energizes or mutes the Web Audio API synthesizer and vacuum-tube indicator LED.                                                                  |
| **Readouts**       | `Pitch` / `Note` / `Gain`                      | Displays live frequency (`Hz`), nearest equal-temperament note name, and output gain (`%`).                                                      |
| **1. Oscillator**  | `Sine`, `Triangle`, `Saw`, `Square`            | Selects the primary oscillator waveform with automatic per-wave gain staging and low-pass filtering.                                             |
| **2. Pitch Field** | `Quantize Scale`                               | Switches between classic `Continuous Glide` and quantized scales (`Chromatic`, `C Major`, `C Natural Minor`, `C Minor Pentatonic`, `Hirajoshi`). |
| **2. Pitch Field** | `Octave Range`                                 | Shifts the 3-octave playing span between `Bass (C2–C5)`, `Standard (C3–C6)`, and `Soprano (C4–C7)`.                                              |
| **3. Vibrato LFO** | `Rate` & `Depth`                               | Modulates oscillator pitch with a sine LFO (`0.5–14.0 Hz` rate, `0–45 Hz` frequency deviation).                                                  |
| **4. Aether Echo** | `Space Delay` & `Cosmic Reverb`                | Blends a `0.34s` feedback tape delay and a procedural `2.8s` stereo impulse-response reverb.                                                     |
| **4. Aether Echo** | `HOLD: ON/OFF`                                 | Latches the current pitch and volume when the cursor leaves the performance field.                                                               |
| **Quick Presets**  | `Classic Clara`, `1950s Sci-Fi`, `Deep Aether` | One-click patch configurations covering traditional solo theremin, retro cinema, and sawtooth ambient tones.                                     |

## Architecture Overview

- **Single-File Delivery:** All markup, custom Moog-inspired walnut/anodized-aluminum CSS, Web Audio DSP graph, and oscilloscope rendering live in `index.html`.
- **Click-Free Parameter Ramping:** All frequency glides (`rampFrequency`) and volume swells (`rampGain`) use `AudioParam.setTargetAtTime` to eliminate zipper noise and audio pops.
- **Harmonic Balance:** `WAVE_GAIN_TRIM` and a `BiquadFilterNode` low-pass stage balance perceived loudness across pure (`sine`, `triangle`) and harmonically dense (`sawtooth`, `square`) waveforms.
