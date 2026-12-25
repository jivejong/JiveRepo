# Psychedelic Shack

Twelve ways to stare at your screen and call it meditation.

## Description

A full-screen visual and audio synthesizer in one HTML file, with sacred geometry, fractals, fluid shaders, lasers, phosphenes, and sound reactivity from your microphone or system audio.

## Design/Architecture

One `index.html` holds the 2D canvas renderers, the WebGL2 fragment shaders, and the Web Audio code. Live audio is split into bass, mid, and high levels that drive the visuals, and particle counts are capped to protect the frame rate.

## Quick start

1. Open `index.html` in a modern browser.
2. Pick one of the 12 modes from the bottom-right panel.

## Requirements

- A modern browser with WebGL2 and Web Audio.
- An internet connection, because Tailwind CSS and the fonts load from CDNs.
- A microphone or a shared audio source, only for sound reactivity.

## Usage

### Modes

1. **Kaleidoscope:** mirrored sectors (4 to 24 folds) of flowing ribbons and particles that follow the cursor and audio beats.
2. **Sacred Yantra:** a breathing mandala of squares, lotus petal rings, and interlocking triangles.
3. **Mandala Weaver:** symmetrical light painting that weaves on its own (**Auto Weave**) while your own strokes persist. Has a greyscale brush and **Clear Canvas**.
4. **Lava Lamp:** rising and merging wax orbs with cursor attraction (WebGL2).
5. **Fractal Art:** Mandelbrot, Tricorn, Burning Ship, and cubic Multibrot fractals with zoom, pan, Julia morph, and click-to-generate (WebGL2).
6. **Laser Lights:** beam arrays, haze, and strobes on clicks and beats.
7. **Cosmic Fireworks:** automatic salvos plus your own click or drag launches.
8. **Closed-Eye Visuals:** tunnel, honeycomb, and cobweb patterns (WebGL2).
9. **Tracers:** echoing motion trails with optional mirror symmetry.
10. **Plasma:** interfering sine waves with a cursor ripple (WebGL2).
11. **Hyperspace:** a starfield jump, with color or greyscale stars.
12. **Melting:** colors that flow and sag downward. Sound changes the pattern, not the motion (WebGL2).

### Controls

- **Mic Sync** reacts to the room. **System Audio** reacts to a shared tab or screen; check the share-audio box in the browser dialog. A gain slider runs from 0.4x to 3.5x.
- **Drone: 432Hz** plays a stereo binaural drone that changes with cursor position.
- Five color palettes: Psychedelic Prism, Bioluminescent, Solar Chakra, Void Neon, and Acid Sunset, with optional auto hue shift.
- `H` or the eye button hides the panels.
- **Save PNG** downloads the current picture.

## Layout

- `index.html`: the whole synthesizer
- [`spec.md`](spec.md): specification
- [`engineering_log.md`](engineering_log.md): build record

## Skills and Technologies Demonstrated

- WebGL2 fragment shaders and Canvas 2D animation
- Live audio analysis and synthesis with the Web Audio API
- Microphone and screen-audio capture

## Attribution

Code is under the [MIT License](../../LICENSE).
