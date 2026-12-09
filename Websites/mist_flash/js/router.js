import { state } from './state.js';
import { renderPatches } from './stage.js';

let sceneLayer = null;
let scenes = {};
let onSceneChange = null;
let activeScene = null;

export function initRouter(sceneLayerEl, sceneMap, onChange) {
  sceneLayer = sceneLayerEl;
  scenes = sceneMap;
  onSceneChange = onChange;
}

export function show(sceneId) {
  if (sceneId === 'verdict' && !state.keyframes[5]) return;
  const nextScene = scenes[sceneId];
  if (!nextScene || !sceneLayer) return;
  if (activeScene) activeScene.leave();
  sceneLayer.replaceChildren();
  activeScene = nextScene;
  activeScene.enter(sceneLayer);
  renderPatches(sceneLayer, sceneId);
  if (onSceneChange) onSceneChange(sceneId);
}
