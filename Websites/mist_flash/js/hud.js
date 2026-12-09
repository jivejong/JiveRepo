import { state, on, setMuted, setReducedMotion } from './state.js';
import { suspects, hints } from './content.js';

function createFrame(suspect) {
  const frame = document.createElement('div');
  frame.className = 'timeline-frame';
  frame.dataset.frame = String(suspect.n);
  frame.dataset.earned = 'false';
  frame.title = suspect.alias;

  const dot = document.createElement('span');
  dot.className = 'timeline-dot';

  const num = document.createElement('span');
  num.className = 'timeline-num';
  num.textContent = String(suspect.n);

  frame.append(dot, num);
  return frame;
}

function createToggle(onClick) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'hud-toggle';
  btn.setAttribute('data-keep', '');
  btn.addEventListener('click', onClick);
  return btn;
}

function buildHudNodes(onBack) {
  const backBtn = document.createElement('button');
  backBtn.type = 'button';
  backBtn.className = 'hud-back';
  backBtn.textContent = '← Foyer';
  backBtn.addEventListener('click', onBack);

  const hintEl = document.createElement('p');
  hintEl.className = 'hud-hint';
  hintEl.hidden = true;

  const timeline = document.createElement('div');
  timeline.className = 'hud-timeline';
  const frames = suspects.map(createFrame);
  timeline.append(...frames);

  const soundBtn = createToggle(() => setMuted(!state.muted));
  const motionBtn = createToggle(() => setReducedMotion(!state.reducedMotion));

  const controls = document.createElement('div');
  controls.className = 'hud-controls';
  controls.append(soundBtn, motionBtn);

  const right = document.createElement('div');
  right.className = 'hud-right';
  right.append(timeline, controls);

  return { backBtn, hintEl, timeline, frames, soundBtn, motionBtn, right };
}

export function mountHud(hudEl, onBack) {
  const { backBtn, hintEl, timeline, frames, soundBtn, motionBtn, right } = buildHudNodes(onBack);
  let currentScene = '';

  hudEl.replaceChildren(backBtn, hintEl, right);

  function syncHint() {
    const showHint = Boolean(state.hintShown[currentScene] && hints[currentScene]);
    hintEl.hidden = !showHint;
    hintEl.textContent = showHint ? `Hint: ${hints[currentScene]}` : '';
  }

  function sync() {
    frames.forEach((frame, index) => {
      const earned = Boolean(state.keyframes[index]);
      frame.classList.toggle('earned', earned);
      frame.dataset.earned = String(earned);
    });
    soundBtn.textContent = state.muted ? 'Sound: off' : 'Sound: on';
    soundBtn.setAttribute('aria-pressed', String(state.muted));
    motionBtn.textContent = state.reducedMotion ? 'Motion: off' : 'Motion: on';
    motionBtn.setAttribute('aria-pressed', String(state.reducedMotion));
    syncHint();
  }

  on('change', sync);
  sync();

  return {
    setScene(sceneId) {
      currentScene = sceneId;
      backBtn.hidden = sceneId === 'foyer' || sceneId === 'intro' || sceneId === 'verdict';
      timeline.hidden = sceneId === 'intro';
      syncHint();
    },
  };
}
