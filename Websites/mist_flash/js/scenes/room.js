import { images } from '../regions.js';

export function createRoom(sceneId) {
  return {
    enter(stageEl) {
      const img = document.createElement('img');
      img.className = 'stage-bg';
      img.src = images[sceneId];
      img.alt = sceneId;
      stageEl.appendChild(img);
    },
    leave() {},
  };
}
