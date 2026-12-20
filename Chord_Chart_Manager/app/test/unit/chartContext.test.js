import { describe, expect, it } from 'vitest';
import { chartContextAfterSave } from '../../src/lib/chartContext';

describe('chartContextAfterSave', () => {
  it('R-040 keeps the song list and takes the saved title and id', () => {
    const songList = [{ id: 1, title: 'One' }, { id: -2, title: 'Two' }];
    const result = chartContextAfterSave({ songList }, -2, { id: 9, title: 'Two edited', artist: 'A' });
    expect(result.songList).toEqual([{ id: 1, title: 'One' }, { id: 9, title: 'Two edited', artist: 'A' }]);
    expect(result.setlistEntry).toBeNull();
  });

  it('R-040 keeps the setlist and updates the entries for the saved song', () => {
    const entry = { entry_id: 'b', position: 2, song_id: 5, title: 'Old', capo_fret: 3 };
    const songList = [{ entry_id: 'a', position: 1, song_id: 4, title: 'First' }, entry];
    const result = chartContextAfterSave({ songList, setlistId: 7, setlistEntry: entry }, 5,
      { id: 5, title: 'New', artist: 'A' });
    expect(result.setlistId).toBe(7);
    expect(result.setlistEntry).toEqual({ ...entry, title: 'New', artist: 'A' });
    expect(result.songList).toEqual([songList[0], result.setlistEntry]);
  });

  it('R-040 gives a new song no neighbors', () => {
    expect(chartContextAfterSave(undefined, undefined, { id: 3 }))
      .toEqual({ songList: [], setlistId: null, setlistEntry: null });
  });
});
