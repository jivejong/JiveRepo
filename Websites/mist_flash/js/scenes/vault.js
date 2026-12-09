import { images, findRegion } from '../regions.js';
import { createBackground, createHotspot } from '../stage.js';
import { show } from '../router.js';
import { state, onChange, setSwitch, awardKeyframe } from '../state.js';

const VERDICT_DELAY_MS = 1500;
let unsubscribe = null;
let verdictTimer = 0;

export function enter(stageEl) {
  const img = createBackground('vault', 'Vault');
  stageEl.appendChild(img);

  const switchBtn = createHotspot(findRegion('vault', 'switch'), 'Kill switch', () => {
    if (!state.switchFlipped) {
      clearTimeout(verdictTimer);
      setSwitch(true);
      return;
    }
    setSwitch(false);
    awardKeyframe(6);
    verdictTimer = setTimeout(() => show('verdict'), VERDICT_DELAY_MS);
  });
  switchBtn.setAttribute('data-keep', '');
  stageEl.appendChild(switchBtn);

  function sync() {
    img.src = state.switchFlipped ? images.vaultOn : images.vault;
    switchBtn.setAttribute('aria-pressed', String(state.switchFlipped));
  }

  unsubscribe = onChange(sync);
  sync();
}

export function leave() {
  clearTimeout(verdictTimer);
  unsubscribe();
}
