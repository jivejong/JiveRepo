import { createRequire } from 'node:module';
import { describe, expect, it } from 'vitest';

const require = createRequire(import.meta.url);
const { parseChartBody } = require('../../server/chartParser.js');
const { chartAsPlayed } = require('../../server/chartAsPlayed.js');

const song = (source, overrides = {}) => ({
  chart_written_key: 'G', preferred_key: null, default_capo: 0,
  chart_content: parseChartBody(source), ...overrides,
});

const played = async (source, key, written = 'G') => (await chartAsPlayed(
  song(source, { chart_written_key: written }), { transposed_key: key },
)).text.split('\n');

describe('setlist pages: the chart as played', () => {
  it('R-136 takes the entry key and capo, else the saved ones, else the written key', async () => {
    const saved = song('G\nla', { preferred_key: 'A', default_capo: 2 });
    const pick = async (chosen, entry) => {
      const { key, capo } = await chartAsPlayed(chosen, entry);
      return [key, capo];
    };
    expect(await pick(saved, { transposed_key: 'C', capo_fret: 0 })).toEqual(['C', 0]);
    expect(await pick(saved, { transposed_key: null, capo_fret: null })).toEqual(['A', 2]);
    expect(await pick(song('G\nla'), {})).toEqual(['G', 0]);
  });

  it('R-136 leaves an untransposed chart reading as its text does', async () => {
    const source = [
      '[Verse]', 'G       D', 'my made up words', '',
      '[Solo]', 'e|--3--|', '(Chorus) x2',
    ].join('\n');
    expect((await played(source, 'G')).join('\n')).toBe(source);
  });

  it('R-136 moves chords over lyrics, inline chords and progressions to the played key', async () => {
    const source = [
      '[Verse]', 'G       D', 'my made up words', '{Em}la la {C}la', '',
      '[Chorus]', 'G D Em', '(Chorus) x2',
    ].join('\n');
    expect(await played(source, 'A')).toEqual([
      '[Verse]', 'A       E', 'my made up words', 'F#m   D', 'la la la', '',
      '[Chorus]', 'A   E   F#m', '(Chorus) x2',
    ]);
  });

  it('R-136 writes the repeat and note of a progression', async () => {
    const chart = { sections: [{ label: null, lines: [
      { type: 'progression', chords: ['G', 'D'], repeat: 2, note: '(let ring)' },
    ] }] };
    const result = await chartAsPlayed(
      { chart_written_key: 'G', chart_content: chart }, { transposed_key: 'A' },
    );
    expect(result.text).toBe('A   E  2x  (let ring)');
  });

  it('R-028 R-136 joins chords that grow into each other, as the screen does', async () => {
    expect(await played('{C}a{F}bcdefgh', 'Db', 'C')).toEqual(['Db | Gb', 'abcdefgh']);
    // The joined label now reaches the third chord, which joins it too.
    expect(await played('{C}a{F}bcd{G}efgh', 'Db', 'C')).toEqual(['Db | Gb | Ab', 'abcdefgh']);
  });

  it('R-136 keeps a literal chord row on its columns when a chord grows', async () => {
    expect(await played('G    |    D\nmy made up words', 'Bb'))
      .toEqual(['Bb   |    F', 'my made up words']);
  });

  it('R-136 says in words which rows could not be transposed', async () => {
    expect(await played('G  D  C7#x\n\nG  D  C7#x  end', 'A')).toEqual([
      'A  E  C7#x  [partly transposed]', '', 'G  D  C7#x  end  [not transposed]',
    ]);
  });
});
