import assert from 'node:assert/strict';
import { test } from 'node:test';
import { searchAll } from '../core/tictactoe.js';

test('R-008 the exhaustive search resolves every opening to a draw', () => {
  const { value, boards_evaluated, draws_found, boards } = searchAll();
  assert.deepEqual([value, draws_found], [0, 9]);
  assert.equal(boards_evaluated, 549946); // every position in the full game tree
  assert.deepEqual(boards.map((board) => board.replaceAll(' ', '').length), Array(9).fill(9));
});
