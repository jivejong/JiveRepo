## Entry 1: MIGHTY WIND — Lab Breath Controller (`index.html`)

### Objective

Create a browser-based wind instrument powered by blowing into a microphone, handling acoustic proximity effect, and hiding a voice-triggered Talk Box Easter egg (_"once upon a time, long ago"_).

### Acoustic Physics & Browser Gotchas Solved

1. **Proximity Effect & Rumble Rejection:**
   - Directional mics exhibit low-frequency bloom below `150 Hz` when close to the mouth, and laptop tapping/room rumble triggers false breaths.
   - **Solution:** Dual-path mic routing. Path A passes through a `200 Hz` high-pass `BiquadFilterNode` for RMS breath sensing. Path B uses an `80 Hz` high-pass filter so the hidden Talk Box vocoder retains warm vocal fundamentals.
2. **Defeating Browser Auto-Gain Suppression:**
   - Chromium's default `getUserMedia` processing treats sustained blowing as background noise and cancels it out.
   - **Solution:** Explicitly set `{ echoCancellation: false, noiseSuppression: false, autoGainControl: false }`.
3. **Voice-Triggered Easter Egg (No Typing Required):**
   - Wired Chromium's `SpeechRecognition` / `webkitSpeechRecognition` to listen silently for _"once upon a time, long ago"_, flipping the instrument into neon-magenta **12-Band Channel Vocoder Talk Box Mode** (`120 Hz – 4200 Hz`).

### Debugging Log: "Breath Meter Moves, No Sound" → "Test Tone Works, Mic/Keys Silent"

- **Symptom 1:** Breath gauge visibly responded to blowing, but no audio output was heard.
  - **Root Causes Identified:** (a) No note key was held down to open the pitch gate, (b) room calibration noise floor could sit above gentle breath RMS, and (c) Chromium could leave `audioCtx.state === 'suspended'` until an explicit gesture called `audioCtx.resume()`.
  - **Fix:** Added **Latch Mode** (ON by default, initialized to root `C4`), lowered default noise floor to `0.008`, boosted gain staging, and added a `440 Hz` **Test Tone** button.
- **Symptom 2:** Test Tone played cleanly, proving `masterGain -> compressor -> destination` was healthy, while mic/keyboard remained silent.
  - **Root Cause:** Disconnected or gated voice routing / initialization ordering between `initAudio()` and `getUserMedia()`.
  - **Fix:** Rebuilt `breath-synth.html` from the ground up with a **unified single master bus**:
    - Synth oscillators, noise source, and Talk Box carrier are initialized and started _first_ (at `0` gain) before requesting mic permission.
    - Combined all breath triggers cleanly via `Math.max(micBreath, spacebarBreath, buttonBreath)`.
    - Added a live **Diagnostic Bar** (`AUDIO`, `MIC`, `MODE`, `NOTE`, `BREATH %`, `FLOOR`, and `try/catch` error display) so any future browser or permission hiccup surfaces immediately.

## Entry 2: MIGHTY WIND v1.1 — Legato Pitch Engine & Mobile Playability (`breath-synth.html`)

### Objective

Port the continuous/snapped pitch-glide engine from **Virtual Washtub Bass** into **MIGHTY WIND** to deliver expressive, horn-like legato bends (`Chromatic` vs. `Microtonal`) and streamline the UI for mobile and phone playability.

### Iterative Refinements & Tuning

1. **Legato Pitch Engine:** Added a **`Chromatic` / `Microtonal`** mode toggle (`P` key) switching between crisp `8 ms` chromatic stepping (`step = 1`) and smooth `45 ms` portamento glide (`step = 0.01`), wired to both the wind voices and the secret Talk Box vocoder carrier.
2. **Responsive Controls Fix:** Expanded the `.controls-box` card to span two grid columns on desktop (collapsing cleanly on mobile) and enabled `flex-wrap: wrap` on `.perf-mini` so `Latch`, `+1 Oct`, and `Chromatic/Microtonal` never overflow the chassis.
3. **Full-Width Pitch Ribbon:** Replaced the bottom on-screen note button row with a full-width **2-octave (`-12 → +12` semitones) Legato Pitch Slide / Bend** slider for ergonomic touch bending while retaining `Z–,` desktop shortcuts.
4. **Spacebar Re-Trigger Fix:** Moved `Spacebar` handling ahead of the `INPUT`/`SELECT` focus guard and added `.blur()` on button presses so releasing and re-pressing `Spacebar` always triggers breath immediately without needing to click **Hold to Blow**.

### Verification Status

- **MIGHTY WIND v1.1:** Verified clean layout on desktop and mobile viewports, smooth legato bends in Microtonal mode, and reliable Spacebar breath re-triggering.
