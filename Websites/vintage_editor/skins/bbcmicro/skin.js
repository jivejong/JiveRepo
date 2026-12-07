export default {
  id: 'bbcmicro',
  name: 'BBC Micro',
  columns: 40,
  uppercase: false,
  cursor: { shape: 'underline', blinkMs: 350, label: null },
  boot: {
    durationMs: 2000,
    image: null,
    lines: [
      { text: 'BBC Computer 32K', atMs: 0 },
      { text: 'Acorn DFS', atMs: 500 },
      { text: 'BASIC', atMs: 1000 },
      { text: '>', atMs: 1400 }
    ]
  },
  click: { kind: 'noise', wave: null, frequencyHz: 1500, durationMs: 14, gain: 0.15 }
};
