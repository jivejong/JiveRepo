# Ren and Stimpy's Multi Oracle System

Seven ways to ask about your future, and none of them accept liability.

## Description

A fortune-telling booth in plain HTML, CSS, and JavaScript, with no libraries or build step. The oracles are Magic 8 Ball, Runes, I Ching, Tarot, Astrology, Tea Leaves, and Crystal Ball.

## Design/Architecture

Each oracle is a module in `oracles/` with the same shape, and `app.js` knows only that shape. `cast` returns data and `render` draws it, so a reading can be tested without a page. All chance comes from `rng.js`, which uses `crypto.getRandomValues` without modulo bias.

## Quick start

```sh
python -m http.server 8000
```

Open <http://localhost:8000>. Opening `index.html` directly does not work, because ES modules do not load from `file://`.

## Requirements

- A modern browser.
- A static web server.
- Node 22 or later, only to run the tests.
- An internet connection for live horoscopes. Without it, Astrology uses built-in readings.

## Usage

Choose an oracle, or leave it on **Let Fortune Decide**, and cast a reading. You can add a question; it appears with the reading and does not affect the draw. Tick **Sound effects** to hear them.

To publish, copy this folder to any static host. All asset paths are relative.

### Add an oracle

1. Create `oracles/yours.js` that exports `{ id, name, sound, cast(rng), render(result, stage) }`. Add `prepare()` if it needs input from the visitor first.
2. Import it in `app.js` and add it to `ORACLES`.
3. Add any styles it needs to `styles.css`.

## Tests

There is nothing to install.

```sh
node --test
```

## Layout

- `index.html`, `styles.css`, `app.js`: the booth
- `oracles/`: one module per oracle
- `dom.js`, `rng.js`, `sound.js`, `swirl.js`: shared helpers
- `fonts/`: the display font and its license
- `tests/`: Node tests
- `docs/`: [specification](docs/SPEC.md) and [engineering log](docs/engineering_log.md)

## Skills and Technologies Demonstrated

- A plug-in design with injectable randomness
- Testing random behavior with scripted input
- SVG, Canvas, and Web Audio without libraries

## Notes

The live horoscope call has not been verified from a deployed site, and the booth has not been checked in Firefox, Safari, on a phone, or with a screen reader. The [engineering log](docs/engineering_log.md) lists the open items.

## Attribution

Daily horoscopes: [FreeHoroscopeAPI](https://freehoroscopeapi.com/). Display font: Shrikhand, under the SIL Open Font License (`fonts/LICENSE.txt`). Code is under the [MIT License](../../LICENSE).
