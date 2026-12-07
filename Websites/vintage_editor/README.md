# Retro Notepad

## Purpose

Retro Notepad is a browser-based plain-text editor built with vanilla HTML, CSS, and ES modules (no frameworks, runtime dependencies, or build step). It provides file open/save (with File System Access write-back where supported, or file input and download otherwise), localStorage crash recovery, Find/Replace, Go To line, Time/Date insertion, Word Wrap, plain-text printing, Web Audio synthesized key clicks, offline PWA support via a hand-written service worker, and eleven 1980s computer skins (IBM 5150, Commodore 64, VIC-20, Amiga, Apple IIe, Atari 400, Sinclair ZX81, TRS-80 Color Computer, Coleco Adam, BBC Micro, and Macintosh 1984).

## Prerequisites

- A modern browser (tested on Chrome and Firefox on Windows, Safari on iPhone, and Chrome on Android).
- Python 3 (for local static serving) or any static HTTP server.
- Node.js (optional, only to run the built-in `node --test` suite).

## Setup

No installation or build step is required. Serve the project folder over HTTP(S):

```sh
cd websites/vintage_editor
python -m http.server 8000
```

Open `http://localhost:8000` in a browser. HTTPS (or `localhost`) is required for service worker offline caching, PWA installation, clipboard API access, and File System Access pickers.

## Usage

1. Open `http://localhost:8000`. Wait up to 3 seconds (or press any key / tap) to dismiss the active skin's boot screen.
2. Type into the editor. All commands are available from the top menu bar (`File`, `Edit`, `Search`, `View`):
   - **File:** `New`, `Open...` (`Ctrl+O`), `Save` (`Ctrl+S`), `Save As...`, `Print...`
   - **Edit:** `Undo`, `Cut`, `Copy`, `Paste`, `Delete`, `Select All`, `Time/Date`
   - **Search:** `Find...` (`Ctrl+F`), `Find Next` (`F3`), `Replace...` (`Ctrl+H`), `Go To...` (`Ctrl+G`)
   - **View:** `Word Wrap`, skin selection (11 skins, default `IBM 5150`), `Mute`
3. To run the automated Node tests:

```sh
cd websites/vintage_editor
node --test
```

## Configuration

No configuration files or environment variables are used. User preferences and unsaved recovery state are stored locally in browser `localStorage`:

- `retro-notepad:prefs` — active skin id (`ibm5150` default) and mute boolean (`false` default).
- `retro-notepad:recovery` — unsaved document text, file name, line-ending style (`\n` or `\r\n`), and tab owner id.
