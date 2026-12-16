// localStorage, or null when the browser denies access to it.
export function deviceStorage() {
  try { return globalThis.localStorage; } catch { return null; }
}
