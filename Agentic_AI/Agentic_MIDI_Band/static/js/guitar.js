import { pitchToMidi } from "./theory.js";

// Plucked-string guitar: a Karplus-Strong string is rendered into an audio buffer once per note and patch
// (cached), then played back through a small amp chain. Clean is the string through a tone filter with a
// slightly detuned double; distorted drives the same string into a clipper and a speaker-cabinet filter.
const BUFFER_SECONDS = 1.6;
const FADE_OUT_SECONDS = 0.04;
const CLIP_DRIVE = 2.5;
const CLIP_BIAS = 0.3;

export const GUITAR_VOICES = {
  clean: { t60: 2.8, brightness: 0.6, pickPos: 0.22 },
  distorted: { t60: 3.6, brightness: 0.85, pickPos: 0.12 },
};

function mulberry32(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Returns Float32Array samples of a plucked string at `hz`. `t60` is the time (s) for the string to fall 60 dB,
// `brightness` (0..1) opens the pick's noise burst, `pickPos` (0..0.5) is where along the string it is plucked.
export function renderPluck(sampleRate, hz, { seconds = BUFFER_SECONDS, t60, brightness, pickPos, seed = 1 }) {
  const frequency = Math.min(hz, sampleRate / 8);
  const delay = sampleRate / frequency - 0.5;
  const total = Math.ceil(seconds * sampleRate);
  const out = new Float32Array(total);
  const burst = Math.ceil(delay) + 2;
  const rand = mulberry32(seed);

  let smoothed = 0;
  let mean = 0;
  for (let i = 0; i < burst; i += 1) {
    smoothed += brightness * (rand() * 2 - 1 - smoothed);
    out[i] = smoothed;
    mean += smoothed;
  }
  mean /= burst;
  const pickLag = Math.max(1, Math.round(pickPos * delay));
  const excitation = new Float32Array(burst);
  for (let i = 0; i < burst; i += 1) excitation[i] = out[i] - mean - (i >= pickLag ? out[i - pickLag] - mean : 0);
  out.set(excitation);

  const loopGain = Math.pow(10, -3 / (frequency * t60));
  for (let i = burst; i < total; i += 1) {
    const pos = i - delay;
    const i0 = Math.floor(pos);
    const frac = pos - i0;
    const near = out[i0] * (1 - frac) + out[i0 + 1] * frac;
    const far = out[i0 - 1] * (1 - frac) + out[i0] * frac;
    out[i] = loopGain * 0.5 * (near + far);
  }

  let peak = 0;
  for (let i = 0; i < total; i += 1) peak = Math.max(peak, Math.abs(out[i]));
  const fadeStart = total - Math.floor(FADE_OUT_SECONDS * sampleRate);
  const scale = peak > 0 ? 1 / peak : 1;
  for (let i = 0; i < total; i += 1) {
    const fade = i >= fadeStart ? (total - i) / (total - fadeStart) : 1;
    out[i] *= scale * fade;
  }
  return out;
}

function makeClipCurve() {
  const curve = new Float32Array(2048);
  const bias = Math.tanh(CLIP_BIAS);
  let peak = 0;
  for (let i = 0; i < curve.length; i += 1) {
    const x = (i * 2) / (curve.length - 1) - 1;
    curve[i] = Math.tanh(CLIP_DRIVE * x + CLIP_BIAS) - bias;
    peak = Math.max(peak, Math.abs(curve[i]));
  }
  for (let i = 0; i < curve.length; i += 1) curve[i] /= peak;
  return curve;
}

export function createGuitarVoice(ctx) {
  const buffers = new Map();
  const clipCurve = makeClipCurve();

  function bufferFor(patch, midi) {
    const key = `${patch}:${midi}`;
    let buffer = buffers.get(key);
    if (!buffer) {
      const hz = 440 * Math.pow(2, (midi - 69) / 12);
      const samples = renderPluck(ctx.sampleRate, hz, { ...GUITAR_VOICES[patch], seed: midi * 7919 + (patch === "clean" ? 1 : 2) });
      buffer = ctx.createBuffer(1, samples.length, ctx.sampleRate);
      buffer.getChannelData(0).set(samples);
      buffers.set(key, buffer);
    }
    return buffer;
  }

  function play(dest, evt, time, stepSec, patch) {
    const midi = pitchToMidi(evt.note);
    if (midi === null) return;
    const distorted = patch === "distorted";
    const vel = Math.min(1, Math.max(0.1, evt.vel));
    const durSec = Math.max(0.08, evt.dur * stepSec * 0.95);
    const releaseSec = distorted ? 0.07 : 0.09;
    const stopAt = time + durSec + releaseSec + 0.02;
    const buffer = bufferFor(patch, midi);

    const amp = ctx.createGain();
    const level = distorted ? 0.11 * (0.6 + 0.4 * vel) : 0.6 * vel;
    amp.gain.setValueAtTime(level, time);
    amp.gain.setValueAtTime(level, time + durSec);
    amp.gain.linearRampToValueAtTime(0.0001, time + durSec + releaseSec);
    amp.connect(dest);

    let input;
    if (distorted) {
      const drive = ctx.createGain();
      drive.gain.setValueAtTime(4 + 6 * vel, time);
      const clipper = ctx.createWaveShaper();
      clipper.curve = clipCurve;
      clipper.oversample = "4x";
      const lowCut = ctx.createBiquadFilter();
      lowCut.type = "highpass";
      lowCut.frequency.setValueAtTime(110, time);
      const cabinet = ctx.createBiquadFilter();
      cabinet.type = "lowpass";
      cabinet.frequency.setValueAtTime(3400, time);
      cabinet.Q.setValueAtTime(0.9, time);
      drive.connect(clipper);
      clipper.connect(lowCut);
      lowCut.connect(cabinet);
      cabinet.connect(amp);
      input = drive;
    } else {
      const tone = ctx.createBiquadFilter();
      tone.type = "lowpass";
      tone.frequency.setValueAtTime(3600, time);
      tone.Q.setValueAtTime(0.6, time);
      tone.connect(amp);
      input = tone;
    }

    const voices = distorted ? [[1, 1]] : [[1, 1], [1.0035, 0.45]];
    const vibratoCents = distorted ? 16 : 8;
    for (const [rate, gainAmount] of voices) {
      const src = ctx.createBufferSource();
      src.buffer = buffer;
      src.playbackRate.setValueAtTime(rate, time);
      const srcGain = ctx.createGain();
      srcGain.gain.setValueAtTime(gainAmount, time);
      src.connect(srcGain);
      srcGain.connect(input);
      if (durSec > 0.45) {
        // Lead-guitar vibrato that fades in on held notes.
        const lfo = ctx.createOscillator();
        const depth = ctx.createGain();
        lfo.frequency.setValueAtTime(5.5, time);
        depth.gain.setValueAtTime(0, time);
        depth.gain.linearRampToValueAtTime(0, time + 0.3);
        depth.gain.linearRampToValueAtTime(vibratoCents, time + 0.7);
        lfo.connect(depth);
        depth.connect(src.detune);
        lfo.start(time);
        lfo.stop(stopAt);
      }
      src.start(time);
      src.stop(stopAt);
    }
  }

  return { play };
}
