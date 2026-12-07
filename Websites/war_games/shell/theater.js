import { arcPoint, project } from '../core/geo.js';
import { coordinates } from '../core/wopr.js';
import { coast, ussrBorder } from './mapdata.js';

const SVG = 'http://www.w3.org/2000/svg';
const SEGMENTS = 32;

const lamp = document.querySelector('#defcon');
const trackLayer = document.querySelector('#tracks');
document.querySelector('#coast').setAttribute('d', coast);
document.querySelector('#ussr-border').setAttribute('d', ussrBorder);
document.querySelector('#cities').append(...Object.values(coordinates).map(drawCity));

export function drawTheater({ phase, wopr }) {
  document.body.classList.toggle('phase2', phase === 2);
  document.body.classList.toggle('launched', wopr.mode === 'LAUNCHED');
  lamp.textContent = `DEFCON ${wopr.defcon_level}`;
  trackLayer.replaceChildren(...wopr.vector_tracks.map(drawTrack));
}

function drawCity([lat, lon]) {
  const { x, y } = project(lat, lon);
  const dot = document.createElementNS(SVG, 'circle');
  dot.setAttribute('cx', x);
  dot.setAttribute('cy', y);
  dot.setAttribute('r', 3);
  return dot;
}

function drawTrack({ origin, destination, progress, arc_type }) {
  const from = project(...coordinates[origin]);
  const to = project(...coordinates[destination]);
  const points = Array.from({ length: SEGMENTS + 1 }, (_, i) => {
    const { x, y } = arcPoint(from, to, (progress * i) / SEGMENTS);
    return `${x},${y}`;
  });
  const line = document.createElementNS(SVG, 'polyline');
  line.setAttribute('points', points.join(' '));
  line.setAttribute('class', arc_type);
  return line;
}
