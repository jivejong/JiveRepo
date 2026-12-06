# Websites

This folder contains three standalone static websites. Each site lives in its own directory and can be run or deployed independently.

## Sites

### `rejection_letter`

**GhostedIn** is a single-page, satirical rejection-letter generator for job seekers. It runs in the browser and offers several letter styles, copy-to-clipboard, and PNG export. Its page loads Tailwind CSS, html2canvas, confetti, and fonts from external CDNs, so those features need an internet connection.

See [the site README](rejection_letter/readme.md) for its feature list and GitHub Pages deployment notes.

### `vintage_bbs`

**Buffer Overflow BBS** is an interactive portfolio presented as a late-1980s bulletin board system. It includes keyboard and mouse navigation, a contact screen, and an arcade of browser games.

See [the site README](vintage_bbs/README.md) for details, configuration, and arcade controls.

### `phreak_lab`

**PHREAK-85** is a single-file interactive simulation of a 1980s CRT broadcast and a 1970s analog central-office switch, built with vanilla HTML, CSS, Canvas, Web Audio, and Web Speech and no dependencies or build step. A stuttering Max Headroom-style host presents a five-part broadcast that connects in-band phone-network signaling to modern prompt injection, and a workbench offers working Blue (MF), Red (payphone coin tone), and Silver (DTMF and AUTOVON) boxes with a live oscilloscope and a cassette-recording mode. All switch behavior and tones are simulated client-side for educational purposes.

See [the site README](phreak_lab/readme.md) for its features, the browser APIs used, and the Easter eggs.

## Run locally

All three sites are static; there is no build or dependency installation step. From the repository root, start a local server for the site you want to view:

```powershell
python -m http.server 8000 --directory Websites/rejection_letter
```

Or run the BBS and its same-origin arcade pages:

```powershell
python -m http.server 8000 --directory Websites/vintage_bbs
```

Or serve the PHREAK-85 lab, whose page is `phreak_lab.html` (open `http://localhost:8000/phreak_lab.html`):

```powershell
python -m http.server 8000 --directory Websites/phreak_lab
```

Then open [http://localhost:8000](http://localhost:8000). Stop the server with **Ctrl+C**.

## Structure

```text
Websites/
├── phreak_lab/         # PHREAK-85 analog switch and Max Headroom lab
├── rejection_letter/   # GhostedIn rejection-letter generator
└── vintage_bbs/        # Buffer Overflow BBS and arcade games
```
