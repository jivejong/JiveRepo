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
