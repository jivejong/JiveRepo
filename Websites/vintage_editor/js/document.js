export function createDocument() {
  const state = {
    name: null,
    handle: null,
    eol: '\n',
    dirty: false,
    restored: false
  };
  let revision = 0;
  const listeners = new Set();

  function notify() {
    for (const fn of listeners) {
      fn(getState());
    }
  }

  function getState() {
    return { ...state };
  }

  function getRevision() {
    return revision;
  }

  function newDocument() {
    state.name = null;
    state.handle = null;
    state.eol = '\n';
    state.dirty = false;
    state.restored = false;
    revision += 1;
    notify();
  }

  function loadDocument(fields) {
    state.name = fields.name ?? null;
    state.handle = fields.handle ?? null;
    state.eol = fields.eol ?? '\n';
    state.dirty = Boolean(fields.dirty);
    state.restored = Boolean(fields.restored);
    revision += 1;
    notify();
  }

  function markDirty() {
    revision += 1;
    if (!state.dirty) {
      state.dirty = true;
      notify();
    }
  }

  function markSaved(fields, savedRevision) {
    if (fields.name !== undefined) {
      state.name = fields.name;
    }
    if (fields.handle !== undefined) {
      state.handle = fields.handle;
    }
    state.restored = false;
    state.dirty = savedRevision !== undefined && savedRevision !== revision;
    notify();
  }

  function onChange(fn) {
    listeners.add(fn);
    return () => listeners.delete(fn);
  }

  return { getState, getRevision, newDocument, loadDocument, markDirty, markSaved, onChange };
}
