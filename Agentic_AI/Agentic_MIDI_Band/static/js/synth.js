import { createGuitarVoice } from "./guitar.js";

const GAIN_RAMP_SEC = 0.015;
const DEFAULT_MASTER_VOLUME = 0.85;
export const INSTRUMENTS = ["drums", "bass", "keys", "guitar", "cowbell"];
export const PATCH_CHOICES = {
  drums: ["808", "acoustic"],
  bass: ["electric", "synth"],
  guitar: ["clean", "distorted"],
  keys: ["piano", "organ", "synth"],
};
export const DEFAULT_PATCHES = { drums: "808", bass: "synth", guitar: "clean", keys: "synth" };
const SEMITONES = {
  C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11,
};

export const STARTER_GROOVE = {
  target_cycle: 1,
  bpm: 112,
  key: "A minor",
  chords: ["Am7", "Fmaj7", "Dm7", "E7"],
  user_request: "",
  tracks: {
    drums: {
      bars: [
        { kick: [0, 6, 8], snare: [4, 12], hat: [0, 2, 4, 6, 8, 10, 12, 14], perc: [15] },
        { kick: [0, 6, 8, 14], snare: [4, 12], hat: [0, 2, 4, 6, 8, 10, 12, 14], perc: [10] },
        { kick: [0, 6, 8], snare: [4, 12], hat: [0, 2, 4, 6, 8, 10, 12, 14], perc: [7, 15] },
        { kick: [0, 6, 8, 10], snare: [4, 12, 14, 15], hat: [0, 2, 4, 6, 8, 10, 12], perc: [3, 11, 13] },
      ],
    },
    bass: {
      bars: [
        [
          { step: 0, note: "A2", vel: 0.9, dur: 4 },
          { step: 6, note: "A2", vel: 0.75, dur: 2 },
          { step: 8, note: "C3", vel: 0.85, dur: 4 },
          { step: 14, note: "E2", vel: 0.7, dur: 2 },
        ],
        [
          { step: 0, note: "F2", vel: 0.9, dur: 4 },
          { step: 6, note: "F2", vel: 0.75, dur: 2 },
          { step: 8, note: "A2", vel: 0.85, dur: 4 },
          { step: 14, note: "C3", vel: 0.75, dur: 2 },
        ],
        [
          { step: 0, note: "D2", vel: 0.9, dur: 4 },
          { step: 6, note: "D2", vel: 0.75, dur: 2 },
          { step: 8, note: "F2", vel: 0.85, dur: 4 },
          { step: 14, note: "A2", vel: 0.75, dur: 2 },
        ],
        [
          { step: 0, note: "E2", vel: 0.9, dur: 4 },
          { step: 6, note: "E2", vel: 0.8, dur: 2 },
          { step: 8, note: "G#2", vel: 0.85, dur: 2 },
          { step: 10, note: "B2", vel: 0.85, dur: 2 },
          { step: 14, note: "E3", vel: 0.8, dur: 2 },
        ],
      ],
    },
    keys: {
      style: "stabs",
      bars: [
        [
          { step: 0, notes: ["A3", "C4", "E4", "G4"], vel: 0.72, dur: 3 },
          { step: 10, notes: ["A3", "C4", "E4", "G4"], vel: 0.62, dur: 2 },
        ],
        [
          { step: 0, notes: ["F3", "A3", "C4", "E4"], vel: 0.72, dur: 3 },
          { step: 10, notes: ["F3", "A3", "C4", "E4"], vel: 0.62, dur: 2 },
        ],
        [
          { step: 0, notes: ["D3", "F3", "A3", "C4"], vel: 0.72, dur: 3 },
          { step: 10, notes: ["D3", "F3", "A3", "C4"], vel: 0.62, dur: 2 },
        ],
        [
          { step: 0, notes: ["E3", "G#3", "B3", "D4"], vel: 0.74, dur: 3 },
          { step: 8, notes: ["E3", "G#3", "B3", "D4"], vel: 0.68, dur: 3 },
        ],
      ],
    },
    guitar: {
      bars: [
        [
          { step: 0, note: "A4", vel: 0.8, dur: 3 },
          { step: 4, note: "C5", vel: 0.7, dur: 2 },
          { step: 6, note: "E5", vel: 0.75, dur: 2 },
          { step: 8, note: "D5", vel: 0.8, dur: 4 },
          { step: 14, note: "C5", vel: 0.65, dur: 2 },
        ],
        [
          { step: 0, note: "C5", vel: 0.8, dur: 3 },
          { step: 4, note: "A4", vel: 0.7, dur: 2 },
          { step: 6, note: "C5", vel: 0.7, dur: 2 },
          { step: 8, note: "F5", vel: 0.8, dur: 4 },
          { step: 14, note: "E5", vel: 0.65, dur: 2 },
        ],
        [
          { step: 0, note: "D5", vel: 0.8, dur: 3 },
          { step: 4, note: "F5", vel: 0.7, dur: 2 },
          { step: 6, note: "E5", vel: 0.7, dur: 2 },
          { step: 8, note: "D5", vel: 0.8, dur: 4 },
          { step: 14, note: "A4", vel: 0.65, dur: 2 },
        ],
        [
          { step: 0, note: "E5", vel: 0.85, dur: 3 },
          { step: 4, note: "G#4", vel: 0.7, dur: 2 },
          { step: 6, note: "B4", vel: 0.75, dur: 2 },
          { step: 8, note: "E5", vel: 0.85, dur: 6 },
        ],
      ],
    },
  },
};

function pitchToHz(pitch) {
  const match = /^([A-G])(#|b)?([1-7])$/.exec(pitch);
  if (!match) return null;
  const [, letter, accidental, octaveStr] = match;
  let semi = SEMITONES[letter];
  if (accidental === "#") semi += 1;
  if (accidental === "b") semi -= 1;
  const midi = (Number(octaveStr) + 1) * 12 + semi;
  return 440 * Math.pow(2, (midi - 69) / 12);
}

function buildNoiseBuffer(ctx) {
  const buffer = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
  const samples = buffer.getChannelData(0);
  for (let i = 0; i < samples.length; i += 1) {
    samples[i] = Math.random() * 2 - 1;
  }
  return buffer;
}

function triggerKick(ctx, dest, time) {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = "sine";
  osc.frequency.setValueAtTime(140, time);
  osc.frequency.exponentialRampToValueAtTime(42, time + 0.14);
  gain.gain.setValueAtTime(0.95, time);
  gain.gain.exponentialRampToValueAtTime(0.001, time + 0.28);
  osc.connect(gain);
  gain.connect(dest);
  osc.start(time);
  osc.stop(time + 0.3);
}

function triggerSnare(ctx, dest, noiseBuffer, time) {
  const noise = ctx.createBufferSource();
  noise.buffer = noiseBuffer;
  const filter = ctx.createBiquadFilter();
  filter.type = "highpass";
  filter.frequency.setValueAtTime(900, time);
  const nGain = ctx.createGain();
  nGain.gain.setValueAtTime(0.45, time);
  nGain.gain.exponentialRampToValueAtTime(0.001, time + 0.16);
  noise.connect(filter);
  filter.connect(nGain);
  nGain.connect(dest);
  noise.start(time);
  noise.stop(time + 0.17);

  const osc = ctx.createOscillator();
  const oGain = ctx.createGain();
  osc.type = "triangle";
  osc.frequency.setValueAtTime(190, time);
  osc.frequency.exponentialRampToValueAtTime(95, time + 0.08);
  oGain.gain.setValueAtTime(0.35, time);
  oGain.gain.exponentialRampToValueAtTime(0.001, time + 0.11);
  osc.connect(oGain);
  oGain.connect(dest);
  osc.start(time);
  osc.stop(time + 0.12);
}

function triggerHat(ctx, dest, noiseBuffer, time) {
  const noise = ctx.createBufferSource();
  noise.buffer = noiseBuffer;
  const filter = ctx.createBiquadFilter();
  filter.type = "highpass";
  filter.frequency.setValueAtTime(7000, time);
  const gain = ctx.createGain();
  gain.gain.setValueAtTime(0.22, time);
  gain.gain.exponentialRampToValueAtTime(0.001, time + 0.055);
  noise.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  noise.start(time);
  noise.stop(time + 0.06);
}

function triggerPerc(ctx, dest, time) {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = "triangle";
  osc.frequency.setValueAtTime(620, time);
  osc.frequency.exponentialRampToValueAtTime(340, time + 0.06);
  gain.gain.setValueAtTime(0.28, time);
  gain.gain.exponentialRampToValueAtTime(0.001, time + 0.08);
  osc.connect(gain);
  gain.connect(dest);
  osc.start(time);
  osc.stop(time + 0.09);
}

function triggerBass(ctx, dest, evt, time, stepSec) {
  const hz = pitchToHz(evt.note);
  if (!hz) return;
  const durSec = Math.max(0.05, evt.dur * stepSec * 0.92);
  const osc = ctx.createOscillator();
  const filter = ctx.createBiquadFilter();
  const gain = ctx.createGain();
  osc.type = "sawtooth";
  osc.frequency.setValueAtTime(hz, time);
  filter.type = "lowpass";
  filter.frequency.setValueAtTime(750, time);
  filter.frequency.exponentialRampToValueAtTime(220, time + durSec);
  const amp = 0.36 * Math.min(1, Math.max(0.1, evt.vel));
  gain.gain.setValueAtTime(0.001, time);
  gain.gain.linearRampToValueAtTime(amp, time + 0.01);
  gain.gain.exponentialRampToValueAtTime(0.001, time + durSec);
  osc.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  osc.start(time);
  osc.stop(time + durSec + 0.02);
}

function noiseBurst(ctx, noiseBuffer, time, dur) {
  const src = ctx.createBufferSource();
  src.buffer = noiseBuffer;
  src.start(time, Math.random() * Math.max(0, noiseBuffer.duration - dur - 0.05));
  src.stop(time + dur);
  return src;
}

function triggerAcousticKick(ctx, dest, noiseBuffer, time, vel) {
  const amp = 0.5 * vel * (0.8 + 0.2 * Math.random());
  const body = ctx.createOscillator();
  const bodyGain = ctx.createGain();
  body.type = "sine";
  body.frequency.setValueAtTime(125, time);
  body.frequency.exponentialRampToValueAtTime(52, time + 0.06);
  bodyGain.gain.setValueAtTime(amp, time);
  bodyGain.gain.exponentialRampToValueAtTime(0.001, time + 0.34);
  body.connect(bodyGain);
  bodyGain.connect(dest);
  body.start(time);
  body.stop(time + 0.36);

  const shell = ctx.createOscillator();
  const shellGain = ctx.createGain();
  shell.type = "sine";
  shell.frequency.setValueAtTime(62, time);
  shellGain.gain.setValueAtTime(amp * 0.5, time);
  shellGain.gain.exponentialRampToValueAtTime(0.001, time + 0.22);
  shell.connect(shellGain);
  shellGain.connect(dest);
  shell.start(time);
  shell.stop(time + 0.24);

  const click = noiseBurst(ctx, noiseBuffer, time, 0.02);
  const clickFilter = ctx.createBiquadFilter();
  const clickGain = ctx.createGain();
  clickFilter.type = "bandpass";
  clickFilter.frequency.setValueAtTime(3800, time);
  clickGain.gain.setValueAtTime(amp * 0.35, time);
  clickGain.gain.exponentialRampToValueAtTime(0.001, time + 0.015);
  click.connect(clickFilter);
  clickFilter.connect(clickGain);
  clickGain.connect(dest);
}

function triggerAcousticSnare(ctx, dest, noiseBuffer, time, vel) {
  const amp = 0.65 * vel * (0.85 + 0.15 * Math.random());
  const shell = ctx.createOscillator();
  const shellGain = ctx.createGain();
  shell.type = "triangle";
  shell.frequency.setValueAtTime(195, time);
  shell.frequency.exponentialRampToValueAtTime(168, time + 0.07);
  shellGain.gain.setValueAtTime(amp * 0.5, time);
  shellGain.gain.exponentialRampToValueAtTime(0.001, time + 0.14);
  shell.connect(shellGain);
  shellGain.connect(dest);
  shell.start(time);
  shell.stop(time + 0.16);

  const ring = ctx.createOscillator();
  const ringGain = ctx.createGain();
  ring.type = "sine";
  ring.frequency.setValueAtTime(330, time);
  ringGain.gain.setValueAtTime(amp * 0.16, time);
  ringGain.gain.exponentialRampToValueAtTime(0.001, time + 0.08);
  ring.connect(ringGain);
  ringGain.connect(dest);
  ring.start(time);
  ring.stop(time + 0.1);

  const wires = noiseBurst(ctx, noiseBuffer, time, 0.28);
  const wireFilter = ctx.createBiquadFilter();
  const wireGain = ctx.createGain();
  wireFilter.type = "highpass";
  wireFilter.frequency.setValueAtTime(1700, time);
  wireGain.gain.setValueAtTime(0.001, time);
  wireGain.gain.linearRampToValueAtTime(amp * 0.6, time + 0.002);
  wireGain.gain.exponentialRampToValueAtTime(0.001, time + 0.26);
  wires.connect(wireFilter);
  wireFilter.connect(wireGain);
  wireGain.connect(dest);
}

function triggerAcousticHat(ctx, dest, noiseBuffer, time, vel) {
  const amp = 0.7 * (0.45 + 0.55 * vel) * (0.9 + 0.1 * Math.random());
  const src = noiseBurst(ctx, noiseBuffer, time, 0.1);
  const high = ctx.createBiquadFilter();
  const shimmer = ctx.createBiquadFilter();
  const gain = ctx.createGain();
  high.type = "highpass";
  high.frequency.setValueAtTime(6000 + Math.random() * 800, time);
  shimmer.type = "bandpass";
  shimmer.frequency.setValueAtTime(9500, time);
  shimmer.Q.setValueAtTime(0.7, time);
  gain.gain.setValueAtTime(amp * 0.55, time);
  gain.gain.exponentialRampToValueAtTime(amp * 0.12, time + 0.02);
  gain.gain.exponentialRampToValueAtTime(0.001, time + 0.09);
  src.connect(high);
  high.connect(shimmer);
  shimmer.connect(gain);
  gain.connect(dest);
}

// The perc lane is a side-stick (rim click) on the acoustic kit.
function triggerAcousticPerc(ctx, dest, noiseBuffer, time, vel) {
  const amp = 0.8 * vel * (0.85 + 0.15 * Math.random());
  const stick = ctx.createOscillator();
  const stickGain = ctx.createGain();
  stick.type = "sine";
  stick.frequency.setValueAtTime(520, time);
  stick.frequency.exponentialRampToValueAtTime(470, time + 0.03);
  stickGain.gain.setValueAtTime(amp * 0.4, time);
  stickGain.gain.exponentialRampToValueAtTime(0.001, time + 0.045);
  stick.connect(stickGain);
  stickGain.connect(dest);
  stick.start(time);
  stick.stop(time + 0.05);

  const click = noiseBurst(ctx, noiseBuffer, time, 0.04);
  const clickFilter = ctx.createBiquadFilter();
  const clickGain = ctx.createGain();
  clickFilter.type = "bandpass";
  clickFilter.frequency.setValueAtTime(1900, time);
  clickFilter.Q.setValueAtTime(3, time);
  clickGain.gain.setValueAtTime(amp * 0.35, time);
  clickGain.gain.exponentialRampToValueAtTime(0.001, time + 0.035);
  click.connect(clickFilter);
  clickFilter.connect(clickGain);
  clickGain.connect(dest);
}

// Drum kits: every voice takes (ctx, dest, noiseBuffer, time, vel).
const KITS = {
  "808": {
    kick: (ctx, dest, _noise, time) => triggerKick(ctx, dest, time),
    snare: (ctx, dest, noise, time) => triggerSnare(ctx, dest, noise, time),
    hat: (ctx, dest, noise, time) => triggerHat(ctx, dest, noise, time),
    perc: (ctx, dest, _noise, time) => triggerPerc(ctx, dest, time),
  },
  acoustic: {
    kick: triggerAcousticKick,
    snare: triggerAcousticSnare,
    hat: triggerAcousticHat,
    perc: triggerAcousticPerc,
  },
};

function triggerCowbell(ctx, dest, time, vel) {
  const filter = ctx.createBiquadFilter();
  const gain = ctx.createGain();
  filter.type = "bandpass";
  filter.frequency.setValueAtTime(2640, time);
  filter.Q.setValueAtTime(0.8, time);
  const amp = 0.34 * Math.min(1, Math.max(0.1, vel));
  gain.gain.setValueAtTime(amp, time);
  gain.gain.exponentialRampToValueAtTime(amp * 0.25, time + 0.03);
  gain.gain.exponentialRampToValueAtTime(0.001, time + 0.32);
  filter.connect(gain);
  gain.connect(dest);
  for (const hz of [540, 800]) {
    const osc = ctx.createOscillator();
    osc.type = "square";
    osc.frequency.setValueAtTime(hz, time);
    osc.connect(filter);
    osc.start(time);
    osc.stop(time + 0.34);
  }
}

function triggerTom(ctx, dest, note, time) {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  const startHz = 90 + (note - 41) * 16;
  osc.type = "sine";
  osc.frequency.setValueAtTime(startHz, time);
  osc.frequency.exponentialRampToValueAtTime(startHz * 0.55, time + 0.18);
  gain.gain.setValueAtTime(0.7, time);
  gain.gain.exponentialRampToValueAtTime(0.001, time + 0.24);
  osc.connect(gain);
  gain.connect(dest);
  osc.start(time);
  osc.stop(time + 0.26);
}

// General MIDI drum note -> the synth's own drum voices (used by the .mid file player).
function triggerGmDrum(ctx, dest, noiseBuffer, note, vel, time, kit) {
  const hit = ctx.createGain();
  hit.gain.setValueAtTime(0.4 + 0.6 * Math.min(1, vel), time);
  hit.connect(dest);
  if (note === 35 || note === 36) kit.kick(ctx, hit, noiseBuffer, time, 1);
  else if (note === 37 || note === 38 || note === 39 || note === 40) kit.snare(ctx, hit, noiseBuffer, time, 1);
  else if ([41, 43, 45, 47, 48, 50].includes(note)) triggerTom(ctx, hit, note, time);
  else if (note === 56) triggerCowbell(ctx, hit, time, 1);
  else if (note >= 42 && note <= 59) kit.hat(ctx, hit, noiseBuffer, time, 0.8);
  else kit.perc(ctx, hit, noiseBuffer, time, 1);
}

function timbreForProgram(program) {
  if (program < 16) return { type: "triangle", cutoff: 3200, pluck: true, attack: 0.005 };
  if (program < 24) return { type: "square", cutoff: 2200, pluck: false, attack: 0.01 };
  if (program < 32) return { type: "sawtooth", cutoff: 2600, pluck: true, attack: 0.005 };
  if (program < 40) return { type: "sawtooth", cutoff: 700, pluck: true, attack: 0.008 };
  if (program < 56) return { type: "sawtooth", cutoff: 1800, pluck: false, attack: 0.08 };
  if (program < 80) return { type: "square", cutoff: 2400, pluck: false, attack: 0.02 };
  if (program < 88) return { type: "sawtooth", cutoff: 2800, pluck: false, attack: 0.01 };
  if (program < 96) return { type: "triangle", cutoff: 1500, pluck: false, attack: 0.1 };
  return { type: "triangle", cutoff: 3500, pluck: true, attack: 0.005 };
}

// General MIDI melodic note with a rough timbre per program family (used by the .mid file player).
function triggerGmNote(ctx, dest, program, note, vel, time, durSec) {
  const timbre = timbreForProgram(program);
  const hz = 440 * Math.pow(2, (note - 69) / 12);
  const holdSec = Math.max(0.05, durSec);
  const amp = 0.17 * Math.min(1, Math.max(0.08, vel));
  const osc = ctx.createOscillator();
  const filter = ctx.createBiquadFilter();
  const gain = ctx.createGain();
  osc.type = timbre.type;
  osc.frequency.setValueAtTime(hz, time);
  filter.type = "lowpass";
  filter.frequency.setValueAtTime(timbre.cutoff, time);
  gain.gain.setValueAtTime(0.001, time);
  gain.gain.linearRampToValueAtTime(amp, time + Math.min(timbre.attack, holdSec * 0.5));
  let endTime;
  if (timbre.pluck) {
    endTime = time + Math.min(1.0, holdSec + 0.05);
    gain.gain.exponentialRampToValueAtTime(0.001, endTime);
  } else {
    gain.gain.setValueAtTime(amp, time + holdSec);
    endTime = time + holdSec + 0.06;
    gain.gain.exponentialRampToValueAtTime(0.001, endTime);
  }
  osc.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  osc.start(time);
  osc.stop(endTime + 0.02);
}

function clampVel(vel) {
  return Math.min(1, Math.max(0.1, vel));
}

function triggerElectricBass(ctx, dest, evt, time, stepSec) {
  const hz = pitchToHz(evt.note);
  if (!hz) return;
  const durSec = Math.max(0.08, evt.dur * stepSec * 0.95);
  const amp = 0.24 * clampVel(evt.vel);
  const body = ctx.createOscillator();
  const bite = ctx.createOscillator();
  const biteGain = ctx.createGain();
  const filter = ctx.createBiquadFilter();
  const gain = ctx.createGain();
  body.type = "triangle";
  bite.type = "sawtooth";
  body.frequency.setValueAtTime(hz, time);
  bite.frequency.setValueAtTime(hz, time);
  biteGain.gain.setValueAtTime(0.3, time);
  filter.type = "lowpass";
  filter.frequency.setValueAtTime(1600, time);
  filter.frequency.exponentialRampToValueAtTime(380, time + Math.min(0.14, durSec));
  const settle = Math.min(0.12, durSec * 0.5);
  gain.gain.setValueAtTime(0.001, time);
  gain.gain.linearRampToValueAtTime(amp, time + 0.004);
  gain.gain.exponentialRampToValueAtTime(amp * 0.5, time + 0.004 + settle);
  gain.gain.exponentialRampToValueAtTime(0.001, time + durSec);
  body.connect(filter);
  bite.connect(biteGain);
  biteGain.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  body.start(time);
  bite.start(time);
  body.stop(time + durSec + 0.02);
  bite.stop(time + durSec + 0.02);
}

function triggerKeysNote(ctx, dest, hz, style, patch, amp, startTime, durSec) {
  if (patch === "organ" || patch === "piano") {
    triggerKeysPatchNote(ctx, dest, hz, patch, amp, startTime, durSec);
    return;
  }
  const osc = ctx.createOscillator();
  const filter = ctx.createBiquadFilter();
  const gain = ctx.createGain();
  osc.type = style === "pad" ? "triangle" : "square";
  osc.frequency.setValueAtTime(hz, startTime);
  filter.type = "lowpass";
  filter.frequency.setValueAtTime(style === "pad" ? 1300 : 2100, startTime);
  const attack = style === "pad" ? Math.min(0.12, durSec * 0.3) : 0.012;
  gain.gain.setValueAtTime(0.001, startTime);
  gain.gain.linearRampToValueAtTime(amp, startTime + attack);
  gain.gain.exponentialRampToValueAtTime(0.001, startTime + durSec);
  osc.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  osc.start(startTime);
  osc.stop(startTime + durSec + 0.02);
}

// Piano: struck partials that decay on their own. Organ: drawbar sines held for the whole note.
function triggerKeysPatchNote(ctx, dest, hz, patch, amp, startTime, durSec) {
  const organ = patch === "organ";
  const partials = organ
    ? [[1, 1], [2, 0.55], [3, 0.3], [4, 0.15]]
    : [[1, 1], [2, 0.35], [3, 0.12]];
  const filter = ctx.createBiquadFilter();
  const gain = ctx.createGain();
  filter.type = "lowpass";
  filter.frequency.setValueAtTime(organ ? 5000 : 4200, startTime);
  let endTime;
  gain.gain.setValueAtTime(0.001, startTime);
  if (organ) {
    const level = amp * 0.6;
    gain.gain.linearRampToValueAtTime(level, startTime + 0.012);
    gain.gain.setValueAtTime(level, startTime + durSec);
    endTime = startTime + durSec + 0.06;
    gain.gain.exponentialRampToValueAtTime(0.001, endTime);
  } else {
    filter.frequency.exponentialRampToValueAtTime(1500, startTime + 0.6);
    gain.gain.linearRampToValueAtTime(amp * 1.1, startTime + 0.003);
    endTime = startTime + Math.min(2.0, Math.max(0.45, durSec * 1.3));
    gain.gain.exponentialRampToValueAtTime(0.001, endTime);
  }
  filter.connect(gain);
  gain.connect(dest);
  partials.forEach(([mult, level], idx) => {
    const osc = ctx.createOscillator();
    const oscGain = ctx.createGain();
    osc.type = !organ && idx === 0 ? "triangle" : "sine";
    osc.frequency.setValueAtTime(hz * mult, startTime);
    oscGain.gain.setValueAtTime(level, startTime);
    osc.connect(oscGain);
    oscGain.connect(filter);
    osc.start(startTime);
    osc.stop(endTime + 0.02);
  });
}

function triggerKeys(ctx, dest, evt, style, patch, time, stepSec) {
  const notes = evt.notes || [];
  if (notes.length === 0) return;
  const durSec = Math.max(0.06, evt.dur * stepSec * 0.92);
  const amp = (0.24 / Math.sqrt(notes.length)) * Math.min(1, Math.max(0.1, evt.vel));
  const arpStep = style === "arp" ? Math.min(0.075, durSec / notes.length) : 0;
  for (let i = 0; i < notes.length; i += 1) {
    const hz = pitchToHz(notes[i]);
    if (!hz) continue;
    triggerKeysNote(ctx, dest, hz, style, patch, amp, time + i * arpStep, durSec);
  }
}

function createMixerGraph(ctx, muted, volumes, masterVolume) {
  const masterGain = ctx.createGain();
  masterGain.gain.setValueAtTime(masterVolume, ctx.currentTime);
  // Safety limiter: four instruments plus a full kit can stack past 0 dBFS on a downbeat.
  const limiter = ctx.createDynamicsCompressor();
  limiter.threshold.setValueAtTime(-8, ctx.currentTime);
  limiter.knee.setValueAtTime(6, ctx.currentTime);
  limiter.ratio.setValueAtTime(14, ctx.currentTime);
  limiter.attack.setValueAtTime(0.003, ctx.currentTime);
  limiter.release.setValueAtTime(0.12, ctx.currentTime);
  masterGain.connect(limiter);
  limiter.connect(ctx.destination);

  const channelGains = {};
  for (const instrument of INSTRUMENTS) {
    const gain = ctx.createGain();
    gain.gain.setValueAtTime(muted[instrument] ? 0 : volumes[instrument], ctx.currentTime);
    gain.connect(masterGain);
    channelGains[instrument] = gain;
  }
  return { masterGain, channelGains };
}

function rampGain(ctx, gainNode, target) {
  if (!ctx || !gainNode) return;
  const now = ctx.currentTime;
  gainNode.gain.cancelScheduledValues(now);
  gainNode.gain.setValueAtTime(gainNode.gain.value, now);
  gainNode.gain.linearRampToValueAtTime(target, now + GAIN_RAMP_SEC);
}

export function createSynth() {
  let ctx = null;
  let masterGain = null;
  let channelGains = null;
  let noiseBuffer = null;
  const muted = Object.fromEntries(INSTRUMENTS.map((name) => [name, false]));
  const volumes = Object.fromEntries(INSTRUMENTS.map((name) => [name, 1]));
  const patches = { ...DEFAULT_PATCHES };
  let guitarVoice = null;
  let masterVolume = DEFAULT_MASTER_VOLUME;

  async function ensureContext() {
    if (!ctx) {
      const AudioCtx = globalThis.AudioContext || globalThis.webkitAudioContext;
      ctx = new AudioCtx();
      ({ masterGain, channelGains } = createMixerGraph(ctx, muted, volumes, masterVolume));
      guitarVoice = createGuitarVoice(ctx);
      noiseBuffer = buildNoiseBuffer(ctx);
    }
    if (ctx.state === "suspended") {
      await ctx.resume();
    }
    return ctx;
  }

  function setInstrumentMute(instrument, isMuted) {
    if (!(instrument in muted)) return false;
    muted[instrument] = Boolean(isMuted);
    rampGain(ctx, channelGains?.[instrument], muted[instrument] ? 0 : volumes[instrument]);
    return muted[instrument];
  }

  function setInstrumentVolume(instrument, level0to1) {
    const parsed = Number(level0to1);
    if (!(instrument in volumes) || !Number.isFinite(parsed)) return null;
    volumes[instrument] = Math.min(1, Math.max(0, parsed));
    rampGain(ctx, channelGains?.[instrument], muted[instrument] ? 0 : volumes[instrument]);
    return volumes[instrument];
  }

  function setPatch(instrument, patch) {
    if (!PATCH_CHOICES[instrument]?.includes(patch)) return false;
    patches[instrument] = patch;
    return true;
  }

  function isInstrumentMuted(instrument) {
    return Boolean(muted[instrument]);
  }

  function setMasterVolume(level0to1) {
    const parsed = Number(level0to1);
    if (!Number.isFinite(parsed)) return masterVolume;
    masterVolume = Math.min(1, Math.max(0, parsed));
    rampGain(ctx, masterGain, masterVolume);
    return masterVolume;
  }

  function scheduleStep(phrase, barIdx, stepIdx, audioTime, stepSec, { cowbellVel = 0 } = {}) {
    if (!ctx || !channelGains) return;
    if (cowbellVel > 0) triggerCowbell(ctx, channelGains.cowbell, audioTime, cowbellVel);
    const drumBar = phrase.tracks.drums.bars[barIdx];
    if (drumBar) {
      const kit = KITS[patches.drums];
      const out = channelGains.drums;
      if (drumBar.kick.includes(stepIdx)) kit.kick(ctx, out, noiseBuffer, audioTime, 1);
      if (drumBar.snare.includes(stepIdx)) kit.snare(ctx, out, noiseBuffer, audioTime, 1);
      if (drumBar.hat.includes(stepIdx)) kit.hat(ctx, out, noiseBuffer, audioTime, stepIdx % 4 === 0 ? 1 : 0.65);
      if (drumBar.perc.includes(stepIdx)) kit.perc(ctx, out, noiseBuffer, audioTime, 1);
    }
    const triggerBassVoice = patches.bass === "electric" ? triggerElectricBass : triggerBass;
    const bassBar = phrase.tracks.bass.bars[barIdx] || [];
    for (const evt of bassBar) {
      if (evt.step === stepIdx) triggerBassVoice(ctx, channelGains.bass, evt, audioTime, stepSec);
    }
    const keysBar = phrase.tracks.keys.bars[barIdx] || [];
    for (const evt of keysBar) {
      if (evt.step === stepIdx) {
        triggerKeys(ctx, channelGains.keys, evt, phrase.tracks.keys.style, patches.keys, audioTime, stepSec);
      }
    }
    const guitarBar = phrase.tracks.guitar?.bars[barIdx] || [];
    for (const evt of guitarBar) {
      if (evt.step === stepIdx) {
        guitarVoice.play(channelGains.guitar, evt, audioTime, stepSec, patches.guitar);
      }
    }
  }

  // Separate output bus for playing a whole .mid file; release() fades it out and detaches it.
  function createAuxBus() {
    const input = ctx.createGain();
    input.gain.setValueAtTime(0.8, ctx.currentTime);
    const limiter = ctx.createDynamicsCompressor();
    input.connect(limiter);
    limiter.connect(masterGain);
    return {
      input,
      release() {
        const now = ctx.currentTime;
        input.gain.cancelScheduledValues(now);
        input.gain.setValueAtTime(input.gain.value, now);
        input.gain.linearRampToValueAtTime(0, now + GAIN_RAMP_SEC * 2);
        globalThis.setTimeout(() => {
          input.disconnect();
          limiter.disconnect();
        }, 100);
      },
    };
  }

  function playGmNote(bus, { channel, program, note, vel, time, durSec }) {
    if (!ctx) return;
    if (channel === 9) triggerGmDrum(ctx, bus.input, noiseBuffer, note, vel, time, KITS[patches.drums]);
    else triggerGmNote(ctx, bus.input, program, note, vel, time, durSec);
  }

  return {
    ensureContext,
    getContext: () => ctx,
    createAuxBus,
    playGmNote,
    setInstrumentMute,
    isInstrumentMuted,
    setInstrumentVolume,
    setPatch,
    getPatch: (instrument) => patches[instrument],
    setMasterVolume,
    scheduleStep,
  };
}
