import assert from 'node:assert/strict';
import { readdirSync, statSync } from 'node:fs';
import { join, sep } from 'node:path';
import { test } from 'node:test';

const root = join(import.meta.dirname, '..');

test('D-013 shipped HTML, CSS, and JS stay within 130 KB', () => {
  const shipped = readdirSync(root, { recursive: true }).filter(
    (path) => /\.(html|css|js)$/.test(path) && !['tests', 'docs'].includes(path.split(sep)[0]),
  );
  const bytes = shipped.reduce((sum, path) => sum + statSync(join(root, path)).size, 0);
  assert.ok(bytes <= 133_120, `${bytes} bytes shipped`);
});
