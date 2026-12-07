import assert from 'node:assert/strict';
import { test } from 'node:test';
import { initialState, step } from '../core/engine.js';
import { play, walkthrough } from './play.js';

const upTo = (command) => walkthrough.slice(0, walkthrough.indexOf(command) + 1);

test('R-002 each film milestone sets its own flag, ending at the WOPR greeting', () => {
  const milestones = {
    'TURN ON IMSAI': 'imsai_booted', 'PUT PHONE IN COUPLER': 'modem_ready',
    'DIAL 408': 'sunnyvale_found', 'READ MICROFICHE': 'falken_researched',
    'READ OBITUARY': 'joshua_unlocked', CONNECT: 'modem_online',
  };
  let state = initialState();
  for (const text of walkthrough) {
    const before = state.world.flags;
    ({ state } = step(state, { type: 'input', text }));
    const raised = Object.keys(before).filter((flag) => !before[flag] && state.world.flags[flag]);
    assert.deepEqual(raised, milestones[text] ? [milestones[text]] : [], text);
  }
  assert.equal(state.phase, 2);
});

test('R-002 skipping a prerequisite is blocked with a hint', () => {
  const skips = [
    [['JOSHUA'], /No carrier/],
    [['W', 'CONNECT'], /No carrier/],
    [['W', 'DIAL 408'], /handset in the coupler/],
    [['S', 'TAKE PHONE', 'N', 'W', 'PUT PHONE IN COUPLER'], /switched off/],
    [[...upTo('DIAL 408'), 'E', 'S', 'S', 'E', 'READ OBITUARY'], /who built/],
    [[...upTo('DIAL 408'), 'CONNECT', 'JOSHUA'], /system's designer/],
  ];
  for (const [commands, hint] of skips) {
    const { state, printed } = play(...commands);
    assert.equal(state.last_frame.resolution_status, 'PREREQUISITE_MISSING', commands.at(-1));
    assert.equal(state.phase, 1);
    assert.match(printed, hint);
  }
});

test('R-004 a wrong or disconnected logon is not recognized', () => {
  for (const commands of [['JOSHUA'], [...upTo('DIAL 408'), 'CONNECT', 'FALKEN']]) {
    const { state, printed } = play(...commands);
    assert.match(printed, /IDENTIFICATION NOT RECOGNIZED BY SYSTEM/);
    assert.equal(state.phase, 1);
  }
  const walkedAway = play(...upTo('DIAL 408'), 'CONNECT', 'E').state;
  assert.equal(walkedAway.world.flags.modem_online, false);
});
