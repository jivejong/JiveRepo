# JS Orchestra

JS Orchestra is a collection of nine browser-based instruments built with Web Audio and Canvas. It includes synths, string instruments, percussion, microphone-controlled instruments, and touch-friendly controllers. The [instrument hub](./index.html) links to each playable station.

## Quick Start

1. Open [`index.html`](./index.html) in a modern browser.
2. Choose an instrument card to open its page.
3. Click the instrument's **Power**, **Start**, or equivalent control to enable audio, then play with the keyboard, pointer, or touch screen.
4. Grant microphone or motion access when prompted for the instruments that use those inputs. If browser permissions are unavailable, use the instrument's keyboard or on-screen controls where offered.

You can also serve the folder from a local web server. Microphone and motion access generally require a secure context such as localhost or HTTPS.

## Instruments

| Folder | Instrument | What it does |
| --- | --- | --- |
| [`beatbox`](./beatbox/) | Beatbox Lab | Turns microphone beatboxing into a drum machine with a 4×16 step sequencer. |
| [`bluetooth_keytar`](./bluetooth_keytar/) | Virtual KeyAccordion | Combines Stradella accordion bass and chords, keytar lead, and an Omnichord-style strumplate. |
| [`guitar`](./guitar/) | Virtual Vanilla Axe | Models six plucked strings, four guitar rigs, and a diatonic chord matrix. |
| [`jaw_harp`](./jaw_harp/) | Virtual Jaw Harp | Synthesizes a mouth harp with breath control and vowel-shaped formants. |
| [`percussion`](./percussion/) | Virtual Hand Percussion | Offers six synthesized percussion voices played by tapping, swiping, or phone motion. |
| [`rerebirth`](./rerebirth/) | RE-REBIRTH | A sample-free TR-808 rhythm composer with eight synthesized drum voices. |
| [`theremin`](./theremin/) | Virtual Theremin | Maps pointer or touch movement to pitch and volume, with an oscilloscope and tone effects. |
| [`washtub_bass`](./washtub_bass/) | Virtual Washtub Bass | A modeled single-string bass with broomstick tension and fretless or fretted modes. |
| [`wind_controller`](./wind_controller/) | Mighty Wind | A breath-controlled flute, sax, trumpet, and ocarina synthesizer with a pitch ribbon. |

Each instrument folder has its own `index.html` and README with more details about its controls and features. Some folders also include a specification and engineering log.

## Project Files

- `index.html` — collection hub and links to all nine instruments
- `README.md` — this guide
- Instrument subfolders — standalone playable pages and their project documentation
