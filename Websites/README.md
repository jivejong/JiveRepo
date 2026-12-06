# Websites

This folder contains two standalone static websites. Each site lives in its own directory and can be run or deployed independently.

## Sites

### `rejection_letter`

**GhostedIn** is a single-page, satirical rejection-letter generator for job seekers. It runs in the browser and offers several letter styles, copy-to-clipboard, and PNG export. Its page loads Tailwind CSS, html2canvas, confetti, and fonts from external CDNs, so those features need an internet connection.

See [the site README](rejection_letter/readme.md) for its feature list and GitHub Pages deployment notes.

### `vintage_bbs`

**Buffer Overflow BBS** is an interactive portfolio presented as a late-1980s bulletin board system. It includes keyboard and mouse navigation, a contact screen, and an arcade of browser games.

See [the site README](vintage_bbs/README.md) for details, configuration, and arcade controls.

## Run locally

Both sites are static; there is no build or dependency installation step. From the repository root, start a local server for the site you want to view:

```powershell
python -m http.server 8000 --directory Websites/rejection_letter
```

Or run the BBS and its same-origin arcade pages:

```powershell
python -m http.server 8000 --directory Websites/vintage_bbs
```

Then open [http://localhost:8000](http://localhost:8000). Stop the server with **Ctrl+C**.

## Structure

```text
Websites/
├── rejection_letter/   # GhostedIn rejection-letter generator
└── vintage_bbs/        # Buffer Overflow BBS and arcade games
```
