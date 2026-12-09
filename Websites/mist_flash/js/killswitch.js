import { state, onChange } from './state.js';

function guardEvent(event) {
  if (!state.switchFlipped) return;
  const target = event.target.closest('button, input');
  if (!target || target.hasAttribute('data-keep')) return;
  event.preventDefault();
  event.stopImmediatePropagation();
}

export function initKillSwitch(rootEl) {
  const symbol = document.getElementById('dead-plugin');
  const viewBox = symbol.getAttribute('viewBox');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${viewBox}">${symbol.innerHTML}</svg>`;
  rootEl.style.setProperty('--dead-plugin-icon', `url("data:image/svg+xml,${encodeURIComponent(svg)}")`);
  document.addEventListener('pointerdown', guardEvent, { capture: true });
  document.addEventListener('click', guardEvent, { capture: true });
  document.addEventListener('keydown', guardEvent, { capture: true });

  function sync() {
    rootEl.classList.toggle('killed', state.switchFlipped);
  }
  onChange(sync);
  sync();
}
