# Apple IIe Reference Sheet

- **Screen color**: `#0a120a` (dark phosphor CRT)
- **Text color**: `#33ff33` (Apple P31 green phosphor; ref: https://en.wikipedia.org/wiki/Apple_IIe)
- **Border color**: `#c8c2b0` (Apple IIe warm putty bezel)
- **Cursor color**: `#33ff33`
- **Font**: `Print Char 21` (from `docs/skins/fonts.md`; ref: https://www.kreativekorp.com/software/fonts/apple2/)
- **Columns**: `40` (40-column text mode)
- **Uppercase display**: `true` (text-transform only, R-036)
- **Cursor**: shape `block`, blinkMs `350`, label `null`
- **Bezel description**: Warm putty Apple IIe monitor bezel around a rounded dark green CRT screen.
- **Boot text & timings** (total `2000` ms, `image: null`):
  - `atMs: 0` — `APPLE //e`
  - `atMs: 700` — `]PR#0`
  - `atMs: 1200` — `]`
- **Click settings**: `kind: 'noise'`, `wave: null`, `frequencyHz: 1400`, `durationMs: 15`, `gain: 0.15`
- **Source links**: https://en.wikipedia.org/wiki/Apple_IIe

Approved by user: 2026-12-06
