export default {
  id: 'ibm5150',
  name: 'IBM 5150',
  columns: 80,
  uppercase: false,
  cursor: { shape: 'underline', blinkMs: 320, label: null },
  boot: {
    durationMs: 2200,
    image: null,
    lines: [
      { text: 'IBM Personal Computer 64KB', atMs: 0 },
      { text: 'Checking RAM... 64KB OK', atMs: 650 },
      { text: 'The IBM Personal Computer DOS', atMs: 1300 },
      { text: 'A>_', atMs: 1750 }
    ]
  },
  click: {
    kind: 'noise',
    wave: null,
    frequencyHz: 1800,
    durationMs: 18,
    gain: 0.18
  }
};
