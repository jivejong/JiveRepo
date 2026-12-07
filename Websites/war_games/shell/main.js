import { initialState, step, WELCOME } from '../core/engine.js';
import { play, setMuted, unlock } from './audio.js';
import { drawDrawer } from './drawer.js';
import { clearScreen, flush, typeLine } from './teletype.js';
import { drawTheater } from './theater.js';

const TICK_MS = 1000;

const form = document.querySelector('#prompt');
const command = document.querySelector('#command');
let state = initialState();
let clock = null;

function dispatch(event) {
  const result = step(state, event);
  state = result.state;
  for (const item of result.out) {
    if (item.t === 'text') typeLine(item.s, state.settings.baud);
    if (item.t === 'sound') play(item.cue);
    if (item.t === 'reboot') reboot();
  }
  drawTheater(state);
  drawDrawer(state);
  if (state.phase === 2) clock ??= setInterval(() => dispatch({ type: 'tick' }), TICK_MS);
}

function reboot() {
  clearInterval(clock);
  clock = null;
  clearScreen();
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  // The echo goes through the same queue so it cannot land inside output still printing.
  typeLine(`> ${command.value}`, state.settings.baud);
  dispatch({ type: 'input', text: command.value });
  setMuted(state.settings.muted);
  command.value = '';
});

document.addEventListener('keydown', (event) => {
  unlock();
  play('key');
  if (event.key === 'Escape') flush();
});

document.addEventListener('click', unlock);

typeLine(WELCOME, state.settings.baud);
