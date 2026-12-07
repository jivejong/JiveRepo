export default {
  id: 'vic20',
  name: 'Commodore VIC-20',
  columns: 22,
  uppercase: true,
  cursor: { shape: 'block', blinkMs: 333, label: null },
  boot: {
    durationMs: 2000,
    image: null,
    lines: [
      { text: '**** CBM BASIC V2 ****', atMs: 0 },
      { text: '3583 BYTES FREE', atMs: 600 },
      { text: 'READY.', atMs: 1200 }
    ]
  },
  click: { kind: 'tone', wave: 'triangle', frequencyHz: 580, durationMs: 14, gain: 0.14 }
};
