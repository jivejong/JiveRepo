export default {
  id: 'trs80coco',
  name: 'TRS-80 Color Computer',
  columns: 32,
  uppercase: true,
  cursor: { shape: 'block', blinkMs: 350, label: null },
  boot: {
    durationMs: 2000,
    image: null,
    lines: [
      { text: 'COLOR BASIC 1.0', atMs: 0 },
      { text: 'COPYRIGHT (C) 1980 TANDY', atMs: 600 },
      { text: 'OK', atMs: 1200 }
    ]
  },
  click: { kind: 'noise', wave: null, frequencyHz: 1200, durationMs: 14, gain: 0.14 }
};
