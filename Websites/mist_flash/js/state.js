const listeners = new Set();

export const state = {
  keyframes: [false, false, false, false, false, false],
  fails: { memo: 0, projection: 0, server: 0 },
  hintShown: { memo: false, projection: false, server: false },
  muted: false,
  reducedMotion: false,
  switchFlipped: false,
};

function emitChange() {
  for (const fn of listeners) fn(state);
}

export function onChange(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

export function awardKeyframe(n) {
  if (state.keyframes[n - 1]) return;
  state.keyframes[n - 1] = true;
  emitChange();
}

export function setMuted(muted) {
  state.muted = muted;
  emitChange();
}

export function setReducedMotion(reduced) {
  state.reducedMotion = reduced;
  emitChange();
}

export function addFail(room) {
  state.fails[room] += 1;
  if (state.fails[room] >= 3) state.hintShown[room] = true;
  emitChange();
}

export function setSwitch(flipped) {
  state.switchFlipped = flipped;
  emitChange();
}
