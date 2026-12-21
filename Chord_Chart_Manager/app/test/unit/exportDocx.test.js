import { createRequire } from 'node:module';
import { inflateRawSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';

const require = createRequire(import.meta.url);
const {
  buildExportDocx, buildSetlistDocx, chartHalfPoints, CELL_EM, TEXT_WIDTH_PT,
} = require('../../server/exportDocx.js');
const { parseChartBody } = require('../../server/chartParser.js');

// A .docx is a zip file. Walk its central directory to read one part.
function part(docx, name) {
  let at = docx.readUInt32LE(docx.lastIndexOf(Buffer.from('PK\x05\x06')) + 16);
  while (docx.readUInt32LE(at) === 0x02014b50) {
    const [method, packed] = [docx.readUInt16LE(at + 10), docx.readUInt32LE(at + 20)];
    const [nameLength, extraLength, commentLength] = [28, 30, 32].map(o => docx.readUInt16LE(at + o));
    const local = docx.readUInt32LE(at + 42);
    if (docx.toString('utf8', at + 46, at + 46 + nameLength) === name) {
      const start = local + 30 + docx.readUInt16LE(local + 26) + docx.readUInt16LE(local + 28);
      const bytes = docx.subarray(start, start + packed);
      return (method === 8 ? inflateRawSync(bytes) : bytes).toString('utf8');
    }
    at += 46 + nameLength + extraLength + commentLength;
  }
  throw new Error(`no part ${name}`);
}

const unescape = text => text.replace(/&(lt|gt|quot|apos|amp);/g,
  (_, entity) => ({ lt: '<', gt: '>', quot: '"', apos: "'", amp: '&' })[entity]);

// [{ style, text, sizes }] for every paragraph; sizes are explicit run sizes.
async function paragraphs(songs) {
  return read(await buildExportDocx(songs));
}

function read(docx) {
  const xml = part(docx, 'word/document.xml');
  return [...xml.matchAll(/<w:p(?: [^>]*)?(?:\/>|>(.*?)<\/w:p>)/gs)].map(([, body = '']) => ({
    style: body.match(/<w:pStyle w:val="([^"]+)"/)?.[1],
    text: unescape([...body.matchAll(/<w:t(?: [^>]*)?>([^<]*)<\/w:t>|<w:tab\/>/g)]
      .map(match => match[1] ?? '\t').join('')),
    sizes: [...body.matchAll(/<w:sz w:val="(\d+)"/g)].map(match => Number(match[1])),
  }));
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
