# Specification: virtual-theremin

Version: 1.0
Date: 2026-12-15
Status: active
Artifact: `index.html`

## 1. Overview & Goals

AetherWave Virtual Theremin is a browser-based musical instrument inspired by Leon Theremin's 1920 dual-antenna heterodyne synthesizer and classic walnut-cheeked analog consoles. It maps 2D mouse and touch coordinates inside an electromagnetic field canvas to continuous or scale-quantized pitch and smooth VCA amplitude.

## 2. Requirements

- **R-001 (Web Audio Engine & Safe Activation):** Audio synthesis must initialize on explicit user gesture (`ENERGIZE THEREMIN` or `POWER` toggle) and support clean power on/off muting without audio pops.
- **R-002 (Dual-Antenna 2D Spatial Mapping):**
  - Horizontal cursor/touch position (`normX` in `[0, 1]`) maps across a 3-octave pitch span (`36` semitones) starting at `C2`, `C3`, or `C4`.
  - Vertical cursor/touch position (`normY` in `[0, 1]`) maps bottom-to-top to an exponential amplitude curve (`Math.pow(normY, 1.6) * 0.55 * trim`).
- **R-003 (Multi-Waveform Oscillator & Sub-Oscillator):**
  - Primary oscillator supports `sine`, `triangle`, `sawtooth` (labeled `Saw` / `SAW`), and `square` waveforms.
  - A `-1` octave (`0.5x` frequency) sine sub-oscillator at `0.14` gain adds analog low-end warmth.
  - Per-waveform gain staging (`WAVE_GAIN_TRIM`) and dynamic low-pass filtering (`BiquadFilterNode`) prevent loudness spikes and harsh aliasing when switching waveforms.
- **R-004 (Pitch Quantization & Visual Scale Guide):**
  - Supports `continuous` (portamento glide) plus `chromatic`, `major`, `minor`, `pentatonic`, and `hirajoshi` scale quantization.
  - Top guide bar (`#noteMarkersContainer`) dynamically renders octave roots and in-scale pitch ticks matching the active scale and octave range.
- **R-005 (Modulation, Spatial Effects & Latch):**
  - Sine LFO vibrato modulates both main and sub oscillator frequencies (`0.5–14.0 Hz` rate, `0–45 Hz` depth).
  - Parallel effects bus includes a `0.34s` feedback delay (`0.38` feedback gain) and a `2.8s` stereo impulse-response convolver reverb.
  - `HOLD` toggle latches the active frequency and gain when the pointer exits the performance field.
- **R-006 (Real-Time Visual Telemetry & Oscilloscope):**
  - DPR-aware HTML5 Canvas renders live time-domain waveforms (`AnalyserNode`, `fftSize = 2048`) with a horizontal amber-to-cyan gradient.
  - Digital readouts display live frequency (`Hz`), nearest note/octave, and gain (`%`), while virtual Volume Loop and Pitch Rod antennas emit reactive proximity auras.

## 3. Constraints

- **C1 (Single-File Architecture):** All HTML structure, custom CSS, Web Audio DSP logic, and Canvas rendering must reside in a single `index.html` file.
- **C2 (Click-Free Parameter Transitions):** Frequency, gain, filter cutoff, LFO, and wet/dry effect changes must use `AudioParam.setTargetAtTime` rather than abrupt value assignments.
- **C3 (Cross-Input Support):** Must support both desktop pointer events (`pointerenter`, `pointermove`, `pointerleave`) and mobile touch events (`touchstart`, `touchmove`, `touchend`) with `touch-action: none` to prevent viewport scrolling during play.

## 4. Design Decisions

- **DC-01 (Time-Constant Differentiation):** Continuous glide mode uses a `20 ms` frequency time constant (`0.02s`) for authentic theremin portamento, whereas quantized scale mode tightens the time constant to `8 ms` (`0.008s`) for crisp note transitions.
- **DC-02 (Sawtooth Harmonic Voicing):** Selecting `sawtooth` applies a `0.72` gain trim and opens the low-pass filter to `3800 Hz` (vs. `2600 Hz` for `square` and `5200 Hz` for `sine`/`triangle`) to preserve rich brassy harmonics while keeping output loudness consistent across presets.
