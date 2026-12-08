import { mountStage } from './stage.js';
import { initRouter, show } from './router.js';
import { mountHud } from './hud.js';
import * as foyer from './scenes/foyer.js';
import { createRoom } from './scenes/room.js';
import * as projection from './scenes/projection.js';

const stageEl = document.getElementById('stage');

if (new URLSearchParams(location.search).has('regions')) {
  import('./regionsView.js');
} else if (stageEl) {
  const stage = mountStage(stageEl);
  const sceneLayer = document.createElement('div');
  sceneLayer.className = 'scene-layer';
  const hudEl = document.createElement('div');
  hudEl.className = 'hud';
  stage.replaceChildren(sceneLayer, hudEl);

  const hud = mountHud(hudEl, () => show('foyer'));
  initRouter(
    sceneLayer,
    {
      foyer,
      memo: createRoom('memo'),
      gallery: createRoom('gallery'),
      booth: createRoom('booth'),
      projection,
      server: createRoom('server'),
    },
    (sceneId) => hud.setScene(sceneId)
  );
  show('foyer');
}
