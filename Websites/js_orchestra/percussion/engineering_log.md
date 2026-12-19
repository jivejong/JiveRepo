## Entry 1: Virtual Hand Percussion (`percussion-lab.html`)

### Objective

Add a mobile-first hand percussion instrument to the JS Orchestra supporting tap, swipe, and physical phone-shake gestures with six procedurally synthesized voices.

### Implementation Highlights

1. **Six Procedural Voices:** Synthesized **Tambourine**, **Cowbell**, **Clave**, **Castanet**, **Shaker / Cabasa**, and **Güiro** using a shared `1.5s` noise buffer, oscillators, and resonant bandpass filters.
2. **Tambourine Jingle Bank & Chorus Bus:** Replaced the snare-like low thump with a light `260 Hz` frame tap, staggered inharmonic metallic bell partials (`3.9–9.4 kHz`), high-Q zill bursts (`7.6–12.6 kHz`), and a dedicated 3-tap LFO-modulated chorus shimmer delay bus (`jingleBus`).
3. **Mobile Shake & Swipe Tuning:** Wired iOS 13+ compliant `DeviceMotionEvent` accelerometer shaking (`delta > 9`, `85 ms` cooldown) and pointer swiping (`dist > 10 px`, `48 ms` cooldown) to both **Shaker / Cabasa** and **Tambourine**, plus an 18-notch **Güiro** scraper.
4. **Mix Rebalancing:** Boosted **Castanet** (`0.95 / 1.55` gain) and **Güiro** (`1.45` gain, `Q = 3.2`) so both cut cleanly through the rest of the kit.

### Verification Status

- **Virtual Hand Percussion:** Complete, single-file, mobile-ready, with working shake, swipe, tap, keyboard shortcuts, and balanced levels across all six instruments.
