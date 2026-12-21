import { createRequire } from 'node:module';
import { describe, expect, it } from 'vitest';

const require = createRequire(import.meta.url);
const { parseExportRequest, setlistIds, pickExport } = require('../../server/exportSelection.js');

const song = (id, title, genres, vibes = [], artist = 'The Invented') => ({
  id, title, artist, vibes, genres: genres.map((name, i) => ({ name, is_primary: i === 0 })),
});

const songs = [
  song(1, 'Zebra', ['Blues'], ['Beach']),
  song(2, 'apple', ['Rock', 'Jazz'], ['Dance', 'Beach']),
  song(3, 'Mango', ['Blues'], ['Mellow']),
  song(4, 'Kiwi', ['Country'], ['Beach'], 'Someone Else'),
];

const entry = (song_id, extra = {}) => (
  { song_id, transposed_key: null, capo_fret: null, notes: null, ...extra });
const setlists = [
  { id: 7, name: 'Friday', songs: [entry(3, { transposed_key: 'A' }), entry(1), entry(3)] },
  { id: 8, name: 'Saturday', songs: [entry(4)] },
];

const pick = body => {
  const request = parseExportRequest(body);
  const wanted = setlistIds(request);
  return pickExport(request, songs, setlists.filter(s => wanted.includes(s.id)));
};
const titles = body => pick(body).songs.map(s => s.title);
const refusal = action => {
  try { action(); } catch (error) { return [error.status, error.code]; }
  return null;
};

describe('export selection', () => {
  const bluesAndJazz = { kind: 'genre', values: ['Blues', 'Jazz'] };

  it('R-135 takes any selected value, then keeps songs matching any filter value', () => {
    expect(titles(bluesAndJazz)).toEqual(['apple', 'Mango', 'Zebra']);
    expect(titles({ ...bluesAndJazz, filter: { kind: 'vibe', values: ['Beach', 'Dance'] } }))
      .toEqual(['apple', 'Zebra']);
  });

  it('R-135 selects by artist, vibe or the entire library, sorted by title', () => {
    expect(titles({ kind: 'artist', values: ['Someone Else'] })).toEqual(['Kiwi']);
    expect(titles({ kind: 'vibe', values: ['Mellow', 'Dance'] })).toEqual(['apple', 'Mango']);
    expect(titles({ kind: 'all' })).toEqual(['apple', 'Kiwi', 'Mango', 'Zebra']);
  });

  it('R-135 filters by a setlist', () => {
    expect(titles({ ...bluesAndJazz, filter: { kind: 'setlist', values: [7] } }))
      .toEqual(['Mango', 'Zebra']);
  });

  it('R-136 keeps setlists in play order with each entry, and drops an emptied one', () => {
    const picked = pick({ kind: 'setlist', values: [7, 8], filter: { kind: 'genre', values: ['Blues'] } });
    expect(picked.setlists.map(s => [s.name, s.entries.map(e => [e.song.title, e.transposed_key])]))
      .toEqual([['Friday', [['Mango', 'A'], ['Zebra', null], ['Mango', null]]]]);
  });

  it('R-135 refuses a selection that matches no song', () => {
    expect(refusal(() => pick({ kind: 'genre', values: ['Polka'] }))).toEqual([422, 'EXPORT_EMPTY']);
    expect(refusal(() => pick({ kind: 'setlist', values: [8], filter: { kind: 'genre', values: ['Blues'] } })))
      .toEqual([422, 'EXPORT_EMPTY']);
  });

  it('R-135 refuses a malformed request', () => {
    for (const body of [
      undefined, {}, { kind: 'era', values: ['1970s'] }, { kind: 'genre', values: [] },
      { kind: 'genre', values: [3] }, { kind: 'setlist', values: ['7'] },
      { kind: 'all', filter: { kind: 'vibe', values: ['Beach'] } },
      { ...bluesAndJazz, filter: { kind: 'genre', values: ['Rock'] } },
      { ...bluesAndJazz, filter: { kind: 'vibe', values: [] } },
    ]) {
      expect(refusal(() => parseExportRequest(body)), JSON.stringify(body)).toEqual([400, 'INVALID_EXPORT']);
    }
  });
});
