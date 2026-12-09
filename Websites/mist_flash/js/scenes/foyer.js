import { regions } from '../regions.js';
import { createBackground, createHotspot } from '../stage.js';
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
  }, SEALED_MS);
}

export function enter(stageEl) {
  stageEl.appendChild(createBackground('foyer', 'Foyer'));

  const noticeEl = document.createElement('p');
  noticeEl.className = 'foyer-notice';
  noticeEl.setAttribute('role', 'status');
  noticeEl.hidden = true;

  for (const region of regions.foyer) {
    const onClick = region.id === 'door.vault'
      ? () => handleVaultClick(noticeEl)
      : () => show(TARGETS[region.id]);
    stageEl.appendChild(createHotspot(region, LABELS[region.id], onClick));
  }
  stageEl.appendChild(noticeEl);
}

export function leave() {
  clearTimeout(noticeTimer);
}
