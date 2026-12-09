import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { show } from '../router.js';
import { state, on, setSwitch, awardKeyframe } from '../state.js';

const VERDICT_DELAY_MS = 1500;
let unsubscribe = null;
let verdictTimer = 0;

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.alt = 'Vault';
  stageEl.appendChild(img);

  const switchRegion = regions.vault.find((r) => r.id === 'switch');
  const switchBtn = document.createElement('button');
  switchBtn.type = 'button';
  switchBtn.className = 'hotspot vault-switch';
  switchBtn.dataset.region = 'switch';
  switchBtn.setAttribute('data-keep', '');
  switchBtn.setAttribute('aria-label', 'Kill switch');
  if (switchRegion) place(switchBtn, switchRegion);

  switchBtn.addEventListener('click', () => {
    if (!state.switchFlipped) {
      clearTimeout(verdictTimer);
      verdictTimer = 0;
      setSwitch(true);
      return;
    }
    setSwitch(false);
    awardKeyframe(6);
    verdictTimer = setTimeout(() => {
      verdictTimer = 0;
      show('verdict');
    }, VERDICT_DELAY_MS);
  });

  stageEl.appendChild(switchBtn);

  function sync() {
    img.src = state.switchFlipped ? images.vaultOn : images.vault;
    switchBtn.setAttribute('aria-pressed', String(state.switchFlipped));
  }

  unsubscribe = on('change', sync);
  sync();
}

export function leave() {
  clearTimeout(verdictTimer);
  verdictTimer = 0;
  if (!unsubscribe) return;
  unsubscribe();
  unsubscribe = null;
}
