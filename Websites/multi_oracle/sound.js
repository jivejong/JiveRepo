// Every sound is synthesized with Web Audio, so there are no audio files.

let audio = null;
let enabled = false;

// Call from a click or key press: browsers only start audio after one.
export function setSound(on) {
  enabled = on;
  if (!on) return;
  audio ??= new AudioContext();
  audio.resume();
}

function note(frequency, delay, length, wave) {
  const start = audio.currentTime + delay;
  const oscillator = new OscillatorNode(audio, { type: wave, frequency });
  const gain = new GainNode(audio, { gain: 0 });
  gain.gain.setValueAtTime(0.08, start);
  gain.gain.exponentialRampToValueAtTime(0.001, start + length);
  oscillator.connect(gain).connect(audio.destination);
  oscillator.start(start);
  oscillator.stop(start + length);
}

export function playCasting() {
  if (!enabled) return;
  for (let i = 0; i < 8; i++) note(220 + (i % 4) * 90 + i * 20, i * 0.1, 0.14, "triangle");
}

export function playReveal({ wave, notes }) {
  if (!enabled) return;
  notes.forEach((frequency, i) => note(frequency, i * 0.13, 0.7, wave));
}
