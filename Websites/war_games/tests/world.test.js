import assert from 'node:assert/strict';
import { test } from 'node:test';
import { initialState } from '../core/engine.js';
import { play } from './play.js';

test('R-001 an accessible object or direction gets its world response', () => {
  assert.match(play('look').printed, /DAVID'S BEDROOM/);
  assert.match(play('GO WEST', 'EXAMINE MANUAL').printed, /IMSAI 8080 user manual/);
  assert.match(play('GO WEST', 'LOOK AT THE MANUAL').printed, /IMSAI 8080 user manual/);
});

test('R-001 rejected commands explain why and leave the world unchanged', () => {
  const rejections = [
    ['XYZZY', 'UNKNOWN_VERB', /don't know how/],
    ['TAKE FROBNICATOR', 'UNKNOWN_NOUN', /any such thing/],
    ['TAKE MANUAL', 'UNREACHABLE', /don't see that/],
    ['GO NORTH', 'UNREACHABLE', /can't go that way/],
    ['TAKE', 'UNKNOWN_NOUN', /want to take/],
  ];
  for (const [command, status, message] of rejections) {
    const { state, printed } = play(command);
    assert.equal(state.last_frame.resolution_status, status, command);
    assert.match(printed, message, command);
    assert.deepEqual({ ...state, last_frame: null }, initialState(), command);
  }
});

test('R-003 a taken item moves from the room into the inventory', () => {
  assert.match(play('S', 'TAKE PHONE', 'I').printed, /PHONE/);
  assert.doesNotMatch(play('S', 'TAKE PHONE', 'LOOK').printed, /PHONE here/);
});

test('R-003 a fixed item cannot be taken', () => {
  const { state, printed } = play('W', 'TAKE IMSAI');
  assert.match(printed, /won't budge/);
  assert.deepEqual(state.world.inventory, []);
});

test('R-003 the gated exit blocks movement and describes the obstacle', () => {
  const { state, printed } = play('S', 'S');
  assert.equal(state.world.current_room, 'HALLWAY');
  assert.match(printed, /no reason to leave yet/);
});
