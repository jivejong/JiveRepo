import test from "node:test";
import assert from "node:assert/strict";

import { createMidiRouter } from "../static/js/midi.js";
import { createScheduler } from "../static/js/scheduler.js";
import { STARTER_GROOVE } from "../static/js/synth.js";

function withMockNavigator(requestMIDIAccess, fn) {
  const orig = Object.getOwnPropertyDescriptor(globalThis, "navigator");
  Object.defineProperty(globalThis, "navigator", {
    configurable: true,
    value: requestMIDIAccess ? { requestMIDIAccess } : {},
  });
  return Promise.resolve().then(fn).finally(() => {
    if (orig) Object.defineProperty(globalThis, "navigator", orig);
  });
}

function makeFakePort(id = "p1", name = "LoopMIDI") {
  const sent = [];
  let cleared = 0;
  return {
    id,
    name,
    sent,
    get cleared() { return cleared; },
    send(bytes, timestamp) { sent.push({ bytes, timestamp }); },
    clear() { cleared += 1; },
  };
}

test("R-015: routes Drums (Ch 10), Bass (Ch 2), and Keys (Ch 1) with phase-locked timestamps and mute gating", async () => {
  const port = makeFakePort();
  await withMockNavigator(async () => ({ outputs: new Map([[port.id, port]]), onstatechange: null }), async () => {
    const muted = { drums: false, bass: false, keys: false };
    const midi = createMidiRouter({ isInstrumentMuted: (inst) => muted[inst] });
    await midi.initMidi();
    assert.equal(midi.setEnabled(true), true);

    midi.scheduleStep({ phrase: STARTER_GROOVE, barIdx: 0, stepIdx: 0 }, 2.1, 0.125, 2.0);
    const ch10Notes = port.sent.filter((m) => m.bytes[0] === 0x99).map((m) => m.bytes[1]);
    const ch2Notes = port.sent.filter((m) => m.bytes[0] === 0x91).map((m) => m.bytes[1]);
    const ch1Notes = port.sent.filter((m) => m.bytes[0] === 0x90).map((m) => m.bytes[1]);
    assert.deepEqual(ch10Notes.sort((a, b) => a - b), [36, 42]);
    assert.deepEqual(ch2Notes, [45]);
    assert.deepEqual(ch1Notes, [57, 60, 64, 67]);
    assert.ok(port.sent.some((m) => m.bytes[0] === 0x80 && m.timestamp > port.sent[0].timestamp));

    port.sent.length = 0;
    muted.keys = true;
    midi.scheduleStep({ phrase: STARTER_GROOVE, barIdx: 0, stepIdx: 0 }, 2.1, 0.125, 2.0);
    assert.equal(port.sent.some((m) => (m.bytes[0] & 0x0f) === 0), false);
    assert.equal(port.sent.some((m) => (m.bytes[0] & 0x0f) === 1), true);
  });
});

test("R-015: disabling MIDI output and scheduler.stop emit active Note-Off plus CC 123 and CC 120 on Ch 1, 2, 10", async () => {
  const port = makeFakePort();
  await withMockNavigator(async () => ({ outputs: new Map([[port.id, port]]), onstatechange: null }), async () => {
    const midi = createMidiRouter();
    await midi.initMidi();
    midi.setEnabled(true);
    midi.scheduleStep({ phrase: STARTER_GROOVE, barIdx: 0, stepIdx: 0 }, 1.1, 0.2, 1.0);
    port.sent.length = 0;

    assert.equal(midi.setEnabled(false), false);
    assert.equal(port.cleared, 1);
    for (const ch of [0, 1, 9]) {
      assert.ok(port.sent.some((m) => m.bytes[0] === (0xb0 | ch) && m.bytes[1] === 123));
      assert.ok(port.sent.some((m) => m.bytes[0] === (0xb0 | ch) && m.bytes[1] === 120));
    }
    assert.ok(port.sent.some((m) => m.bytes[0] === 0x81 && m.bytes[1] === 45 && m.timestamp === undefined));

    const fakeCtx = { currentTime: 0 };
    const scheduler = createScheduler({
      synth: { ensureContext: async () => fakeCtx, getContext: () => fakeCtx, scheduleStep: () => {} },
      midi,
      onVisualStep: () => {},
    });
    midi.setEnabled(true);
    await scheduler.start(STARTER_GROOVE);
    port.sent.length = 0;
    scheduler.stop();
    assert.ok(port.sent.some((m) => m.bytes[0] === 0xb9 && m.bytes[1] === 123));
  });
});

test("R-015: unsupported browser disables MIDI output with explanatory status", async () => {
  await withMockNavigator(undefined, async () => {
    let latestState = null;
    const midi = createMidiRouter({ onStateChange: (s) => { latestState = s; } });
    const res = await midi.initMidi();
    assert.equal(res.supported, false);
    assert.equal(midi.setEnabled(true), false);
    assert.equal(latestState.supported, false);
    assert.match(latestState.statusText, /UNSUPPORTED/i);
  });
});
