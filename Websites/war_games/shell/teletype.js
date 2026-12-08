import { play } from './audio.js';

const FRAME_MS = 20;

const terminal = document.querySelector('#terminal');
const paper = terminal.appendChild(new Text());
let queue = '';
let timer = null;
let charactersPerSecond = 0;
// Slow rates earn less than one character per frame, so the fraction carries over.
let earned = 0;
// Timers fire late, so pacing counts elapsed time rather than frames.
let lastFrame = 0;

export function typeLine(line, baud) {
  charactersPerSecond = baud / 10;
  queue += `${line}\n`;
  if (timer) return;
  lastFrame = performance.now();
  timer = setInterval(typeFrame, FRAME_MS);
}

export function flush() {
  reveal(queue.length);
}

export function clearScreen() {
  clearInterval(timer);
  timer = null;
  queue = '';
  paper.data = '';
}

function typeFrame() {
  const now = performance.now();
  earned += (charactersPerSecond * (now - lastFrame)) / 1000;
  lastFrame = now;
  const count = Math.floor(earned);
  earned -= count;
  // One click per frame, not per character: fast rates would otherwise smear into noise.
  if (count) play('tty');
  reveal(count);
}

function reveal(count) {
  paper.appendData(queue.slice(0, count));
  queue = queue.slice(count);
  terminal.scrollTop = terminal.scrollHeight;
  if (queue) return;
  clearInterval(timer);
  timer = null;
}
