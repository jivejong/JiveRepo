import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { show } from '../router.js';
import { state } from '../state.js';

const SEALED_MS = 2500;
let noticeTimer = 0;

const TARGETS = {
  'door.memo': 'memo',
  'door.gallery': 'gallery',
  'door.booth': 'booth',
  'door.projection': 'projection',
  'door.server': 'server',
  'desk.board': 'board',
};

const LABELS = {
  'door.memo': 'Memo Study',
  'door.gallery': 'Vector Gallery',
  'door.booth': 'Audio Booth',
  'door.projection': 'Projection Room',
  'door.server': 'Server Ward',
  'door.vault': 'Vault',
  'desk.board': 'Evidence Board',
};

function handleVaultClick(noticeEl) {
  const earned = state.keyframes.slice(0, 5).filter(Boolean).length;
  if (earned >= 5) {
    show('vault');
    return;
  }
  clearTimeout(noticeTimer);
  noticeEl.textContent = `The vault is sealed. Keyframes: ${earned}/5.`;
  noticeEl.hidden = false;
  noticeTimer = setTimeout(() => {
    noticeEl.hidden = true;
    noticeTimer = 0;
  }, SEALED_MS);
}

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.foyer;
  img.alt = 'Foyer';
  stageEl.appendChild(img);

  const noticeEl = document.createElement('p');
  noticeEl.className = 'foyer-notice';
  noticeEl.setAttribute('role', 'status');
  noticeEl.hidden = true;

  for (const region of regions.foyer) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'hotspot';
    btn.dataset.region = region.id;
    btn.setAttribute('aria-label', LABELS[region.id] || region.id);
    place(btn, region);
    const target = TARGETS[region.id];
    if (target) btn.addEventListener('click', () => show(target));
    else if (region.id === 'door.vault') btn.addEventListener('click', () => handleVaultClick(noticeEl));
    stageEl.appendChild(btn);
  }
  stageEl.appendChild(noticeEl);
}

export function leave() {
  clearTimeout(noticeTimer);
  noticeTimer = 0;
}
