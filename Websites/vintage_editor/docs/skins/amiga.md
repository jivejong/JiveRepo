# Commodore Amiga (Workbench 1.3) Reference Sheet

- **Screen color**: `#0055aa` (Workbench 1.3 blue; ref: https://en.wikipedia.org/wiki/AmigaOS_1.x)
- **Text color**: `#ffffff` (white)
- **Border color**: `#ffffff` (Workbench window frame)
- **Cursor color**: `#ff8800` (Workbench orange block)
- **Font**: `TopazDouble` (from `docs/skins/fonts.md`; ref: https://github.com/amigavision/TopazDouble)
- **Columns**: `80` (80-column Topaz CLI)
- **Uppercase display**: `false`
- **Cursor**: shape `block`, blinkMs `400`, label `null`
- **Bezel description**: Crisp Workbench 1.3 white/orange border framing the `#0055aa` CLI screen.
- **Boot text & timings** (total `2200` ms, `image: 'boot.svg'` original geometric floppy-check SVG):
  - `atMs: 0` — `AmigaDOS`
  - `atMs: 800` — `1> _`
- **Click settings**: `kind: 'tone'`, `wave: 'sine'`, `frequencyHz: 720`, `durationMs: 12`, `gain: 0.12`
- **Source links**: https://en.wikipedia.org/wiki/AmigaOS_1.x

Approved by user: 2026-12-06
