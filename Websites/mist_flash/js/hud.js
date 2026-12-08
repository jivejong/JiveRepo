import { state, on } from './state.js';
import { suspects } from './content.js';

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

export function mountHud(hudEl, onBack) {
  const backBtn = document.createElement('button');
  backBtn.type = 'button';
  backBtn.className = 'hud-back';
  backBtn.textContent = '← Foyer';
  backBtn.addEventListener('click', onBack);

  const timeline = document.createElement('div');
  timeline.className = 'hud-timeline';
  const frames = suspects.map(createFrame);
  timeline.append(...frames);

  hudEl.replaceChildren(backBtn, timeline);

  function syncTimeline() {
    frames.forEach((frame, index) => {
      const earned = Boolean(state.keyframes[index]);
      frame.classList.toggle('earned', earned);
      frame.dataset.earned = String(earned);
    });
  }

  on('change', syncTimeline);
  syncTimeline();

  return {
    setScene(sceneId) {
      backBtn.hidden = sceneId === 'foyer';
    },
  };
}
