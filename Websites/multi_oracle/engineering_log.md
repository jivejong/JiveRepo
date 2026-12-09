# Engineering log: Ren and Stimpy's Multi Oracle System

Requirements are in [SPEC.md](SPEC.md). This log records how the build went.

> Entries up to 2026-12-08 were written afterward, from the working session, not as each stage happened.

## 2026-12-08: Kickoff and requirements

**Idea:** a fortune-telling web app with several methods behind one shared randomizer.

| Decision | Reason |
|---|---|
| Single page; HTML, CSS and vanilla JS | No build step; works on static hosting |
| Dropdown with "Let Fortune Decide" | Visitor can choose or leave it to chance |
| Pick the method first, then the fortune | Large sets (78 cards) do not crowd out small ones (20 answers) |
| One module per oracle, with `rng` passed in | New methods plug in; tests can force results |
| Real mechanics where feasible, otherwise simulated | Authenticity without needless complexity |
| Voice fits each method | Each oracle feels distinct |
| Optional question box that never affects the draw | Flavor only |
| Late-night carnival booth, psychedelic; original art | Theme |
| GitHub Pages | Hosting |
| Version 1 with three oracles; sound later | Prove the plug-in design first |

**Gate report:** `SPEC.md` drafted, open items answered. Passed.

## 2026-12-08: Version 1 build

**Built:** randomizer (rejection sampling), Magic 8 Ball, Runes, I Ching, booth UI.

**Changes from the plan**
- Added `dom.js` (element builder) and `swirl.js` (backdrop).
- Bundled the Shrikhand font (SIL Open Font License) so nothing loads from outside.
- Runes drawn as SVG strokes instead of relying on a runic font.

**Gate report:** 9 tests passed. Chromium at desktop and phone sizes showed no console errors or sideways scrolling. Confirmed working on the developer's machine.

**Issue:** port 8000 was in use by another app, and the browser kept showing a cached page. A hard refresh (Ctrl+F5) fixed it.

## 2026-12-08: Version 2 build

**Built:** Tarot, Astrology, Tea Leaves, Crystal Ball, synthesized sound.

**Changes from the plan**
- Horoscope provider changed from CosmyDay to FreeHoroscopeAPI. No response format could be found for CosmyDay.
- Sound included in this version rather than left for later.
- Oracle contract gained `sound`, an optional `prepare()` and an async `cast()`.
- Added `sound.js`.
- Tarot uses a three-card spread. This was the suggested option, adopted without a separate sign-off.
- The 56 minor cards combine a rank meaning with a suit theme instead of having individual text.

**Defects found and fixed during testing**
- At 320 px wide, tarot cards and hexagrams crowded the booth frame.
- Birthday dialog labels were centered.

**Gate report:** 16 tests passed. Chromium at 1280, 390 and 320 px: all seven oracles reachable through "Let Fortune Decide", no console errors. The horoscope service was simulated.

## 2026-12-08: Version 2.1, astrology fix

| | |
|---|---|
| Symptom | Astrology did not work against the live service |
| Cause | Code read `data.horoscope_data`; the service returns `data.horoscope` |
| Why tests missed it | The simulated response used the same unconfirmed field name, taken from a third-party listing |
| Fix | One line in `oracles/astrology.js`; test updated to the live response shape |
| Result | 16 tests passed. Developer confirmed it works in the browser |

**Lesson:** base a simulated response on a captured real one. Until then, treat the integration as untested.

## Open items

- [ ] Deploy to GitHub Pages and cast each oracle on the live site.
- [ ] Check Firefox, Safari and a real phone.
- [ ] Check with a screen reader and keyboard only.
- [ ] Listen to the sound effects and adjust.
- [ ] Compare several hexagram numbers with an I Ching reference. Tests check uniqueness and pairing, but not the order of the pairs.
- [ ] Review the fortune text.
- [ ] Optional: individual text for the 56 minor tarot cards.
