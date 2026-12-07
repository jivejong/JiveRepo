import assert from 'node:assert/strict';
import { test } from 'node:test';
import { arcPoint, project } from '../core/geo.js';

test('R-006 arcs start and end on their projected cities', () => {
  const from = project(80, -170);
  const to = project(20, 180);
  assert.deepEqual([from, to], [{ x: 0, y: 0 }, { x: 1000, y: 400 }]);
  assert.deepEqual(arcPoint(from, to, 0), from);
  assert.deepEqual(arcPoint(from, to, 1), to);
});
