const LINES = [
  [0, 1, 2], [3, 4, 5], [6, 7, 8],
  [0, 3, 6], [1, 4, 7], [2, 5, 8],
  [0, 4, 8], [2, 4, 6],
];

// Plays out the whole game tree, once for each of X's nine opening moves.
// `boards` holds the finished board that best play reaches from each opening.
export function searchAll() {
  const count = { boards: 1 }; // the empty board itself
  const openings = Array.from({ length: 9 }, (_, cell) => {
    const board = Array(9).fill(' ');
    board[cell] = 'X';
    return minimax(board, 'O', count);
  });
  return {
    value: Math.max(...openings.map((opening) => opening.value)),
    boards_evaluated: count.boards,
    draws_found: openings.filter((opening) => opening.value === 0).length,
    boards: openings.map((opening) => opening.end),
  };
}

// Unmemoized and unpruned on purpose: every reachable position is visited.
// The value is from X's side: 1 X wins, -1 O wins, 0 draw.
function minimax(board, mark, count) {
  count.boards += 1;
  // A completed line belongs to whoever moved last, not to `mark`.
  if (hasLine(board)) return { value: mark === 'X' ? -1 : 1, end: board.join('') };
  if (!board.includes(' ')) return { value: 0, end: board.join('') };

  const sign = mark === 'X' ? 1 : -1;
  const opponent = mark === 'X' ? 'O' : 'X';
  let best = null;
  for (let cell = 0; cell < board.length; cell += 1) {
    if (board[cell] !== ' ') continue;
    board[cell] = mark;
    const result = minimax(board, opponent, count);
    board[cell] = ' ';
    if (!best || result.value * sign > best.value * sign) best = result;
  }
  return best;
}

function hasLine(board) {
  return LINES.some(
    ([a, b, c]) => board[a] !== ' ' && board[a] === board[b] && board[a] === board[c],
  );
}
