import assert from 'node:assert/strict';
import { test } from 'node:test';
import { parse } from '../core/parser.js';
import { lexicon } from '../core/world.js';

// [input, status, verb, direct object, preposition, indirect object]
const cases = [
  ['examine the manual', 'VALID', 'EXAMINE', 'MANUAL', null, null],
  ['look at the manual', 'VALID', 'EXAMINE', 'MANUAL', null, null],
  ['GO NORTH', 'VALID', 'GO', 'NORTH', null, null],
  ['n', 'VALID', 'GO', 'NORTH', null, null],
  ['put a phone in the acoustic coupler', 'VALID', 'PUT', 'PHONE', 'IN', 'COUPLER'],
  ['turn on imsai 8080', 'VALID', 'TURN_ON', 'IMSAI', null, null],
  ['dial 408', 'VALID', 'DIAL', '408', null, null],
  ['xyzzy', 'UNKNOWN_VERB', null, null, null, null],
  ['take frobnicator', 'UNKNOWN_NOUN', 'TAKE', null, null, null],
  ['put phone in', 'UNKNOWN_NOUN', 'PUT', 'PHONE', 'IN', null],
];

test('R-001 commands parse into verb, noun, and preposition slots', () => {
  for (const [input, ...expected] of cases) {
    const frame = parse(input, lexicon);
    const actual = [
      frame.resolution_status,
      frame.verb_id,
      frame.direct_object_id,
      frame.preposition_id,
      frame.indirect_object_id,
    ];
    assert.deepEqual(actual, expected, input);
  }
});
