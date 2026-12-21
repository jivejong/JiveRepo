/**
 * lib/api.js
 *
 * All API calls to the Express server.
 * Centralised here so the server URL is in one place,
 * and offline detection is handled consistently.
 */

// Relative by default so the app works same-origin behind HTTPS (Caddy /
// Tailscale) in production — which is required for the service worker anyway.
// In dev, the Vite proxy forwards /api to the server (see vite.config.js), so
// relative also works there. Set VITE_API_URL only for a cross-origin setup.
const BASE = import.meta.env.VITE_API_URL || '';

// R-121: a request that gets no answer ends with an error so sync can report it.
const REQUEST_TIMEOUT_MS = 15_000;

async function send(method, path, body) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json' },
  };
  if (body !== undefined) opts.body = JSON.stringify(body);

  const res = await fetch(`${BASE}${path}`, { ...opts, signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS) });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    const error = new Error(err.error || `HTTP ${res.status}`);
    error.status = res.status;
    if (typeof err.code === 'string') error.code = err.code;
    if (typeof err.category === 'string') error.category = err.category;
    throw error;
  }
  return res;
}

async function request(method, path, body) {
  const res = await send(method, path, body);
  const result = await res.json();
  if (res.headers.get('X-Operation-Replayed') === 'true' && result && typeof result === 'object') {
    Object.defineProperty(result, '_operation_replayed', { value: true });
  }
  return result;
}

const get    = (path)        => request('GET',    path);
const post   = (path, body)  => request('POST',   path, body);
const put    = (path, body)  => request('PUT',    path, body);
const del    = (path, body)  => request('DELETE', path, body);

// ── Songs ────────────────────────────────────────────────────────────────────
export const songs = {
  list:      ()            => get('/api/songs'),
  get:       (id)          => get(`/api/songs/${id}`),
  create:    (data)        => post('/api/songs', data),
  update:    (id, data)    => put(`/api/songs/${id}`, data),
  remove:    (id, data)    => del(`/api/songs/${id}`, data),
};

// ── Tags ─────────────────────────────────────────────────────────────────────
export const tags = {
  all:    ()                       => get('/api/tags'),
};

export const tagDefinitions = {
  all: () => get('/api/tag-definitions'),
  create: (category, name) => post('/api/tag-definitions', { category, name }),
  rename: (category, id, name) => put(`/api/tag-definitions/${category}/${id}`, { name }),
  remove: (category, id, decision) => del(`/api/tag-definitions/${category}/${id}`, decision),
};

// ── Setlists ──────────────────────────────────────────────────────────────────
export const setlists = {
  all:         ()               => get('/api/setlists'),
  get:         (id)             => get(`/api/setlists/${id}`),
  mutate:      operation       => post('/api/setlists/mutations', operation),
};

// ── Full library export (for offline sync) ────────────────────────────────────
// Returns { songs: [...full songs incl. chart_content...], facets, exported_at }
export const library = () => get('/api/export');

// ── Word export (R-135 to R-137) ─────────────────────────────────────────────
// The selection is described in server/exportSelection.js.
export async function exportWord(selection) {
  const res = await send('POST', '/api/export/docx', selection);
  const named = /filename="([^"]+)"/.exec(res.headers.get('Content-Disposition') || '');
  return { blob: await res.blob(), filename: named?.[1] || 'chord-charts.docx' };
}

// Outside the service worker's /api/ cache, so an answer comes from the server itself.
export const health = () => get('/healthz');

// ── Stats & import ───────────────────────────────────────────────────────────
export const stats  = () => get('/api/stats');

