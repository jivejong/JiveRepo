import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { show } from '../router.js';

const TARGETS = {
  'door.memo': 'memo',
  'door.gallery': 'gallery',
  'door.booth': 'booth',
  'door.projection': 'projection',
  'door.server': 'server',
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

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.foyer;
  img.alt = 'Foyer';
  stageEl.appendChild(img);

  for (const region of regions.foyer) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'hotspot';
    btn.dataset.region = region.id;
    btn.setAttribute('aria-label', LABELS[region.id] || region.id);
    place(btn, region);
    const target = TARGETS[region.id];
    if (target) btn.addEventListener('click', () => show(target));
    stageEl.appendChild(btn);
  }
}

export function leave() {}
