# Gallery of Illusions: Specification

As built, 2026-12-08. Describes what `index.html` does now. Update this file before changing behavior.

## 1. Purpose

A one-page stereogram toy styled as a 1995 mall poster kiosk. It should still pay off for a visitor who never manages to see the 3D image.

## 2. Constraints

- One file: `index.html`. Plain HTML, CSS and vanilla JavaScript.
- No libraries, build step, server, or external assets.
- Deterministic rendering: no `Math.random` and no clock inside the engine. All patterns come from a seeded generator.
- Hosted as a static page (GitHub Pages).
- No *Mallrats* dialogue and no "Magic Eye" branding. All bystander lines are original.

## 3. Functional requirements

| ID | Requirement |
| --- | --- |
| F1 | Show an 800 x 500 single-image stereogram. The schooner loads by default. |
| F2 | Offer scenes: schooner, donut, chocolate pretzel, pyramid, two mysteries, and a custom message. |
| F3 | Custom message: up to 24 characters, uppercased, word-wrapped and sized to fit. Empty shows `TYPE A SECRET`. Typing switches to the message scene. |
| F4 | Textures: random dots and 90s confetti. |
| F5 | Alignment dots (on by default), spaced at the current background repeat distance. |
| F6 | Cross-eyed option that inverts the depth map. |
| F7 | X-ray slider, 0 to 100%, fading in the un-inverted depth map. Resets when the scene changes or the message is typed. |
| F8 | Save PNG as `stereogram.png`. Includes alignment dots when on. Never exports a wiggle frame or the X-ray layer. |
| F9 | **I STILL CAN'T SEE IT** shows one bystander line per click. The fifth starts the wiggle reveal. **BACK TO THE POSTER** stops it. |
| F10 | Changing scene, texture, viewing mode, dots or message stops the reveal and restarts the bystander lines. |
| F11 | Mystery scenes show a guess box. Enter or **GUESS** checks the answer, ignoring case. |
| F12 | Staring timer counts while the tab is visible. A note appears at 01:00. |
| F13 | Picture and texture are stored in the URL hash (section 5). If the browser refuses the URL update, the page still redraws. |

## 4. Design

| Part | Responsibility |
| --- | --- |
| `<script id="engine">` | Pure functions: `separation`, `rng`, `texture`, `render`, `wiggle`. No DOM access. |
| Second `<script>` | Scene drawing, controls, kiosk behavior, URL hash, export. |
| Offscreen canvas `pen` | Draws each depth map in grays: black = far, white = near. |
| `#view` | The stereogram or wiggle frame. |
| `#xray` | Depth map overlay. |

**Flow:** scene draw function → depth array (0 to 1) → optional inversion → `Engine.render` → canvas → alignment dots.

**Separation:** `round(EYE * (1 - MU * z) / (2 - MU * z))`, with `EYE = 240` and `MU = 1/3`. Far repeats every 120px and near every 96px.

**Renderer:** row by row, after Thimbleby, Inglis and Witten (1994): link pixel pairs, skip hidden surfaces, then color from right to left.

**Wiggle:** each pixel shifts by `round(shift * (z - 0.5))`, nearer pixels win, brightness follows depth, gaps show dim background. `shift` follows a sine over 16 frames, peak 30px, one frame every 70ms.

**Seed:** `SEED = 1995` for textures and the terrazzo floor.

## 5. URL hash

| Key | Values | Notes |
| --- | --- | --- |
| `tex` | `dots`, `confetti` | Anything else means `dots`. |
| `scene` | `boat`, `donut`, `pretzel`, `pyramid`, `mystery1`, `mystery2` | Unknown values mean `boat`. |
| `msg` | Text, cut to 24 characters | If present and not empty, overrides `scene`. |

Cross-eyed, alignment dots and X-ray are viewer settings and are not stored.

## 6. Acceptance checks

1. The same inputs render identical pixels twice in the same browser.
2. In flat areas, pixels one separation apart match.
3. All scenes load and no console errors appear.
4. The wiggle animates, and stopping it restores the poster exactly.
5. Both mysteries accept a right answer and reject a wrong one.
6. A scene link opens that scene.
7. Scene and message changes redraw inside an embedded preview frame.
8. The canvas displays at 800px wide on a desktop-width window.
9. **Manual:** a person who can free-view stereograms sees each scene.

## 7. Backlog (not built)

- Animated mode: rotating torus and trefoil knot inside the static
- Depth-brush painter with soft brush and blur
- Mall ambience audio and a sting when the reveal starts
- More textures: CRT or ASCII glyphs, vaporwave plasma
- "Easter Bunny" scene with large, bold hidden text
