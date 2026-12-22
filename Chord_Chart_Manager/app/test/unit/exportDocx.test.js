import { createRequire } from 'node:module';
import { describe, expect, it } from 'vitest';

const require = createRequire(import.meta.url);
const {
  buildExportDocx, buildSetlistDocx, chartHalfPoints, chordSpans, CELL_EM, TEXT_WIDTH_PT,
} = require('../../server/exportDocx.js');
const { parseChartBody } = require('../../server/chartParser.js');
const { part, read } = require('../docxRead.cjs');

async function paragraphs(songs) {
  return read(await buildExportDocx(songs));
}

const lines = async songs => (await paragraphs(songs)).map(p => [p.style, p.text]);

const song = (overrides = {}) => ({
  title: 'Paper Lantern', artist: 'The Invented', performance_key: 'G', alt_key: null,
  original_key: 'A', capo_fret: 0, preferred_key: null, bpm: null, release_year: null,
  bb_structure: null, genres: [], vibes: [], chart_source: 'G\nhello', ...overrides,
});

describe('Word export writer', () => {
  it('R-136 writes the heading, the details block and the chart lines', async () => {
    const full = song({
      alt_key: 'A', capo_fret: 2, preferred_key: 'A', bpm: 128, release_year: 1977,
      bb_structure: 'Intro, 2x verse', vibes: ['Chill'],
      genres: [{ name: 'Blues', is_primary: false }, { name: 'Rock', is_primary: true }],
      chart_source: '[Verse]\n    G       C\nMy made up & <odd> line\n\n[Chorus]\n{G}la {C}la',
    });
    expect(await lines([full])).toEqual([
      ['Heading2', 'Paper Lantern – G (A)\tThe Invented\tA'],
      ['CCMDetails', 'Capo 2 | Saved key A | 128 BPM | 1977'],
      ['CCMDetails', 'Genres: Rock, Blues | Vibes: Chill'],
      ['CCMDetails', 'BeatBuddy: Intro, 2x verse'],
      ['CCMDetails', ''],
      ['CCMChart', '[Verse]'],
      ['CCMChart', '    G       C'],
      ['CCMChart', 'My made up & <odd> line'],
      ['CCMChart', ''],
      ['CCMChart', '[Chorus]'],
      ['CCMChart', '{G}la {C}la'],
    ]);
  });

  it('R-136 leaves out empty values and keeps the songs in the order given', async () => {
    const bare = song({ title: 'Second', performance_key: null, original_key: null });
    expect(await lines([song({ title: 'First' }), bare])).toEqual([
      ['Heading2', 'First – G\tThe Invented\tA'],
      ['CCMDetails', ''],
      ['CCMChart', 'G'],
      ['CCMChart', 'hello'],
      ['Heading2', 'Second\tThe Invented\t'],
      ['CCMDetails', ''],
      ['CCMChart', 'G'],
      ['CCMChart', 'hello'],
    ]);
  });

  it('R-136 shrinks every chart line of a wide song, and only that song', async () => {
    const wide = song({ chart_source: `G\n${'x'.repeat(91)}` });
    const limit = song({ chart_source: `G\n${'x'.repeat(90)}${' '.repeat(40)}` });
    const sizes = (await paragraphs([wide, limit]))
      .filter(p => p.style === 'CCMChart').map(p => p.sizes);
    expect(sizes).toEqual([[19], [19], [], []]);
  });

  it('R-136 picks the largest half point at which the widest line does not wrap', () => {
    const width = (columns, halfPoints) => columns * CELL_EM * (halfPoints / 2);
    expect(chartHalfPoints(['x'.repeat(90)])).toBe(20);
    expect(chartHalfPoints(['x'.repeat(171)])).toBe(10);
    for (let columns = 91; columns <= 400; columns += 1) {
      const size = chartHalfPoints(['x'.repeat(columns)]);
      expect(width(columns, size)).toBeLessThanOrEqual(TEXT_WIDTH_PT);
      expect(width(columns, size + 1)).toBeGreaterThan(TEXT_WIDTH_PT);
    }
  });

  it('R-136 lays tabs out on 8-column stops and drops characters Word cannot hold', async () => {
    const odd = song({ title: `Bell${String.fromCharCode(7)}`, chart_source: '\n\nab\tC\r\n\tD\n\n' });
    expect(await lines([odd])).toEqual([
      ['Heading2', 'Bell – G\tThe Invented\tA'],
      ['CCMDetails', ''],
      ['CCMChart', 'ab      C'],
      ['CCMChart', '        D'],
    ]);
  });

  it('R-136 writes each setlist in play order with every song as played', async () => {
    const lantern = song({
      alt_key: 'A', preferred_key: 'D', default_capo: 0, chart_written_key: 'G',
      chart_content: parseChartBody('G\nhello'),
    });
    const entry = { song: lantern, transposed_key: 'A', capo_fret: 2, notes: 'Start slow' };
    const usual = { song: lantern, transposed_key: null, capo_fret: null, notes: null };
    const docx = await buildSetlistDocx([
      { name: 'Friday', entries: [entry, usual] },
      { name: 'Saturday', entries: [usual] },
    ]);
    const asSaved = [
      ['Heading2', 'Paper Lantern – D\tThe Invented\tA'],
      ['CCMDetails', ''],
      ['CCMChart', 'D'],
      ['CCMChart', 'hello'],
    ];
    expect(read(docx).map(p => [p.style, p.text])).toEqual([
      ['Heading1', 'Friday'],
      ['Heading2', 'Paper Lantern – A\tThe Invented\tA'],
      ['CCMDetails', 'Capo 2'],
      ['CCMDetails', 'Note: Start slow'],
      ['CCMDetails', ''],
      ['CCMChart', 'A'],
      ['CCMChart', 'hello'],
      ...asSaved,
      ['Heading1', 'Saturday'],
      ...asSaved,
    ]);
  });

  it('R-136 starts every song on a new page, but never the first one or an empty page', async () => {
    const starts = paragraphs => paragraphs.filter(p => p.newPage).map(p => p.text.split('\t')[0]);
    const three = ['One', 'Two', 'Three'].map(title => song({ title }));
    expect(starts(await paragraphs(three))).toEqual(['Two – G', 'Three – G']);
    expect((await paragraphs([three[0]])).some(p => p.newPage)).toBe(false);

    const lantern = song({ chart_written_key: 'G', chart_content: parseChartBody('G\nhello') });
    const entry = { song: lantern, transposed_key: null, capo_fret: null, notes: null };
    const docx = await buildSetlistDocx([
      { name: 'Friday', entries: [entry, entry] },
      { name: 'Saturday', entries: [entry] },
    ]);
    expect(read(docx).filter(p => p.newPage).map(p => [p.style, p.text.split('\t')[0]])).toEqual([
      ['Heading2', 'Paper Lantern – G'],
      ['Heading1', 'Saturday'],
    ]);
  });

  it('R-136 bolds the chords and nothing else', async () => {
    const spans = line => chordSpans(line).map(([start, end]) => line.slice(start, end));
    expect(spans('    G       C#m7/E')).toEqual(['G', 'C#m7/E']);
    expect(spans('| G | C | Am |')).toEqual(['G', 'C', 'Am']);
    expect(spans('C G7 Dm7 C#m7')).toEqual(['C', 'G7', 'Dm7', 'C#m7']);
    expect(spans('Intro: G  C  D')).toEqual(['G', 'C', 'D']);
    expect(spans('{G}la la {Am7}la')).toEqual(['{G}', '{Am7}']);
    expect(spans('G')).toEqual(['G']);
    expect(spans('Am I the one')).toEqual([]);
    expect(spans('Baby Baby Baby')).toEqual([]);
    expect(spans('[Chorus]')).toEqual([]);
    expect(spans('')).toEqual([]);

    const chart = song({ chart_source: '[Verse]\n    G       Am\nHello {C}there my friend\nBaby Baby' });
    const [, ...rows] = (await paragraphs([chart])).filter(p => p.style === 'CCMChart');
    expect(rows.map(p => [p.text, p.bold])).toEqual([
      ['    G       Am', ['G', 'Am']],
      ['Hello {C}there my friend', ['{C}']],
      ['Baby Baby', []],
    ]);

    // A setlist page is built from the structure; its chord row is bold too.
    const lantern = song({ chart_written_key: 'G', chart_content: parseChartBody('G\nhello') });
    const entry = { song: lantern, transposed_key: 'A', capo_fret: null, notes: null };
    const page = read(await buildSetlistDocx([{ name: 'Friday', entries: [entry] }]))
      .filter(p => p.style === 'CCMChart');
    expect(page.map(p => [p.text, p.bold])).toEqual([['A', ['A']], ['hello', []]]);
  });

  it('R-136 bolds chords at the size of the rest of a shrunk song', async () => {
    const wide = song({ chart_source: `G   C\n${'x'.repeat(100)}` });
    const sizes = (await paragraphs([wide])).filter(p => p.style === 'CCMChart')
      .flatMap(p => p.sizes);
    expect(new Set(sizes).size).toBe(1);
  });

  // The limits below are the lines a page held when Word counted them (L-141): a
  // song with no details block holds 60 chart lines at 10 point and 67 at 9 point,
  // 59 as the first of the file; with a capo and a genres line it holds 58 and 65;
  // with four detail lines 57 and 63.
  const plain = n => song({ chart_source: Array.from({ length: n }, (_, i) => `line ${i + 1}`).join('\n') });
  const filler = song({ title: 'Filler' });
  const chartSizes = async songs => (await paragraphs(songs))
    .filter(p => p.style === 'CCMChart').map(p => p.sizes);
  // The size of the chart of the last song, or none when it keeps the style's 10 point.
  const lastSize = async songs => {
    const sizes = new Set((await chartSizes(songs)).slice(-songs.at(-1).chart_source.split('\n').length).flat());
    return sizes.size ? [...sizes] : [];
  };

  it('R-136 sets a song one point smaller when 1 to 7 lines would run onto a second page', async () => {
    expect(await lastSize([filler, plain(60)])).toEqual([]);
    for (const n of [61, 62, 63, 64, 65, 66, 67]) expect(await lastSize([filler, plain(n)])).toEqual([18]);
    expect(await lastSize([filler, plain(68)])).toEqual([]);
    expect(await lastSize([filler, plain(75)])).toEqual([]);
  });

  it('R-136 leaves a song alone when one point smaller would still not fit it on the page', async () => {
    const heavy = n => ({
      ...plain(n), capo_fret: 2, preferred_key: 'A', bpm: 120, bb_structure: 'Intro', note: 'x',
      vibes: ['Chill'], genres: [{ name: 'Rock', is_primary: true }],
    });
    expect(await lastSize([filler, heavy(57)])).toEqual([]);
    expect(await lastSize([filler, heavy(58)])).toEqual([18]);
    expect(await lastSize([filler, heavy(63)])).toEqual([18]);
    expect(await lastSize([filler, heavy(64)])).toEqual([]); // 7 over, but 9 point holds only 63
  });

  it('R-136 counts the details block and the extra room the first song of the file needs', async () => {
    const detailed = n => ({ ...plain(n), capo_fret: 2, vibes: ['Chill'], genres: [{ name: 'Rock', is_primary: true }] });
    expect(await lastSize([filler, detailed(58)])).toEqual([]);
    expect(await lastSize([filler, detailed(59)])).toEqual([18]);
    expect(await lastSize([filler, detailed(65)])).toEqual([18]);
    expect(await lastSize([filler, detailed(66)])).toEqual([]);
    expect(await lastSize([plain(59), filler])).toEqual([]);
    expect((await chartSizes([plain(60), filler])).slice(0, 60).flat()).toEqual(Array(60).fill(18));
  });

  it('R-136 takes one point off the size a wide song already has, and only for a song that just overflows', async () => {
    const wideAt = (n, columns) => song({
      chart_source: ['G', 'x'.repeat(columns), ...Array.from({ length: n - 2 }, (_, i) => `line ${i}`)].join('\n'),
    });
    const size = chartHalfPoints(['x'.repeat(101)]); // 17: 8.5 point
    expect(size).toBe(17); // and it holds 71 lines of a song with no details block
    expect(await lastSize([filler, wideAt(71, 101)])).toEqual([17]);
    expect(await lastSize([filler, wideAt(72, 101)])).toEqual([15]);
    expect(await lastSize([filler, wideAt(78, 101)])).toEqual([15]);
    expect(await lastSize([filler, wideAt(79, 101)])).toEqual([17]);
  });

  it('R-136 gives an empty chart line the size of the others, so a smaller song really is smaller', async () => {
    const wide = song({ chart_source: `G\n\n${'x'.repeat(100)}` });
    const size = chartHalfPoints(['x'.repeat(100)]);
    const rows = (await paragraphs([wide])).filter(p => p.style === 'CCMChart');
    expect(rows[1].text).toBe('');
    expect(rows.map(p => p.markSize)).toEqual([size, size, size]);
    // A song kept at 10 point leaves the mark to the style, so restyling still works.
    const normal = (await paragraphs([song({ chart_source: 'G\n\nhello' })])).filter(p => p.style === 'CCMChart');
    expect(normal.map(p => p.markSize)).toEqual([undefined, undefined, undefined]);
  });

  it('R-136 allows for a setlist title above the first song of a setlist', async () => {
    const page = n => {
      const lines = Array.from({ length: n }, (_, i) => `lyric ${i + 1}`).join('\n');
      const lantern = song({ chart_written_key: 'G', chart_content: parseChartBody(lines) });
      return { song: lantern, transposed_key: null, capo_fret: null, notes: null };
    };
    const sizeOf = async setlists => {
      const rows = read(await buildSetlistDocx(setlists)).filter(p => p.style === 'CCMChart');
      return [...new Set(rows.flatMap(p => p.sizes))];
    };
    // The first setlist of the file holds 55 lines under its title, the others 57.
    expect(await sizeOf([{ name: 'A', entries: [page(55)] }])).toEqual([]);
    expect(await sizeOf([{ name: 'A', entries: [page(56)] }])).toEqual([18]);
    expect(await sizeOf([{ name: 'A', entries: [] }, { name: 'B', entries: [page(57)] }])).toEqual([]);
    expect(await sizeOf([{ name: 'A', entries: [] }, { name: 'B', entries: [page(58)] }])).toEqual([18]);
    // Its second song starts a page of its own and holds 60 lines.
    expect(await sizeOf([{ name: 'A', entries: [page(5), page(60)] }])).toEqual([]);
    expect(await sizeOf([{ name: 'A', entries: [page(5), page(61)] }])).toEqual([18]);
  });

  it('R-136 uses a portrait page and Courier New for the chart', async () => {
    const docx = await buildExportDocx([song()]);
    const document = part(docx, 'word/document.xml');
    expect(document).toMatch(/<w:pgSz w:w="12240" w:h="15840" w:orient="portrait"\/>/);
    expect(document).toMatch(/<w:pgMar [^>]*w:right="700"[^>]*w:left="700"/);
    const style = part(docx, 'word/styles.xml').match(/<w:style [^>]*w:styleId="CCMChart".*?<\/w:style>/s)[0];
    expect(style).toContain('w:ascii="Courier New"');
    expect(style).toContain('<w:sz w:val="20"/>');
  });
});
