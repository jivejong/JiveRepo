import { mountStage, place } from './stage.js';
import { images, regions } from './regions.js';

function createBox(region) {
  const box = document.createElement('div');
  box.className = `region-box region-${region.kind}`;
  const label = document.createElement('span');
  label.className = 'region-label';
  label.textContent = `${region.id} (${region.kind})`;
  box.appendChild(label);
  return place(box, region);
}

function createBar(onPrev, onNext) {
  const bar = document.createElement('div');
  bar.className = 'regions-bar';

  const prev = document.createElement('button');
  prev.type = 'button';
  prev.textContent = 'Prev';
  prev.addEventListener('click', onPrev);

  const title = document.createElement('span');
  title.className = 'regions-title';

  const next = document.createElement('button');
  next.type = 'button';
  next.textContent = 'Next';
  next.addEventListener('click', onNext);

  bar.append(prev, title, next);
  return { bar, title };
}

export function mountRegionsView(stageEl) {
  const stage = mountStage(stageEl);
  const keys = Object.keys(images);
  let index = 0;

  const img = document.createElement('img');
  img.className = 'stage-bg';

  const overlay = document.createElement('div');
  const { bar, title } = createBar(
    () => render((index - 1 + keys.length) % keys.length),
    () => render((index + 1) % keys.length)
  );

  function render(nextIndex) {
    index = nextIndex;
    const key = keys[index];
    img.src = images[key];
    img.alt = key;
    title.textContent = `${key} (${index + 1}/${keys.length})`;
    overlay.replaceChildren(...regions[key].map(createBox));
  }

  stage.replaceChildren(img, overlay, bar);
  render(0);
}

const stageEl = document.getElementById('stage');
if (stageEl) {
  const hasRegions = new URLSearchParams(location.search).has('regions');
  if (hasRegions) {
    mountRegionsView(stageEl);
  } else {
    mountStage(stageEl);
    const hint = document.createElement('p');
    hint.className = 'regions-hint';
    hint.textContent = 'Open ?regions to view the region map.';
    stageEl.replaceChildren(hint);
  }
}
