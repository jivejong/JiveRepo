export default {
  id: 'amiga',
  name: 'Commodore Amiga',
  columns: 80,
  uppercase: false,
  cursor: { shape: 'block', blinkMs: 400, label: null },
  boot: {
    durationMs: 2200,
    image: 'boot.svg',
    lines: [
      { text: 'AmigaDOS', atMs: 0 },
      { text: '1> _', atMs: 800 }
    ]
  },
  click: { kind: 'tone', wave: 'sine', frequencyHz: 720, durationMs: 12, gain: 0.12 }
};
