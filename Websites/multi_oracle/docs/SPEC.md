# SPEC: Ren and Stimpy's Multi Oracle System

Status: Version 2 built (all seven oracles) | Last updated: 2026-12-08

## 1. Overview

A single-page web app that tells fortunes using several methods, all driven by one shared randomizer. Built with HTML, CSS and vanilla JavaScript.

**Goals**
- Show what the web platform can do without libraries.
- Make a new oracle easy to add without changing the core.

**Constraints**
- No frameworks, libraries or build step.
- No backend, accounts or API keys. The one outside service is the horoscope API.
- Static hosting only.

**Out of scope for version 1:** reading history, sharing, offline/PWA support.

## 2. Functional requirements

| ID | Requirement |
|---|---|
| F1 | A dropdown lists the available methods plus "Let Fortune Decide" (default). |
| F2 | "Let Fortune Decide" picks a method uniformly at random, then that method casts its fortune. |
| F3 | One button casts the reading. The result replaces the previous one without a page reload. |
| F4 | Every reading shows which method produced it. |
| F5 | Each method writes in its own voice. All fortune text is original, apart from API readings. |
| F6 | Use real mechanics where feasible; simulate where real mechanics add needless complexity. |
| F7 | An optional question box. The question is shown with the reading and never affects the draw. |

## 3. Oracles

| Method | Mechanics | Voice | Version |
|---|---|---|---|
| Magic 8 Ball | One of 20 answers: 10 positive, 5 noncommittal, 5 negative | Curt | 1 |
| Runes | One rune from the 24 of the Elder Futhark | Saga-like | 1 |
| I Ching | Three-coin method | Calm, proverbial | 1 |
| Astrology | Sun sign from birthday, daily reading from an API | The provider's; almanac-style fallback | 2 |
| Tarot | Three cards (past, present, future) from 78, no repeats, reversals. Minor meanings combine rank and suit | Theatrical | 2 |
| Tea Leaves | Simulated: three symbols; depth in the cup gives the timing | Kindly old tea reader | 2 |
| Crystal Ball | Simulated: swirling mist and a composed vision | Dramatic | 2 |

### 3.1 Runes
- Runes are drawn as SVG strokes, so they do not depend on a runic font.
- Reversal is a 50/50 draw, only for reversible runes.
- Not reversible: Gebo, Hagalaz, Nauthiz, Isa, Jera, Eihwaz, Sowilo, Ingwaz, Dagaz.

### 3.2 I Ching
- Cast six lines, bottom to top. Each is the sum of three coins (2 or 3 each).

| Sum | Line | Changing | Probability |
|---|---|---|---|
| 6 | Yin | Yes | 1/8 |
| 7 | Yang | No | 3/8 |
| 8 | Yin | No | 3/8 |
| 9 | Yang | Yes | 1/8 |

- Look up the hexagram in King Wen order.
- If any line is changing, flip those lines and show the second hexagram too.

### 3.3 Astrology
- Ask for birth month and day only, in a `<dialog>`, whether astrology is chosen directly or by fate. Dismissing it cancels the reading.
- Work out the sign in the browser. Only the sign is sent to the API. The birthday is not stored.
- API: FreeHoroscopeAPI, `GET https://freehoroscopeapi.com/api/v1/get-horoscope/daily?sign={sign}`, reading `data.horoscope`.
- Show a "Powered by FreeHoroscopeAPI" link with its readings, and label the reading as entertainment.
- Cache one reading per sign per day.
- If the request fails, times out (6 seconds) or returns an unexpected shape, show a local reading and say so.
- Response shape confirmed from a live call on 2026-12-08.
- Confirmed working from the app in the developer's browser on 2026-12-08.
- **Not yet verified:** the call from the deployed GitHub Pages site.

### 3.4 Sound
- Synthesized with Web Audio. No audio files.
- Off until the visitor ticks "Sound effects".

## 4. Architecture

```text
index.html     dropdown, button, reading stage
styles.css
app.js         holds the oracle registry and wires the UI
dom.js         small element builder
swirl.js       paints the backdrop
sound.js       synthesized sound effects
rng.js         the only source of randomness
oracles/       one module per method (seven)
fonts/         Shrikhand display font and its license
tests/         node --test, no dependencies
```

### 4.1 Randomizer
- Uses `crypto.getRandomValues` with rejection sampling, so there is no modulo bias.
- Provides `int(n)` and `pick(list)`.
- Nothing else in the app generates random numbers that affect a reading.

### 4.2 Oracle contract

```js
export default {
  id: "runes",
  name: "Runes",
  sound: { wave: "sine", notes: [220] },
  prepare() {},             // optional: ask the visitor for input; null cancels
  cast(rng, input) {},      // returns plain data (or a promise of it)
  render(result, stage) {}, // draws that data into the stage element
};
```

Passing `rng` in lets a test supply fixed numbers and get a predictable reading.

## 5. Non-functional requirements
- Theme: a late-night carnival booth, psychedelic and trippy.
- Hosting: GitHub Pages. All asset paths are relative.
- Works in current versions of Chrome, Edge, Firefox and Safari, on phone and desktop.
- Usable by keyboard. New readings are announced to screen readers.
- Respects `prefers-reduced-motion`.
- Visuals are original, made with CSS, SVG, canvas or Unicode. No likenesses of Ren or Stimpy.
- Local development uses `python -m http.server`, because ES modules do not load from `file://`.

## 6. Acceptance criteria
- [ ] All seven oracles work, both chosen directly and through "Let Fortune Decide".
- [ ] All 20 answers, 24 runes, 64 hexagrams and 78 cards have text.
- [ ] Tests with a fixed randomizer confirm rune reversal rules and I Ching changing lines.
- [ ] It runs from static hosting with no console errors.

## 7. Still to verify
- Live horoscope call from GitHub Pages. See `engineering_log.md` for the full list of open items.
- Firefox, Safari, a real phone and a screen reader.

## 8. Change log
- 2026-12-08: First draft.
- 2026-12-08: Closed open items (question box, theme, hosting, sound). Built version 1; added `dom.js`, `swirl.js` and a bundled display font.
- 2026-12-08: Added Tarot, Astrology, Tea Leaves, Crystal Ball and sound. Switched the primary horoscope API to FreeHoroscopeAPI, whose response field was listed by a third party.
- 2026-12-08: Fixed the horoscope field name to `data.horoscope`, per a live response.
