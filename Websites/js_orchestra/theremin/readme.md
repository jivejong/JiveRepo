# Virtual Theremin

Played without touching anything, provided you do not count the mouse.

## Description

A single-page theremin built with Web Audio and a Canvas oscilloscope. A mouse or finger sets pitch from left to right and volume from bottom to top, with four waveforms, scale quantization, vibrato, delay, and reverb.

## Design/Architecture

- **Single file:** the markup, the walnut and aluminum styling, the audio graph, and the oscilloscope all live in `index.html`.
- **Smooth ramps:** pitch and volume changes (`rampFrequency`, `rampGain`) use `AudioParam.setTargetAtTime` to avoid zipper noise and pops.
- **Loudness balance:** `WAVE_GAIN_TRIM` and a low-pass filter even out the simple waveforms (sine, triangle) and the bright ones (sawtooth, square).

## Quick start

1. Open `index.html` in a current desktop or mobile browser.
2. Click **ENERGIZE THEREMIN**, or the **POWER** toggle at the top left.
3. Move your cursor or finger inside the field. Pitch rises toward the right antenna. Volume is silent at the bottom and loudest toward the top and left.

The theremin has no keyboard controls.

## Requirements

- A modern browser with Web Audio support.
- An internet connection. The page loads Tailwind CSS from a CDN and fonts from Google Fonts.

## Usage

| Module | Control | Function |
| :--- | :--- | :--- |
| Header | `POWER ON/OFF` | Starts or mutes the synthesizer and its indicator light |
| Readouts | `Pitch`, `Note`, `Gain` | Frequency in Hz, nearest note name, and output level |
| 1. Oscillator | `Sine`, `Triangle`, `Saw`, `Square` | Waveform, with gain and filtering set per wave |
| 2. Pitch Field | `Quantize Scale` | `Continuous Glide`, `Chromatic`, `C Major`, `C Natural Minor`, `C Minor Pentatonic`, or `Hirajoshi` |
| 2. Pitch Field | `Octave Range` | Three octaves: `Bass (C2–C5)`, `Standard (C3–C6)`, or `Soprano (C4–C7)` |
| 3. Vibrato LFO | `Rate`, `Depth` | Sine vibrato, 0.5–14.0 Hz rate and 0–45 Hz deviation |
| 4. Aether Echo | `Space Delay`, `Cosmic Reverb` | A 0.34 s feedback delay and a 2.8 s stereo reverb |
| 4. Aether Echo | `HOLD: ON/OFF` | Keeps the current pitch and volume when the cursor leaves the field |
| Quick Presets | `Classic Clara`, `1950s Sci-Fi`, `Deep Aether` | Solo theremin, old cinema, and sawtooth ambient sounds |
