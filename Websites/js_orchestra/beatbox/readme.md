## BEATBOX LAB — Voice-to-Drum Synthesizer (`beatbox-synth.html`)

Turns live microphone beatboxing into a zero-feedback **TR-808/909 drum machine** with a built-in **4×16 step sequencer**.

### Highlights

- **3-Band Spectral Transient Classifier:** Splits raw mic audio into **LOW (`180 Hz` LPF)**, **MID (`1100 Hz` BPF)**, and **HIGH (`6200 Hz` HPF)** channels with live RMS meters, adjustable threshold sliders, and a dedicated **`HAT GAIN`** preamp.

- **Anti-Double-Hit & Anti-Bleed Gating:** Combines a `62%` drop-back re-arm gate on the Kick, a `1.15` Hi-to-Mid spectral ratio gate, and a `120 ms` Snare-to-Hat blanking window for crisp separation.

- **Closed vs. Open Hi-Hat Detection:** Automatically distinguishes short **`"chh"`** bursts (Closed Hat) from sustained **`"chhhh"`** hisses (Open Hat).

- **4×16 Step Sequencer with Live `ARM REC`:** Record your vocal grooves directly onto the glowing step grid at `70–165 BPM`, then tweak steps live.

### Controls

| Input                          | Function                                             |
| ------------------------------ | ---------------------------------------------------- |
| **Mic: `"boots"`**             | Kick Drum                                            |
| **Mic: `"kuh"` / `"t"`**       | Snare Drum                                           |
| **Mic: `"chh"` / `"chhhh"`**   | Closed Hat / Open Hat                                |
| **`B/1`, `P/2`, `T/3`, `Y/4`** | Manual drum pads (Kick, Snare, C. Hat, O. Hat)       |
| **`Spacebar`**                 | Play / Stop Step Sequencer                           |
| **`Arm Rec`**                  | Quantize live mic hits directly into the active step |

## Quick Start

1. Open **`index.html`** in any modern browser (Chromium recommended for `SpeechRecognition` Talk Box support in AETHER WIND).

2. Click **Power On** / **Power On / Arm Mic** to unlock the Web Audio API context.

3. Plug in headphones for the best acoustic, breath-controller, and beatbox experience—and let the lab experiments begin!
