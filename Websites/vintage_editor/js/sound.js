export function createSound(getSkin, storage, initialMuted = false) {
  let muted = Boolean(initialMuted);
  let ctx = null;
  let noiseBuffer = null;

  function unlock() {
    if (!ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) {
        return;
      }
      ctx = new AudioCtx();
    }
    if (ctx.state === 'suspended') {
      ctx.resume();
    }
  }

  window.addEventListener('pointerup', unlock, { once: true, capture: true });
  window.addEventListener('keydown', unlock, { once: true, capture: true });

  function getNoiseBuffer() {
    if (noiseBuffer) {
      return noiseBuffer;
    }
    const len = Math.floor(ctx.sampleRate * 0.05);
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i += 1) {
      data[i] = Math.random() * 2 - 1;
    }
    noiseBuffer = buf;
    return buf;
  }

  function playClick() {
    const skin = getSkin();
    if (muted || !ctx || ctx.state !== 'running' || !skin?.click) {
      return;
    }
    const { kind, wave, frequencyHz, durationMs, gain } = skin.click;
    const now = ctx.currentTime;
    const dur = Math.max(0.005, durationMs / 1000);

    const amp = ctx.createGain();
    amp.gain.setValueAtTime(gain, now);
    amp.gain.exponentialRampToValueAtTime(0.001, now + dur);
    amp.connect(ctx.destination);

    if (kind === 'noise') {
      const src = ctx.createBufferSource();
      src.buffer = getNoiseBuffer();
      const filter = ctx.createBiquadFilter();
      filter.type = 'bandpass';
      filter.frequency.setValueAtTime(frequencyHz, now);
      src.connect(filter);
      filter.connect(amp);
      src.start(now);
      src.stop(now + dur);
      return;
    }

    const osc = ctx.createOscillator();
    osc.type = wave || 'triangle';
    osc.frequency.setValueAtTime(frequencyHz, now);
    osc.connect(amp);
    osc.start(now);
    osc.stop(now + dur);
  }

  function isMuted() {
    return muted;
  }

  function toggleMute() {
    muted = !muted;
    const prefs = storage.readPrefs();
    storage.writePrefs({ ...prefs, muted });
    return muted;
  }

  return { playClick, isMuted, toggleMute };
}
