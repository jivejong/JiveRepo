import { state, on } from '../state.js';
import { show } from '../router.js';

const LOAD_MS = 3000;
const INTRO_MS = 8000;

let rafId = 0;
let enterTimer = 0;
let unsubscribe = null;

function createIntroDom() {
  const screen = document.createElement('div');
  screen.className = 'intro-screen';

  const content = document.createElement('div');
  content.className = 'intro-content';

  const loader = document.createElement('div');
  loader.className = 'intro-loader';
  const pctEl = document.createElement('p');
  pctEl.className = 'intro-pct';
  pctEl.textContent = 'Loading… 0%';
  const bar = document.createElement('div');
  bar.className = 'intro-bar';
  const fill = document.createElement('div');
  fill.className = 'intro-bar-fill';
  bar.appendChild(fill);
  loader.append(pctEl, bar);

  const title = document.createElement('h1');
  title.className = 'intro-title';
  title.textContent = 'Who Killed Flash?';

  const subtitle = document.createElement('p');
  subtitle.className = 'intro-subtitle';
  subtitle.textContent = 'A case in six keyframes';

  const enterBtn = document.createElement('button');
  enterBtn.type = 'button';
  enterBtn.className = 'intro-enter';
  enterBtn.textContent = 'Enter';
  enterBtn.hidden = true;
  enterBtn.addEventListener('click', () => show('foyer'));

  const skipBtn = document.createElement('button');
  skipBtn.type = 'button';
  skipBtn.className = 'intro-skip';
  skipBtn.textContent = 'Skip Intro';
  skipBtn.addEventListener('click', () => show('foyer'));

  content.append(loader, title, subtitle, enterBtn);
  screen.append(content, skipBtn);
  return { screen, pctEl, enterBtn };
}

export function enter(stageEl) {
  const { screen, pctEl, enterBtn } = createIntroDom();
  stageEl.appendChild(screen);

  function applyReducedMotion() {
    if (!state.reducedMotion) return;
    cancelAnimationFrame(rafId);
    rafId = 0;
    clearTimeout(enterTimer);
    enterTimer = 0;
    pctEl.textContent = 'Loading… 100%';
    enterBtn.hidden = false;
  }

  unsubscribe = on('change', applyReducedMotion);
  if (state.reducedMotion) {
    applyReducedMotion();
    return;
  }

  const start = performance.now();
  function tick(now) {
    const pct = Math.min(100, Math.round(((now - start) / LOAD_MS) * 100));
    pctEl.textContent = `Loading… ${pct}%`;
    rafId = pct < 100 ? requestAnimationFrame(tick) : 0;
  }

  rafId = requestAnimationFrame(tick);
  enterTimer = setTimeout(() => {
    enterBtn.hidden = false;
  }, INTRO_MS);
}

export function leave() {
  cancelAnimationFrame(rafId);
  rafId = 0;
  clearTimeout(enterTimer);
  enterTimer = 0;
  if (unsubscribe) {
    unsubscribe();
    unsubscribe = null;
  }
}
