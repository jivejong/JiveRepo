let ctx = null;
let muted = false;

function createNoiseBuffer(audioCtx, seconds) {
  const length = Math.max(1, Math.floor(audioCtx.sampleRate * seconds));
  const buffer = audioCtx.createBuffer(1, length, audioCtx.sampleRate);
  const channel = buffer.getChannelData(0);
  for (let i = 0; i < length; i += 1) channel[i] = Math.random() * 2 - 1;
  return buffer;
}

function createFanVoice(audioCtx, dest) {
  const source = audioCtx.createBufferSource();
  source.buffer = createNoiseBuffer(audioCtx, 2);
  source.loop = true;

  const filter = audioCtx.createBiquadFilter();
  filter.type = 'lowpass';
  filter.frequency.value = 800;

  const gain = audioCtx.createGain();
  gain.gain.setValueAtTime(0, audioCtx.currentTime);
  gain.gain.linearRampToValueAtTime(0.4, audioCtx.currentTime + 5);

  source.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  source.start();

  let stopped = false;
  return {
    stop() {
      if (stopped) return;
      stopped = true;
      source.stop();
      source.disconnect();
      filter.disconnect();
      gain.disconnect();
    },
  };
}

function createClickVoice(audioCtx, dest) {
  const now = audioCtx.currentTime;
  const osc = audioCtx.createOscillator();
  osc.type = 'square';
  osc.frequency.setValueAtTime(1200, now);
  osc.frequency.exponentialRampToValueAtTime(200, now + 0.06);

  const gain = audioCtx.createGain();
  gain.gain.setValueAtTime(0.25, now);
  gain.gain.exponentialRampToValueAtTime(0.001, now + 0.06);

  osc.connect(gain);
  gain.connect(dest);
  osc.start(now);
  osc.stop(now + 0.06);

  let stopped = false;
  return {
    stop() {
      if (stopped) return;
      stopped = true;
      osc.disconnect();
      gain.disconnect();
    },
  };
}

function createWhooshVoice(audioCtx, dest) {
  const now = audioCtx.currentTime;
  const source = audioCtx.createBufferSource();
  source.buffer = createNoiseBuffer(audioCtx, 0.6);

  const filter = audioCtx.createBiquadFilter();
  filter.type = 'bandpass';
  filter.Q.value = 2;
  filter.frequency.setValueAtTime(300, now);
  filter.frequency.exponentialRampToValueAtTime(3000, now + 0.6);

  const gain = audioCtx.createGain();
  gain.gain.setValueAtTime(0.001, now);
  gain.gain.linearRampToValueAtTime(0.35, now + 0.25);
  gain.gain.exponentialRampToValueAtTime(0.001, now + 0.6);

  source.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  source.start(now);
  source.stop(now + 0.6);

  let stopped = false;
  return {
    stop() {
      if (stopped) return;
      stopped = true;
      source.disconnect();
      filter.disconnect();
      gain.disconnect();
    },
  };
}

function scheduleKick(audioCtx, dest, t) {
  const osc = audioCtx.createOscillator();
  osc.type = 'sine';
  osc.frequency.setValueAtTime(150, t);
  osc.frequency.exponentialRampToValueAtTime(40, t + 0.12);

  const gain = audioCtx.createGain();
  gain.gain.setValueAtTime(0.45, t);
  gain.gain.exponentialRampToValueAtTime(0.001, t + 0.12);

  osc.connect(gain);
  gain.connect(dest);
  osc.start(t);
  osc.stop(t + 0.12);
}

function scheduleHat(audioCtx, dest, t, hatBuffer) {
  const source = audioCtx.createBufferSource();
  source.buffer = hatBuffer;

  const filter = audioCtx.createBiquadFilter();
  filter.type = 'highpass';
  filter.frequency.value = 8000;

  const gain = audioCtx.createGain();
  gain.gain.setValueAtTime(0.18, t);
  gain.gain.exponentialRampToValueAtTime(0.001, t + 0.03);

  source.connect(filter);
  filter.connect(gain);
  gain.connect(dest);
  source.start(t);
  source.stop(t + 0.03);
}

function scheduleBass(audioCtx, dest, t, hz) {
  const osc = audioCtx.createOscillator();
  osc.type = 'sawtooth';
  osc.frequency.setValueAtTime(hz, t);

  const gain = audioCtx.createGain();
  gain.gain.setValueAtTime(0.16, t);
  gain.gain.exponentialRampToValueAtTime(0.001, t + 0.22);

  osc.connect(gain);
  gain.connect(dest);
  osc.start(t);
  osc.stop(t + 0.22);
}

function scheduleLoopStep(audioCtx, dest, t, step, hatBuffer) {
  if (step % 2 === 0) scheduleKick(audioCtx, dest, t);
  else scheduleHat(audioCtx, dest, t, hatBuffer);
  if (step % 8 === 0) scheduleBass(audioCtx, dest, t, 55);
  else if (step % 8 === 4) scheduleBass(audioCtx, dest, t, 65.41);
}

function createLoopVoice(audioCtx, dest) {
  const loopGain = audioCtx.createGain();
  loopGain.connect(dest);
  const hatBuffer = createNoiseBuffer(audioCtx, 0.04);
  let step = 0;
  let nextTime = audioCtx.currentTime;
  let stopped = false;

  const timerId = setInterval(() => {
    if (stopped) return;
    while (nextTime < audioCtx.currentTime + 0.12) {
      scheduleLoopStep(audioCtx, loopGain, nextTime, step, hatBuffer);
      nextTime += 0.25;
      step = (step + 1) % 16;
    }
  }, 25);

  return {
    stop() {
      if (stopped) return;
      stopped = true;
      clearInterval(timerId);
      loopGain.gain.value = 0;
      loopGain.disconnect();
    },
  };
}

function createToneVoice(audioCtx, dest, opts) {
  const now = audioCtx.currentTime;
  const osc = audioCtx.createOscillator();
  osc.type = 'sine';
  osc.frequency.setValueAtTime(opts?.hz || 440, now);

  const gain = audioCtx.createGain();
  gain.gain.setValueAtTime(0.001, now);
  gain.gain.linearRampToValueAtTime(0.25, now + 0.01);
  gain.gain.setValueAtTime(0.25, now + 0.38);
  gain.gain.exponentialRampToValueAtTime(0.001, now + 0.4);

  osc.connect(gain);
  gain.connect(dest);
  osc.start(now);
  osc.stop(now + 0.4);

  let stopped = false;
  return {
    stop() {
      if (stopped) return;
      stopped = true;
      osc.disconnect();
      gain.disconnect();
    },
  };
}

const VOICES = {
  fan: createFanVoice,
  click: createClickVoice,
  whoosh: createWhooshVoice,
  loop: createLoopVoice,
  tone: createToneVoice,
};

export let master = null;

export function unlock() {
  if (!ctx) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    ctx = new AudioCtx();
    master = ctx.createGain();
    master.gain.value = muted ? 0 : 1;
    master.connect(ctx.destination);
  }
  if (ctx.state === 'suspended') ctx.resume();
}

export function setMuted(nextMuted) {
  muted = Boolean(nextMuted);
  if (master) master.gain.value = muted ? 0 : 1;
}

export function voice(name, opts) {
  const builder = VOICES[name];
  if (!ctx || !master || !builder) return { stop() {} };
  return builder(ctx, master, opts);
}
