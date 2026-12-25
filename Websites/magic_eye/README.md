# Gallery of Illusions

A 1995 mall poster kiosk, including the part where you stand in front of it and see nothing.

## Description

A one-page stereogram generator. It builds single-image stereograms, the hidden-3D-picture posters of the 90s, from scratch in one HTML file, with no libraries or image files.

## Design/Architecture

1. Each scene is drawn on an offscreen canvas as a grayscale depth map: black is far, white is near.
2. The renderer links the pairs of pixels in each row that both eyes must see as one point. Nearer points repeat at a shorter spacing.
3. Linked pixels get the same color from a generated texture, with hidden-surface removal to reduce echoes.

The engine (`<script id="engine">`) is pure functions: no DOM, no clock, no `Math.random`. Textures come from a seeded generator, so the same input gives the same picture in the same browser setup. Fonts and edge smoothing differ between browsers.

The algorithm follows Thimbleby, Inglis and Witten, _Displaying 3D Images: Algorithms for Single-Image Random-Dot Stereograms_ (IEEE Computer, 1994).

## Quick start

Open `index.html` in a browser.

## Requirements

- A desktop browser at 100% zoom.

## Configuration

| Constant | Default | Effect |
| -------- | ------- | ------ |
| `EYE` | 240 | Eye separation in pixels. The background repeats every `EYE / 2`. |
| `MU` | 1/3 | Depth of field. Higher means deeper 3D and harder viewing. |
| `SEED` | 1995 | Changes the texture and floor patterns. |
| `SWING` | 30 | How far the wiggle reveal rocks. |
| `FRAMES` | 16 | Frames in one full rock. |

## Usage

### See the picture

- **Look through the screen** (default): relax your eyes as if looking far behind the glass, until the two dots at the top become three. Hold there.
- **Cross your eyes:** check **Cross-eyed** first, then cross until the dots become three.

If a shape looks sunken, switch the **Cross-eyed** setting.

Still nothing? Click **I STILL CAN'T SEE IT** five times. The mall bystanders weigh in, then the hidden shape rocks side to side. Stop if you get eye strain. Some people cannot see stereograms at all.

### What is on the poster

- Schooner, donut, chocolate pretzel, and pyramid scenes
- Two mystery images with a guess box
- Your own hidden message, up to 24 characters
- Random-dot and 90s confetti textures
- An X-ray slider that fades in the depth map
- PNG export, with the alignment dots if they are on
- A staring timer, because someone has been at that poster all day

### Share a link

The URL keeps the current picture and texture.

| Link ending | Opens |
| ----------- | ----- |
| `#tex=dots&scene=donut` | A named scene |
| `#tex=confetti&scene=mystery1` | A mystery image |
| `#tex=dots&msg=HELLO+THERE` | A hidden message |

Scene names: `boat`, `donut`, `pretzel`, `pyramid`, `mystery1`, `mystery2`. Anyone who sees the URL can read a message in it.

### Add a picture

> Spoiler warning: the mystery answers are in the source.

1. Write a draw function that paints your shape in grays on the `pen` canvas (800 x 500).
2. Add it to `SCENES`.
3. Add a matching `<option>` to the scene menu.
4. For a mystery, add its answer pattern to `ANSWERS`.

Bold, chunky shapes work best. Keep them clear of the alignment dots.

## Layout

- `index.html`: the whole page
- `docs/`: [specification](docs/spec.md) and [engineering log](docs/engineering_log.md)

## Skills and Technologies Demonstrated

- A stereogram renderer in plain JavaScript and Canvas
- Deterministic output from a seeded random generator
- Shareable state in the URL hash

## Notes

- The poster is fixed at 800 x 500. Narrow screens shrink it, which can weaken the effect.
- Automated checks have run in headless Chromium only. Firefox, Safari, and phones are untested.
- A link saved with an empty message reopens on the schooner.
- A guess passes if it contains an accepted word.
- The wiggle and the bystander lines do not check the reduced-motion setting.

## Attribution

Code is under the [MIT License](./license).
