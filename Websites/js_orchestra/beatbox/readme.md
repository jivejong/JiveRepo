# Beatbox Lab

A drum machine you play with your mouth. Best rehearsed where nobody is trying to work.

## Description

Beatbox Lab turns live microphone beatboxing into TR-808/909-style drum sounds, with a built-in 4×16 step sequencer.

- **Three-band classifier:** splits the microphone into low (180 Hz low-pass), mid (1100 Hz band-pass), and high (6200 Hz high-pass) channels, with live level meters, threshold sliders, and a `HAT GAIN` control.
- **Double-hit and bleed gating:** the kick re-arms after a drop to 62% of its threshold, hats pass a 1.15 high-to-mid ratio test, and a hat is ignored for 120 ms after a snare.
- **Closed and open hi-hat:** a short "chh" is a closed hat. A long "chhhh" is an open one.
- **Step sequencer:** record hits straight onto the grid at 70–165 BPM, then edit steps while it plays.

## Quick start

1. Open `index.html` in a modern browser.
2. Click **Power On / Arm Mic** and allow microphone access.
3. Beatbox, or tap the manual pads. Click **Arm Rec** to write your hits into the sequencer.

## Requirements

- A modern browser with Web Audio support.
- A microphone for beatboxing. Browsers generally require localhost or HTTPS to grant access.
- Headphones are recommended, so the microphone does not pick up the drums.

## Usage

| Input | Function |
| --- | --- |
| Mic: "boots" | Kick drum |
| Mic: "kuh" or "t" | Snare drum |
| Mic: "chh" or "chhhh" | Closed hat or open hat |
| `B`/`1`, `P`/`2`, `T`/`3`, `Y`/`4` | Manual pads: kick, snare, closed hat, open hat |
| `Space` | Play or stop the sequencer |
| **Arm Rec** | Quantize live mic hits into the current step |
