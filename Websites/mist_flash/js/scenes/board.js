import { findRegion } from '../regions.js';
import { createBackground, place } from '../stage.js';
import { show } from '../router.js';
import { state, onChange } from '../state.js';
import { suspects } from '../content.js';

let unsubscribe = null;

function createFolder(suspect, region) {
  const folder = document.createElement('div');
  folder.className = 'board-folder';
  folder.setAttribute('aria-label', suspect.alias);
  place(folder, region);

  const stamp = document.createElement('span');
  stamp.className = 'board-stamp';
  stamp.textContent = 'CLUE ✓';
  folder.appendChild(stamp);

  return { folder, stamp, index: suspect.n - 1 };
}

export function enter(stageEl) {
  stageEl.appendChild(createBackground('board', 'Evidence Board'));

  const entries = [];
  for (const suspect of suspects) {
    const entry = createFolder(suspect, findRegion('board', `folder.${suspect.n}`));
    stageEl.appendChild(entry.folder);
    entries.push(entry);
  }

  const closeBtn = document.createElement('button');
  closeBtn.type = 'button';
  closeBtn.className = 'board-close';
  closeBtn.textContent = 'Close board';
  closeBtn.addEventListener('click', () => show('foyer'));
  stageEl.appendChild(place(closeBtn, findRegion('board', 'btn.close')));

  function sync() {
    for (const { stamp, index } of entries) {
      stamp.hidden = !state.keyframes[index];
    }
  }
  unsubscribe = onChange(sync);
  sync();
}

export function leave() {
  unsubscribe();
}
