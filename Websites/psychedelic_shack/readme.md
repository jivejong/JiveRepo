# Psychedelic Shack — 9-Mode Psychedelic Visual & Audio Synthesizer

**Psychedelic Shack** is a single-file, full-screen interactive geometric and shader visual synthesizer built with HTML5 Canvas 2D, WebGL2 fragment shaders, Tailwind CSS, and the Web Audio API. Designed for immersive visual meditation, VJing, and sound-reactive exploration, it combines sacred geometry, generative fractals, viscous fluid shaders, volumetric lasers, closed-eye phosphenes, and real-time microphone/system audio synchronization in one portable `.html` file.

---

## Core Visual Modes (9 Engines)

1. **Kaleidoscope:** Mirrored N-fold radial sectors (`4` to `24` folds) featuring flowing harmonic Lissajous ribbons and glowing geometric particles that spin and burst with cursor movement or audio beats.
2. **Sacred Yantra:** A breathing Sri Yantra-inspired mandala featuring an outer _Bhupura_ earth square with 4 cardinal T-gates, concentric rotating lotus petal rings, interlocking upward (Shiva) and downward (Shakti) triangles, and a luminous central _Bindu_.
3. **Mandala Weaver:** Interactive N-fold symmetrical light-painting engine persisted onto a high-DPI offscreen buffer with mirrored reflections and a one-click **Clear Canvas** reset.
4. **Lava Lamp (WebGL2):** GPU-accelerated metaball fluid shader simulating rising, merging, and cooling wax orbs with subsurface thermal luminescence and magnetic cursor attraction.
5. **Fractal Art (WebGL2):** Generative continuous-potential fractal explorer supporting **Mandelbrot**, **Tricorn**, **Burning Ship**, and **Cubic Multibrot ($z^3$)** formulas, Pickover orbit traps, stripe interference, kaleidoscopic sector folding, scroll-wheel zoom, drag-to-pan, **Julia Morph** cursor control, and **Click-to-Generate** procedural mutations.
6. **Laser Lights:** Volumetric liquid-sky laser beam arrays, atmospheric haze cones, rotating mid-air holographic diffraction tunnels, and click/beat-triggered strobe pulses.
7. **Cosmic Fireworks:** Rhythmic automatic launches plus click-or-drag custom launches bursting into _Chrysanthemum_, _Sacred Geometry Ring_, and _Willow_ particle trails.
8. **Closed-Eye Visuals (WebGL2):** GPU phosphene synthesizer over a velvety _eigengrau_ backdrop cycling through classic Klüver form constants (_Phosphene Tunnel_, _Honeycomb Lattice_, and _Logarithmic Cobweb Spiral_) with press-to-bloom retinal pressure waves.
9. **Tracers (Pareidolia):** Stroboscopic multi-echo motion trail renderer with toggleable bilateral Rorschach mirror symmetry, connective organic filaments, and subtle gaze-like focal rings.

---

## Audio & Interactive Controls

- **Sound Activation (`Mic Sync` & `System Audio`):** Connects to your microphone (`getUserMedia`) or browser tab/system audio (`getDisplayMedia`) via an `AnalyserNode` (`fftSize = 512`). Splits live audio into **Bass**, **Mid**, and **High** frequency envelopes with a real-time spectrum meter, adjustable **Sound Reactivity Gain** (`0.4x`–`3.5x`), and automatic beat detection that triggers firework bursts, laser strobes, phosphene blooms, and fractal rotations.
- **432Hz Generative Binaural Drone (`Drone: 432Hz`):** Synthesizes a stereo theta binaural drone (`108Hz` left sine / `112Hz` right triangle through a resonant low-pass filter) whose pitch and filter cutoff modulate smoothly with cursor coordinates.
- **Cosmic Spectrum Palettes:** Switch between _Psychedelic Prism_, _Bioluminescent_, _Solar Chakra_, _Void Neon_, and _Acid Sunset_, with optional **Auto Hue-Shift**.
- **Pure Immersion Mode (`H` Key or Eye Toggle):** Hides all HUD chrome for unobstructed full-screen projection.
- **High-Res PNG Snapshot (`Save PNG`):** Composites both the WebGL2 shader layer and 2D additive canvas layer into a downloadable PNG file.

---

## Quick Start

1. Open `index.html` directly in any modern desktop or mobile browser (Chrome, Edge, Firefox, Safari).
2. Select any of the **9 Visual Synthesizer Modes** from the bottom-right glassmorphic HUD.
3. Click **Mic Sync** to react to room music/voice, or **System Audio** (checking _"Share tab/system audio"_ in the browser dialog) to synchronize directly with playing media.
4. Press **`H`** at any time to toggle the UI overlay.
