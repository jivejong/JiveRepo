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
  const nextScene = scenes[sceneId];
  if (!nextScene || !sceneLayer) return;
  if (activeScene) activeScene.leave();
  sceneLayer.replaceChildren();
  activeScene = nextScene;
  activeScene.enter(sceneLayer);
  if (onSceneChange) onSceneChange(sceneId);
}
