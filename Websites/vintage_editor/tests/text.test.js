import test from 'node:test';
import assert from 'node:assert/strict';
import {
  decodeUtf8, detectEol, toEditorText, toFileText,
  findNext, replaceSpan, parseLineNumber, lineStart
} from '../js/text.js';

test('R-005 decodeUtf8 accepts UTF-8 and rejects invalid or NUL bytes', () => {
  const cases = [
    [new TextEncoder().encode('café'), 'café'],
    [new Uint8Array([0xff, 0xfe]), null],
    [new Uint8Array([0x61, 0x00, 0x62]), null]
  ];
  for (const [bytes, expected] of cases) {
    assert.equal(decodeUtf8(bytes), expected);
  }
});

test('R-009 line endings preserve first detected style', () => {
  assert.equal(detectEol('a\r\nb\nc'), '\r\n');
  assert.equal(detectEol('a\nb\r\nc'), '\n');
  assert.equal(detectEol('plain'), '\n');
  assert.equal(toEditorText('a\r\nb\rc'), 'a\nb\nc');
  assert.equal(toFileText('a\nb', '\r\n'), 'a\r\nb');
});

test('R-017 R-019 findNext wraps and respects matchCase', () => {
  assert.deepEqual(findNext('Cat cat', 'cat', 0, true), { start: 4, end: 7 });
  assert.deepEqual(findNext('Cat cat', 'cat', 0, false), { start: 0, end: 3 });
  assert.deepEqual(findNext('cat dog', 'cat', 4, true), { start: 0, end: 3 });
  assert.equal(findNext('cat', 'missing', 0, false), null);
});

test('R-021 replaceSpan spans first to last match and treats $ literally', () => {
  const res = replaceSpan('x a y a z', 'a', '$1', true);
  assert.deepEqual(res, { start: 2, end: 7, text: '$1 y $1', count: 2 });
  assert.equal(replaceSpan('abc', 'zzz', 'x', false), null);
});

test('R-023 parseLineNumber and lineStart clamp and reject invalid input', () => {
  assert.equal(parseLineNumber('40'), 40);
  assert.equal(parseLineNumber('0'), null);
  assert.equal(parseLineNumber('abc'), null);
  assert.equal(lineStart('a\nb\nc', 2), 2);
  assert.equal(lineStart('a\nb\nc', 500), 4);
});
