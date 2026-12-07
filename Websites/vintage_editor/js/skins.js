import { DEFAULT_SKIN, SKINS } from '../skins/registry.js';

function measureScrollbarWidth() {
  const probe = document.createElement('div');
  probe.style.cssText = 'position:absolute;top:-9999px;width:100px;height:100px;overflow:scroll;';
  document.body.appendChild(probe);
  const width = probe.offsetWidth - probe.clientWidth;
  probe.remove();
  return width;
}

export function createSkinManager(textarea, storage) {
  const loaded = new Map();
  const listeners = new Set();
  const scrollbarWidth = measureScrollbarWidth();
  let active = null;

  async function loadSkins() {
    for (const id of SKINS) {
      const link = document.createElement('link');
      link.rel = 'stylesheet';
      link.href = `./skins/${id}/skin.css`;
      document.head.appendChild(link);
      const mod = await import(`../skins/${id}/skin.js`);
      loaded.set(id, mod.default);
    }
  }

  function applySkin(id) {
    const skin = loaded.get(id) ?? loaded.get(DEFAULT_SKIN);
    active = skin;
    document.documentElement.dataset.skin = skin.id;
    textarea.style.textTransform = skin.uppercase ? 'uppercase' : 'none';
    textarea.style.width = skin.columns
      ? `min(100%, calc(${skin.columns}ch + ${scrollbarWidth}px))`
      : '100%';
    return skin;
  }

  async function chooseSkin(id) {
    if (active && active.id === id) {
      return;
    }
    const selStart = textarea.selectionStart;
    const selEnd = textarea.selectionEnd;
    const scrollTop = textarea.scrollTop;
    const scrollLeft = textarea.scrollLeft;

    const skin = applySkin(id);
    const prefs = storage.readPrefs();
    storage.writePrefs({ ...prefs, skin: skin.id });

    textarea.setSelectionRange(selStart, selEnd);
    textarea.scrollTop = scrollTop;
    textarea.scrollLeft = scrollLeft;

    for (const fn of listeners) {
      await fn(skin);
    }
  }

  function getActive() {
    return active;
  }

  function list() {
    return SKINS.map((id) => loaded.get(id)).filter(Boolean);
  }

  function onChange(fn) {
    listeners.add(fn);
    return () => listeners.delete(fn);
  }

  return { loadSkins, applySkin, chooseSkin, getActive, list, onChange };
}
