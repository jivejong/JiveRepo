# Engineering Log — The Data Swamps of Northwind

**Project:** The Data Swamps of Northwind (`data_swamps_of_northwind.html`)  
**Stack:** HTML5, CSS3, Vanilla JS (ES6+), Canvas 2D API, Web Audio API  
**Date:** December 8, 2026  

---

## 1. Architectural Philosophy

The goal was to build a responsive, authentic *Pitfall!* tribute with **zero external dependencies**. Keeping everything in a single HTML file eliminates build tooling, asset loading failures, and CORS headaches, while ensuring instant startup time.

### Key Constraints
- **No external images or spritesheets:** All characters, enemies, and treasures are encoded as compact ASCII pixel matrices and rendered via `fillRect`.
- **No external audio files:** All sound effects are synthesized on the fly using `AudioContext` oscillators and gain envelopes.
- **Zero layout thrashing:** The game loop updates the canvas at 60fps via `requestAnimationFrame`, while DOM HUD updates are lightweight text assignments.

---

## 2. Core Engineering Decisions

### Virtual Resolution (`320×200`)
Rather than scaling game physics to arbitrary viewport sizes, the canvas uses a fixed internal resolution of `320×200` (classic 16:10 retro aspect ratio). CSS scales the canvas to fit the CRT bezel while preserving sharp pixels via `image-rendering: pixelated` and `ctx.imageSmoothingEnabled = false`.

### Physics & Platforming Feel
Classic 8-bit platformers can feel punishing if collision detection is overly rigid. To keep the controls crisp and fair:
- **Clamped Delta Time (`dt`):** `dt` is capped at `0.05s` so tab-switching or frame drops never cause Harry to tunnel through floors or pits.
- **Coyote Time (`0.10s`) & Jump Buffering (`0.11s`):** Allows jumps to register slightly after stepping off a ledge or slightly before landing, making gator-hopping and vine-grabbing feel responsive.
- **Generous Vine Grab Radius:** Pendulum math (`Math.sin(t * 2.15) * 0.78`) drives the swinging Fiber Vine, with an 18px grab radius and a `0.35s` release cooldown so Harry doesn't immediately re-snap to the vine after letting go.

### Deterministic 16-Screen World
Instead of random procedural generation (which can create unwinnable screen combinations), the 16 sectors are defined in a deterministic `SCREENS` array. Each sector specifies:
- `pitType` (`none`, `null_pit`, `gators`, `wide_swamp`, `ladder_hole`)
- `vine`, `ladder`, `logs`, `scorpion`, and underground `wall` placement
- `treeSeed` for deterministic canopy and trunk variation without storing background bitmaps

Treasures are tracked in a separate `INITIAL_TREASURES` array mapped to specific `(screen, layer, x)` coordinates so all 12 items are guaranteed reachable.

### Procedural Web Audio Synthesizer
The `Sound` module lazily initializes `AudioContext` on the first user interaction (respecting browser autoplay policies) and exposes discrete methods (`jump`, `vineGrab`, `treasure`, `logHit`, `death`, `victory`). Each effect uses `exponentialRampToValueAtTime` on frequency and gain to avoid audible clicks/pops when oscillators stop.

---

## 3. Known Tradeoffs & Future Roadmap

- **State Persistence:** High scores currently reset on page reload. A lightweight `localStorage` high-score table would be an easy, zero-dependency addition.
- **Input Polish:** Touch controls use `touchstart`/`touchend` with `passive: false` to prevent scroll-zoom interference on mobile devices. Adding multi-touch sliding across the D-pad would further improve mobile ergonomics.
- **Expanded Hazards:** Future iterations could add classic *Pitfall!* mechanics like rolling barrel/log clusters, underground water hazards, or a minimap toggle showing which sectors still hold uncollected treasures.