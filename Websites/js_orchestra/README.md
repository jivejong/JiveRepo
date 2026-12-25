# JS Orchestra

Nine instruments that live in a browser tab. Your neighbors may wish they had stayed there.

## Description

JS Orchestra is a collection of synths, strings, drums, and breath-controlled instruments that generate their sound with the Web Audio API. Each one is a single HTML page, and the [instrument hub](./index.html) links to all of them.

## Instruments

### [Beatbox Lab](./beatbox/)

Turns microphone beatboxing into a drum machine. It sorts what it hears into kick, snare, and closed or open hi-hat, and records hits into a 4×16 step sequencer. Manual pads cover the sounds your mouth declines to make.

### [Virtual KeyAccordion](./bluetooth_keytar/)

Turns a computer keyboard into accordion bass and chords plus a keytar lead. The touchpad area works as an Omnichord-style strumplate or a pitch and filter ribbon. You can load your own synth patches or audio samples.

### [Virtual Vanilla Axe](./guitar/)

A six-string guitar modeled with plucked-string synthesis. Pick a major key, choose chords with the number keys, and strum or fingerpick them. Four rigs run from nylon classical to tube overdrive.

### [Virtual Jaw Harp](./jaw_harp/)

A synthesized mouth harp with vowel-shaped filtering. Twang the reed, drag to change the mouth shape, and sustain it with your breath or a button.

### [Virtual Hand Percussion](./percussion/)

Six synthesized percussion voices, from tambourine to güiro. Tap or swipe to play, or shake your phone for the tambourine and shaker.

### [RE-REBIRTH](./rerebirth/)

A TR-808-style rhythm composer with eight drum voices and no samples. It has a 16-step sequencer, swing, per-voice level, decay, and tone, and preset patterns to start from.

### [Virtual Theremin](./theremin/)

Move a pointer or finger across the field to set pitch and volume. Scale quantization is there for anyone who would like to be in tune, along with vibrato, delay, and reverb.

### [Virtual Washtub Bass](./washtub_bass/)

A single-string bass whose pitch you set with broomstick tension. It offers fretless and fretted modes and four tones across two octaves.

### [Mighty Wind](./wind_controller/)

A breath-controlled flute, sax, trumpet, and ocarina. Blow into the microphone, play notes from the keyboard, and bend them with a pitch ribbon in chromatic or microtonal glide.

## Design/Architecture

The orchestra has no conductor. The hub is a page of links, and each instrument runs on its own.

```text
index.html (hub)
   └── links to <instrument>/index.html
                   keyboard, pointer, mic, or motion
                      → the page's own JavaScript
                      → Web Audio graph → speakers
                      → on-screen controls and graphics
```

- **One page per instrument:** markup, styles, and code live in that folder's `index.html`. Instruments share no script or stylesheet, so you can change one without touching the other eight.
- **No build and no backend:** the pages are static files. They save nothing in browser storage, and their code makes no network requests. The exceptions to working offline are the CDN assets listed under Requirements, and Mighty Wind's speech recognition, which some browsers run on a remote server.
- **Audio starts on request:** each page creates its audio context after you interact with it, because browsers block sound until then.
- **Sound is generated in the page:** oscillators, noise, and filters do the work. The guitar computes each plucked note into a buffer before playing it, and only the KeyAccordion plays audio files, when you load your own.

## Quick start

1. Open [`index.html`](./index.html) in a modern browser.
2. Choose an instrument card to open its page.
3. Click the instrument's **Power**, **Start**, or equivalent control to enable audio. Browsers stay silent until you do.
4. Play with the keyboard, pointer, or touch screen, depending on the instrument. Grant microphone or motion access if prompted.

To serve the folder from a local web server instead, run this from the `js_orchestra` folder and open `http://localhost:8000`:

```sh
python -m http.server 8000
```

## Requirements

- A modern browser with Web Audio support.
- An internet connection for Jaw Harp, Hand Percussion, and the Theremin. They load Tailwind CSS from a CDN, and the Theremin also loads Google Fonts.
- Localhost or HTTPS for microphone and motion access, which browsers generally block elsewhere.
- A microphone for Beatbox Lab. It is optional for Jaw Harp and Mighty Wind, which have on-screen controls.
- A phone with motion sensors, only if you want to shake the percussion.

## Layout

```text
js_orchestra/
├── index.html          instrument hub
├── README.md           this guide
└── <instrument>/       one folder per instrument
    ├── index.html      the playable page
    ├── readme.md       controls and features
    ├── spec.md         specification
    └── engineering_log.md
```

`bluetooth_keytar` keeps its specification and engineering log in `docs/` and carries its own license file.

## Skills and Technologies Demonstrated

- **Sound synthesis:** oscillators, noise, filters, and envelopes in the Web Audio API, with no recorded instrument samples built in.
- **Signal processing:** Karplus-Strong plucked strings (guitar), formant filtering (jaw harp), and a 12-band channel vocoder (Mighty Wind).
- **Live input:** microphone analysis for drum classification and breath control, and phone accelerometer input.
- **Interface work:** keyboard, pointer, and touch controls, with Canvas 2D graphics on most pages.
- **Plain web stack:** HTML, CSS, and JavaScript with no build step.

## Attribution

Released under the [MIT License](../../LICENSE).
