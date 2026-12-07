export default {
  id: 'zx81',
  name: 'Sinclair ZX81',
  columns: 32,
  uppercase: true,
  cursor: { shape: 'block', blinkMs: 400, label: 'K' },
  boot: {
    durationMs: 1800,
    image: null,
    lines: [
      { text: 'SINCLAIR ZX81', atMs: 0 },
      { text: '1K RAM', atMs: 700 }
    ]
  },
  click: { kind: 'tone', wave: 'square', frequencyHz: 1100, durationMs: 8, gain: 0.06 }
};
