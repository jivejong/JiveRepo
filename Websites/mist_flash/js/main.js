import { initRouter, show } from './router.js';
import { mountHud } from './hud.js';
import { state, onChange } from './state.js';
import { unlock, setMuted as setAudioMuted } from './audio.js';
import { initKillSwitch } from './killswitch.js';
import * as intro from './scenes/intro.js';
import * as foyer from './scenes/foyer.js';
import * as memo from './scenes/memo.js';
import * as gallery from './scenes/gallery.js';
import * as booth from './scenes/booth.js';
import * as projection from './scenes/projection.js';
import * as server from './scenes/server.js';
import * as board from './scenes/board.js';
import * as vault from './scenes/vault.js';
import * as verdict from './scenes/verdict.js';

const stageEl = document.getElementById('stage');
stageEl.classList.add('stage');
const sceneLayer = document.createElement('div');
sceneLayer.className = 'scene-layer';
const hudEl = document.createElement('div');
hudEl.className = 'hud';
stageEl.replaceChildren(sceneLayer, hudEl);

// click, not pointerdown, so that keyboard activation also unlocks audio
document.addEventListener('click', unlock, { once: true, capture: true });
initKillSwitch(document.documentElement);

function syncStageSettings() {
  setAudioMuted(state.muted);
  stageEl.classList.toggle('reduced-motion', state.reducedMotion);
}

onChange(syncStageSettings);
syncStageSettings();

const hud = mountHud(hudEl, () => show('foyer'));
initRouter(
  sceneLayer,
  {
    intro,
    foyer,
    memo,
    gallery,
    booth,
    projection,
    server,
    board,
    vault,
    verdict,
  },
  hud.setScene
);
show('intro');
