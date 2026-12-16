# Websites

Fifteen standalone browser apps, built on one idea: **the platform is already a framework.** Most are HTML, CSS, and vanilla JavaScript with no build step. You can open the source, read all of it, and ship it by copying a folder to any static host. **Console of Cringe** adds a launcher for a collection of satirical arcade games.

The themes are playful (a 1980s BBS, a Cold War terminal, a Pitfall! clone in a data swamp). The engineering is deliberate: small payloads, explicit structure, logic that can be tested without a browser, and behavior you can see.

## Philosophy

### Fast and compact

- **The browser is the runtime.** Canvas, Web Audio, SVG, CSS custom properties, ES modules, `fetch`, `localStorage`, service workers, and the View Transitions API do the work that a framework or a package would otherwise do.
- **Nothing to download but the app.** No `node_modules`, no bundle, no transpiler, no polyfills. The code a site ships is the code in its folder.
- **Small enough to hold in your head.** Most sites' own HTML, CSS, and JavaScript are under 100 KB, and most compress to under 20 KB. [JOSHUA-83](war_games/) enforces its 130 KB ceiling with a test that fails the build when the payload grows past it.
- **Generate instead of download.** Sound is synthesized with Web Audio oscillators, sprites are drawn from character matrices, the war-room map is a hand-simplified SVG path, and stereograms are computed pixel by pixel. Where a site does need bulk assets (Who Killed Flash's artwork, Movie Rental's catalogs, Retro Notepad's period fonts), they are data files, not code, and the page says so.

### Plain HTML/CSS/JS, on purpose

- **HTML is the structure, CSS is the theme.** Skins and eras are swapped by changing a `data-*` attribute on `<body>` and letting CSS custom properties cascade. No re-render is needed to turn a phosphor terminal into Windows 95.
- **Vanilla JavaScript, written to be read.** Plain functions, factories, and a few classes. No decorators, no JSX, no reactive runtime to learn first.
- **Plain DOM calls.** Pages are built with `textContent`, `createElement`, and small element builders such as `multi_oracle`'s `el()`, where string children always become text nodes. A few sites also assemble markup with `innerHTML`.
- **Progressive and respectful.** `prefers-reduced-motion` is honored, audio starts only after a user gesture, features that need a newer API (File System Access, Speech Synthesis, Wake Lock) fall back or are skipped rather than breaking the page.
- **Static means portable.** Relative URLs only. Copy the folder, push it to GitHub Pages, or serve it with `python -m http.server`.

### Choose architecture from the problem

[Buffer Overflow BBS](vintage_bbs/README.md) makes the case directly: a complete interactive experience in under 50 KB of source, because the problem did not need a framework. A single HTML file is the right shape for a 1,500-line synthesizer. A pure-function core with a thin DOM shell is the right shape for a game you want to test with `node --test`. A folder of plug-in modules is the right shape for seven fortune-telling methods. The patterns below were each picked for the site they sit in.

## Sites

| Site                                             | Pattern                                                       | Summary                                                                                                                                                                    |
| ------------------------------------------------ | ------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`war_games`](war_games/)                        | Functional core, imperative shell                             | **JOSHUA-83**, a Cold War terminal: a verb-noun text adventure, then a WOPR strategic-defense simulation with an SVG theater map and synthesized audio.                    |
| [`vintage_editor`](vintage_editor/)              | Composition root, command modules, skins as data, offline PWA | **Retro Notepad**, a plain-text editor with eleven 1980s computer skins. Opens and saves files, recovers unsaved text, and works offline.                                  |
| [`multi_oracle`](multi_oracle/)                  | Plug-in contract, injectable randomness                       | **Ren and Stimpy's Multi Oracle System**, a fortune booth with seven oracles and optional Web Audio sound.                                                                 |
| [`eliza_eras`](eliza_eras/)                      | Engine, data, and view separation                             | **ELIZA // Through the Eras**, Weizenbaum's 1966 chatbot with four era personas and an "Under the Hood" trace panel.                                                       |
| [`mist_flash`](mist_flash/)                      | Scene router, observer store, data-driven hotspots            | **Who Killed Flash**, a MYST-style investigation game with six suspects. Desktop browsers.                                                                                 |
| [`movie_rental`](movie_rental/)                  | In-browser ETL pipeline                                       | **Blockbuster vs. Hollywood Video**, a split-screen lookup terminal that parses and joins two ~20,000-row CSV catalogs client-side.                                        |
| [`vintage_bbs`](vintage_bbs/)                    | Phase state machine, URL-carried state, iframe arcade         | **Buffer Overflow BBS**, a late-1980s bulletin board that doubles as a portfolio and an arcade.                                                                            |
| [`dataswamp_pitfall`](dataswamp_pitfall/)        | Single file, delta-time game loop, virtual resolution         | **The Data Swamps of Northwind**, an Atari 2600-style _Pitfall!_ clone with 16 sectors and 12 treasures.                                                                   |
| [`phreak_lab`](phreak_lab/)                      | Single file, sectioned subsystems, graceful degradation       | **PHREAK-85**, a simulated 1980s CRT broadcast and 1970s central-office switch with working Blue, Red, and Silver boxes.                                                   |
| [`bluetooth_keytar`](bluetooth_keytar/)          | Single file, data-driven key map, JSON patches                | **Bluetooth Keytar**, a Web Audio synthesizer that turns a wireless keyboard and touchpad into an accordion, keytar, and Omnichord.                                        |
| [`magic_eye`](magic_eye/)                        | Pure engine module plus UI script, URL-hash state             | **Mall Austereograms**, a 1995 stereogram kiosk that generates single-image random-dot stereograms on Canvas.                                                              |
| [`rejection_letter`](rejection_letter/readme.md) | Single file with CDN helpers                                  | **GhostedIn**, a satirical rejection-letter generator with copy and PNG export. The one site that loads third-party libraries (see [Exceptions](#exceptions-to-the-rule)). |
| [`console_of_cringe`](console_of_cringe/)         | Arcade launcher with standalone HTML cabinets                 | **Console of Cringe**, a retro cabinet launcher for satirical games about AI agents, software teams, and hiring. Each game is a separate browser page.                                     |
| [`psychedelic_shack`](psychedelic_shack/)         | Single-file Canvas/WebGL visual and audio synthesizer         | Nine generative visual modes, including fractals, lasers, and phosphenes, with sound-reactive and microphone input.                                                                |
| [`theremin`](theremin/)                           | Single-file Web Audio instrument                              | A mouse and touch controlled theremin with waveform, scale, vibrato, delay, and reverb controls.                                                                                 |

Each folder has its own README with controls, features, and details. Sites that were built spec-first also carry their `SPEC.md`, design decisions, and engineering log under `docs/`.

### Console of Cringe cabinets

The [Console of Cringe launcher](console_of_cringe/) opens the cabinet pages below. Cabinet folders include their own README, specification, and engineering log.

| Cabinet folder | Game |
| --- | --- |
| [`blades_of_linkedin`](console_of_cringe/blades_of_linkedin/) | Blades of LinkedIn |
| [`buggy`](console_of_cringe/buggy/) | Buggy: Bug Finder |
| [`contextipede`](console_of_cringe/contextipede/) | Contextipede |
| [`context_crawler`](console_of_cringe/context_crawler/) | Context Crawler |
| [`guardrail_2027`](console_of_cringe/guardrail_2027/) | Guardrail: 2027 |
| [`jira_command`](console_of_cringe/jira_command/) | Jira Command |
| [`jobber`](console_of_cringe/jobber/) | Jobber: ATS Gauntlet |
| [`sandbox_qix`](console_of_cringe/sandbox_qix/) | Context Crawler (current page title; this folder name is retained) |
| [`smash_kpi`](console_of_cringe/smash_kpi/) | Smash KPI |
| [`systemtime`](console_of_cringe/systemtime/) | Systemtime: Stack Builder |
| [`tap_out`](console_of_cringe/tap_out/) | Tap Out: Deploy Friday |
| [`tempest_of_bugs`](console_of_cringe/tempest_of_bugs/) | Tempest of Bugs |

## Footprint

Measured from the files in this folder. "Code" is every `.html`, `.js`, and `.css` file a visitor's browser loads, excluding `docs/` and `tests/`. "Gzipped" is that code compressed together, which approximates what a typical static host sends. Console of Cringe is omitted because its launcher can load one of 12 separate game pages.

| Site                |  Code | Gzipped | Other assets                                    |
| ------------------- | ----: | ------: | ----------------------------------------------- |
| `magic_eye`         | 19 KB |    7 KB | None                                            |
| `rejection_letter`  | 23 KB |    8 KB | None, but loads three CDN scripts and web fonts |
| `war_games`         | 42 KB |   16 KB | None                                            |
| `multi_oracle`      | 44 KB |   17 KB | One 20 KB display font                          |
| `bluetooth_keytar`  | 45 KB |   12 KB | None                                            |
| `eliza_eras`        | 45 KB |   12 KB | None                                            |
| `vintage_editor`    | 57 KB |   15 KB | 2 MB of period fonts for the eleven skins       |
| `phreak_lab`        | 58 KB |   16 KB | None                                            |
| `vintage_bbs` shell | 59 KB |   17 KB | 96 KB modem-handshake recording                 |
| `movie_rental`      | 61 KB |   14 KB | 3 MB of CSV catalogs (the data being queried)   |
| `dataswamp_pitfall` | 64 KB |   15 KB | None                                            |
| `mist_flash`        | 99 KB |   23 KB | 28 MB of JPEG scene artwork                     |
| `psychedelic_shack`| 131 KB |   27 KB | Loads Tailwind CSS and web fonts from CDNs       |
| `theremin`         | 52 KB |   11 KB | Loads Tailwind CSS and web fonts from CDNs       |

`vintage_bbs` also contains seven arcade games (Asteroids, Breakout, Centipede, Galaxian, Invaders, Missile Command, and Pac-Man) that are separate programs and are not counted in the shell figure.

## Architectural patterns

The sites fall into a handful of recurring shapes. They are listed from the most structured to the simplest.

### 1. Functional core, imperative shell

_Used by [`war_games`](war_games/)._

All game logic lives in `core/` as pure functions with no DOM, no clock, and no randomness. The shell in `shell/` turns the core's output into text, SVG, and sound.

```text
   keystroke / timer tick
            │
            ▼
   ┌─────────────────────────┐        ┌───────────────────────────┐
   │  shell/  (impure)       │        │  core/  (pure)            │
   │  DOM, teletype, SVG,    │ event  │  parser, world, wopr,     │
   │  Web Audio, setInterval ├───────►│  tic-tac-toe, geometry    │
   │                         │◄───────┤  step(state, event)       │
   └─────────────────────────┘  out[] │     → { state, out[] }    │
                                      └───────────────────────────┘
```

- One state object and one function, `step(state, event)`, which returns the next state and a list of output items (text, sound cues) as plain data.
- Time enters only as `tick` events, so the DEFCON escalation and launch countdown are tested by feeding in ticks, not by waiting.
- Tests import `core/` only; they never touch the DOM and never need a browser.

### 2. Composition root with injected modules

_Used by [`vintage_editor`](vintage_editor/)._

Every module is a `create...()` factory with no hidden globals. `js/main.js` is the only place that knows about all of them: it builds the editor, document, storage, caret locator, skins, cursor, and sound, then passes each command module exactly what it needs.

```text
main.js  (composition root)
  ├─ createEditor / createDocument / createStorage / createCaretLocator ...
  └─ commands/{file,edit,search,view}.js   ← each exports commands({ editor, doc, ... })
                      │
                      ▼
       menu bar, keyboard shortcuts   (both built from the same command list)
```

- **Commands are data.** Each file in `commands/` returns a list of commands. The menu bar and the shortcut map are built from that one list, so a command cannot appear in a menu without working from the keyboard.
- **Skins are folders.** Each of the eleven skins is a `skin.js` (data: columns, cursor, boot text, click sound) plus a `skin.css` (appearance, scoped by `[data-skin="..."]`), listed in `skins/registry.js`. Adding a skin touches no existing file.
- **Offline by a hand-written service worker.** `sw.js` precaches a versioned file list, and a test fails if any shipped asset is missing from that list.
- **Crash-safe.** Unsaved text is written to `localStorage` on a short timer while you type, and again on `pagehide` and when the tab is hidden.

### 3. Plug-in contract

_Used by [`multi_oracle`](multi_oracle/)._

Each oracle is a module that default-exports the same small shape, and `app.js` knows only that shape.

```js
export default {
  id: "magic8",
  name: "Magic 8 Ball",
  sound: { wave: "square", notes: [196, 147] },
  cast(rng, input) {
    /* returns a plain result object */
  },
  render(result, stage) {
    /* builds DOM for that result */
  },
  // optional: prepare() asks the visitor for something first
};
```

- Adding an oracle means writing one file, importing it, and adding it to one array.
- `cast` is separate from `render`, so a reading can be tested as data without any DOM.
- **Injectable randomness.** All chance flows through `createRng()`, which uses `crypto.getRandomValues` and rejects out-of-range words to avoid modulo bias. Tests pass a scripted generator and get repeatable readings.
- A shared `el()` / `svg()` builder turns string children into text nodes, so nothing is parsed as HTML.
- The network is optional: the Astrology oracle fetches a daily horoscope and falls back to built-in readings when the service is unavailable, and caches each day's reading per sign.

### 4. Engine, data, and view

_Used by [`eliza_eras`](eliza_eras/)._

```text
eras.js    pure data: synonyms, reflections, ranked rules, fallbacks per era
engine.js  ElizaEngine class: no DOM access at all; returns a reply plus a trace object
app.js     DOM binding: renders replies and the "Under the Hood" inspector
styles.css era skins as CSS variable blocks keyed on body[data-era]
```

- Switching era calls `setRuleset()` on the engine and changes one attribute on `<body>`.
- Every reply carries a trace (strategy used, rule weight, captured groups, memory depth), so the inspector is a view over data the engine produces anyway.

### 5. Scene router, observer store, and data-driven hotspots

_Used by [`mist_flash`](mist_flash/)._

```text
main.js ──► router.show(sceneId) ──► scene.leave(); scene.enter(stageEl)
                                        │
 regions.js   hotspot coordinates, as percentages of the artwork
 content.js   suspects, hints, indictments, verdict text
 state.js     one state object + onChange(listener) notifications
 hud.js, killswitch.js   subscribe to state; scenes write to state
```

- Ten scenes share a two-method lifecycle (`enter`, `leave`). The router owns teardown, so scenes cannot leak listeners into each other.
- Coordinates and copy live in data modules, separate from behavior. Because hotspots are percentages, the same code works at any window size.
- State changes go through a few named functions (`awardKeyframe`, `addFail`, `setMuted`) that notify subscribers. The HUD, the kill-switch overlay, and the scenes all react to the same source of truth.

### 6. In-browser ETL pipeline

_Used by [`movie_rental`](movie_rental/)._

```text
fetch(2 CSVs) → RFC-4180 parser → normalize → Map-based hash join → render + telemetry
```

- A character-by-character CSV state machine handles quoted fields, escaped quotes, and embedded commas.
- Records are indexed in native `Map`s keyed by normalized title plus ISO release date, so the join is O(N + M) rather than a nested loop.
- It is built for dirty data: duplicate rows collapse, mixed date formats normalize, and missing IDs and zero-stock shelves are flagged rather than dropped.
- A 25-row embedded sample takes over when the CSVs cannot be fetched (for example from `file://`), so the page never opens empty.

### 7. Phase state machine and URL-carried state

_Used by [`vintage_bbs`](vintage_bbs/)._

- The BBS is a sequence of "phases" (boot, input, crack intro, puzzle, menu, terminal) that are `<div>`s toggled with an `.active` class. Asynchronous sequences, such as typed boot text and the modem handshake, advance the phase.
- State that must survive a page change travels in the query string (`?menu=1&mode=mouse`), not in a store.
- Each arcade game is an independent program loaded in a same-origin iframe. They share exactly one contract, `arcade-return.js`: Escape returns to the BBS menu, in the same input mode.

### 8. Single-file, sectioned apps

_Used by [`dataswamp_pitfall`](dataswamp_pitfall/), [`phreak_lab`](phreak_lab/), [`bluetooth_keytar`](bluetooth_keytar/), [`magic_eye`](magic_eye/), and [`rejection_letter`](rejection_letter/)._

When an app is one idea, one file is the simplest thing that works: nothing to wire, nothing to miss, and it opens by double-clicking. Without modules, the structure comes from discipline. Each file is split into numbered, banner-commented sections that read top to bottom, from constants through state and logic to rendering and input.

| Site                | What the sections add up to                                                                                                                                                                                                                                                                                                    |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `dataswamp_pitfall` | A fixed 320x200 virtual canvas scaled up crisp; procedural sprites drawn from character matrices; a Web Audio sound synthesizer; a deterministic 16-sector world; and a `requestAnimationFrame` loop that clamps its time step (`dt` capped at 50 ms) so a stalled tab cannot teleport the player.                             |
| `phreak_lab`        | A Web Audio engine with a live oscilloscope; a 320x240 offscreen canvas rendered at about 18 FPS for the CRT look; a speech engine with a synthesized fallback; and a simulated central-office switch with its three signaling boxes.                                                                                          |
| `bluetooth_keytar`  | A polyphonic synth, musical layouts held as data, and a `Map` from `event.code` to handlers so physical key positions (not characters) trigger notes on any keyboard layout. Voices are plain JSON patches that can be exported and dropped back in. Stage mode adds fullscreen, Keyboard Lock, and Wake Lock where supported. |
| `magic_eye`         | Two script blocks: an `Engine` of pure functions (no DOM, no clock, a seeded `mulberry32` generator) and a UI script that draws to Canvas. Settings live in the URL hash, so any image can be shared by link.                                                                                                                  |
| `rejection_letter`  | One HTML file of styles, letter data, and rendering logic, with copy-to-clipboard and PNG export.                                                                                                                                                                                                                              |

## Cross-cutting techniques

- **Determinism where it counts.** Seeded or injected random sources (`magic_eye`, `multi_oracle`) and tick-driven time (`war_games`) turn "random" and "real-time" behavior into repeatable test inputs.
- **Data apart from behavior.** Era rulebooks, skin definitions, oracle tables, scene hotspots, and patches are plain data that code reads. Extending an app usually means adding data.
- **Synthesized media.** Oscillators, matrices, SVG paths, and per-pixel Canvas drawing replace audio, image, and map files.
- **Visible internals.** The diagnostics drawer in `war_games`, the "Under the Hood" panel in `eliza_eras`, the telemetry strip in `movie_rental`, and the oscilloscope in `phreak_lab` show what the program is doing.
- **Graceful degradation.** Offline fallbacks (`multi_oracle`, `movie_rental`), speech fallbacks (`phreak_lab`), clipboard and File System Access fallbacks (`vintage_editor`), and reduced-motion support.
- **Shareable state.** A URL hash (`magic_eye`) or query string (`vintage_bbs`) carries state with no server and no storage.

## How they are built

The larger sites are developed spec-first, and the documents travel with the code:

- `SPEC.md` holds numbered requirements with verification criteria.
- `docs/KICKOFF/DESIGN.md` records each design decision with its options, rationale, and the condition for revisiting it. `PLAN.md` breaks the work into slices.
- `docs/ENGINEERING_LOG.md` is a dated record of what changed and why.
- Some sites (`war_games`, `vintage_editor`, `mist_flash`) also have a `docs/trim/` or close-out review that checks for dead code and unneeded tests.
- `war_games`, `vintage_editor`, and `multi_oracle` have automated tests that run on Node's built-in runner, with nothing to install. Besides logic, they check structure: the payload ceiling, the service-worker file list, and counts of oracles and runes.

```sh
cd Websites/war_games      # or vintage_editor, or multi_oracle
node --test
```

## Exceptions to the rule

The philosophy is a default, not a vow, and a few places depart from it:

- **`rejection_letter` loads Tailwind CSS, html2canvas, and canvas-confetti from CDNs**, plus Google Fonts. Its copy, PNG export, and confetti need an internet connection.
- **`psychedelic_shack` and `theremin` load Tailwind CSS and web fonts from CDNs.** Their core visuals and audio run in the browser after the page loads.
- **`movie_rental` loads its fonts from Google Fonts** when online. The data parsing and join are fully local.
- **`multi_oracle`'s Astrology oracle calls FreeHoroscopeAPI** when online, and falls back to built-in readings without it.
- **Some sites bundle fonts and large media** as described under [Footprint](#footprint).

## Run locally

All the sites are static; there is no build or dependency installation step. From the repository root, start a local server for the site you want to view, replacing `rejection_letter` with its folder name:

```powershell
python -m http.server 8000 --directory Websites/rejection_letter
```

Then open [http://localhost:8000](http://localhost:8000). Stop the server with **Ctrl+C**.

`eliza_eras`, `mist_flash`, `multi_oracle`, `vintage_editor`, and `war_games` use ES modules, so they must be served over HTTP; opening their `index.html` directly from disk will not work.

`movie_rental` fetches `blockbuster.csv` and `hollywood.csv` on load, so serve it over HTTP to search the full catalogs; opening `index.html` directly from disk falls back to an embedded 25-row sample with a manual CSV loader.

Serve `vintage_editor` on a port of its own. Its service worker caches the app for offline use, so another site served later on the same port could show cached editor files instead:

```powershell
python -m http.server 8001 --directory Websites/vintage_editor
```

## Structure

```text
Websites/
├── bluetooth_keytar/    # Bluetooth Keytar Web Audio synthesizer
├── console_of_cringe/   # Arcade launcher and satirical HTML cabinets
├── dataswamp_pitfall/   # The Data Swamps of Northwind Pitfall!-style game
├── eliza_eras/          # ELIZA chatbot with era personas
├── magic_eye/           # Mall Austereograms 1995 stereogram kiosk
├── mist_flash/          # Who Killed Flash game
├── movie_rental/        # Blockbuster vs. Hollywood Video inventory terminal
├── multi_oracle/        # Ren and Stimpy's Multi Oracle System
├── phreak_lab/          # PHREAK-85 analog switch and Max Headroom lab
├── psychedelic_shack/   # Nine-mode generative visual and audio synthesizer
├── rejection_letter/    # GhostedIn rejection-letter generator
├── theremin/            # Virtual Web Audio theremin
├── vintage_bbs/         # Buffer Overflow BBS and arcade games
├── vintage_editor/      # Retro Notepad text editor
└── war_games/           # JOSHUA-83 terminal simulator
```
