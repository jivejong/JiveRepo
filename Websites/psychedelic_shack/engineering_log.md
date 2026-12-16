# Engineering log: Psychedelic Shack

Opened: 2026-12-15
SPEC version: 1.11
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

## L-006 Denser, faster, more colourful Cosmic Fireworks

Date: 2026-12-16
Stage: build
Type: SLICE
What: In `renderFireworks`, `launchInterval` changed from `max(0.45, 1.45 - complexity*0.08)` to `max(0.14, 0.5 - complexity*0.03)`, with 30% of launches becoming 2-3 rocket salvos; rocket travel shortened to 26-40 frames. In `explodeFirework`, spark count raised from `min(180, 48+sym*5+cx*6)` to `min(320, 110+sym*8+cx*10)`, speeds raised ~30-40%, spark size increased, every 4th spark takes an accent hue, and a fourth `peony` style was added.
Why: User asked for a denser, faster, larger and more colourful display.
Basis: ACTUAL
Evidence: `index.html` `launchFirework()`, `explodeFirework()`, `renderFireworks()`; syntax-checked with `node --check`; not yet visually or performance-tested at 60fps in a browser. The 1600 spark cap (C2) is unchanged, so under heavy load the oldest sparks are trimmed.
Traces: R-004, C2
Status: active

## L-007 Self-drawing Mandala Weaver with Auto Weave toggle

Date: 2026-12-16
Stage: build
Type: SLICE
What: Added a transparent `autoCanvas` layer, `stepAutoMandala()` (drifting Lissajous/rose path painted through the existing N-fold `paintMandalaStroke`, now taking a target context) and an `Auto Weave: On/Off` context button (`state.mandalaAuto`, default on). The layer fades each frame via `destination-out`, pauses while the pointer is down, and is cleared by Clear Canvas. Manual strokes still go to the persistent `mandalaCanvas`.
Why: Mandala mode should generate on its own while keeping user drawing. A separate fading layer avoids saturating to white under `lighter` blending and keeps user strokes persistent as R-002 requires.
Basis: ACTUAL
Evidence: `index.html` `autoCanvas`, `stepAutoMandala()`, `renderMandalaMode(dt)`, `autoWeaveBtn`; syntax-checked with `node --check`; not yet visually tested. Auto layer is cleared on window resize (the user layer is preserved).
Traces: R-002, DC-01
Status: active

## L-008 Multicolored Kaleidoscope and Mandala

Date: 2026-12-16
Stage: build
Type: SLICE
What: Added `getMultiColor()` (hue sweeps the full wheel from the palette `baseHue`, palette saturation and lightness kept). Kaleidoscope ribbons and particles, and both Mandala brush strokes (direct and mirrored), now use it, with a per-sector or per-fold hue offset so neighbouring wedges differ. Other modes still use `getDynamicColor()`.
Why: Only Rainbow spanned the wheel; Abyss, Chakra, Void and Sunset spread only 55-95 degrees, so these modes looked near-monochrome. Palette `spread` values were left unchanged.
Basis: ACTUAL
Evidence: `index.html` `getMultiColor()`, `renderKaleidoscope()`, `paintMandalaStroke()`; syntax-checked, not yet visually checked. Consequence: for these two modes the palette now only picks the starting hue and tone, so palettes look more alike there.
Traces: R-002, R-005, DC-04
Status: active

## L-009 Narrow the multicolor sweep

Date: 2026-12-16
Stage: build
Type: DECISION
What: `getMultiColor()` now sweeps `max(palette.spread, MULTI_MIN_SWEEP)` degrees with `MULTI_MIN_SWEEP = 180`, instead of a fixed 360. Rainbow still covers 360; Abyss, Chakra, Void and Sunset cover 180.
Why: Full-wheel sweep (L-008) made the palettes look alike in Kaleidoscope and Mandala. User asked for a narrower sweep.
Basis: ACTUAL
Evidence: `index.html` `getMultiColor()`; syntax-checked, not visually checked. The 180 value is my choice (user gave no number) and is a single constant to tune.
Traces: R-002, R-005, DC-04
Status: active

## L-010 Remove the central pulsing ring from Laser Lights

Date: 2026-12-16
Stage: build
Type: DECISION
What: Deleted the "holographic diffraction tunnel" polygon (drawn at the pointer-driven convergence point in `renderLaserLights`). Beam cones, `laserPulse` strobe and beat response are unchanged.
Why: User found the pulsing shape in the middle of the show unwanted.
Basis: ACTUAL
Evidence: `index.html` `renderLaserLights()`; syntax-checked, not visually checked. `targetX/targetY` are still used to aim the beams. The spec never listed the ring as a requirement.
Traces: R-004
Status: active

## L-011 Fix Kaleidoscope centre wash-out

Date: 2026-12-16
Stage: build
Type: BUG
What: In `renderKaleidoscope`, each ribbon stroke now uses a linear gradient that is fully transparent at its inner end (`baseR*0.35`) and reaches full alpha halfway along. The ribbon lightness boost fell from `10 + bass*18` to `bass*8`. Ribbon outer colour and alpha are otherwise the same.
Why: All `symmetry` wedges x `complexity` ribbons start within ~10px of the centre and are drawn with `globalCompositeOperation = 'lighter'`, so their alpha summed to white there.
Basis: INFERRED
Evidence: Diagnosis from code reading (overlap count up to 24x12 at the hub, plus lightness boost); fix is syntax-checked, not yet visually confirmed by user. Particles are unchanged and may still add some brightness near the centre. Costs up to ~288 `createLinearGradient` calls per frame at max settings.
Traces: R-002
Status: active

## L-012 Second pass on Kaleidoscope white dominance

Date: 2026-12-16
Stage: build
Type: BUG
What: Ribbon gradient now stays near-transparent until 30% along (alpha x0.15) and reaches full alpha at 80%. Added `densityScale = min(1, sqrt(36 / (symmetry * complexity)))` multiplying ribbon and particle alpha, `KALEIDO_LIGHT_OFFSET = -12` replacing the positive lightness boosts, and a particle fade by radius (`min(1, r / (0.28 * min(width, height)))`). Background fade (0.14), speed and geometry are unchanged.
Why: L-011 helped but the view was still white dominant: additive overlap still summed to white, and trails accumulate in the 0.14 fade buffer.
Basis: INFERRED
Evidence: `index.html` `renderKaleidoscope()`; syntax-checked, not visually confirmed. The constants 36, 0.28, -12 and the 0.3/0.8 stops are my tuning guesses. If it is still too bright, next levers are the 0.14 background fade (more fade = shorter trails) and `KALEIDO_LIGHT_OFFSET`.
Traces: R-002
Status: active

## L-013 Apply the anti-white-out treatment to Mandala

Date: 2026-12-16
Stage: build
Type: BUG
What: In `paintMandalaStroke`, stroke alpha is now multiplied by `density = min(1, sqrt(8 / folds))` and `hubFade = 0.25 + 0.75 * min(1, r / (0.22 * min(width, height)))`, and the positive lightness boosts (16 and 22) were replaced by `MANDALA_LIGHT_OFFSET = -12` (and -6 for the mirror stroke). Applies to both the user's persistent strokes and the auto-weave layer.
Why: Same mechanism as L-011/L-012: wedge and mirror strokes are summed with `lighter` blending, most heavily near the centre, and the user buffer never fades, so it tends toward white.
Basis: INFERRED
Evidence: `index.html` `paintMandalaStroke()`; syntax-checked, not visually confirmed. 8, 0.22, 0.25 and -12 are tuning guesses. Strokes drawn exactly at the centre now render at 25% strength by design. Existing mandala content on a loaded page is not retroactively changed.
Traces: R-002
Status: active

## L-014 Greyscale option for the Mandala

Date: 2026-12-16
Stage: build
Type: SLICE
What: Added `state.mandalaGrey` (default off), `getGreyColor()` / `getMandalaColor()` and a `Color: Multi / Greyscale` context button. In greyscale, stroke lightness follows a smooth cosine wave between `GREY_MIN_LIGHT = 32` and `GREY_MAX_LIGHT = 86` (0 saturation), driven by the same ratio as the colour brush, so the shade varies with radius, time and fold. Density and hub fades from L-013 still apply.
Why: User asked for shades of white and grey in the Mandala.
Basis: ACTUAL
Evidence: `index.html` `getGreyColor()`, `getMandalaColor()`, `paintMandalaStroke()`, `mandalaColorBtn`; syntax-checked, not visually checked. Toggle affects new strokes only; existing strokes keep their colour. The 32/86 range is my choice, and greys may still sum toward white where many strokes overlap since the brush is additive.
Traces: R-002, DC-01
Status: active

## L-015 Add Plasma, Hyperspace and Melting modes

Date: 2026-12-16
Stage: build
Type: SLICE
What: Added three modes (12 total). `PLASMA_FRAGMENT_SRC` and `MELTING_FRAGMENT_SRC` (WebGL2, sharing `FX_COMMON_GLSL` and a single `renderShaderFx(prog)` uniform setup) and `renderHyperspace(dt)` (2D, 900-star pool, streaks from a pointer-steered vanishing point). New `state.fxPulse` is set by click/beat, kept at 0.8+ while the pointer is held, and decays at 0.94 per frame. Hue sweep uses `MULTI_MIN_SWEEP` (L-009), lightness is capped at 0.62 in the shaders to avoid white-out. Added three mode buttons, context hints, WebGL-visibility handling, echo exclusion and audio-beat hooks. Mandala hint text shortened so the 3-button bar fits.
Why: User asked for three more visualizations: Plasma, Hyperspace (Star Wars-style travel) and Melting.
Basis: ACTUAL
Evidence: `index.html` `PLASMA_FRAGMENT_SRC`, `MELTING_FRAGMENT_SRC`, `renderShaderFx()`, `renderHyperspace()`, `MODE_CONFIG`. Loaded headlessly in Chromium (SwiftShader WebGL) via Playwright: all three modes rendered with no console warnings or page errors, and Kaleidoscope/Mandala still rendered. Not tested on a real GPU or for 60fps, not tested with live audio, and click/hold surge was not exercised. Hyperspace star count formula (150 + 60 x complexity), fade 0.28 and focal scale are my tuning guesses. Mode counts in the spec's live text were updated 9 to 12 because adding modes requires it; the dated v1.0 change_log and gate report were left as history.
Traces: R-008, R-006, DC-01, DC-04
Status: active

## L-016 Stop Melting jitter under sound; let sound change the pattern instead

Date: 2026-12-16
Stage: build
Type: BUG
What: Melting now uses `state.meltTime` (advances at `dt * speed`, no audio scaling) instead of the global clock, a click-only `u_pulse`, and plain `complexity` (no `+ mid*3`). It no longer receives the audio-beat `fxPulse` hook. A new `state.meltAudio` (`bass*0.6 + mid*0.4`, attack 2.0/s, release 0.8/s) feeds `u_audio`, which cross-fades the contour bands into concentric rings (`ringBands`) and nudges hue by up to 0.08. Plasma and Hyperspace are unchanged.
Why: The user reported Melting was jittery with sound. Raw per-frame bass drove warp strength, mid drove the noise scale, and loudness changed the global clock speed, so the pattern jumped every frame.
Basis: INFERRED
Evidence: `index.html` `renderShaderFx(prog, isMelting)`, `MELTING_FRAGMENT_SRC`, `animate()`. Diagnosis from code reading. Checked in headless Chromium on a scratch copy with the audio level forced to 1: shader compiles and the pattern becomes clear concentric rings (hue also follows the rings) with the melt texture still visible. Not exercised with real audio or a real GPU, so the 2.0/0.8 rates, the 0.6/0.4 weights and the ring frequency (18) are my guesses. Side effect: the global `state.time`, which still includes audio speed-up, no longer affects Melting at all, but click/hold surge still increases the heat spot.
Traces: R-008
Status: active

## L-017 Greyscale option for Hyperspace

Date: 2026-12-16
Stage: build
Type: SLICE
What: Added `state.hyperGrey` (default off) and a `Color: Multi / Greyscale` button (`hyperColorBtn`) shown only in Hyperspace. In greyscale each star's colour is `hsl(0, 0%, 45% + 50% * star.colorRatio)` with the same alpha, width and streak as before, so stars keep a stable shade for their whole flight.
Why: User asked for a greyscale mode for Hyperspace, matching the Mandala toggle.
Basis: ACTUAL
Evidence: `index.html` `renderHyperspace()`, `hyperColorBtn`, `updateContextBar()`. The 45-95% lightness range is my choice. Checked headlessly in Chromium (see below).
Traces: R-008, DC-01
Status: active
