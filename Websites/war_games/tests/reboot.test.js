import assert from 'node:assert/strict';
import { test } from 'node:test';
import { initialState, WELCOME } from '../core/engine.js';
import { play, walkthrough } from './play.js';

test('R-010 BAUD changes the rate only to an allowed value', () => {
  assert.equal(play('BAUD 2400').state.settings.baud, 2400);
  const { state, printed } = play('BAUD 55');
  assert.equal(state.settings.baud, 1200);
  assert.match(printed, /300, 1200, 2400, 9600/);
});

test('R-010 REBOOT restores the boot state and keeps player settings', () => {
  const { state, out } = play(...walkthrough, 'BAUD 300', 'REBOOT');
  const boot = initialState();
  assert.deepEqual(state, { ...boot, settings: { ...boot.settings, baud: 300 } });
  assert.deepEqual(out, [{ t: 'reboot' }, { t: 'text', s: WELCOME }]);
});
