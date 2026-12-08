const listeners = new Set();

export const state = {
  keyframes: [false, false, false, false, false, false],
  fails: { memo: 0, projection: 0, server: 0 },
  hintShown: { memo: false, projection: false, server: false },
  muted: false,
  reducedMotion: false,
  switchFlipped: false,
};

export function on(event, fn) {
  if (event !== 'change') return;
  listeners.add(fn);
}

export function awardKeyframe(n) {
  const index = n - 1;
  if (index < 0 || index >= state.keyframes.length || state.keyframes[index]) return;
  state.keyframes[index] = true;
  for (const fn of listeners) fn(state);
}
