# Engineering log: Psychedelic Shack

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation iterative-expansion; style single-file-webgl2-canvas-synth
Standard: engineering-log-standard 1.1

## L-001 Establish single-file dual-canvas (2D + WebGL2) psychedelic synthesizer architecture

Date: 2026-12-15
Stage: design
Type: DECISION
What: Built AetherYantra as a self-contained single HTML file (`index.html`) pairing a full-viewport HTML5 2D Canvas (`sacredCanvas`), an offscreen persistent buffer (`mandalaCanvas`), and a hardware-accelerated WebGL2 fragment shader canvas (`glCanvas`) behind a collapsible glassmorphic HUD.
Why: Enables 60fps additive geometric rendering alongside pixel-level GPU shaders (metaballs, deep-zoom fractals, and fBM phosphenes) without external build steps or multi-file fragmentation.
Basis: ACTUAL
Evidence: R-001, R-002, C1, C2; `index.html` `<canvas id="glCanvas">`, `<canvas id="sacredCanvas">`, `handleResize()`, and `animate()`.
Traces: R-001, R-002, C1, C2
Status: active

## L-002 Deliver core sacred geometry engines & 432Hz binaural Web Audio drone

Date: 2026-12-15
Stage: build
Type: SLICE
What: Implemented the initial 3 geometric modes (`renderKaleidoscope`, `renderSacredYantra`, and `renderMandalaMode` with `paintMandalaStroke`), 4 HSL spectrum palettes, cursor echo ripples, high-DPI PNG composite export, and a 108Hz/112Hz stereo binaural Web Audio synthesizer (`initAudioEngine`, `updateAudioModulation`).
Why: Provides an immediate tactile and meditative baseline where symmetry folds, speed, complexity, and pointer position drive both visual geometry and harmonic sound.
Basis: ACTUAL
Evidence: `index.html` lines covering `PALETTES`, `initAudioEngine()`, `renderKaleidoscope()`, `renderSacredYantra()`, and `paintMandalaStroke()`; satisfies R-002, R-005, R-007.
Traces: R-002, R-005, R-007, DC-01
Status: active

## L-003 Expand visual suite with WebGL2 Lava Lamp, Generative Fractal Art, Lasers, and Fireworks

Date: 2026-12-15
Stage: build
Type: SLICE
What: Added GPU fragment shaders `LAVA_FRAGMENT_SRC` and `FRACTAL_FRAGMENT_SRC` (supporting Mandelbrot, Tricorn, Burning Ship, Multibrot $z^3$, Pickover orbit traps, Julia morphing, and click-to-mutate procedural generations via `triggerNewFractalGeneration`), plus 2D volumetric `renderLaserLights`, `renderFireworks`, and the 5th `sunset` palette.
Why: Broadens the visual vocabulary from static sacred symmetry to fluid thermodynamics, infinite mathematical recursion, and kinetic light shows.
Basis: ACTUAL
Evidence: `index.html` `initWebGL()`, `renderLavaLamp()`, `FRACTAL_PRESETS`, `triggerNewFractalGeneration()`, `renderMandelbrot()`, `renderLaserLights()`, and `renderFireworks()`; satisfies R-003, R-004.
Traces: R-003, R-004, DC-02
Status: active

## L-004 Add Closed-Eye Visuals (CEV) and Tracers (Pareidolia) modes

Date: 2026-12-15
Stage: build
Type: SLICE
What: Added `CEV_FRAGMENT_SRC` (`renderClosedEyeVisuals`) simulating retinal phosphenes and Klüver form constants (Tunnel, Honeycomb Lattice, Cobweb Spiral) over an eigengrau field, alongside `renderTracersPareidolia` using a rolling ghost-frame buffer and bilateral Rorschach mirror symmetry.
Why: Captures classic entoptic and stroboscopic visual phenomena with interactive pressure blooms and toggleable bilateral symmetry.
Basis: ACTUAL
Evidence: `index.html` `CEV_FRAGMENT_SRC`, `renderClosedEyeVisuals()`, `initTracerAgents()`, and `renderTracersPareidolia()`; satisfies R-003, R-004.
Traces: R-003, R-004
Status: active

## L-005 Integrate real-time Microphone and System/Tab Sound Activation engine

Date: 2026-12-15
Stage: build
Type: SLICE
What: Added `startSoundReactivity()` and `processAudioReactivity()` using Web Audio `AnalyserNode` (`fftSize = 512`) over `getUserMedia` (mic) and `getDisplayMedia` (system/tab audio), extracting Bass, Mid, and High envelopes with live HUD meters, gain scaling (`0.4x`–`3.5x`), and transient beat triggers across all 9 modes.
Why: Transforms AetherYantra into a live music-reactive visual synthesizer capable of syncing to external room audio or browser media playback.
Basis: ACTUAL
Evidence: `index.html` `startSoundReactivity()`, `processAudioReactivity()`, `audioSensitivityRow`, and mode-level `state.audioReactive` hooks; satisfies R-006, DC-03.
Traces: R-006, DC-03
Status: active
