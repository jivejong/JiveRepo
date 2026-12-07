import test from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const ASSET_DIRS = ['css', 'js', 'skins', 'fonts', 'icons'];

function collectAssets(dir, prefix, out = []) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const rel = `${prefix}/${entry.name}`;
    if (entry.isDirectory()) {
      collectAssets(join(dir, entry.name), rel, out);
    } else {
      out.push(rel);
    }
  }
  return out;
}

test('R-048 sw.js FILES includes every app asset, index.html, and manifest', () => {
  const root = process.cwd();
  const swText = readFileSync(join(root, 'sw.js'), 'utf8');
  const match = swText.match(/const FILES = \[([\s\S]*?)\];/);
  assert.ok(match, 'FILES array not found in sw.js');
  const listed = new Set([...match[1].matchAll(/'([^']+)'/g)].map((m) => m[1]));

  const expected = ['./index.html', './manifest.webmanifest'];
  for (const dir of ASSET_DIRS) {
    collectAssets(join(root, dir), `./${dir}`, expected);
  }
  for (const file of expected) {
    assert.ok(listed.has(file), `Missing from sw.js FILES: ${file}`);
  }
});
