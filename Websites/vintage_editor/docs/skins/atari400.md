# Atari 400 Reference Sheet

- **Screen color**: `#1f4b8e` (Atari OS Memo Pad blue; ref: https://en.wikipedia.org/wiki/Atari_8-bit_computers)
- **Text color**: `#c8dfff` (light blue-white)
- **Border color**: `#112b52` (dark blue overscan)
- **Cursor color**: `#c8dfff`
- **Font**: `AtariClassic` (from `docs/skins/fonts.md`; ref: https://github.com/a8bit/EightBit-Atari-Fonts)
- **Columns**: `40` (GRAPHICS 0, 40x24)
- **Uppercase display**: `true` (text-transform only, R-036)
- **Cursor**: shape `block`, blinkMs `350`, label `null`
- **Bezel description**: Dark blue overscan border framing the 40-column Atari Memo Pad screen.
- **Boot text & timings** (total `2000` ms, `image: null`):
  - `atMs: 0` — `ATARI COMPUTER - MEMO PAD`
  - `atMs: 900` — `READY`
- **Click settings**: `kind: 'tone'`, `wave: 'square'`, `frequencyHz: 900`, `durationMs: 10`, `gain: 0.08`
- **Source links**: https://en.wikipedia.org/wiki/Atari_8-bit_computers

Approved by user: 2026-12-06
