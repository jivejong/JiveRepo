import { regions } from './regions.js';

export function mountStage(el) {
  el.classList.add('stage');
  return el;
}

export function place(node, region) {
  node.style.position = 'absolute';
  node.style.left = `${region.x}%`;
  node.style.top = `${region.y}%`;
  node.style.width = `${region.w}%`;
  node.style.height = `${region.h}%`;
  return node;
}

function createPatchNode(patch) {
  const el = document.createElement('div');
  el.className = 'art-patch';
  el.dataset.patch = patch.id;
  place(el, patch);
  if (patch.bg) el.style.backgroundColor = patch.bg;
  if (patch.text) {
    if (patch.fg) el.style.color = patch.fg;
    el.textContent = patch.text;
    if (patch.id === 'patch.audio_year') el.classList.add('art-patch-tag');
    return el;
  }
  el.classList.add('art-patch-icon');
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', 'art-patch-svg');
  svg.setAttribute('viewBox', '0 0 64 64');
  const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
  use.setAttribute('href', '#dead-plugin');
  svg.appendChild(use);
  el.appendChild(svg);
  return el;
}

export function renderPatches(sceneLayer, sceneId) {
  const patches = (regions[sceneId] || []).filter((region) => region.kind === 'patch');
  if (patches.length === 0) return;

  const layer = document.createElement('div');
  layer.className = 'patch-layer';
  layer.setAttribute('aria-hidden', 'true');
  for (const patch of patches) layer.appendChild(createPatchNode(patch));

  const bg = sceneLayer.querySelector('.stage-bg');
  if (bg) bg.insertAdjacentElement('afterend', layer);
  else sceneLayer.prepend(layer);
}
