import test from "node:test";
import assert from "node:assert/strict";

import { STARTER_GROOVE, createSynth } from "../static/js/synth.js";

function makeFakeAudioContext() {
  const gains = [];
  const makeParam = (init = 1) => {
    const param = {
      value: init,
      events: [],
      setValueAtTime(v, t) { param.value = v; param.events.push(["set", v, t]); },
      linearRampToValueAtTime(v, t) { param.value = v; param.events.push(["ramp", v, t]); },
      exponentialRampToValueAtTime(v, t) { param.value = v; param.events.push(["exp", v, t]); },
      cancelScheduledValues(t) { param.events.push(["cancel", t]); },
    };
    return param;
  };
  const makeNode = () => {
    const node = {
      connectedTo: [],
      gain: makeParam(1),
      frequency: makeParam(440),
      type: "",
      connect(dest) { node.connectedTo.push(dest); },
      start() {},
      stop() {},
    };
    return node;
  };
  return class FakeAudioContext {
    constructor() {
      this.currentTime = 1.0;
      this.sampleRate = 44100;
      this.state = "running";
      this.destination = { kind: "destination" };
      this.gains = gains;
      FakeAudioContext.lastInstance = this;
    }
    createGain() { const g = makeNode(); gains.push(g); return g; }
    createBuffer() { return { getChannelData: () => new Float32Array(16) }; }
    createOscillator() { return makeNode(); }
    createBufferSource() { return { ...makeNode(), buffer: null }; }
    createBiquadFilter() { return makeNode(); }
  };
}

test("R-013: setInstrumentMute isolates Keys silence and restores without affecting Drums or Bass", async () => {
  const prevAudioCtx = globalThis.AudioContext;
  const FakeCtx = makeFakeAudioContext();
  globalThis.AudioContext = FakeCtx;
  try {
    const synth = createSynth();
    assert.equal(synth.setInstrumentMute("drums", true), true);
    await synth.ensureContext();
    const [master, drums, bass, keys] = FakeCtx.lastInstance.gains;
    assert.equal(master.connectedTo[0], FakeCtx.lastInstance.destination);
    assert.equal(drums.connectedTo[0], master);
    assert.equal(drums.gain.value, 0);
    assert.equal(bass.gain.value, 1);
    assert.equal(keys.gain.value, 1);

    assert.equal(synth.setInstrumentMute("keys", true), true);
    assert.equal(synth.isInstrumentMuted("keys"), true);
    assert.equal(keys.gain.value, 0);
    assert.equal(bass.gain.value, 1);

    assert.equal(synth.setInstrumentMute("keys", false), false);
    assert.equal(synth.isInstrumentMuted("keys"), false);
    assert.equal(keys.gain.value, 1);
  } finally {
    globalThis.AudioContext = prevAudioCtx;
  }
});

test("R-014: setMasterVolume scales masterGain across 0..1 boundaries without interrupting step scheduling", async () => {
  const prevAudioCtx = globalThis.AudioContext;
  const FakeCtx = makeFakeAudioContext();
  globalThis.AudioContext = FakeCtx;
  try {
    const synth = createSynth();
    await synth.ensureContext();
    const [master] = FakeCtx.lastInstance.gains;
    for (const [input, expected] of [[0, 0], [0.5, 0.5], [1, 1], [-0.2, 0], [1.5, 1]]) {
      assert.equal(synth.setMasterVolume(input), expected);
      assert.equal(master.gain.value, expected);
      synth.scheduleStep(STARTER_GROOVE, 0, 0, 1.05, 0.13);
    }
  } finally {
    globalThis.AudioContext = prevAudioCtx;
  }
});
