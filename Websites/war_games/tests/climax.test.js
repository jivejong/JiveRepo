import assert from 'node:assert/strict';
import { test } from 'node:test';
import { step } from '../core/engine.js';
import { afterTicks } from './play.js';

function enter(state, ...commands) {
  let out = [];
  for (const text of commands) ({ state, out } = step(state, { type: 'input', text }));
  return { state, printed: out.map((item) => item.s).join('\n') };
}

test('R-008 zero players at DEFCON 2 or 1 ends in no winner and DEFCON 5', () => {
  for (const ticks of [45, 65]) {
    const { state, printed } = enter(afterTicks(ticks).state, 'TIC-TAC-TOE', '0');
    const { defcon_level, climax_status, countdown_seconds, vector_tracks } = state.wopr;
    assert.deepEqual(
      [defcon_level, climax_status, countdown_seconds, vector_tracks],
      [5, 'RESOLVED_NONE', null, []],
    );
    assert.equal(printed.match(/WINNER: NONE/g).length, 12);
    assert.match(printed, /NOT TO PLAY\.\nHOW ABOUT A NICE GAME OF CHESS\?$/);
    assert.equal(state.metrics.scenarios_aborted, 12);
  }
});

test('R-008 the climax is not offered above DEFCON 2', () => {
  const { state, printed } = enter(afterTicks(15).state, 'TIC-TAC-TOE');
  assert.equal(printed, "LATER. LET'S FINISH THE GAME.");
  assert.equal(state.wopr.climax_status, 'IDLE');
});

test('R-008 any answer but 0 cancels the climax', () => {
  const { state } = enter(afterTicks(45).state, 'TIC-TAC-TOE', '2', '0');
  assert.deepEqual([state.wopr.climax_status, state.wopr.defcon_level], ['IDLE', 2]);
});

test('R-007 an unanswered climax question does not hold the launch', () => {
  let { state } = enter(afterTicks(69).state, 'TIC-TAC-TOE');
  ({ state } = step(state, { type: 'tick' }));
  assert.deepEqual([state.wopr.mode, state.wopr.climax_status], ['LAUNCHED', 'IDLE']);
});

test('R-008 the game can be named with hyphens or spaces', () => {
  for (const name of ['TIC-TAC-TOE', 'tic tac toe']) {
    assert.equal(enter(afterTicks(45).state, name).printed, 'NUMBER OF PLAYERS:');
  }
});
