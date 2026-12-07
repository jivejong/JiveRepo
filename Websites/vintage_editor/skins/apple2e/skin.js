export default {
  id: 'apple2e',
  name: 'Apple IIe',
  columns: 40,
  uppercase: true,
  cursor: { shape: 'block', blinkMs: 350, label: null },
  boot: {
    durationMs: 2000,
    image: null,
    lines: [
      { text: 'APPLE //e', atMs: 0 },
      { text: ']PR#0', atMs: 700 },
      { text: ']', atMs: 1200 }
    ]
  },
  click: { kind: 'noise', wave: null, frequencyHz: 1400, durationMs: 15, gain: 0.15 }
};
