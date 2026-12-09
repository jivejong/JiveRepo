# Ren and Stimpy's Multi Oracle System

A fortune-telling booth in plain HTML, CSS and JavaScript. No libraries, no build step.
Seven oracles: Magic 8 Ball, Runes, I Ching, Tarot, Astrology, Tea Leaves and Crystal Ball.
See [SPEC.md](SPEC.md) and the [engineering log](engineering_log.md).

## Run it

```sh
python -m http.server 8000
```

Open <http://localhost:8000>. Opening `index.html` directly will not work, because ES modules do not load from `file://`.

## Test it

Needs Node 22 or later. There is nothing to install.

```sh
node --test
```

## Publish on GitHub Pages

1. Push these files to the root of a repository.
2. Go to **Settings > Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, then `main` and `/ (root)`.

## Add an oracle

1. Create `oracles/yours.js` that exports `{ id, name, sound, cast(rng), render(result, stage) }`.
   Add `prepare()` if it needs input from the visitor first.
2. Import it in `app.js` and add it to `ORACLES`.
3. Add any styles it needs to `styles.css`.

## Credits

Daily horoscopes: [FreeHoroscopeAPI](https://freehoroscopeapi.com/).

Display font: Shrikhand, under the SIL Open Font License (`fonts/LICENSE.txt`).
