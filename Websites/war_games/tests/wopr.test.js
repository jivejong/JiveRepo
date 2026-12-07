import assert from 'node:assert/strict';
import { test } from 'node:test';
import { play, walkthrough } from './play.js';

const atCatalog = [...walkthrough, 'HELLO'];
const asSoviets = [...atCatalog, 'GLOBAL THERMONUCLEAR WAR', '2'];

test('R-005 a secondary game is steered back to Global Thermonuclear War', () => {
  for (const title of ['CHESS', 'play fighter combat', "FALKEN'S MAZE"]) {
    const { state, printed } = play(...atCatalog, title);
    assert.equal(state.wopr.mode, 'CATALOG', title);
    assert.match(printed, /WOULDN'T YOU PREFER/, title);
  }
});

test('R-005 choosing Global Thermonuclear War asks for a side and sets up the theater', () => {
  assert.match(play(...atCatalog, 'GLOBAL THERMONUCLEAR WAR').printed, /WHICH SIDE/);
  const { state, printed } = play(...asSoviets);
  assert.equal(state.wopr.player_side, 'USSR');
  assert.equal(state.wopr.defcon_level, 5);
  assert.match(printed, /PRIMARY TARGETS/);
});

test('R-006 enemy cities are accepted as primary then secondary targets', () => {
  const { state } = play(...asSoviets, 'LAS VEGAS, SEATTLE', 'Omaha');
  assert.equal(state.wopr.mode, 'ESCALATION');
  assert.deepEqual(state.wopr.active_targets.map((target) => target.name), ['LAS VEGAS', 'SEATTLE', 'OMAHA']);
});

test('R-006 an unrecognized target rejects the whole line and asks again', () => {
  for (const line of ['PARIS', 'SEATTLE, PARIS', 'MOSCOW', '']) {
    const { state, printed } = play(...asSoviets, line);
    assert.equal(state.wopr.mode, 'TARGETS_PRIMARY', line);
    assert.deepEqual(state.wopr.active_targets, [], line);
    assert.match(printed, /NOT RECOGNIZED.*\n.*PRIMARY TARGETS/, line);
  }
});
