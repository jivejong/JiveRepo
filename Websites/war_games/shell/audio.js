const KEYPAD = '123456789*0#';
const ROW_HZ = [697, 770, 852, 941];
const COLUMN_HZ = [1209, 1336, 1477];

let context = null;
let master = null;
let noise = null;

const cues = {
  key: (now) => hiss(1800, now, 0.02, 0.3),
  tty: (now) => hiss(3200, now, 0.01, 0.12),
  dtmf: (now, digits) => {
    [...digits].forEach((digit, i) => {
      const key = KEYPAD.indexOf(digit);
      tone('sine', ROW_HZ[Math.floor(key / 3)], now + i * 0.15, 0.1, 0.15);
      tone('sine', COLUMN_HZ[key % 3], now + i * 0.15, 0.1, 0.15);
    });
  },
  handshake: (now) => {
    tone('sine', 2225, now, 1, 0.12);
    tone('sine', 1270, now + 1, 1, 0.12);
    hiss(1700, now + 2, 0.5, 0.2);
  },
  alarm: (now) => {
    for (let i = 0; i < 6; i += 1) tone('square', i % 2 ? 660 : 880, now + i * 0.2, 0.2, 0.08);
  },
  launch: (now) => {
    tone('sawtooth', 880, now, 2, 0.15).frequency.exponentialRampToValueAtTime(55, now + 2);
  },
};

// Browsers only start audio from a user gesture, and not from every key, so resume each time.
export function unlock() {
  if (!context) createContext();
  context.resume();
}

export function setMuted(muted) {
  master.gain.value = muted ? 0 : 1;
}

export function play(cue) {
  // Text can print before the first gesture has unlocked sound.
  if (!context) return;
  const [name, argument] = cue.split(':');
  cues[name](context.currentTime, argument);
}

function createContext() {
  context = new AudioContext();
  master = context.createGain();
  master.connect(context.destination);
  noise = context.createBuffer(1, context.sampleRate, context.sampleRate);
  const samples = noise.getChannelData(0);
  for (let i = 0; i < samples.length; i += 1) samples[i] = Math.random() * 2 - 1;
}

function volume(level) {
  const gain = context.createGain();
  gain.gain.value = level;
  gain.connect(master);
  return gain;
}

function tone(shape, frequency, start, duration, level) {
  const oscillator = context.createOscillator();
  oscillator.type = shape;
  oscillator.frequency.setValueAtTime(frequency, start);
  oscillator.connect(volume(level));
  oscillator.start(start);
  oscillator.stop(start + duration);
  return oscillator;
}

function hiss(frequency, start, duration, level) {
  const source = context.createBufferSource();
  source.buffer = noise;
  const filter = context.createBiquadFilter();
  filter.type = 'bandpass';
  filter.frequency.value = frequency;
  source.connect(filter).connect(volume(level));
  source.start(start);
  source.stop(start + duration);
}
