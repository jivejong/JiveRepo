export default {
  id: 'atari400',
  name: 'Atari 400',
  columns: 40,
  uppercase: true,
  cursor: { shape: 'block', blinkMs: 350, label: null },
  boot: {
    durationMs: 2000,
    image: null,
    lines: [
      { text: 'ATARI COMPUTER - MEMO PAD', atMs: 0 },
      { text: 'READY', atMs: 900 }
    ]
  },
  click: { kind: 'tone', wave: 'square', frequencyHz: 900, durationMs: 10, gain: 0.08 }
};
