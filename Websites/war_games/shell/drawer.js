import { snapshot } from '../core/engine.js';

const drawer = document.querySelector('#drawer');

export function drawDrawer(state) {
  drawer.hidden = !state.settings.debug;
  if (drawer.hidden) return;
  drawer.textContent = JSON.stringify(snapshot(state), null, 2);
}
