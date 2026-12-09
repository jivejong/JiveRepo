# Websites

This folder contains eight standalone static websites. Each site lives in its own directory and can be run or deployed independently.

## Sites

### `rejection_letter`

**GhostedIn** is a single-page, satirical rejection-letter generator for job seekers. It runs in the browser and offers several letter styles, copy-to-clipboard, and PNG export. Its page loads Tailwind CSS, html2canvas, confetti, and fonts from external CDNs, so those features need an internet connection.

See [the site README](rejection_letter/readme.md) for its feature list and GitHub Pages deployment notes.

### `vintage_bbs`

**Buffer Overflow BBS** is an interactive portfolio presented as a late-1980s bulletin board system. It includes keyboard and mouse navigation, a contact screen, and an arcade of browser games.

See [the site README](vintage_bbs/README.md) for details, configuration, and arcade controls.

### `phreak_lab`

**PHREAK-85** is a single-file interactive simulation of a 1980s CRT broadcast and a 1970s analog central-office switch, built with vanilla HTML, CSS, Canvas, Web Audio, and Web Speech and no dependencies or build step. A stuttering Max Headroom-style host presents a 19-segment broadcast that connects in-band phone-network signaling to modern prompt injection, and a workbench offers working Blue (MF), Red (payphone coin tone), and Silver (DTMF and AUTOVON) boxes with a live oscilloscope and a cassette-recording mode. All switch behavior and tones are simulated client-side for educational purposes.

See [the site README](phreak_lab/readme.md) for its features, the browser APIs used, and the Easter eggs.

### `bluetooth_keytar`

**Bluetooth Keytar** is a single-file Web Audio synthesizer that turns a wireless keyboard and touchpad into an instrument: Stradella accordion bass and chords on the left hand, a keytar lead on the right, and an Omnichord-style strumplate or pitch/filter ribbon on the touchpad. It has built-in patches and loads custom `.json` patches and audio samples.

See [the site README](bluetooth_keytar/readme.md) for the keymap and the custom voice format.

### `eliza_eras`

**ELIZA // Through the Eras** is a client-side take on Joseph Weizenbaum's 1966 psychotherapist chatbot. You can switch between 1966, 1994, 2014, and 2026 personas, each with its own rulebook and visual skin, and inspect how each reply was matched in an "Under the Hood" panel.

See [the site README](eliza_eras/readme.md) for the engine design and how to add a persona.

### `vintage_editor`

**Retro Notepad** is a plain-text editor with 1980s computer skins, from the IBM 5150 to the 1984 Macintosh. It opens and saves files, recovers unsaved text, offers find and replace, and works offline as an installable PWA.

See [the site README](vintage_editor/README.md) for menus, shortcuts, tests, and local storage keys.

### `war_games`

**JOSHUA-83** is a Cold War terminal simulator in two phases: a verb-noun text adventure, then a WOPR strategic defense simulation with an SVG theater map and synthesized audio.

See [the site README](war_games/README.md) for commands, a walkthrough, and tests.

### `mist_flash`

**Who Killed Flash** is a MYST-style browser game, for desktop browsers, in which you investigate six suspects in the death of Flash. It is still in development, so not every room is playable yet.

See [the spec](mist_flash/SPEC.md), [the build plan](mist_flash/docs/KICKOFF/PLAN.md), and [the engineering log](mist_flash/docs/ENGINEERING_LOG.md). The spec and plan reveal the puzzle solutions.

## Run locally

All the sites are static; there is no build or dependency installation step. From the repository root, start a local server for the site you want to view, replacing `rejection_letter` with its folder name:

```powershell
python -m http.server 8000 --directory Websites/rejection_letter
```

Then open [http://localhost:8000](http://localhost:8000). Stop the server with **Ctrl+C**.

`eliza_eras`, `mist_flash`, `vintage_editor`, and `war_games` use ES modules, so they must be served over HTTP; opening their `index.html` directly from disk will not work.

Serve `vintage_editor` on a port of its own. Its service worker caches the app for offline use, so another site served later on the same port could show cached editor files instead:

```powershell
python -m http.server 8001 --directory Websites/vintage_editor
```

## Structure

```text
Websites/
├── bluetooth_keytar/   # Bluetooth Keytar Web Audio synthesizer
├── eliza_eras/         # ELIZA chatbot with era personas
├── mist_flash/         # Who Killed Flash game (in development)
├── phreak_lab/         # PHREAK-85 analog switch and Max Headroom lab
├── rejection_letter/   # GhostedIn rejection-letter generator
├── vintage_bbs/        # Buffer Overflow BBS and arcade games
├── vintage_editor/     # Retro Notepad text editor
└── war_games/          # JOSHUA-83 terminal simulator
```
