/*
 * chartAsPlayed.js — one setlist entry's chart as plain text lines, the way the
 * chart screen shows it (SPEC R-136).
 *
 * The key, capo and transposition come from the screen's own modules. The layout
 * follows app/src/lib/chartRenderer.jsx in character columns: keep the two in step.
 */
const path = require("path");
const { pathToFileURL } = require("url");
const { transposeDecoratedRawLines } = require("./chartParser");

// ES modules shared with the client, loaded from the app folder.
const shared = (file) => import(pathToFileURL(path.join(__dirname, "..", file)).href);

// The editor and the chart screen put tab stops every 8 columns; Word does not.
function expandTabs(line) {
  let out = "";
  for (const char of line) out += char === "\t" ? " ".repeat(8 - (out.length % 8)) : char;
  return out;
}

// Write each piece at its column. A piece whose column is already taken follows
// on, giving up leading spaces first, so later text stays in place when it can.
function place(pieces) {
  let out = "";
  for (const { column, text } of pieces) {
    const over = out.length - column;
    out += over <= 0 ? " ".repeat(-over) + text : text.replace(new RegExp(`^ {0,${over}}(?= )`), "");
  }
  return out;
}

// R-028: chords that would overlap share one label, "G | C", as on the screen.
function chordRow(chords, lyric) {
  const columnOf = (pos) => {
    const at = Number.isFinite(pos) ? Math.max(0, Math.trunc(pos)) : 0;
    return expandTabs(lyric.slice(0, at)).length + Math.max(0, at - lyric.length);
  };
  const label = (members) => {
    const ordered = [...members].sort((a, b) => a.index - b.index);
    return { members: ordered, column: ordered[0].column, text: ordered.map((m) => m.sym).join(" | ") };
  };
  const items = chords
    .map((chord, index) => ({ index, sym: String(chord.sym || ""), column: columnOf(chord.pos) }))
    .sort((a, b) => a.column - b.column || a.index - b.index);

  const clusters = [];
  for (const item of items) {
    const last = clusters[clusters.length - 1];
    if (last && item.column < last.end) {
      last.members.push(item);
      last.end = Math.max(last.end, item.column + item.sym.length);
    } else {
      clusters.push({ members: [item], end: item.column + item.sym.length });
    }
  }
  // A joined label is wider than its chords and can now reach the next one.
  const groups = clusters.map((cluster) => label(cluster.members));
  for (let i = 1; i < groups.length; i += 1) {
    const previous = groups[i - 1];
    if (groups[i].column < previous.column + previous.text.length) {
      groups.splice(i - 1, 2, label([...previous.members, ...groups[i].members]));
      i = 0;
    }
  }
  return place(groups);
}

// A literal chord row paired with its lyric keeps each chord at its stored column.
function rawRow(line, original) {
  const before = original?.paired_to_next ? original.chord_spans : null;
  const after = line.chord_spans;
  if (line.text === original?.text || !before?.length || after?.length !== before.length) return line.text;
  const pieces = [{ column: 0, text: line.text.slice(0, after[0].start) }];
  after.forEach((span, i) => pieces.push(
    { column: before[i].start, text: span.symbol },
    { column: before[i].end, text: line.text.slice(span.end, after[i + 1]?.start) },
  ));
  return place(pieces);
}

// The screen flags a row it could not transpose; on paper that has to be words.
const FLAGS = { unresolved: "  [not transposed]", partial: "  [partly transposed]" };

function lineText(line, original) {
  switch (line.type) {
    case "lyric": {
      const lyric = String(line.text || "");
      return line.chords?.length ? [chordRow(line.chords, lyric), expandTabs(lyric)] : [expandTabs(lyric)];
    }
    case "progression":
      return [[(line.chords || []).join("   "), line.repeat && `${line.repeat}x`, line.note]
        .filter(Boolean).join("  ")];
    case "repeat":
      return [`(${line.ref})${line.times ? ` x${line.times}` : ""}`];
    case "raw":
      return [rawRow(line, original) + (FLAGS[line.transposition_status] || "")];
    case "spacer":
      return [""];
    default:
      return [];
  }
}

function chartText(content, original = content) {
  return (content?.sections || []).flatMap((section, s) => [
    ...(section.label ? [`[${section.label}]`] : []),
    ...(section.lines || []).flatMap((line, l) => lineText(line, original.sections[s]?.lines?.[l])),
  ]).join("\n");
}

/* `song` is a full song as GET /api/export gives it; `entry` a setlist entry. */
async function chartAsPlayed(song, entry) {
  const [{ keyAfter, keyDelta, transposeChart, transposeChord }, { resolveStartingPerformance }] =
    await Promise.all([shared("transpose.js"), shared("src/setlistOverrides.js")]);
  const written = song.chart_written_key || song.performance_key || "C";
  const start = resolveStartingPerformance(song, entry);
  const offset = keyDelta(written, start.key);
  const key = keyAfter(written, offset);
  let content = song.chart_content;
  if (offset !== 0) {
    content = transposeDecoratedRawLines(
      transposeChart(content, offset, key),
      (symbol) => transposeChord(symbol, offset, key),
    );
  }
  return { key, capo: start.capo, text: chartText(content, song.chart_content) };
}

module.exports = { chartAsPlayed, expandTabs };
