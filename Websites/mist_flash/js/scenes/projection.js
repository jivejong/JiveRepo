import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { awardKeyframe } from '../state.js';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const TARGET_INDEX = 84;

function formatMonth(index) {
  return `${MONTHS[index % 12]} ${2008 + Math.floor(index / 12)}`;
}

function regionById(id) {
  return regions.projection.find((region) => region.id === id);
}

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.projection;
  img.alt = 'Projection Room';

  const player = document.createElement('div');
  player.className = 'projection-player';
  place(player, regionById('widget.player'));
  const message = document.createElement('p');
  message.className = 'projection-message';
  player.appendChild(message);

  const scrubber = document.createElement('div');
  scrubber.className = 'projection-scrubber';
  place(scrubber, regionById('widget.scrubber'));
  const label = document.createElement('div');
  label.className = 'scrubber-label';
  label.textContent = formatMonth(0);
  const range = document.createElement('input');
  range.type = 'range';
  range.min = '0';
  range.max = '95';
  range.step = '1';
  range.value = '0';
  range.setAttribute('aria-label', 'Scrubber month');
  range.addEventListener('input', () => {
    label.textContent = formatMonth(Number(range.value));
  });
  scrubber.append(label, range);

  const confirmBtn = document.createElement('button');
  confirmBtn.type = 'button';
  confirmBtn.className = 'hotspot';
  confirmBtn.dataset.region = 'btn.keyframe';
  confirmBtn.setAttribute('aria-label', 'Confirm keyframe');
  place(confirmBtn, regionById('btn.keyframe'));
  confirmBtn.addEventListener('click', () => {
    if (Number(range.value) === TARGET_INDEX) {
      message.textContent = 'January 27, 2015';
      awardKeyframe(4);
      return;
    }
    message.textContent = 'No switch that month.';
  });

  stageEl.append(img, player, scrubber, confirmBtn);
}

export function leave() {}
