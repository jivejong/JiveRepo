# Specification: washtub-bass

Version: 1.0
Date: 2026-12-18
Status: active
Artifact: `index.html`

> **Note (2026-12-25):** The file this spec calls `washtub-bass.html` is now `index.html`.

## 1. Overview & Goals

Virtual Washtub Bass (Gutbucket) is a zero-dependency, single-file Web Audio API single-string bass synthesizer built for the JS Orchestra. Inspired by traditional homemade washtub basses, it pairs an interactive flexing broomstick and clothesline string canvas with a 2-octave continuous/fretted pitch slider and four distinct synthesized bass tones: **Upright**, **Electric**, **Slap**, and **Synth Bass**.

## 2. Requirements

- **R-001 (Safe Activation & Monophonic Continuous Glide Engine):**
  - Web Audio context and continuous dual oscillators (`oscMain`, `oscSub`) initialize on explicit user gesture (`Power On`, canvas tap, or `Spacebar`).
  - Signal chain routes `oscMain + oscSub -> bodyFilter (lowpass) -> midFilter (peaking) -> driveNode (WaveShaperNode) -> ampGain -> masterGain -> DynamicsCompressorNode -> audioCtx.destination`.
  - Supports instant choking via `Mute [Esc]`.

- **R-002 (2-Octave Range & Speaker-Friendly Tuning):**
  - Covers a 2-octave (`24` semitone) span from **`E2` (`MIDI 40`, `82.4 Hz`)** to **`E4` (`MIDI 64`, `329.6 Hz`)**, voiced up one octave from standard `E1` so fundamental notes translate cleanly on laptop and small speakers.

- **R-003 (Fretless vs. Fretted Mode):**
  - **Fretless Mode:** Continuous pitch glide (`step = 0.01`, `25 ms` `setTargetAtTime` smoothing) for authentic sliding gutbucket glissandos.
  - **Fretted Mode:** Chromatic snapping (`step = 1`, `8 ms` `setTargetAtTime` smoothing) for locked-in fretted bass lines.
  - Toggleable via the `Fretless / Fretted` button or keyboard shortcut `F`.

- **R-004 (Four Distinct Synthesized Bass Tones):**
  - **Upright:** Triangle fundamental + sine sub-octave (`0.55` gain), soft drive (`2`), and woody low-pass sweep (`920 Hz → 210 Hz`).
  - **Electric:** Warm triangle + sine blend with a dedicated **`400 Hz` peaking EQ boost (`+7.5 dB`, `Q = 1.6`)** for articulate P-bass midrange growl, moderate drive (`3.2`), and smooth low-pass sweep (`1150 Hz → 280 Hz`).
  - **Slap:** Dual-triangle string voicing (eliminating harsh sawtooth fizz), fast sine **thumb-knock transient** (`240 Hz → 75 Hz`), tight bandpass **fret-clack noise burst** (`2800 Hz`, `Q = 2.4`, `30 ms`), and resonant low-pass sweep (`2600 Hz → 340 Hz`).
  - **Synth Bass:** Detuned dual-sawtooth oscillators (`0.503x` sub), higher filter resonance (`Q = 4.8`), heavy drive (`10`), and squelchy sweep (`2400 Hz → 180 Hz`).

- **R-005 (Interactive Canvas & Performance Controls):**
  - DPR-aware HTML5 Canvas renders a galvanized washtub resonator, flexing wooden broomstick angled by pitch tension, and a single clothesline string with decaying sine-wave vibration physics and brass glow.
  - Playable via clicking/tapping the string canvas, `Pluck [Space]`, `Arrow Keys` (`←`/`→`/`↑`/`↓` stepping pitch by 1 semitone), and the **Broomstick Pitch Tension** slider.

## 3. Constraints

- **C1 (Single-File Architecture):** All HTML structure, vintage wood/brass CSS, Web Audio DSP, and Canvas physics must reside in a single `washtub-bass.html` file.
- **C2 (Zero External Samples):** All bass body resonances, slap transients, and fret-clack bursts must be procedurally generated in real time.

## 4. Design Decisions

- **DC-01 (Shifting Base Pitch to E2):** Moving the base pitch from `E1` (`41.2 Hz`) to `E2` (`82.4 Hz`) prevents small-speaker rolloff while maintaining a punchy bass presence in a browser mix.
- **DC-02 (Organic Electric & Slap Voicing):** Replacing raw sawtooth/square oscillators with triangle/sine blends plus a `400 Hz` peaking EQ on **Electric** and procedural thumb-knock/fret-clack transients on **Slap** achieves natural plucked-string character without external samples.
