# Gallery of Illusions: Engineering Log

Reconstructed at the end of the first session, 2026-12-08 (times US Eastern, approximate). Add new entries at the bottom.

## Session 1: 2026-12-08

### 10:26 Starting point

Brainstorm notes from Gemini. Built directly in chat with Claude, without a staged workflow, because this is a one-page app.

### v1: core renderer

Seeded renderer, schooner, custom message, two textures, alignment dots, cross-eyed switch, X-ray, PNG export, URL hash.

Corrections to the brainstorm:
- `E` in the separation formula is eye separation, not strip width. The background repeats every `E / 2`.
- Alignment dot spacing must change in cross-eyed mode (96px instead of 120px).
- 60fps animation is unproven. One render took about 17 to 22ms on a cloud test machine.
- Tiny hidden text would be very hard to read in a stereogram.

Decisions:
- Left out the *Mallrats* dialogue. "Magic Eye" is a trademark, so the title is "Gallery of Illusions".

### 10:32 Kiosk and wiggle reveal

Feedback: "30 years later I still can't see it." Added a wiggle reveal that shows depth through motion, as the payoff of a five-click bystander ticker. Also added the oak frame, sticker, plaque, terrazzo floor and staring timer.

- **Problem:** filling gaps from the left neighbor left streaks along shape edges.
- **Fix:** gaps now show dim background texture.

### 10:34 Bug: error when choosing "My message"

- **Reproduced:** in a Chromium `srcdoc` iframe, `history.replaceState` throws. It ran before `draw()`, so the poster never redrew. The reported error text was not quoted, so the match is assumed.
- **Fix:** wrapped the URL update in `try`/`catch`.
- **Why tests missed it:** they only opened the file directly.

### 10:40 Five more images

Added donut, chocolate pretzel, pyramid and two mysteries with a guess box. `scene` added to the URL hash. X-ray now resets on scene change so it cannot spoil the next picture.

- Shrank the pretzel to keep it clear of the alignment dots.

### 10:45 Release prep

File renamed to `index.html` for GitHub Pages. README written.

### 11:09 Documentation

Added `spec.md` and this log. Re-ran all automated checks on the final `index.html`.

## State at close of session 1

**Passed (headless Chromium):**
- Repeat renders identical for all six built-in pictures
- Schooner: 87,698 of 87,698 flat-area samples matched at the expected spacing
- Wiggle animates and restores the poster exactly
- Guess box, scene links, PNG download, staring timer
- Embedded preview frame redraws, no console errors

**Not tested:**
- Whether a person sees each scene by free-viewing (friend test pending)
- Firefox, Safari, phones
- The live GitHub Pages deployment

The test scripts (Playwright) are not in the repository.

**Known issues, found by reading the code:**
1. A link saved with an empty message (`msg=`) reopens on the schooner, not the message scene.
2. Guess matching is loose: any answer containing an accepted word passes.
3. The wiggle and ticker do not check the reduced-motion setting. The wiggle starts only after five clicks.
4. Narrow screens shrink the 800px canvas, which can weaken the effect.

**Next:** collect friend-test results, then pick from the backlog in `spec.md`.
