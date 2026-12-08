# PHREAK-85 // Analog Switch & Max Headroom Lab

> **0 dependencies · 0 build steps · 1 single HTML file**  
> An interactive 1980s CRT broadcast and simulated 1970s analog central office switch built entirely with vanilla HTML, CSS, Canvas, Web Audio, and Web Speech.

_Historical Telecom Simulation — All central office switch behavior, trunk signaling, and coin tones are simulated 100% client-side for educational and nostalgic purposes. Modern public telephone networks moved to out-of-band signaling (SS7/SIP) decades ago._

---

## Why This Exists (Fun → Curiosity → Depth → Solutions)

- **Fun:** A stuttering, glitch-prone 1985 Max Headroom-style host teaching phone phreaking alongside working **Blue**, **Red**, and **Silver** boxes—complete with a "Cassette Recording Mode" for anyone who remembers holding a tape recorder up to a payphone handset.
- **Curiosity:** How much tactile, audio-visual interactivity can you ship in a single static file—smaller than a single React module—using only native browser APIs?
- **Depth:** Authentic Bell System multi-frequency (MF) pairs, payphone coin pulse timings (`1700 + 2200 Hz`), AUTOVON 4th-column DTMF precedence tones, a live `AnalyserNode` oscilloscope, an 18 FPS offscreen-buffered CRT renderer with horizontal slice tearing, and a mobile-hardened TTS engine with an automatic Web Audio synth-voice fallback.
- **Solutions:** Phone phreaking only worked because early telecom networks mixed the **control plane** and the **data plane** on the same audio channel. Fifty years later, engineers are relearning the exact same architectural lesson with SQL injection and **LLM prompt injection**.

---

## Features

### 1. Max Headroom CRT Monitor (18 FPS)

- **3D Wireframe Backdrop:** Perspective-projected rotating wireframe cube and horizon grid rendered on a `320×240` offscreen `<canvas>`.
- **Authentic Video Glitching:** Horizontal slice-tearing, temporal frame-stutters, camera snap-zooms, CSS CRT scanlines, and Web Audio bandpass-filtered static bursts with a live **Glitch Intensity** slider (`LOW` / `MED` / `MAX`).
- **19-Segment History Broadcast:** A chronological tour of phone phreaking from the 1954 signaling paper to the 2006 retirement of the Wawina trunk, ending on modern AI prompt injection, with synchronized retro closed captions and a segment tag on the monitor panel.
- **Mobile-Hardened Speech + Retro-Synth Fallback:** Uses native `window.speechSynthesis` with a 450ms watchdog timer. If a mobile browser or in-app WebView (like LinkedIn or Reddit) blocks TTS, it automatically switches to a pure Web Audio Speak-&-Spell / retro-synth voice routed straight through the live oscilloscope.
- **Reactive Host:** After the broadcast ends, Max glitches back in to react when you seize a trunk, route an Easter egg, or drop a virtual quarter.

### 2. Simulated 1970s Central Office Switch & Workbench

- **Live Oscilloscope:** Real-time `AnalyserNode` waveform display reacting to every oscillator, coin burst, and synth-voice syllable.
- **Blue Box (In-Band MF Signaling):**
  - Hold **2600 Hz** to seize the simulated trunk and trigger a switch wink-back.
  - Dial `KP` (or `KP2`) + routing digits + `ST` using authentic Bell System MF pairs.
  - **Built-in Easter Eggs:**
    - `KP 555 ST` — Bell Time & Temperature
    - `KP 2600 ST` — Vintage BBS 2400-baud carrier handshake
    - `KP 1987 ST` — Chicago Channel 11 signal intrusion
    - `KP 000 ST` — Operator intercept (SIT tri-tone)
- **Red Box (Payphone Coin Tones):**
  - Synthesizes `1700 Hz + 2200 Hz` bursts with historical timings: Nickel (`1×66ms`), Dime (`2×66ms`), and Quarter (`5×33ms`).
  - **Cassette Recording Mode:** Adds a `300–3400 Hz` telephone bandpass filter, analog tape hiss, and LFO pitch wobble.
- **Silver Box (DTMF + AUTOVON):**
  - Full 4×4 DTMF matrix including the military 4th-column precedence tones (`A/FO` Flash Override, `B/F` Flash, `C/I` Immediate, `D/P` Priority).

---

## Quick Start

No `npm install`, no bundler, no server required.

1. Download or clone the repository.
2. Open `phreak_lab_.html` directly in any modern desktop or mobile browser.
3. Tap **▶ RUN BROADCAST** (or jump straight into the **Blue**, **Red**, or **Silver** box tabs).

_(To deploy on GitHub Pages, simply rename `phreak_lab.html` to `index.html` or point your Pages branch directly to the folder.)_

---

## Broadcast History Sources

- Phil Lapsley, [_Exploding the Phone_](https://groveatlantic.com/book/exploding-the-phone/)
- [Phreaking Out Ma Bell](https://spectrum.ieee.org/tech-history/cyberspace/phreaking-out-ma-bell), IEEE Spectrum (Ralph Barclay)
- [Blue box](https://en.wikipedia.org/wiki/Blue_box) and [Joybubbles](https://en.wikipedia.org/wiki/Joybubbles), Wikipedia
- [Common Channel Interoffice Signaling: An Overview](https://bitsavers.mirrorservice.org/magazines/Bell_System_Technical_Journal/BSTJ_V57N02_197802.pdf), BSTJ, February 1978
- [Wawina, MN telephone sounds](http://telephoneworld.org/telephone-sounds/wawina-mn-telephone-sounds/), Telephone World

---

## Browser-Native APIs Used

| Capability                                                | Native API                                                                                |
| :-------------------------------------------------------- | :---------------------------------------------------------------------------------------- |
| Tone synthesis, tape hiss, bandpass filters & synth voice | Web Audio API (`OscillatorNode`, `BiquadFilterNode`, `GainNode`, `AudioBufferSourceNode`) |
| Live waveform oscilloscope                                | Web Audio `AnalyserNode` + 2D `<canvas>`                                                  |
| 18 FPS CRT host, wireframe cube & slice tearing           | Offscreen 2D `<canvas>` + `drawImage` strip blitting                                      |
| Broadcast narration                                       | Web Speech API (`window.speechSynthesis`) with automatic Web Audio fallback               |
| Scanlines, CRT vignette & responsive layout               | Pure CSS Grid, Flexbox & `repeating-linear-gradient`                                      |

---

_Part of **The Jive Repo** — exploring enterprise architecture and engineering discipline through unapologetically nerdy side projects._
