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
