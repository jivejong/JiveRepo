# Engineering log: virtual-theremin

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation greenfield; style analog-heterodyne-v1
Standard: engineering-log-standard 1.1

## L-001 Adopt single-file Web Audio API theremin architecture

Date: 2026-12-15
Stage: design
Type: DECISION
What: Built Virtual Theremin as a single self-contained HTML file (`index.html`) combining Tailwind utility styling, custom hardware-inspired CSS, a real-time Web Audio API synthesis graph, and a DPR-scaled HTML5 Canvas oscilloscope.
Why: Enables immediate zero-build browser execution while delivering smooth sub-frame audio parameter ramping and responsive pointer/touch performance.
Basis: ACTUAL
Evidence: R-001, R-002, C1, C3; `index.html` `initAudio()`, `rampFrequency()`, and `drawOscilloscope()` run self-contained in browser without build tooling.
Traces: R-001, R-002, C1, C3
Status: active

## L-002 Deliver dual-antenna mouse/touch performance field and effects rack

Date: 2026-12-15
Stage: build
Type: SLICE
What: Implemented continuous 2D pointer/touch mapping (X-axis 3-octave pitch, Y-axis exponential VCA gain), reactive pitch-rod and volume-loop proximity auras, 6 pitch quantization modes, LFO vibrato, feedback tape delay, procedural convolution reverb, Hold latch, and 3 presets.
Why: Translates classic dual-antenna heterodyne theremin playability to mouse and touch interfaces with expressive modulation and visual feedback.
Basis: ACTUAL
Evidence: `index.html` `updateThereminFromPointer()`, `calculatePitchFromX()`, `createReverbImpulse()`, and `renderNoteMarkers()`; satisfies R-002 through R-006.
Traces: R-002, R-003, R-004, R-005, R-006, DC-01
Status: active

## L-003 Add prominent Sawtooth oscillator mode with harmonic gain trim

Date: 2026-12-15
Stage: iterate
Type: SLICE
What: Elevated the Saw (`sawtooth`) waveform button with dedicated amber accent styling, custom sawtooth SVG glyph, `SAW` status badge, per-waveform gain trim (`WAVE_GAIN_TRIM.sawtooth = 0.72`), and dynamic low-pass filter cutoff adjustment (`3800 Hz`).
Why: Gives players a rich, harmonically dense sawtooth voice alongside Sine, Triangle, and Square waves without perceived volume jumps or audio clicks when switching mid-note.
Basis: ACTUAL
Evidence: `index.html` `#waveformGroup` `[data-wave="sawtooth"]`, `WAVE_GAIN_TRIM`, `rampGain()`, and waveform click handler; satisfies R-003, C2, DC-02.
Traces: R-003, C2, DC-02
Status: active
