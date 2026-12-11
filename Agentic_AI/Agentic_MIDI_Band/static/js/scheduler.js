const LOOKAHEAD_MS = 25;
const SCHEDULE_AHEAD_SEC = 0.1;
const STEPS_PER_BAR = 16;
const BARS_PER_PHRASE = 4;

import { cowbellVelocity } from "./easter.js";

export function createScheduler({ synth, midi = null, onVisualStep, onBarOneStepZero }) {
  let playing = false;
  let timerId = null;
  let rafId = null;
  let activePhrase = null;
  let pendingPhrase = null;
  let currentBar = 0;
  let currentStep = 0;
  let nextNoteTime = 0;
  let cowbellOn = false;
  const visualQueue = [];

  function stagePendingPhrase(phrase) {
    pendingPhrase = phrase;
  }

  function advanceCursor() {
    nextNoteTime += 15 / activePhrase.bpm;
    currentStep += 1;
    if (currentStep < STEPS_PER_BAR) return;
    currentStep = 0;
    currentBar = (currentBar + 1) % BARS_PER_PHRASE;
    if (currentBar !== 0) return;
    const swapped = pendingPhrase !== null;
    if (swapped) {
      activePhrase = pendingPhrase;
      pendingPhrase = null;
    }
    if (onBarOneStepZero) {
      onBarOneStepZero({ phrase: activePhrase, swapped, audioTime: nextNoteTime });
    }
  }

  function scheduleAhead() {
    const ctx = synth.getContext();
    if (!ctx || !playing || !activePhrase) return;
    while (nextNoteTime < ctx.currentTime + SCHEDULE_AHEAD_SEC) {
      const stepSec = 15 / activePhrase.bpm;
      const cowbellVel = cowbellOn ? cowbellVelocity(currentBar, currentStep) : 0;
      synth.scheduleStep(activePhrase, currentBar, currentStep, nextNoteTime, stepSec, { cowbellVel });
      if (midi) {
        midi.scheduleStep(
          { phrase: activePhrase, barIdx: currentBar, stepIdx: currentStep, cowbellVel },
          nextNoteTime,
          stepSec,
          ctx.currentTime,
        );
      }
      visualQueue.push({
        bar: currentBar,
        step: currentStep,
        audioTime: nextNoteTime,
        bpm: activePhrase.bpm,
        key: activePhrase.key,
        chords: activePhrase.chords,
      });
      advanceCursor();
    }
  }

  function drainVisualQueue() {
    if (!playing) return;
    const ctx = synth.getContext();
    if (ctx) {
      while (visualQueue.length > 0 && visualQueue[0].audioTime <= ctx.currentTime + 0.005) {
        onVisualStep(visualQueue.shift());
      }
    }
    if (typeof globalThis.requestAnimationFrame === "function") {
      rafId = globalThis.requestAnimationFrame(drainVisualQueue);
    }
  }

  async function start(phrase) {
    if (playing) return;
    const ctx = await synth.ensureContext();
    activePhrase = phrase;
    pendingPhrase = null;
    currentBar = 0;
    currentStep = 0;
    visualQueue.length = 0;
    nextNoteTime = ctx.currentTime + 0.04;
    playing = true;
    scheduleAhead();
    if (!playing) return;
    timerId = globalThis.setInterval(scheduleAhead, LOOKAHEAD_MS);
    if (typeof globalThis.requestAnimationFrame === "function") {
      rafId = globalThis.requestAnimationFrame(drainVisualQueue);
    }
  }

  function stop() {
    playing = false;
    pendingPhrase = null;
    if (timerId !== null) globalThis.clearInterval(timerId);
    if (rafId !== null && typeof globalThis.cancelAnimationFrame === "function") {
      globalThis.cancelAnimationFrame(rafId);
    }
    timerId = null;
    rafId = null;
    visualQueue.length = 0;
    if (midi) midi.allNotesOff();
  }

  return {
    start,
    stop,
    isPlaying: () => playing,
    getCurrentBar: () => currentBar,
    stagePendingPhrase,
    getActivePhrase: () => activePhrase,
    // Live edit: swap the phrase being played right now and drop any staged one (it was built from the old state).
    replaceActivePhrase: (phrase) => {
      activePhrase = phrase;
      pendingPhrase = null;
    },
    setCowbell: (on) => {
      cowbellOn = Boolean(on);
    },
  };
}
