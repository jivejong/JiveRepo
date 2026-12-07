# BBC Micro Reference Sheet

- **Screen color**: `#000000` (black; ref: https://en.wikipedia.org/wiki/BBC_Micro)
- **Text color**: `#ffffff` (white)
- **Border color**: `#000000` (black)
- **Cursor color**: `#ffffff`
- **Font**: `Bedstead` (from `docs/skins/fonts.md`; ref: https://bjh21.me.uk/bedstead/)
- **Columns**: `40` (Mode 7 Teletext 40x25)
- **Uppercase display**: `false`
- **Cursor**: shape `underline`, blinkMs `350`, label `null`
- **Bezel description**: Charcoal/black Acorn monitor frame around a crisp black 40-column screen.
- **Boot text & timings** (total `2000` ms, `image: null`):
  - `atMs: 0` — `BBC Computer 32K`
  - `atMs: 500` — `Acorn DFS`
  - `atMs: 1000` — `BASIC`
  - `atMs: 1400` — `>`
- **Click settings**: `kind: 'noise'`, `wave: null`, `frequencyHz: 1500`, `durationMs: 14`, `gain: 0.15`
- **Source links**: https://en.wikipedia.org/wiki/BBC_Micro

Approved by user: 2026-12-06
