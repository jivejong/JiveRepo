import { initialState, step } from '../core/engine.js';

export const walkthrough = [
  'W', 'TURN ON IMSAI', 'E', 'S', 'TAKE PHONE', 'N', 'W', 'PUT PHONE IN COUPLER', 'DIAL 408',
  'E', 'S', 'S', 'E', 'READ MICROFICHE', 'READ OBITUARY', 'W', 'N', 'N', 'W', 'CONNECT', 'JOSHUA',
];

export function play(...commands) {
  let state = initialState();
  let out = [];
  for (const text of commands) ({ state, out } = step(state, { type: 'input', text }));
  return { state, out, printed: out.map((item) => item.s).join('\n') };
}

const struck = [...walkthrough, 'HELLO', 'GLOBAL THERMONUCLEAR WAR', '2', 'SEATTLE', 'OMAHA'];

// A strike under way, advanced by `count` clock ticks.
export function afterTicks(count) {
  let { state } = play(...struck);
  const out = [];
  for (let tick = 0; tick < count; tick += 1) {
    const result = step(state, { type: 'tick' });
    state = result.state;
    out.push(...result.out);
  }
  return { state, printed: out.map((item) => item.s ?? item.cue).join('\n') };
}
