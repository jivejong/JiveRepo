# Commodore VIC-20 Reference Sheet

- **Screen color**: `#ffffff` (VIC-I white; ref: https://www.c64-wiki.com/wiki/VIC-20)
- **Text color**: `#2e2c9b` (dark blue; ref: https://www.c64-wiki.com/wiki/VIC-20)
- **Border color**: `#70a4b2` (cyan overscan border)
- **Cursor color**: `#2e2c9b`
- **Font**: `Pet Me 2X` (from `docs/skins/fonts.md`; ref: https://www.kreativekorp.com/software/fonts/c64/)
- **Columns**: `22` (22x23 VIC-I text mode)
- **Uppercase display**: `true` (text-transform only, R-036)
- **Cursor**: shape `block`, blinkMs `333`, label `null`
- **Bezel description**: Cyan overscan border (`#70a4b2`) framing the 22-column white screen.
- **Boot text & timings** (total `2000` ms, `image: null`):
  - `atMs: 0` — `**** CBM BASIC V2 ****`
  - `atMs: 600` — `3583 BYTES FREE`
  - `atMs: 1200` — `READY.`
- **Click settings**: `kind: 'tone'`, `wave: 'triangle'`, `frequencyHz: 580`, `durationMs: 14`, `gain: 0.14`
- **Source links**: https://www.c64-wiki.com/wiki/VIC-20

Approved by user: 2026-12-06
