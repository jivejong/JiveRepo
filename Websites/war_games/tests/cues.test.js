import assert from 'node:assert/strict';
import { test } from 'node:test';
import { play, walkthrough } from './play.js';

const toDial = walkthrough.slice(0, walkthrough.indexOf('DIAL 408') + 1);

test('R-009 dialing and connecting emit their sound cues', () => {
  assert.deepEqual(play(...toDial).out[0], { t: 'sound', cue: 'dtmf:408' });
  assert.deepEqual(play(...toDial, 'CONNECT').out[0], { t: 'sound', cue: 'handshake' });
});

test('R-009 MUTE toggles the sound setting', () => {
  assert.equal(play('MUTE').state.settings.muted, true);
  assert.equal(play('MUTE', 'MUTE').state.settings.muted, false);
});
