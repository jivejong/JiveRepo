const GAIN_RAMP_SEC = 0.015;
const DEFAULT_MASTER_VOLUME = 0.85;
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

function triggerKeysNote(ctx, dest, hz, style, amp, startTime, durSec) {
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

function triggerKeys(ctx, dest, evt, style, time, stepSec) {
  const notes = evt.notes || [];
  if (notes.length === 0) return;
  const durSec = Math.max(0.06, evt.dur * stepSec * 0.92);
  const amp = (0.24 / Math.sqrt(notes.length)) * Math.min(1, Math.max(0.1, evt.vel));
  const arpStep = style === "arp" ? Math.min(0.075, durSec / notes.length) : 0;
  for (let i = 0; i < notes.length; i += 1) {
    const hz = pitchToHz(notes[i]);
    if (!hz) continue;
    triggerKeysNote(ctx, dest, hz, style, amp, time + i * arpStep, durSec);
  }
}

function createMixerGraph(ctx, muted, masterVolume) {
  const masterGain = ctx.createGain();
  masterGain.gain.setValueAtTime(masterVolume, ctx.currentTime);
  masterGain.connect(ctx.destination);

  const channelGains = {};
  for (const instrument of ["drums", "bass", "keys"]) {
    const gain = ctx.createGain();
    gain.gain.setValueAtTime(muted[instrument] ? 0 : 1, ctx.currentTime);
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
  const muted = { drums: false, bass: false, keys: false };
  let masterVolume = DEFAULT_MASTER_VOLUME;

  async function ensureContext() {
    if (!ctx) {
      const AudioCtx = globalThis.AudioContext || globalThis.webkitAudioContext;
      ctx = new AudioCtx();
      ({ masterGain, channelGains } = createMixerGraph(ctx, muted, masterVolume));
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
    rampGain(ctx, channelGains?.[instrument], muted[instrument] ? 0 : 1);
    return muted[instrument];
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

  function scheduleStep(phrase, barIdx, stepIdx, audioTime, stepSec) {
    if (!ctx || !channelGains) return;
    const drumBar = phrase.tracks.drums.bars[barIdx];
    if (drumBar) {
      if (drumBar.kick.includes(stepIdx)) triggerKick(ctx, channelGains.drums, audioTime);
      if (drumBar.snare.includes(stepIdx)) triggerSnare(ctx, channelGains.drums, noiseBuffer, audioTime);
      if (drumBar.hat.includes(stepIdx)) triggerHat(ctx, channelGains.drums, noiseBuffer, audioTime);
      if (drumBar.perc.includes(stepIdx)) triggerPerc(ctx, channelGains.drums, audioTime);
    }
    const bassBar = phrase.tracks.bass.bars[barIdx] || [];
    for (const evt of bassBar) {
      if (evt.step === stepIdx) triggerBass(ctx, channelGains.bass, evt, audioTime, stepSec);
    }
    const keysBar = phrase.tracks.keys.bars[barIdx] || [];
    for (const evt of keysBar) {
      if (evt.step === stepIdx) {
        triggerKeys(ctx, channelGains.keys, evt, phrase.tracks.keys.style, audioTime, stepSec);
      }
    }
  }

  return {
    ensureContext,
    getContext: () => ctx,
    setInstrumentMute,
    isInstrumentMuted,
    setMasterVolume,
    scheduleStep,
  };
}
