// Equirectangular crop of longitude -170..180 and latitude 20..80 onto a 1000 by 400 map.
export function project(lat, lon) {
  return { x: ((lon + 170) / 350) * 1000, y: ((80 - lat) / 60) * 400 };
}

// Point at progress p (0 to 1) on a quadratic Bezier that bows upward between a and b.
export function arcPoint(a, b, p) {
  const lift = 0.3 * Math.hypot(b.x - a.x, b.y - a.y);
  const control = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 - lift };
  const along = (start, middle, end) => (1 - p) ** 2 * start + 2 * (1 - p) * p * middle + p ** 2 * end;
  return { x: along(a.x, control.x, b.x), y: along(a.y, control.y, b.y) };
}
