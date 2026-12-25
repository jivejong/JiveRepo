# Retro Notepad

A plain-text editor for people who miss waiting for their computer to boot.

## Description

A browser text editor with eleven 1980s computer skins, built with HTML, CSS, and ES modules, with no runtime dependencies or build step. It opens and saves files, recovers unsaved text, and works offline.

The skins: IBM 5150, Commodore 64, VIC-20, Amiga, Apple IIe, Atari 400, Sinclair ZX81, TRS-80 Color Computer, Coleco Adam, BBC Micro, and Macintosh 1984.

## Design/Architecture

`js/main.js` is the composition root: it builds each module and passes each command module what it needs. The menu bar and keyboard shortcuts come from one command list. A skin is a folder of data and CSS, and a hand-written service worker (`sw.js`) caches the app.

Files are written back through the File System Access API where the browser supports it, and otherwise through a file input and download.

## Quick start

From the repository root:

```sh
cd Websites/vintage_editor
python -m http.server 8000
```

Open `http://localhost:8000`.

## Requirements

- A modern browser. Tested on Chrome and Firefox on Windows, Safari on iPhone, and Chrome on Android.
- A static HTTP server, such as Python 3.
- HTTPS or `localhost` for offline use, installation, clipboard access, and the file pickers.
- Node.js, only to run the tests.

## Configuration

There are no config files or environment variables. The browser's `localStorage` holds:

- `retro-notepad:prefs`: active skin (default `ibm5150`) and mute setting (default `false`).
- `retro-notepad:recovery`: unsaved text, file name, line-ending style (`\n` or `\r\n`), and tab owner ID.

## Usage

Wait up to 3 seconds, or press a key or tap, to leave the boot screen. Then type.

| Menu | Commands |
| :--- | :--- |
| File | `New`, `Open...` (`Ctrl+O`), `Save` (`Ctrl+S`), `Save As...`, `Print...` |
| Edit | `Undo`, `Cut`, `Copy`, `Paste`, `Delete`, `Select All`, `Time/Date` |
| Search | `Find...` (`Ctrl+F`), `Find Next` (`F3`), `Replace...` (`Ctrl+H`), `Go To...` (`Ctrl+G`) |
| View | `Word Wrap`, skin selection, `Mute` |

## Tests

From `Websites/vintage_editor/`:

```sh
node --test
```

## Layout

- `index.html`, `css/`, `js/`: the editor
- `skins/`: one folder per computer
- `fonts/`, `icons/`: local assets
- `sw.js`, `manifest.webmanifest`: offline and install support
- `tests/`: Node tests
- `spikes/`: early experiments
- `docs/`: [specification](docs/SPEC.md), [engineering log](docs/ENGINEERING_LOG.md), and close-out

## Skills and Technologies Demonstrated

- Modular vanilla JavaScript with a composition root
- Offline PWA with a hand-written service worker
- File access with fallbacks, and crash recovery
- Data-driven theming

## Attribution

Each font keeps its own license in `fonts/`. Code is under the [MIT License](./license).
