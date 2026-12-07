import assert from 'node:assert/strict';
import { test } from 'node:test';
import { step } from '../core/engine.js';
import { play, walkthrough } from './play.js';

const struck = [...walkthrough, 'HELLO', 'GLOBAL THERMONUCLEAR WAR', '2', 'LAS VEGAS, SEATTLE', 'OMAHA'];

test('R-006 accepted targets launch missile, bomber, and retaliation tracks', () => {
  const kinds = play(...struck).state.wopr.vector_tracks.map((track) => track.arc_type);
  assert.deepEqual(kinds, ['missile', 'incoming', 'missile', 'incoming', 'bomber']);
});

test('R-006 tracks advance with each tick and stop at their destination', () => {
  let { state } = play(...struck);
  const progressAfter = new Map();
  for (let tick = 1; tick <= 70; tick += 1) {
    ({ state } = step(state, { type: 'tick' }));
    progressAfter.set(tick, state.wopr.vector_tracks[0].progress);
  }
  assert.deepEqual([30, 60, 70].map((tick) => progressAfter.get(tick)), [0.5, 1, 1]);
});
