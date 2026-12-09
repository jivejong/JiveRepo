import test from "node:test";
import assert from "node:assert/strict";

import { createScheduler } from "../static/js/scheduler.js";
import { createSessionController } from "../static/js/session.js";

function makePhrase(targetCycle, bpm = 120) {
  return {
    target_cycle: targetCycle,
    bpm,
    key: "A minor",
    chords: ["Am7", "Fmaj7", "Dm7", "E7"],
    user_request: "",
    tracks: { drums: { bars: [{}, {}, {}, {}] }, bass: { bars: [[], [], [], []] }, keys: { style: "stabs", bars: [[], [], [], []] } },
  };
}

function makeSseResponse(chunks, status = 200) {
  const encoder = new TextEncoder();
  let idx = 0;
  const body = new ReadableStream({
    pull(controller) {
      if (idx < chunks.length) {
        controller.enqueue(encoder.encode(chunks[idx++]));
        return;
      }
      controller.close();
    },
  });
  return { ok: status >= 200 && status < 300, status, body };
}

test("R-003: stagePendingPhrase swaps phrase and BPM atomically on Bar 1 Step 0", async () => {
  const fakeCtx = { currentTime: 0 };
  const steps = [];
  const swaps = [];
  const p1 = makePhrase(1, 120);
  const p2 = makePhrase(2, 150);

  let scheduler;
  const synth = {
    ensureContext: async () => fakeCtx,
    getContext: () => fakeCtx,
    scheduleStep(phrase, bar, step, audioTime, stepSec) {
      steps.push({ cycle: phrase.target_cycle, bar, step, bpm: phrase.bpm, audioTime, stepSec });
      if (phrase.target_cycle === 1 && bar === 0 && step === 1) scheduler.stagePendingPhrase(p2);
      if (steps.length < 66) fakeCtx.currentTime = audioTime + 0.05;
      else scheduler.stop();
    },
  };

  scheduler = createScheduler({
    synth,
    onVisualStep: () => {},
    onBarOneStepZero: (info) => swaps.push(info),
  });
  await scheduler.start(p1);
  scheduler.stop();

  assert.equal(swaps.length, 1);
  assert.equal(swaps[0].swapped, true);
  assert.equal(swaps[0].phrase.target_cycle, 2);
  assert.equal(steps[63].cycle, 1);
  assert.equal(steps[64].cycle, 2);
  assert.equal(steps[64].bar, 0);
  assert.equal(steps[64].step, 0);
  assert.equal(steps[64].bpm, 150);
  assert.ok(Math.abs((steps[64].audioTime - steps[63].audioTime) - 0.125) < 1e-9);
  assert.ok(Math.abs((steps[65].audioTime - steps[64].audioTime) - 0.1) < 1e-9);
});

test("R-002 / R-008 / R-012: triggerCycle streams split SSE updates, stages once, and blocks duplicate evolve", async () => {
  const staged = [];
  const chatter = [];
  const p2 = makePhrase(2, 132);
  let fetchCalls = 0;

  const scheduler = { isPlaying: () => true, stagePendingPhrase: (p) => staged.push(p) };
  const chunks = [
    'event: agent_update\ndata: {"target_cycle":2,"instrument":"drums","band_note":"Pocket locked","fallback":false}\n\nevent: age',
    'nt_update\ndata: {"target_cycle":2,"instrument":"keys","band_note":"Held prior keys","fallback":true}\n\n',
    'event: agent_update\ndata: {"target_cycle":2,"instrument":"bass","band_note":"Walked roots","fallback":false}\n\n',
    `event: cycle_ready\ndata: ${JSON.stringify(p2)}\n\n`,
  ];
  const session = createSessionController({
    initialPhrase: makePhrase(1, 120),
    scheduler,
    fetchImpl: async () => {
      fetchCalls += 1;
      return makeSseResponse(chunks);
    },
    onAgentUpdate: (u) => chatter.push(u),
  });

  const okFirst = await session.triggerCycle("");
  const okDup = await session.triggerCycle("");
  assert.equal(okFirst, true);
  assert.equal(okDup, false);
  assert.equal(fetchCalls, 1);
  assert.equal(chatter.length, 3);
  assert.equal(chatter[1].fallback, true);
  assert.equal(staged.length, 1);
  assert.equal(staged[0].bpm, 132);
});

test("R-004: network failure, cycle_error, and missed Bar 4 emit warnings without stopping playback", async () => {
  const cases = [
    { name: "offline", fetchImpl: async () => { throw new Error("connection refused"); }, expectToken: "BAND OFFLINE" },
    { name: "cycle_error", fetchImpl: async () => makeSseResponse(['event: cycle_error\ndata: {"target_cycle":2,"reason":"All failed"}\n\n']), expectToken: "FALLBACK" },
  ];

  for (const c of cases) {
    const statuses = [];
    const session = createSessionController({
      initialPhrase: makePhrase(1, 120),
      scheduler: { isPlaying: () => true, stagePendingPhrase: () => { throw new Error("should not stage"); } },
      fetchImpl: c.fetchImpl,
      onStatusChange: (text, tone) => statuses.push({ text, tone }),
    });
    const ok = await session.triggerCycle("");
    assert.equal(ok, false, c.name);
    assert.ok(statuses.some((s) => s.tone === "warn" && s.text.includes(c.expectToken)), c.name);
  }

  const missedStatuses = [];
  let aborted = false;
  const hangingSession = createSessionController({
    initialPhrase: makePhrase(1, 120),
    scheduler: { isPlaying: () => true, stagePendingPhrase: () => {} },
    fetchImpl: (_url, opts) => new Promise((_res, rej) => {
      opts.signal.addEventListener("abort", () => {
        aborted = true;
        rej(Object.assign(new Error("Aborted"), { name: "AbortError" }));
      });
    }),
    onStatusChange: (text, tone) => missedStatuses.push({ text, tone }),
  });
  const pending = hangingSession.triggerCycle("");
  hangingSession.handleBarOneStepZero({ phrase: makePhrase(1, 120), swapped: false });
  assert.equal(await pending, false);
  assert.equal(aborted, true);
  assert.ok(missedStatuses.some((s) => s.tone === "warn" && s.text.includes("MISSED BAR 4")));
});

test("R-007: prompt validator rejects empty/whitespace/>200 and Bar 1 submits trimmed request", async () => {
  const sentBodies = [];
  const session = createSessionController({
    initialPhrase: makePhrase(1, 120),
    scheduler: { isPlaying: () => true, getCurrentBar: () => 0, stagePendingPhrase: () => {} },
    fetchImpl: async (_url, opts) => {
      sentBodies.push(JSON.parse(opts.body));
      return makeSseResponse([`event: cycle_ready\ndata: ${JSON.stringify(makePhrase(2, 120))}\n\n`]);
    },
  });
  for (const bad of ["", "   ", "x".repeat(201)]) {
    assert.equal(session.submitUserRequest(bad).ok, false);
  }
  assert.equal(sentBodies.length, 0);

  const okRes = session.submitUserRequest("  go half-time and add a drum fill on bar 4  ");
  assert.equal(okRes.ok, true);
  assert.equal(okRes.queued, false);
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(sentBodies.length, 1);
  assert.equal(sentBodies[0].user_request, "go half-time and add a drum fill on bar 4");
});

test("R-009: Auto-Jam decrements cap to 0, toggles off, and triggers no extra cycle", async () => {
  let fetchCalls = 0;
  let cycle = 1;
  const states = [];
  const session = createSessionController({
    initialPhrase: makePhrase(1, 120),
    scheduler: { isPlaying: () => true, getCurrentBar: () => 0, stagePendingPhrase: () => {} },
    fetchImpl: async () => {
      fetchCalls += 1;
      cycle += 1;
      return makeSseResponse([`event: cycle_ready\ndata: ${JSON.stringify(makePhrase(cycle, 120))}\n\n`]);
    },
    onCycleStateChange: (s) => states.push(s),
  });
  session.setAutoJamCap(2);

  assert.equal(session.toggleAutoJam(), true);
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(fetchCalls, 1);
  assert.equal(states.at(-1).autoJamRemaining, 1);
  assert.equal(states.at(-1).autoJamEnabled, true);

  session.handleBarOneStepZero({ phrase: makePhrase(2, 120), swapped: true });
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(fetchCalls, 2);
  assert.equal(states.at(-1).autoJamRemaining, 0);
  assert.equal(states.at(-1).autoJamEnabled, false);

  session.handleBarOneStepZero({ phrase: makePhrase(3, 120), swapped: true });
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(fetchCalls, 2);
});

test("R-011: playhead updates steps 0..15, bars 1..4, BPM, key, and active chord in sync with audio", async () => {
  const origSetInterval = globalThis.setInterval;
  const origClearInterval = globalThis.clearInterval;
  const origRaf = globalThis.requestAnimationFrame;
  const origCancelRaf = globalThis.cancelAnimationFrame;
  let tickScheduler = null;
  let tickVisual = null;
  globalThis.setInterval = (cb) => { tickScheduler = cb; return 1; };
  globalThis.clearInterval = () => { tickScheduler = null; };
  globalThis.requestAnimationFrame = (cb) => { tickVisual = cb; return 1; };
  globalThis.cancelAnimationFrame = () => { tickVisual = null; };

  const fakeCtx = { currentTime: 0 };
  const scheduled = [];
  const visuals = [];
  const phrase = makePhrase(1, 120);
  const synth = {
    ensureContext: async () => fakeCtx,
    getContext: () => fakeCtx,
    scheduleStep(_p, bar, step, audioTime) { scheduled.push({ bar, step, audioTime }); },
  };

  try {
    const scheduler = createScheduler({ synth, onVisualStep: (evt) => visuals.push(evt) });
    await scheduler.start(phrase);
    tickVisual();
    assert.equal(visuals.length, 0);

    for (let i = 0; i < 65; i += 1) {
      fakeCtx.currentTime = 0.04 + i * 0.125;
      tickScheduler();
      tickVisual();
    }
    scheduler.stop();
  } finally {
    globalThis.setInterval = origSetInterval;
    globalThis.clearInterval = origClearInterval;
    globalThis.requestAnimationFrame = origRaf;
    globalThis.cancelAnimationFrame = origCancelRaf;
  }

  assert.equal(visuals.length, 65);
  for (let i = 0; i < 64; i += 1) {
    assert.equal(visuals[i].bar, Math.floor(i / 16));
    assert.equal(visuals[i].step, i % 16);
    assert.equal(visuals[i].bpm, 120);
    assert.equal(visuals[i].key, "A minor");
    assert.equal(visuals[i].chords[visuals[i].bar], phrase.chords[Math.floor(i / 16)]);
    assert.ok(Math.abs(visuals[i].audioTime - scheduled[i].audioTime) < 1e-9);
  }
  assert.equal(visuals[64].bar, 0);
  assert.equal(visuals[64].step, 0);
});
