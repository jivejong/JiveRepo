export const suspects = [
  { n: 1, alias: 'The Archivist', identity: "Steve Jobs' open letter", room: 'memo' },
  { n: 2, alias: 'Vector Replicator', identity: 'Canvas / SVG / CSS3', room: 'gallery' },
  { n: 3, alias: 'Audio Specialist', identity: 'Web Audio API', room: 'booth' },
  { n: 4, alias: 'The Projectionist', identity: 'HTML5 video and YouTube', room: 'projection' },
  { n: 5, alias: 'Server Operator', identity: 'Zero-day patch popups', room: 'server' },
  { n: 6, alias: 'The Vault Keeper', identity: 'Adobe', room: 'vault' },
];

export const hints = {
  memo: 'Some evidence only plays with the plugin running. Find the quiet ones first.',
  projection: "Find the month the world's biggest video site made its HTML5 player the default.",
  server: 'Only the ✕ actually closes one. Every other button makes more.',
};

export const indictments = [
  { key: 'lockin', summary: "Flash is 100% proprietary, owned by one company; the web's future is open standards." },
  { key: 'touchscreens', summary: 'Flash was built for mice, not fingers; rollovers mean nothing on a touchscreen.' },
  { key: 'crashes', summary: 'Apple says Flash is the number one reason Macs crash.' },
  { key: 'battery', summary: 'Flash video decoded in software roughly halves battery life compared with hardware-decoded H.264.' },
];

export const letterUrl = 'https://web.archive.org/web/20100501010616/http://www.apple.com/hotnews/thoughts-on-flash/';

export const popupLines = [
  'A critical security patch is ready to install now.',
  'Plugin version out of date. Update immediately to continue.',
  'Security advisory: restart your browser after patching.',
  'Urgent vulnerability fix available for your web plugin.',
];

export const verdict = {
  heading: 'Final verdict: all six are responsible.',
  victimLine: "Born FutureSplash. Raised by Macromedia. Died in Adobe's care.",
};
