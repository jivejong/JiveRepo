# Mall Austereograms

A 1995 mall poster kiosk in your browser. It generates single-image stereograms (the hidden-3D-picture posters of the 90s) from scratch, in one HTML file. No libraries, no build step, no image files.

## How to see it

Use a desktop browser at 100% zoom.

- **Look through the screen** (default): relax your eyes as if staring at something far behind the glass, until the two dots at the top become three. Hold there and wait for the picture.
- **Cross your eyes:** check **Cross-eyed** first, then cross until the dots become three.

If a shape looks sunken instead of popping out, switch the **Cross-eyed** setting.

Still nothing? Click **I STILL CAN'T SEE IT** five times. The mall bystanders weigh in, then the hidden shape rocks side to side so you can see it without any eye tricks. Stop if you get eye strain. Some people can't see stereograms at all.

## Features

- Schooner, donut, chocolate pretzel and pyramid scenes
- Two mystery images with a guess box
- Your own hidden message, up to 24 characters
- Random-dot and 90s confetti textures
- Alignment dots and wall-eyed or cross-eyed viewing
- X-ray slider that fades in the hidden depth map
- PNG export (includes the alignment dots if they're on)
- A staring timer, because someone has been at that poster all day

## Share a link

The page keeps the current picture and texture in the URL, so you can copy it from the address bar.

| Link ending                    | Opens            |
| ------------------------------ | ---------------- |
| `#tex=dots&scene=donut`        | A named scene    |
| `#tex=confetti&scene=mystery1` | A mystery image  |
| `#tex=dots&msg=HELLO+THERE`    | A hidden message |

Scene names: `boat`, `donut`, `pretzel`, `pyramid`, `mystery1`, `mystery2`. A message in a link is readable by anyone who looks at the URL.

## Run it

Open `index.html` in a browser.

## How it works

1. Each scene is drawn on an offscreen canvas as a grayscale **depth map**: black is far, white is near.
2. For every row of pixels, the renderer works out which pairs of pixels both eyes must see as the same point. Nearer points repeat at a shorter spacing.
3. Linked pixels get the same color from a generated texture, with hidden-surface removal to reduce echo artifacts.

The algorithm follows Thimbleby, Inglis and Witten, _Displaying 3D Images: Algorithms for Single-Image Random-Dot Stereograms_ (IEEE Computer, 1994).

The engine (`<script id="engine">`) is pure functions: no DOM, no clock, no `Math.random`. Textures come from a seeded generator, so the same input gives the same picture in the same browser setup. Fonts and edge smoothing can differ between browsers.

## Tuning

| Constant | Default | Effect                                                                    |
| -------- | ------- | ------------------------------------------------------------------------- |
| `EYE`    | 240     | Eye separation in pixels. The background pattern repeats every `EYE / 2`. |
| `MU`     | 1/3     | Depth of field. Higher means deeper 3D and harder viewing.                |
| `SEED`   | 1995    | Changes the texture and floor patterns.                                   |
| `SWING`  | 30      | How far the wiggle reveal rocks.                                          |
| `FRAMES` | 16      | Frames in one full rock.                                                  |

## Add a picture

> Spoiler warning: the mystery answers are in the source.

1. Write a draw function that paints your shape in grays on the `pen` canvas (800 x 500).
2. Add it to `SCENES`.
3. Add a matching `<option>` to the scene menu.
4. For a mystery, add its answer pattern to `ANSWERS`.

Bold, chunky shapes work best. Keep them clear of the alignment dots at the top.

## Known limits

- The poster is fixed at 800 x 500. Narrow screens shrink it, which can weaken the effect.
- Automated checks have run in headless Chromium only. Firefox, Safari and phones are untested.
