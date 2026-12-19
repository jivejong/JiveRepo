import { describe, expect, it } from 'vitest';
import { jumpTarget, songIndexEntries } from '../../src/lib/songIndex.js';
import { sortSongs } from '../../src/lib/songSort.js';

// All titles and artists are invented.
const songs = [
  { id: 1, title: 'Apple Song', artist: 'Zed Band' },
  { id: 2, title: 'avocado', artist: 'Yarn' },
  { id: 3, title: 'Banana Boat', artist: 'Zed Band' },
  { id: 4, title: '99 Examples', artist: 'Mid Band' },
  { id: 5, title: '(Quiet) Song', artist: 'Mid Band' },
  { id: 6, title: 'Éclair', artist: null },
  { id: 7, title: 'Zebra', artist: 'Abel' },
];

const at = (entries, label) => entries.find(entry => entry.label === label);

describe('the jump index beside the song list', () => {
  it('R-006 gives a title list one entry per letter, with # first and the first song under each letter', () => {
    const sorted = sortSongs(songs, { key: 'title', direction: 'asc' });
    const entries = songIndexEntries(sorted, { key: 'title', direction: 'asc' });

    expect(entries.map(entry => entry.label)).toEqual(['#', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ']);
    expect(sorted.map(song => song.title)).toEqual(
      ['(Quiet) Song', '99 Examples', 'Apple Song', 'avocado', 'Banana Boat', 'Éclair', 'Zebra']);
    expect(at(entries, '#').index).toBe(0);
    expect(at(entries, 'A').index).toBe(2);
    expect(at(entries, 'B').index).toBe(4);
    expect(at(entries, 'E').index).toBe(5);   // an accent does not move a title to #
    expect(at(entries, 'Z').index).toBe(6);
    expect(at(entries, 'C').index).toBeNull();
  });

  it('R-006 follows the list order when it is descending and puts songs with no value last under ?', () => {
    const sorted = sortSongs(songs, { key: 'artist', direction: 'desc' });
    const entries = songIndexEntries(sorted, { key: 'artist', direction: 'desc' });

    expect(entries.map(entry => entry.label).slice(0, 3)).toEqual(['Z', 'Y', 'X']);
    expect(entries.map(entry => entry.label).slice(-2)).toEqual(['#', '?']);
    expect(at(entries, 'Z').index).toBe(0);
    expect(at(entries, '?').index).toBe(sorted.findIndex(song => song.artist === null));
    expect(sorted.at(-1).artist).toBeNull();
    expect(at(entries, 'A').index).toBe(sorted.findIndex(song => song.artist === 'Abel'));
  });

  it('R-006 jumps from a letter with no songs to the next letter that has some, in the order shown', () => {
    const asc = songIndexEntries(sortSongs(songs, { key: 'title', direction: 'asc' }), { key: 'title', direction: 'asc' });
    const positionOf = (entries, label) => entries.findIndex(entry => entry.label === label);

    expect(jumpTarget(asc, positionOf(asc, 'C'))).toBe(at(asc, 'E').index);   // C and D are empty
    expect(jumpTarget(asc, positionOf(asc, 'A'))).toBe(2);
    expect(jumpTarget(asc, positionOf(asc, 'Z'))).toBe(6);

    const desc = songIndexEntries(sortSongs(songs, { key: 'title', direction: 'desc' }), { key: 'title', direction: 'desc' });
    expect(jumpTarget(desc, positionOf(desc, 'Y'))).toBe(at(desc, 'E').index);   // Y to F are empty going down
    expect(jumpTarget([{ index: null }, { index: null }], 0)).toBeNull();
    // past the last entry that has songs, it goes back to the last one
    expect(jumpTarget([{ index: 3 }, { index: null }], 1)).toBe(3);
  });

  it('R-006 indexes an era sort by decade and a date-added sort by month, in list order', () => {
    const dated = [
      { id: 1, title: 'A', release_year: 1969, created_at: '2026-12-18T10:00:00Z' },
      { id: 2, title: 'B', release_year: 1975, created_at: '2026-12-19T10:00:00Z' },
      { id: 3, title: 'C', release_year: 1978, created_at: '2027-01-02T10:00:00Z' },
      { id: 4, title: 'D', release_year: null, created_at: '2027-01-03T10:00:00Z' },
    ];
    const era = songIndexEntries(sortSongs(dated, { key: 'era', direction: 'asc' }), { key: 'era', direction: 'asc' });
    expect(era.map(entry => [entry.label, entry.index])).toEqual([['60s', 0], ['70s', 1], ['?', 3]]);

    const added = songIndexEntries(sortSongs(dated, { key: 'created_at', direction: 'asc' }), { key: 'created_at', direction: 'asc' });
    expect(added.map(entry => [entry.label, entry.index])).toEqual([['Dec’26', 0], ['Jan’27', 2]]);
    expect(added[1].title).toBe('Jan 2027');
  });

  it('R-006 has no entries to show for an empty list except the letters, all without songs', () => {
    const entries = songIndexEntries([], { key: 'title', direction: 'asc' });
    expect(entries).toHaveLength(27);
    expect(entries.every(entry => entry.index === null)).toBe(true);
  });
});
