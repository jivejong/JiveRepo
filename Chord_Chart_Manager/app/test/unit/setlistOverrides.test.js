import { describe, expect, it } from 'vitest';
import {
  buildPerformanceSaveTarget,
  resolveStartingPerformance,
} from '../../src/setlistOverrides.js';

const song = {
  id: 42,
  chart_written_key: 'D',
  preferred_key: 'G',
  default_capo: 3,
};

describe('setlist entry starting performance', () => {
  // Each entry override wins; a null override falls back to the song's
  // preferred key and default capo, then to the written key and capo 0.
  it.each([
    ['both overrides', song, { transposed_key: 'A', capo_fret: 5 }, { key: 'A', capo: 5 }],
    ['key only', song, { transposed_key: 'Bb', capo_fret: null }, { key: 'Bb', capo: 3 }],
    ['capo only', song, { transposed_key: null, capo_fret: 4 }, { key: 'G', capo: 4 }],
    ['no overrides', song, { transposed_key: null, capo_fret: null }, { key: 'G', capo: 3 }],
    ['explicit zero capo', song, { transposed_key: null, capo_fret: 0 }, { key: 'G', capo: 0 }],
    ['no song preferences', { chart_written_key: 'Eb' }, undefined, { key: 'Eb', capo: 0 }],
  ])('R-037 R-054 resolves %s', (_name, forSong, entry, expected) => {
    expect(resolveStartingPerformance(forSong, entry)).toEqual(expected);
  });
});

describe('performance save target', () => {
  it('R-055 saves setlist context to the specific setlist entry', () => {
    expect(buildPerformanceSaveTarget({
      song,
      setlistId: 9,
      setlistEntry: { position: 2, entry_id: 'local-entry-uuid' },
    }, 'Bb', 0)).toEqual({
      kind: 'setlist',
      setlistId: 9,
      entryId: 'local-entry-uuid',
      payload: { transposed_key: 'Bb', capo_fret: 0 },
    });
  });

  it('R-038 keeps song-list saves on the song preference fields', () => {
    expect(buildPerformanceSaveTarget({ song }, 'A', 2)).toEqual({
      kind: 'song',
      songId: 42,
      payload: { preferred_key: 'A', default_capo: 2 },
    });
  });
});
