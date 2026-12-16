# Psychedelic Shack — 12-Mode Psychedelic Visual & Audio Synthesizer

**Psychedelic Shack** is a single-file, full-screen interactive geometric and shader visual synthesizer built with HTML5 Canvas 2D, WebGL2 fragment shaders, Tailwind CSS, and the Web Audio API. Designed for immersive visual meditation, VJing, and sound-reactive exploration, it combines sacred geometry, generative fractals, viscous fluid shaders, plasma and melting colour fields, a hyperspace starfield, volumetric lasers, closed-eye phosphenes, and real-time microphone/system audio synchronization in one portable `.html` file.

---

## Core Visual Modes (12 Engines)

1. **Kaleidoscope:** Mirrored N-fold radial sectors (`4` to `24` folds) featuring multicolored flowing harmonic Lissajous ribbons and glowing geometric particles that spin and burst with cursor movement or audio beats. Ribbons and particles are dimmed toward the hub so overlapping light keeps its colour instead of washing out to white.
2. **Sacred Yantra:** A breathing Sri Yantra-inspired mandala featuring an outer _Bhupura_ earth square with 4 cardinal T-gates, concentric rotating lotus petal rings, interlocking upward (Shiva) and downward (Shakti) triangles, and a luminous central _Bindu_.
3. **Mandala Weaver:** An N-fold symmetrical light-painting engine that **weaves on its own** (toggle with **Auto Weave**) on a continuously fading layer, while your own drag strokes persist on a high-DPI offscreen buffer with mirrored reflections. Switch new strokes between a multicolored brush and a **Greyscale** brush (shades of grey to white) with the **Color** button, and use **Clear Canvas** to reset both layers.
4. **Lava Lamp (WebGL2):** GPU-accelerated metaball fluid shader simulating rising, merging, and cooling wax orbs with subsurface thermal luminescence and magnetic cursor attraction.
5. **Fractal Art (WebGL2):** Generative continuous-potential fractal explorer supporting **Mandelbrot**, **Tricorn**, **Burning Ship**, and **Cubic Multibrot ($z^3$)** formulas, Pickover orbit traps, stripe interference, kaleidoscopic sector folding, scroll-wheel zoom, drag-to-pan, **Julia Morph** cursor control, and **Click-to-Generate** procedural mutations.
6. **Laser Lights:** Volumetric liquid-sky laser beam arrays, atmospheric haze cones, and click/beat-triggered strobe pulses.
7. **Cosmic Fireworks:** A dense, fast-paced automatic display with occasional double and triple salvos, plus click-or-drag custom launches, bursting into large, multi-colour _Chrysanthemum_, _Sacred Geometry Ring_, _Willow_, and _Peony_ particle trails.
8. **Closed-Eye Visuals (WebGL2):** GPU phosphene synthesizer over a velvety _eigengrau_ backdrop cycling through classic Klüver form constants (_Phosphene Tunnel_, _Honeycomb Lattice_, and _Logarithmic Cobweb Spiral_) with press-to-bloom retinal pressure waves.
9. **Tracers (Pareidolia):** Stroboscopic multi-echo motion trail renderer with toggleable bilateral Rorschach mirror symmetry, connective organic filaments, and subtle gaze-like focal rings.
10. **Plasma (WebGL2):** Classic interfering sine-wave plasma with radial symmetry petals, a cursor-centred ripple, and click/hold/beat surges.
11. **Hyperspace:** A light-speed starfield jump with streaks flowing from a cursor-steered vanishing point; click or hold to engage hyperdrive. Includes a **Color** toggle for multicolor or greyscale stars.
12. **Melting (WebGL2):** Domain-warped colour that flows and sags downward at a steady pace, with a cursor heat spot. Sound never changes its motion; instead a smoothed audio level blends the pattern from flowing bands into concentric rings.

---

## Audio & Interactive Controls

- **Sound Activation (`Mic Sync` & `System Audio`):** Connects to your microphone (`getUserMedia`) or browser tab/system audio (`getDisplayMedia`) via an `AnalyserNode` (`fftSize = 512`). Splits live audio into **Bass**, **Mid**, and **High** frequency envelopes with a real-time spectrum meter, adjustable **Sound Reactivity Gain** (`0.4x`–`3.5x`), and automatic beat detection that triggers firework bursts, laser strobes, phosphene blooms, fractal rotations, and plasma and hyperdrive surges.
- **432Hz Generative Binaural Drone (`Drone: 432Hz`):** Synthesizes a stereo theta binaural drone (`108Hz` left sine / `112Hz` right triangle through a resonant low-pass filter) whose pitch and filter cutoff modulate smoothly with cursor coordinates.
- **Cosmic Spectrum Palettes:** Switch between _Psychedelic Prism_, _Bioluminescent_, _Solar Chakra_, _Void Neon_, and _Acid Sunset_, with optional **Auto Hue-Shift**. Kaleidoscope, Mandala, Plasma, Hyperspace and Melting use a wider hue sweep so they stay multicolored under every palette.
- **Pure Immersion Mode (`H` Key or Eye Toggle):** Hides all HUD chrome for unobstructed full-screen projection.
- **High-Res PNG Snapshot (`Save PNG`):** Composites both the WebGL2 shader layer and 2D additive canvas layer into a downloadable PNG file.

---

## Quick Start

1. Open `index.html` directly in any modern desktop or mobile browser (Chrome, Edge, Firefox, Safari).
2. Select any of the **12 Visual Synthesizer Modes** from the bottom-right glassmorphic HUD.
3. Click **Mic Sync** to react to room music/voice, or **System Audio** (checking _"Share tab/system audio"_ in the browser dialog) to synchronize directly with playing media.
4. Press **`H`** at any time to toggle the UI overlay.
