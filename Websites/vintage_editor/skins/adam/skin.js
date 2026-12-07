export default {
  id: 'adam',
  name: 'Coleco Adam',
  columns: 31,
  uppercase: false,
  cursor: { shape: 'underline', blinkMs: 350, label: null },
  boot: {
    durationMs: 2000,
    image: null,
    lines: [
      { text: 'SMARTWRITER', atMs: 0 },
      { text: 'TYPEWRITER MODE', atMs: 800 }
    ]
  },
  click: { kind: 'noise', wave: null, frequencyHz: 1600, durationMs: 16, gain: 0.16 }
};
