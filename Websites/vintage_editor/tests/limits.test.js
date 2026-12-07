import test from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { extname, join } from 'node:path';

const EXTS = new Set(['.js', '.css', '.html', '.webmanifest']);
const SKIP = new Set(['docs', 'spikes', 'fonts', 'node_modules', '.git']);

function collectFiles(dir, out = []) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (!SKIP.has(entry.name)) {
        collectFiles(join(dir, entry.name), out);
      }
    } else if (EXTS.has(extname(entry.name))) {
      out.push(join(dir, entry.name));
    }
  }
  return out;
}

test('R-004 constraint: no source file exceeds 300 lines', () => {
  const files = collectFiles(process.cwd());
  for (const file of files) {
    const lines = readFileSync(file, 'utf8').split(/\r?\n/).length;
    assert.ok(lines <= 300, `${file} has ${lines} lines (limit 300)`);
  }
});
