export default {
  id: 'c64',
  name: 'Commodore 64',
  columns: 40,
  uppercase: true,
  cursor: { shape: 'block', blinkMs: 333, label: null },
  boot: {
    durationMs: 2000,
    image: null,
    lines: [
      { text: '    **** COMMODORE 64 BASIC V2 ****', atMs: 0 },
      { text: '', atMs: 0 },
      { text: ' 64K RAM SYSTEM  38911 BASIC BYTES FREE', atMs: 500 },
      { text: '', atMs: 500 },
      { text: 'READY.', atMs: 1200 }
    ]
  },
  click: {
    kind: 'tone',
    wave: 'triangle',
    frequencyHz: 620,
    durationMs: 14,
    gain: 0.14
  }
};
