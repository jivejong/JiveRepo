# Websites

This folder contains twelve standalone static websites. Each site lives in its own directory and can be run or deployed independently.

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

**Who Killed Flash** is a MYST-style browser game, for desktop browsers, in which you investigate six suspects in the death of Flash.

See [the site README](mist_flash/README.md) for prerequisites, controls, and links to project documents (the spec, design, and plan reveal the puzzle solutions).

### `dataswamp_pitfall`

**The Data Swamps of Northwind** is a single-file, Atari 2600-inspired *Pitfall!* clone built with vanilla HTML, CSS, Canvas, and Web Audio with no dependencies or external assets. Guide Query Harry across 16 wrapping sectors of the Northwind Swamp and underground server tunnels to recover 12 data treasures before the 10-minute batch window expires, with synthesized 8-bit sound effects and keyboard or touch controls.

See [the site README](dataswamp_pitfall/README.md) for controls, hazards, and treasures.

### `magic_eye`

**Mall Austereograms** (*Gallery of Illusions*) is a single-file 1995 mall poster kiosk that generates single-image random-dot and 90s confetti stereograms from scratch on HTML5 Canvas with no libraries or external image files. It includes four preset scenes, two mystery images with a guess box, custom hidden messages (up to 24 characters), wall-eyed and cross-eyed modes, an X-ray depth-map slider, PNG export, shareable URL hashes, and a wiggle reveal if you click "I STILL CAN'T SEE IT" five times.

See [the site README](magic_eye/README.md) for viewing instructions, URL sharing, and tuning constants.

### `movie_rental`

**Blockbuster vs. Hollywood Video** is a zero-dependency retro split-screen inventory lookup terminal comparing both chains' catalogs from 1945 through 2010. On load it fetches two local CSV catalogs (`blockbuster.csv` and `hollywood.csv`, ~20,414 rows each), parses them with a custom RFC-4180 parser, and runs an in-browser hash join with live ETL telemetry and a 2010 store-closure cutoff. Its page loads retro fonts from Google Fonts when online.

See [the site README](movie_rental/README.md) for the data schema, features, and fallback mode.

### `multi_oracle`

**Ren and Stimpy's Multi Oracle System** is a zero-dependency fortune-telling booth built with plain HTML, CSS, and ES modules, offering seven oracles (Magic 8 Ball, Runes, I Ching, Tarot, Astrology, Tea Leaves, and Crystal Ball) plus a "Let Fortune Decide" option, optional Web Audio sound effects, and a bundled display font. The Astrology oracle fetches daily horoscopes from FreeHoroscopeAPI when online and falls back to built-in readings offline.

See [the site README](multi_oracle/README.md) for tests, adding an oracle, and credits.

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
├── dataswamp_pitfall/   # The Data Swamps of Northwind Pitfall!-style game
├── eliza_eras/          # ELIZA chatbot with era personas
├── magic_eye/           # Mall Austereograms 1995 stereogram kiosk
├── mist_flash/          # Who Killed Flash game
├── movie_rental/        # Blockbuster vs. Hollywood Video inventory terminal
├── multi_oracle/        # Ren and Stimpy's Multi Oracle System
├── phreak_lab/          # PHREAK-85 analog switch and Max Headroom lab
├── rejection_letter/    # GhostedIn rejection-letter generator
├── vintage_bbs/         # Buffer Overflow BBS and arcade games
├── vintage_editor/      # Retro Notepad text editor
└── war_games/           # JOSHUA-83 terminal simulator
```
