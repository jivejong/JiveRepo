import assert from 'node:assert/strict';
import { test } from 'node:test';
import { step } from '../core/engine.js';
import { afterTicks } from './play.js';

test('R-007 DEFCON steps down at each quarter of the flight', () => {
  const levels = [14, 15, 30, 45, 60].map((ticks) => afterTicks(ticks).state.wopr.defcon_level);
  assert.deepEqual(levels, [5, 4, 3, 2, 1]);
  const { printed } = afterTicks(15);
  assert.equal(printed, 'alarm\nNORAD ALERT: DEFCON 4');
  assert.match(afterTicks(45).printed, /DEFCON 2\nFALKEN: DID YOU EVER PLAY TIC-TAC-TOE/);
});

test('R-007 the 10-second countdown expires into a launch', () => {
  assert.equal(afterTicks(69).state.wopr.countdown_seconds, 1);
  const { state, printed } = afterTicks(70);
  assert.equal(state.wopr.mode, 'LAUNCHED');
  assert.match(printed, /LAUNCH IN 10\n.*LAUNCH IN 1\nlaunch\nLAUNCH CODE/s);
});

test('R-007 a launched run accepts only system commands', () => {
  const { state } = afterTicks(70);
  const ignored = step(state, { type: 'input', text: 'TIC-TAC-TOE' }).state;
  assert.deepEqual(ignored.wopr, state.wopr);
  assert.notEqual(ignored.last_frame.resolution_status, 'VALID');
  assert.equal(step(state, { type: 'input', text: 'REBOOT' }).state.phase, 1);
});
