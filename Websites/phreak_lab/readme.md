# PHREAK-85 // Analog Switch and Max Headroom Lab

A telephone network from the 1970s, safely confined to one browser tab.

## Description

A simulated 1980s CRT broadcast and 1970s central-office switch in a single HTML file. A glitchy host narrates the history of phone phreaking while you try the **Blue**, **Red**, and **Silver** boxes.

All switch behavior, trunk signaling, and coin tones are simulated in your browser for educational and nostalgic purposes. Modern telephone networks moved to out-of-band signaling (SS7 and SIP) decades ago.

## Design/Architecture

- **Audio:** a Web Audio engine drives the tones, noise, and a live oscilloscope.
- **Picture:** the host and wireframe backdrop render on a 320x240 offscreen canvas at about 18 FPS.
- **Speech:** narration uses the browser's speech synthesis. If it has not started within 450 ms, a synthesized voice takes over.
- **Switch:** a simulated central office responds to the three boxes.

## Quick start

1. Open `index.html` in a desktop or mobile browser.
2. Tap **RUN BROADCAST**, or go straight to a box tab.

## Requirements

- A modern browser with Web Audio.

## Usage

### Broadcast monitor

A 19-segment tour from the 1954 signaling paper to the 2006 retirement of the Wawina trunk, ending on AI prompt injection, with closed captions and a **Glitch Intensity** slider. Afterward, the host reacts to what you do at the switch.

### Blue box

Hold **2600 Hz** to seize the simulated trunk, then dial `KP` (or `KP2`), routing digits, and `ST`.

| Dial | Result |
| :--- | :--- |
| `KP 555 ST` | Bell time and temperature |
| `KP 2600 ST` | Vintage BBS 2400-baud handshake |
| `KP 1987 ST` | Chicago Channel 11 signal intrusion |
| `KP 000 ST` | Operator intercept tones |

### Red box

Plays 1700 Hz + 2200 Hz coin bursts: nickel (1×66 ms), dime (2×66 ms), and quarter (5×33 ms). **Cassette Recording Mode** adds a telephone filter, tape hiss, and pitch wobble.

### Silver box

A full 4×4 DTMF keypad, including the military AUTOVON priority tones in the fourth column.

## Layout

- `index.html`: the whole lab

## Skills and Technologies Demonstrated

| Capability | Browser API |
| :--- | :--- |
| Tones, hiss, filters, and synth voice | Web Audio |
| Oscilloscope | `AnalyserNode` and 2D canvas |
| CRT host and tearing effects | Offscreen 2D canvas |
| Narration | Web Speech |
| Layout and scanlines | CSS Grid, Flexbox, and gradients |

## Notes

### Why this exists

Phone phreaking worked because early networks carried control signals and voice on the same channel. SQL injection and LLM prompt injection teach the same lesson again. The other question was how much interaction one static file can hold.

### Broadcast history sources

- Phil Lapsley, [_Exploding the Phone_](https://groveatlantic.com/book/exploding-the-phone/)
- [Phreaking Out Ma Bell](https://spectrum.ieee.org/tech-history/cyberspace/phreaking-out-ma-bell), IEEE Spectrum (Ralph Barclay)
- [Blue box](https://en.wikipedia.org/wiki/Blue_box) and [Joybubbles](https://en.wikipedia.org/wiki/Joybubbles), Wikipedia
- [Common Channel Interoffice Signaling: An Overview](https://bitsavers.mirrorservice.org/magazines/Bell_System_Technical_Journal/BSTJ_V57N02_197802.pdf), BSTJ, February 1978
- [Wawina, MN telephone sounds](http://telephoneworld.org/telephone-sounds/wawina-mn-telephone-sounds/), Telephone World

## Attribution

Part of The Jive Repo. Code is under the [MIT License](./license).
