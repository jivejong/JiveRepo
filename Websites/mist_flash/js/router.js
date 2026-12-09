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
  if (activeScene) activeScene.leave();
  sceneLayer.replaceChildren();
  activeScene = scenes[sceneId];
  activeScene.enter(sceneLayer);
  renderPatches(sceneLayer, sceneId);
  onSceneChange(sceneId);
}
