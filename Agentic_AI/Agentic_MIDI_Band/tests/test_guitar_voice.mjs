import test from "node:test";
import assert from "node:assert/strict";

import { GUITAR_VOICES, createGuitarVoice, renderPluck } from "../static/js/guitar.js";

const SR = 44100;

// Autocorrelation pitch estimate with parabolic refinement, searching +-12% around the expected period.
function estimatePeriod(samples, expectedPeriod) {
  const start = Math.floor(0.05 * SR);
  const len = 4096;
  const lo = Math.floor(expectedPeriod * 0.88);
  const hi = Math.ceil(expectedPeriod * 1.12);
  const r = (lag) => {
    let sum = 0;
    for (let i = 0; i < len; i += 1) sum += samples[start + i] * samples[start + i + lag];
    return sum;
  };
  let best = lo;
  let bestVal = -Infinity;
  for (let lag = lo; lag <= hi; lag += 1) {
    const v = r(lag);
    if (v > bestVal) {
      bestVal = v;
      best = lag;
    }
  }
  const a = r(best - 1);
  const b = r(best);
  const c = r(best + 1);
  return best + (0.5 * (a - c)) / (a - 2 * b + c);
}

function zeroCrossingRate(samples, fromSec, toSec) {
  const from = Math.floor(fromSec * SR);
  const to = Math.floor(toSec * SR);
  let crossings = 0;
  for (let i = from + 1; i < to; i += 1) if (samples[i - 1] < 0 !== samples[i] < 0) crossings += 1;
  return crossings / (to - from);
}

function rms(samples, fromSec, toSec) {
  const from = Math.floor(fromSec * SR);
  const to = Math.floor(toSec * SR);
  let sum = 0;
  for (let i = from; i < to; i += 1) sum += samples[i] * samples[i];
  return Math.sqrt(sum / (to - from));
}

for (const patch of Object.keys(GUITAR_VOICES)) {
  test(`renderPluck (${patch}) is in tune across the guitar range`, () => {
    for (const hz of [82.41, 164.81, 329.63, 659.26, 1318.51]) {
      const samples = renderPluck(SR, hz, { ...GUITAR_VOICES[patch], seed: 7 });
      const measured = SR / estimatePeriod(samples, SR / hz);
      const cents = 1200 * Math.log2(measured / hz);
      assert.ok(Math.abs(cents) < 12, `${hz} Hz measured ${measured.toFixed(2)} Hz (${cents.toFixed(1)} cents)`);
    }
  });

  test(`renderPluck (${patch}) rings, damps its highs, stays finite, and is deterministic`, () => {
    const a = renderPluck(SR, 220, { ...GUITAR_VOICES[patch], seed: 3 });
    const b = renderPluck(SR, 220, { ...GUITAR_VOICES[patch], seed: 3 });
    assert.deepEqual(a, b);
    assert.ok(a.every(Number.isFinite));
    assert.ok(a.every((v) => Math.abs(v) <= 1.0001), "normalised to +-1");
    assert.ok(Math.abs(a[a.length - 1]) < 1e-3, "faded out at the end");
    assert.ok(rms(a, 0.8, 1.0) > 0.005, "still ringing after 0.8 s");
    assert.ok(rms(a, 0.8, 1.0) < rms(a, 0.0, 0.2), "decays");
    assert.ok(zeroCrossingRate(a, 0.9, 1.1) < zeroCrossingRate(a, 0.0, 0.05), "the pick's bright attack mellows as the string rings");
  });
}

test("distorted strings sustain longer than clean ones", () => {
  const clean = renderPluck(SR, 220, { ...GUITAR_VOICES.clean, seed: 5 });
  const dist = renderPluck(SR, 220, { ...GUITAR_VOICES.distorted, seed: 5 });
  assert.ok(rms(dist, 1.0, 1.4) / rms(dist, 0, 0.2) > rms(clean, 1.0, 1.4) / rms(clean, 0, 0.2));
});

test("guitar voice caches one buffer per note and patch, and builds the amp chain", () => {
  let buffersMade = 0;
  const made = [];
  const param = () => ({ setValueAtTime() {}, linearRampToValueAtTime() {}, exponentialRampToValueAtTime() {} });
  const node = (kind) => {
    made.push(kind);
    return { connect() {}, start() {}, stop() {}, gain: param(), frequency: param(), Q: param(), detune: param(), playbackRate: param() };
  };
  const ctx = {
    sampleRate: 8000,
    createBuffer: (_c, n) => {
      buffersMade += 1;
      const data = new Float32Array(n);
      return { getChannelData: () => data };
    },
    createGain: () => node("gain"),
    createBufferSource: () => node("src"),
    createBiquadFilter: () => node("filter"),
    createWaveShaper: () => node("shaper"),
    createOscillator: () => node("osc"),
  };
  const voice = createGuitarVoice(ctx);
  const dest = { connect() {} };
  const evt = { note: "A4", vel: 0.8, dur: 2 };
  voice.play(dest, evt, 0, 0.125, "clean");
  voice.play(dest, evt, 1, 0.125, "clean");
  assert.equal(buffersMade, 1, "same note + patch reuses its buffer");
  assert.ok(!made.includes("shaper"), "clean has no clipper");
  voice.play(dest, evt, 2, 0.125, "distorted");
  assert.equal(buffersMade, 2);
  assert.ok(made.includes("shaper"), "distorted runs through the clipper");
  voice.play(dest, { note: "nope", vel: 1, dur: 1 }, 3, 0.125, "clean");
  assert.equal(buffersMade, 2, "unparseable pitch is ignored");
});
