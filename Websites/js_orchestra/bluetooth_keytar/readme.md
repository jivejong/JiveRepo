# Bluetooth Keytar

A wireless keyboard becomes an accordion, a keytar, and a strumplate. The spreadsheet it was bought for can wait.

## Description

A single-file Web Audio synthesizer for any computer keyboard and touchpad, including wireless Bluetooth ones. It combines a Stradella accordion layout, an 80s-style keytar lead, and an Omnichord-style strumplate. It is plain HTML, CSS, and JavaScript of about 60 KB, with no frameworks, build step, or audio samples.

- **Synth engine:** polyphonic dual-oscillator subtractive synthesis with a sub-oscillator, resonant low-pass filter envelopes, stereo delay, vibrato, and compression.
- **Three modes:** Desktop, Performance (held like a keytar), and Easy (eight custom one-key chords).
- **Five patches:** switch on the fly, export as `.json`, or load your own patches and audio samples.
- **Stage mode:** fullscreen with Keyboard Lock, so `Tab`, `Space`, and `Escape` stay with the app, and Wake Lock, so the screen stays on. Both depend on browser support.

## Quick start

1. Download or clone this folder.
2. Open `index.html` in a current Chromium, Firefox, or Safari browser.
3. Click **POWER ON SYNTH ENGINE** to start audio.
4. Choose **Desktop**, **Performance**, or **Easy** in the top bar, edit the chord sets if you like, and play.

To serve it locally instead, run this from the folder:

```sh
npx serve .
```

## Usage

### Desktop mode (default)

**Left hand.** Enter five root notes in the **Chord Sets** box (default `F, C, G, D, A`). Each chord key plays a full voicing and sets the harmony for the strumplate.

| Row | Col 1 (`F`) | Col 2 (`C`) | Col 3 (`G`) | Col 4 (`D`) | Col 5 (`A`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Dominant 7th | `1` | `2` | `3` | `4` | `5` |
| Minor triad | `Q` | `W` | `E` | `R` | `T` |
| Major triad | `A` | `S` | `D` | `F` | `G` |
| Bass note | `Z` | `X` | `C` | `V` | `B` |

`Left Arrow` and `Right Arrow` shift the five columns along the circle of fifths (`Bb` through `B`).

**Right hand.** One octave, `C` to `C`.

| Input | Function |
| --- | --- |
| `H` `J` `K` `L` `;` `'` `Enter` `\` | White keys |
| `U` `I` `P` `[` `]` | Black keys |
| `-` / `=` | Octave down or up (-2 to +2) |
| `6` to `0` | Patches: Musette Reed, Juno Brass, Keytar Lead, DX E-Piano, Custom Slot |

### Performance mode

**Left hand.** Uses the first four chord-set roots (default `F, C, G, D`), turned on their side for two-handed wireless play.

| Chord set | Minor | Major | Bass |
| :--- | :---: | :---: | :---: |
| Col 1 (`F`) | `Z` | `X` | `C` |
| Col 2 (`C`) | `A` | `S` | `D` |
| Col 3 (`G`) | `Q` | `W` | `E` |
| Col 4 (`D`) | `1` | `2` | `3` |

`Left Arrow` and `Right Arrow` shift the chord sets along the circle of fifths.

**Right hand.** A diagonal layout, `C` to `C`.

| Note | C | C# | D | D# | E | F | F# | G | G# | A | A# | B | High C |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Key | `M` | `J` | `K` | `I` | `O` | `0` | `9` | `,` | `.` | `L` | `;` | `P` | `-` |

`[` and `]` shift the octave (-2 to +2). Switch patches with the top-bar buttons. The `6` to `0` hotkeys are off so that `9` and `0` can play notes.

### Easy mode

Enter up to eight chords in the **Easy Chords** box (default `C, F, G, Am, Dm, Em, Bb, G7`). Major, `m`, `7`, `m7`, `maj7`, `dim`, and `5` chords work.

| Chords | Keys |
| --- | --- |
| 1–4 | `Z`, `A`, `Q`, `1` |
| 5–8 | `X`, `S`, `W`, `2` |

The right hand, octave keys, and patch buttons work as in Performance mode.

### All modes

| Input | Function |
| --- | --- |
| Hold `Space` | Bellows swell: opens the filter and raises the volume |
| Hold `Shift` | Vibrato on the lead notes |
| `Tab` | Switch the pad between strumplate and ribbon |
| `Escape` | Panic: silence all voices and reset pitch bend |

### Touchpad

The center pad responds to click-and-drag and to two-finger scrolling.

- **Strumplate (default):** vertical position plucks 15 strings tuned across three octaves to the last chord you played.
- **Ribbon:** left and right bend the lead by up to ±2 semitones and spring back on release. Up and down sweep the low-pass filter.

### Custom voices

Drag a file onto the window, or click **Load Voice (.json / audio)**, to load it into slot `0`.

- **Audio samples** (`.wav`, `.mp3`, `.ogg`) play chromatically across the keyboard, with a root of C4 (MIDI 60).
- **Synth patches** (`.json`) follow the format below. **Export Patch** on a built-in sound gives you a template.

```json
{
  "name": "Juno Brass",
  "type": "synth",
  "osc1": { "wave": "sawtooth", "detune": -8, "oct": 0 },
  "osc2": { "wave": "square", "detune": 9, "oct": 0 },
  "subLevel": 0.35,
  "filter": { "cutoff": 950, "q": 5.5, "env": 2900 },
  "env": { "a": 0.045, "d": 0.28, "s": 0.65, "r": 0.32 },
  "delayMix": 0.22
}
```

## Attribution

Released under the [MIT License](./license).
