<requirements_spec source="user_chat" version="1.0" project="Psychedelic Shack">
<goal>
<idea>A full-screen, single-file psychedelic visual and audio synthesizer ("Psychedelic ShackYantra") combining 9 interactive 2D Canvas and WebGL2 shader modes (Kaleidoscope, Sacred Yantra, Mandala Weaver, Lava Lamp, Generative Fractal Art, Laser Lights, Cosmic Fireworks, Closed-Eye Visuals, and Tracers/Pareidolia) with a 432Hz binaural drone and live Microphone/System sound reactivity.</idea>
<problem>Users seeking an immersive, browser-based psychedelic visual synthesizer and music visualizer need responsive 60fps sacred geometry, GPU fractals, and entoptic shaders without installing native VJ software or configuring multi-file build pipelines.</problem>
<success>Runs smoothly at 60fps in a single standalone HTML file, supports all 9 visual modes with live parameter sliders and 5 cosmic palettes, reacts in real time to Microphone or System/Tab audio, hides all UI chrome on 'H' key press, and exports composite high-DPI PNG snapshots.</success>
<actors>
<actor>Visualizer / User: explores and manipulates the 9 visual modes via mouse/touch gestures, adjusts symmetry/speed/complexity/palette controls, activates 432Hz drone or Mic/System sound sync, and downloads PNG snapshots.</actor>
<actor>Maintainer: extends shaders, visual modes, or audio-reactive mappings inside index.html using this specification and engineering_log.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No local build pipeline is configured because the application ships as a single self-contained HTML file using CDN Tailwind CSS and Google Fonts (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Single-file dual-canvas (2D + WebGL2) full-viewport architecture</title>
<statement>The application MUST be delivered as a single self-contained HTML file (`index.html`) managing a full-viewport 2D Canvas (`sacredCanvas`), an offscreen persistent Mandala buffer (`mandalaCanvas`), and a WebGL2 fragment shader canvas (`glCanvas`) scaled cleanly to `devicePixelRatio` (capped at 2).</statement>
<verification>
<criterion>Given `index.html` opened in a WebGL2-capable browser, when the viewport is resized or rotated, then `handleResize()` updates both canvas backing stores and preserves existing Mandala Weaver strokes.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Interactive sacred geometry and persistent Mandala light-painting engines</title>
<statement>The system MUST render N-fold mirrored Kaleidoscope ribbons and particles, a multi-layered Sri Yantra (Bhupura gates, lotus rings, interlocking Shiva/Shakti triangles, and Bindu), and a persistent N-fold symmetrical Mandala Weaver brush with a Clear Canvas action.</statement>
<verification>
<criterion>Given `state.mode === 'mandala'`, when the user drags across the canvas with `symmetry = 12`, then 12 direct and 12 mirrored strokes persist on `mandalaCanvas` until `clearCanvasBtn` is clicked.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>GPU-accelerated WebGL2 Lava Lamp, Generative Fractal Art, and Closed-Eye Visuals</title>
<statement>The WebGL2 pipeline MUST compile and execute fragment shaders for viscous metaballs (`Lava Lamp`), multi-formula continuous-potential fractals (`Fractal Art` with Mandelbrot, Tricorn, Burning Ship, Multibrot $z^3$, Pickover orbit traps, Julia morphing, and click-to-generate mutations), and retinal phosphene form constants (`Closed-Eye Visuals`).</statement>
<verification>
<criterion>Given `state.mode === 'mandelbrot'`, when the user clicks on the canvas with less than 5px pointer displacement, then `triggerNewFractalGeneration()` increments `state.fractal.generation` and smoothly interpolates to the next procedural preset.</criterion>
<criterion>Given `state.mode === 'cev'`, when `cevLatticeBtn` is clicked, then `state.cevFormIndex` cycles across Tunnel (0), Honeycomb (1), and Cobweb (2).</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Volumetric Laser Lights, Cosmic Fireworks, and Tracers (Pareidolia) modes</title>
<statement>The 2D rendering engine MUST provide volumetric laser fan cones with click/beat strobe pulses (`Laser Lights`), rhythmic and click/drag-launched multi-style particle bursts (`Fireworks`), and a rolling ghost-frame trail renderer with toggleable bilateral mirror symmetry (`Tracers`).</statement>
<verification>
<criterion>Given `state.mode === 'fireworks'`, when `launchBurstBtn` is clicked, then 5 staggered firework rockets launch and explode into Chrysanthemum, Sacred Ring, or Willow spark patterns.</criterion>
<criterion>Given `state.mode === 'tracers'` and `state.tracerPareidolia === true`, then each historical agent frame renders symmetrically across `centerX`.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>Real-time HUD parameter controls, 5 cosmic palettes, and Pure Immersion toggle</title>
<statement>The collapsible glassmorphic HUD MUST dynamically adjust `symmetry` (4–24), `speed` (0.0x–3.0x), `complexity` (2–12), `autoHueShift`, and 5 HSL color palettes (`rainbow`, `abyss`, `chakra`, `void`, `sunset`), and MUST hide all UI chrome when the Eye toggle button or `H` key is pressed.</statement>
<verification>
<criterion>Given `state.hudVisible === true`, when the user presses the `H` key, then `controlHud`, `topRightActions`, and `brandBadge` transition to hidden so only the visual canvas remains visible.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Real-time Microphone and System/Tab Sound Activation</title>
<statement>The application MUST support live audio reactivity via `getUserMedia` (`Mic Sync`) and `getDisplayMedia` (`System Audio`) analyzed through a Web Audio `AnalyserNode` (`fftSize = 512`), extracting smoothed Bass, Mid, and High envelopes scaled by `sensitivity` (`0.4x`–`3.5x`) to modulate visual scale, glow, and beat-triggered events across all 9 modes.</statement>
<verification>
<criterion>Given `state.audioReactive.active === true` and incoming audio energy spikes above `ar.bass > 0.68`, then `processAudioReactivity()` updates HUD spectrum bars and triggers mode-appropriate beat responses (such as launching a firework or pulsing laser intensity).</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="F-07" status="active">
<title>432Hz generative binaural drone and composite PNG snapshot export</title>
<statement>The top-right action bar MUST provide a toggleable stereo 432Hz-rooted binaural Web Audio drone (`108Hz` / `112Hz`) modulated by cursor coordinates, plus a `Save PNG` action that composites `glCanvas` and `sacredCanvas` into a timestamped PNG download.</statement>
<verification>
<criterion>Given `snapshotBtn` is clicked while in a WebGL2 mode (`lavalamp`, `mandelbrot`, or `cev`), then the exported PNG captures both the active WebGL2 framebuffer (`preserveDrawingBuffer: true`) and the 2D canvas overlay.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Core Visual State: `mode` in `{'kaleidoscope','yantra','mandala','lavalamp','mandelbrot','lasers','fireworks','cev','tracers'}`, `symmetry` in `[4..24]`, `speed` in `[0..3]`, `complexity` in `[2..12]`, `palette` in `{'rainbow','abyss','chakra','void','sunset'}`.</contract>
<contract id="DC-02">Fractal Generation State: `generation >= 1`, `formula` in `{0: Mandelbrot, 1: Tricorn, 2: Burning Ship, 3: Multibrot z^3}`, `trapStyle` in `{0..3}`, `kaleidoMix` in `[0..1]`, interpolated at `lerpRate = 0.12` per frame.</contract>
<contract id="DC-03">Audio Reactive State: `AnalyserNode` (`fftSize = 512`, `smoothingTimeConstant = 0.78`) split into `bass` (bins `0..8%`), `mid` (`8%..38%`), and `high` (`38%..100%`), scaled by `sensitivity` (`0.4..3.5`) with a `0.28s` transient beat cooldown.</contract>
</data_contracts>

<non_goals>
<item>Server-side rendering, cloud preset storage, or multi-user WebSocket sync.</item>
<item>Multi-file module bundling (must remain a single portable `.html` file).</item>
</non_goals>

<later>
<item priority="could">Add preset export/import JSON URL hash sharing for specific fractal coordinates and synthesizer states.</item>
<item priority="later">Add MIDI controller CC mapping for hardware VJ faders and knobs.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Single-file HTML5 implementation (`index.html`) containing all HTML, CSS, 2D Canvas logic, WebGL2 GLSL shaders, and Web Audio synthesis.</constraint>
<constraint basis="chosen" area="performance">C2: Frame delta `dt` clamped to `<= 0.05s` and particle counts capped (`MAX_PARTICLES = 95`, `fwSparks <= 1600`) to sustain 60fps across desktop and mobile devices.</constraint>
<constraint basis="chosen" area="compatibility">C3: `glCanvas` initialized with `preserveDrawingBuffer: true` so `drawImage(glCanvas, ...)` reliably captures WebGL2 frames during PNG snapshot export.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Browsers require explicit user gesture before starting `AudioContext`, `getUserMedia`, or `getDisplayMedia`; all audio triggers are bound directly to click handlers.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">None — all 9 visual modes, WebGL2 shaders, sound-reactive FFT pipelines, and UI controls are implemented and verified.</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-007">Initial complete specification covering all 9 visual modes, WebGL2 shaders, 432Hz binaural drone, Mic/System sound activation, and PNG export.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">All 9 visual modes, audio-reactive pipelines, and HUD controls map cleanly to R-001 through R-007.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Single-file HTML5 + WebGL2 + Web Audio architecture verified against DC-01 through DC-03.</check>

<summary>Psychedelic Shack v1.0 specification locks the 9-mode 2D/WebGL2 visual synthesizer, real-time Mic/System FFT audio engine, 432Hz drone, and pure-immersion HUD controls.</summary>
</gate_report>
</requirements_spec>
