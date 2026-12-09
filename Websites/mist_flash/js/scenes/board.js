import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { show } from '../router.js';
import { state, on } from '../state.js';
import { suspects } from '../content.js';

let unsubscribe = null;

function createFolder(suspect, region) {
  const folder = document.createElement('div');
  folder.className = 'board-folder';
  folder.dataset.region = region.id;
  folder.dataset.suspect = String(suspect.n);
  folder.dataset.alias = suspect.alias;
  folder.setAttribute('aria-label', suspect.alias);
  place(folder, region);

  const stamp = document.createElement('span');
  stamp.className = 'board-stamp';
  stamp.textContent = 'CLUE ✓';
  folder.appendChild(stamp);

  return { folder, stamp, index: suspect.n - 1 };
}

export function enter(stageEl) {
  const regionById = new Map(regions.board.map((r) => [r.id, r]));
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.board;
  img.alt = 'Evidence Board';
  stageEl.appendChild(img);

  const entries = [];
  for (const suspect of suspects) {
    const region = regionById.get(`folder.${suspect.n}`);
    if (!region) continue;
    const entry = createFolder(suspect, region);
    stageEl.appendChild(entry.folder);
    entries.push(entry);
  }

  const closeRegion = regionById.get('btn.close');
  if (closeRegion) {
    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'board-close';
    closeBtn.dataset.region = 'btn.close';
    closeBtn.textContent = 'Close board';
    closeBtn.addEventListener('click', () => show('foyer'));
    stageEl.appendChild(place(closeBtn, closeRegion));
  }

  function sync() {
    for (const { folder, stamp, index } of entries) {
      const earned = Boolean(state.keyframes[index]);
      folder.dataset.earned = String(earned);
      stamp.hidden = !earned;
    }
  }
  unsubscribe = on('change', sync);
  sync();
}

export function leave() {
  if (!unsubscribe) return;
  unsubscribe();
  unsubscribe = null;
}
