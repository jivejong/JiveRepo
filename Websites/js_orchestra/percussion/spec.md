# Specification: percussion-lab

Version: 1.0
Date: 2026-12-18
Status: active
Artifact: `index.html`

> **Note (2026-12-25):** The file this spec calls `percussion-lab.html` is now `index.html`. The page loads Tailwind CSS from a CDN, so it needs a connection despite "zero-dependency" above.

## 1. Overview & Goals

Virtual Hand Percussion is a zero-dependency, single-file Web Audio API mobile-first hand percussion instrument built for the JS Orchestra. It procedurally synthesizes six classic percussion instruments—**Tambourine**, **Cowbell**, **Clave**, **Castanet**, **Shaker / Cabasa**, and **Güiro**—with touch/pointer swiping, physical phone-shake accelerometer support, and zero external audio samples.

## 2. Requirements

- **R-001 (Safe Activation & Master Bus):**
  - Web Audio context initializes on explicit user gesture (`Power On`, instrument selection, canvas tap/swipe, or `Spacebar`).
  - All six voices sum into `masterGain -> DynamicsCompressorNode (-10 dB, 4:1) -> audioCtx.destination`.
  - Shares a single `1.5s` mono white-noise buffer across noise-based instruments.

- **R-002 (Six Procedurally Synthesized Percussion Voices):**
  - **Tambourine:** Light wooden frame tap (`260 Hz → 140 Hz`, `0.18` gain) layered with staggered inharmonic metallic bell partials (`3920–9420 Hz`) and high-Q metallic jingle burst clusters (`7600–12600 Hz`, `Q = 3.6`). Routed into a dedicated **3-tap chorus shimmer delay bus (`jingleBus`)** (`14 ms`, `29 ms`, `47 ms` taps with LFO modulation and light feedback).
  - **Cowbell:** Classic dual detuned square-wave oscillators (`540 Hz` + `800 Hz`) through a `720 Hz` bandpass resonator (`Q = 2.6`).
  - **Clave:** Resonant hollow wood sine knock (`2520 Hz → 2380 Hz`, `0.095s` decay).
  - **Castanet:** Authentic dual-click flam (`0 ms` and `18 ms` offsets) using bandpass-filtered noise (`1950 Hz` and `2350 Hz`, `Q = 3.2`, boosted `0.95` / `1.55` gain, `36 ms` decay).
  - **Shaker / Cabasa:** Bandpass-filtered noise bursts (`4800–6200 Hz`, `Q = 1.4`) whose duration scales dynamically with swipe length (`0.05s` short flick → `0.18s` continuous cabasa pass).
  - **Güiro (Scraper):** Swipe-driven 18-notch wooden scraper; each ridge triggers a pitch-scaled bandpass tick (`1850 Hz + pitchOffset * 280 Hz`, `Q = 3.2`, `1.45` gain, `42 ms` decay).

- **R-003 (Mobile Shake Accelerometer & Pointer Gestures):**
  - **Enable Shake** requests `DeviceMotionEvent.requestPermission()` (iOS 13+ compliant) and listens for acceleration deltas (`delta > 9`, `85 ms` cooldown) to trigger **Tambourine** jingles, **Shaker / Cabasa**, or the active instrument.
  - **Swipe-to-Shake / Scrape:** Pointer drags trigger continuous **Shaker / Cabasa** and **Tambourine** shakes (`dist > 10 px`, `48 ms` cooldown) as well as ridge-by-ridge **Güiro** ticks.
  - **Keyboard Shortcuts:** `Space` triggers the active instrument (quick 6-tick scrape burst on Güiro); `1–6` switch instruments.

- **R-004 (Interactive Canvas Visualizer):**
  - DPR-aware HTML5 Canvas renders custom vector silhouettes and hit-energy animations for each instrument (18-notch wooden güiro, 10-jingle brass tambourine, cowbell, clave/castanet sticks, and shaker/cabasa bead ring).

## 3. Constraints

- **C1 (Single-File Architecture):** All HTML markup, Tailwind utility styling, Web Audio DSP, accelerometer handling, and Canvas visuals must reside in a single `percussion-lab.html` file.
- **C2 (Zero External Samples):** Every metallic chime, wooden click, and scrape transient must be procedurally generated in real time.

## 4. Design Decisions

- **DC-01 (Multi-Tap Chorus Shimmer Bus for Tambourine):** Routing only the tambourine's bell partials and high-Q zill bursts through a 3-tap LFO-modulated delay bus creates the illusion of a full ring of brass jingles without smearing the transient of the wooden clave or castanet.
- **DC-02 (Light Frame Tap on Tambourine):** Reducing the low-frequency rim thump prevents the tambourine from sounding like a snare drum head, keeping the focus on the shimmering metallic jingles.
