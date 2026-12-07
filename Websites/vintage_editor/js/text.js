const UTF8_DECODER = new TextDecoder('utf-8', { fatal: true });

export function decodeUtf8(bytes) {
  try {
    const text = UTF8_DECODER.decode(bytes);
    return text.includes('\u0000') ? null : text;
  } catch {
    return null;
  }
}

export function detectEol(text) {
  const crlf = text.indexOf('\r\n');
  const lf = text.indexOf('\n');
  if (crlf !== -1 && (lf === -1 || crlf < lf)) {
    return '\r\n';
  }
  return '\n';
}

export function toEditorText(text) {
  return text.replace(/\r\n|\r/g, '\n');
}

export function toFileText(text, eol) {
  return eol === '\r\n' ? text.replace(/\n/g, '\r\n') : text;
}

function buildSearchRegex(query, matchCase) {
  const escaped = query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return new RegExp(escaped, matchCase ? 'gu' : 'gui');
}

export function findNext(text, query, from, matchCase) {
  if (!query) {
    return null;
  }
  const re = buildSearchRegex(query, matchCase);
  const startAt = Math.max(0, Math.min(from, text.length));
  re.lastIndex = startAt;
  let match = re.exec(text);
  if (!match && startAt > 0) {
    re.lastIndex = 0;
    match = re.exec(text);
  }
  if (!match) {
    return null;
  }
  return { start: match.index, end: match.index + match[0].length };
}

export function replaceSpan(text, query, replacement, matchCase) {
  if (!query) {
    return null;
  }
  const re = buildSearchRegex(query, matchCase);
  const matches = [...text.matchAll(re)];
  if (matches.length === 0) {
    return null;
  }
  const start = matches[0].index;
  const last = matches[matches.length - 1];
  const end = last.index + last[0].length;
  const replaced = text.slice(start, end).replace(re, () => replacement);
  return { start, end, text: replaced, count: matches.length };
}

export function parseLineNumber(input) {
  const trimmed = String(input).trim();
  if (!/^\d+$/.test(trimmed)) {
    return null;
  }
  const n = Number(trimmed);
  return n >= 1 && Number.isSafeInteger(n) ? n : null;
}

export function lineStart(text, n) {
  let line = 1;
  let pos = 0;
  while (line < n) {
    const next = text.indexOf('\n', pos);
    if (next === -1) {
      break;
    }
    pos = next + 1;
    line += 1;
  }
  return pos;
}
