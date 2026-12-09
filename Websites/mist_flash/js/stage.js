import { images, regions } from './regions.js';

export function place(node, region) {
  node.style.position = 'absolute';
  node.style.left = `${region.x}%`;
  node.style.top = `${region.y}%`;
  node.style.width = `${region.w}%`;
  node.style.height = `${region.h}%`;
  return node;
}

export function createBackground(sceneId, alt) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images[sceneId];
  img.alt = alt;
  return img;
}

export function createHotspot(region, label, onClick) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'hotspot';
  btn.setAttribute('aria-label', label);
  btn.addEventListener('click', onClick);
  return place(btn, region);
}

function createPatchNode(patch) {
  const el = document.createElement('div');
  el.className = 'art-patch';
  place(el, patch);
  el.style.backgroundColor = patch.bg;
  if (patch.text) {
    el.style.color = patch.fg;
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

  sceneLayer.querySelector('.stage-bg').insertAdjacentElement('afterend', layer);
}
