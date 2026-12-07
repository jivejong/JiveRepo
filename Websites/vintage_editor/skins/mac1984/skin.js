export default {
  id: 'mac1984',
  name: 'Macintosh (1984)',
  columns: null,
  uppercase: false,
  cursor: { shape: 'bar', blinkMs: 500, label: null },
  boot: {
    durationMs: 2200,
    image: 'boot.svg',
    lines: [
      { text: 'Welcome to Macintosh.', atMs: 0 }
    ]
  },
  click: { kind: 'noise', wave: null, frequencyHz: 1300, durationMs: 14, gain: 0.14 }
};
