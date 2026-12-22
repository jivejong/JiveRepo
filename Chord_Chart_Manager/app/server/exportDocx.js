/*
 * exportDocx.js — songs or setlists in, one Word file out (SPEC R-136).
 *
 * Songs are written in the order given; choosing and sorting them is the
 * caller's job. The layout is in docs/PLAN-export.md, "The file".
 */
const { Document, HeadingLevel, Packer, Paragraph, Tab, TextRun } = require("docx");
const { chartAsPlayed, expandTabs } = require("./chartAsPlayed");
const { decoratedChordAnalysis, isDecoratedChordLine, _isChord: isChord } = require("./chartParser");

// US Letter, portrait. Measures are twentieths of a point. The side margins are
// a hair under half an inch: 90 Courier New characters are just over 7.5 inches.
const PAGE = { width: 12240, height: 15840 };
const MARGIN = { top: 720, bottom: 720, left: 700, right: 700 };
const TEXT_WIDTH_PT = (PAGE.width - MARGIN.left - MARGIN.right) / 20;
const CELL_EM = 1229 / 2048; // Courier New advance width
const NORMAL_HALF_POINTS = 20;
const SMALLEST_HALF_POINTS = 2; // Word's own floor of 1 point

// Styles the page-fit estimate below reads, in half points and twentieths of a point.
const HEADING1 = { halfPoints: 36, spacing: { before: 480, after: 120 } };
const HEADING2 = { halfPoints: 28, spacing: { before: 360, after: 40 } };
const DETAILS_HALF_POINTS = 18;

// Characters XML cannot hold; one of them would make Word refuse the whole file.
const UNWRITABLE = /[^\t\n\r\u0020-\uD7FF\uE000-\uFFFD\u{10000}-\u{10FFFF}]/gu;
const writable = (value) => String(value ?? "").replace(UNWRITABLE, "");
const oneLine = (value) => writable(value).replace(/\s*[\r\n\t]+\s*/g, " ");

function chartLines(source) {
  const lines = writable(source).split(/\r?\n/).map(expandTabs);
  while (lines.length && !lines[0].trim()) lines.shift();
  while (lines.length && !lines[lines.length - 1].trim()) lines.pop();
  return lines;
}

// R-136: the chords of a line are bold. In a row of chords each chord is bold,
// whether the importer's rules call the row a chord row or every word of it is
// a chord symbol; any other line has its inline {C} markers bold. Courier New
// Bold is as wide as the regular face, so the columns do not move.
// Returns [start, end) pairs.
function chordSpans(line) {
  if (isDecoratedChordLine(line)) {
    return decoratedChordAnalysis(line).spans.map(({ start, end }) => [start, end]);
  }
  const words = [...line.matchAll(/\S+/g)];
  if (words.length && words.every((word) => isChord(word[0]))) {
    return words.map((word) => [word.index, word.index + word[0].length]);
  }
  return [...line.matchAll(/\{[^}]*\}/g)].map((marker) => [marker.index, marker.index + marker[0].length]);
}

// The line as text runs, its chords bold.
function chartRuns(line, size) {
  const runs = [];
  let at = 0;
  for (const [start, end] of chordSpans(line)) {
    if (start > at) runs.push(new TextRun({ text: line.slice(at, start), size }));
    runs.push(new TextRun({ text: line.slice(start, end), size, bold: true }));
    at = end;
  }
  if (at < line.length || !runs.length) runs.push(new TextRun({ text: line.slice(at), size }));
  return runs;
}

// R-136, the end of a song. A song that runs just past one page, by 1 to 7 chart
// lines, is set one point smaller so that it fits on the page, when one point is
// enough; a smaller song that still ran over would only be harder to read. Where Word breaks
// the page is worked out here from the line heights of the fonts (ascent plus
// descent, in em). It matches Word's own count of lines to a page for every
// details block and chart size measured (docs/PLAN-export.md, "Pages"). Word
// leaves out a heading's space before at the top of a page, except on the first
// page of the file.
const BODY_PT = (PAGE.height - MARGIN.top - MARGIN.bottom) / 20;
const COURIER_LINE = 2320 / 2048;
const CALIBRI_LINE = 2500 / 2048;
const ORPHAN_LINES = 7;
const pt = (halfPoints) => halfPoints / 2;
// A setlist title above the first song: its line, then the gap before the song's
// heading, which is no longer at the top of the page. Word makes the gap the larger
// of the title's space after and the heading's space before, not their sum.
const SETLIST_TITLE_PT = pt(HEADING1.halfPoints) * CALIBRI_LINE
  + Math.max(HEADING1.spacing.after, HEADING2.spacing.before) / 20;

// How many chart lines the first page of a song holds. `above` is what stands
// over the heading, in points.
function firstPageLines(detailCount, halfPoints, above) {
  const used = above + pt(HEADING2.halfPoints) * CALIBRI_LINE + HEADING2.spacing.after / 20
    + (detailCount + 1) * pt(DETAILS_HALF_POINTS) * CALIBRI_LINE; // the block ends in an empty line
  return Math.floor((BODY_PT - used) / (COURIER_LINE * pt(halfPoints)) + 1e-9);
}

function orphanFreeHalfPoints(lineCount, detailCount, halfPoints, above) {
  const over = lineCount - firstPageLines(detailCount, halfPoints, above);
  if (over < 1 || over > ORPHAN_LINES) return halfPoints;
  const smaller = Math.max(SMALLEST_HALF_POINTS, halfPoints - 2);
  return lineCount <= firstPageLines(detailCount, smaller, above) ? smaller : halfPoints;
}

// R-136: 10 point, or for a song with a line over 90 characters the largest half
// point at which its widest line does not wrap.
function chartHalfPoints(lines) {
  const columns = lines.reduce((widest, line) => Math.max(widest, line.trimEnd().length), 0);
  if (!columns) return NORMAL_HALF_POINTS;
  const fits = Math.floor((TEXT_WIDTH_PT * 2) / (columns * CELL_EM));
  return Math.max(SMALLEST_HALF_POINTS, Math.min(NORMAL_HALF_POINTS, fits));
}

// Title – Key (Alt)<tab>Artist<tab>OriginalKey, as in the source documents.
// Every song starts a page (R-136), except the first of the file.
function headingParagraph(song, newPage) {
  const key = [song.performance_key, song.alt_key && `(${song.alt_key})`].filter(Boolean).join(" ");
  const title = [song.title, key].filter(Boolean).map(oneLine).join(" – ");
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    pageBreakBefore: newPage,
    children: [new TextRun({
      children: [title, new Tab(), oneLine(song.artist), new Tab(), oneLine(song.original_key)],
    })],
  });
}

function detailLines(song) {
  const genres = [...(song.genres ?? [])]
    .sort((a, b) => Number(b.is_primary) - Number(a.is_primary))
    .map((genre) => genre.name);
  const vibes = song.vibes ?? [];
  const facts = [
    song.capo_fret ? `Capo ${song.capo_fret}` : "",
    song.preferred_key ? `Saved key ${song.preferred_key}` : "",
    song.bpm ? `${song.bpm} BPM` : "",
    song.release_year ? String(song.release_year) : "",
  ];
  const tags = [
    genres.length ? `Genres: ${genres.join(", ")}` : "",
    vibes.length ? `Vibes: ${vibes.join(", ")}` : "",
  ];
  return [
    facts.filter(Boolean).join(" | "),
    tags.filter(Boolean).join(" | "),
    song.bb_structure ? `BeatBuddy: ${song.bb_structure}` : "",
    song.note ? `Note: ${song.note}` : "",
  ].filter(Boolean).map(oneLine);
}

// `above` is the height of a setlist title standing over the song on its page.
function songParagraphs(song, newPage, above = 0) {
  const lines = chartLines(song.chart_source);
  const details = detailLines(song);
  const halfPoints = orphanFreeHalfPoints(lines.length, details.length, chartHalfPoints(lines), above);
  // Only a shrunk song sets a size on its text, so restyling "CCM Chart" in Word
  // still changes every other song at once.
  const size = halfPoints === NORMAL_HALF_POINTS ? undefined : halfPoints;
  return [
    headingParagraph(song, newPage),
    // The empty line keeps the chart apart from the heading and the details.
    ...[...details, ""].map((text) => new Paragraph({ style: "CCMDetails", text })),
    // The paragraph mark carries the size too: an empty line has no run, and takes its
    // height from the mark, which would stay at the style's 10 point in a shrunk song.
    ...lines.map((text) => new Paragraph({
      style: "CCMChart", run: size ? { size } : undefined, children: chartRuns(text, size),
    })),
  ];
}

const TIGHT = { before: 0, after: 0, line: 240, lineRule: "auto" };

function pack(children) {
  const document = new Document({
    styles: {
      default: {
        document: { run: { font: "Calibri", size: 22 } },
        heading1: {
          run: { font: "Calibri", size: HEADING1.halfPoints, bold: true, color: "000000" },
          paragraph: { spacing: HEADING1.spacing, keepNext: true, outlineLevel: 0 },
        },
        heading2: {
          run: { font: "Calibri", size: HEADING2.halfPoints, bold: true, color: "000000" },
          paragraph: { spacing: HEADING2.spacing, keepNext: true, outlineLevel: 1 },
        },
      },
      paragraphStyles: [
        {
          id: "CCMDetails", name: "CCM Details", basedOn: "Normal", quickFormat: true,
          run: { size: DETAILS_HALF_POINTS, color: "555555" }, paragraph: { spacing: TIGHT },
        },
        {
          id: "CCMChart", name: "CCM Chart", basedOn: "Normal", quickFormat: true,
          run: { font: "Courier New", size: NORMAL_HALF_POINTS, noProof: true },
          paragraph: { spacing: TIGHT },
        },
      ],
    },
    sections: [{
      properties: { page: { size: PAGE, margin: MARGIN } },
      children,
    }],
  });
  return Packer.toBuffer(document);
}

async function buildExportDocx(songs) {
  const firstPageGap = HEADING2.spacing.before / 20; // the file's first heading keeps its space before
  return pack(songs.flatMap((song, at) => songParagraphs(song, at > 0, at > 0 ? 0 : firstPageGap)));
}

// A setlist page shows the song as played: the entry's key and capo, its note,
// and neither the alternate key nor the saved key, which would name another one.
async function pageAsPlayed({ song, ...entry }) {
  const { key, capo, text } = await chartAsPlayed(song, entry);
  return {
    ...song, performance_key: key, alt_key: null, preferred_key: null,
    capo_fret: capo, chart_source: text, note: entry.notes,
  };
}

/* setlists: [{ name, entries: [{ song, transposed_key, capo_fret, notes }] }],
 * entries in play order. */
async function buildSetlistDocx(setlists) {
  const children = [];
  for (const [at, { name, entries }] of setlists.entries()) {
    // A setlist starts a page as a song does; its first song stays under its name.
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: at > 0, text: oneLine(name) }));
    for (const [place, entry] of entries.entries()) {
      const above = place > 0 ? 0 : SETLIST_TITLE_PT + (at > 0 ? 0 : HEADING1.spacing.before / 20);
      children.push(...songParagraphs(await pageAsPlayed(entry), place > 0, above));
    }
  }
  return pack(children);
}

module.exports = {
  buildExportDocx, buildSetlistDocx, chartHalfPoints, chartLines, chordSpans, firstPageLines,
  CELL_EM, TEXT_WIDTH_PT, SETLIST_TITLE_PT,
};
