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

export function on(event, fn) {
  if (event !== 'change') return () => {};
  listeners.add(fn);
  return () => listeners.delete(fn);
}

export function awardKeyframe(n) {
  const index = n - 1;
  if (index < 0 || index >= state.keyframes.length || state.keyframes[index]) return;
  state.keyframes[index] = true;
  emitChange();
}

export function setMuted(muted) {
  const next = Boolean(muted);
  if (state.muted === next) return;
  state.muted = next;
  emitChange();
}

export function setReducedMotion(reduced) {
  const next = Boolean(reduced);
  if (state.reducedMotion === next) return;
  state.reducedMotion = next;
  emitChange();
}

export function addFail(room) {
  if (!(room in state.fails)) return;
  state.fails[room] += 1;
  if (state.fails[room] >= 3) state.hintShown[room] = true;
  emitChange();
}

export function setSwitch(flipped) {
  const next = Boolean(flipped);
  if (state.switchFlipped === next) return;
  state.switchFlipped = next;
  emitChange();
}
