import { sortValue } from './songSort.js';

// The jump index beside the song list (R-006): one entry per letter for the
// text sorts, one per era or month for the others, in the order the list is shown.
export const MIN_SONGS_FOR_INDEX = 20;

const LETTER_SORTS = new Set(['title', 'artist', 'genre', 'vibe']);
const LETTERS = ['#', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'];
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export function firstLetter(value) {
  const first = String(value).trim().normalize('NFD').charAt(0).toUpperCase();
  return first >= 'A' && first <= 'Z' ? first : '#';
}

function bucket(value, key) {
  if (LETTER_SORTS.has(key)) {
    const letter = firstLetter(value);
    return { id: letter, label: letter, title: letter };
  }
  if (key === 'era') {
    const text = String(value);
    const decade = /^(\d{4})s$/.exec(text);
    return { id: text, label: decade ? `${decade[1].slice(2)}s` : text, title: text };
  }
  const date = new Date(value);
  const month = MONTHS[date.getUTCMonth()];
  const year = date.getUTCFullYear();
  return { id: `${year}-${String(date.getUTCMonth() + 1).padStart(2, '0')}`, label: month, title: `${month} ${year}`, year };
}

// The entries of the index for a list already sorted by sortSongs. An entry's index is the
// position of the first song under it, or null when no song is (a letter with no songs).
// Songs with no value for the sort come last, as in the list, under "?".
export function songIndexEntries(sortedSongs, { key = 'title', direction = 'asc' } = {}) {
  const first = new Map();
  let missingAt = null;
  sortedSongs.forEach((song, index) => {
    const value = sortValue(song, key);
    if (value == null || value === '') {
      if (missingAt === null) missingAt = index;
      return;
    }
    const entry = bucket(value, key);
    if (!first.has(entry.id)) first.set(entry.id, { ...entry, index });
  });
  let entries;
  if (LETTER_SORTS.has(key)) {
    const order = direction === 'desc' ? [...LETTERS].reverse() : LETTERS;
    entries = order.map(letter => ({
      id: letter, label: letter, title: letter, index: first.get(letter)?.index ?? null,
    }));
  } else {
    entries = [...first.values()];
    if (new Set(entries.map(entry => entry.year)).size > 1) {
      entries = entries.map(entry => ({ ...entry, label: `${entry.label}\u2019${String(entry.year).slice(2)}` }));
    }
  }
  if (missingAt !== null) entries.push({ id: '?', label: '?', title: 'No value', index: missingAt });
  return entries;
}

// Where a tap on the entry at `position` goes: that entry's first song, or, for a letter
// with no songs, the next entry that has some, else the last one before it.
export function jumpTarget(entries, position) {
  for (let i = position; i < entries.length; i += 1) {
    if (entries[i].index !== null) return entries[i].index;
  }
  for (let i = Math.min(position, entries.length) - 1; i >= 0; i -= 1) {
    if (entries[i].index !== null) return entries[i].index;
  }
  return null;
}
