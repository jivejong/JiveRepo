import assert from 'node:assert/strict';
import { test } from 'node:test';
import { snapshot, step } from '../core/engine.js';
import { afterTicks, play } from './play.js';

test('R-011 DEBUG keeps the last command in view: tokens, slots, and flags', () => {
  const { state } = play('S', 'TAKE PHONE', 'DEBUG');
  const { frame, flags } = snapshot(state);
  assert.equal(state.settings.debug, true);
  assert.deepEqual(frame.normalized_tokens, ['TAKE', 'PHONE']);
  assert.deepEqual([frame.verb_id, frame.direct_object_id], ['TAKE', 'PHONE']);
  assert.equal(flags.imsai_booted, false);
});

test('R-011 the climax search counts appear in the snapshot', () => {
  let { state } = afterTicks(45);
  for (const text of ['TIC-TAC-TOE', '0']) ({ state } = step(state, { type: 'input', text }));
  const { boards_evaluated, draws_found } = snapshot(state).metrics;
  assert.deepEqual([boards_evaluated, draws_found], [549946, 9]);
});
