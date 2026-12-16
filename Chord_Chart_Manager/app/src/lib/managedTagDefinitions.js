import * as api from './api.js';
import * as cache from './cache.js';

export const MANAGED_TAG_DEFINITIONS_CACHE_KEY = 'managed_tag_definitions';

const unavailable = error => ({ definitions: null, source: 'unavailable', cacheWarning: '', error });
const fromCache = definitions => ({ definitions, source: 'cache', cacheWarning: '', error: '' });
const isDefinitionSet = value => Boolean(value) && Array.isArray(value.genres) && Array.isArray(value.vibes);

async function loadSavedDefinitionsOffline() {
  let saved;
  try {
    saved = await cache.getMeta(MANAGED_TAG_DEFINITIONS_CACHE_KEY);
  } catch (error) {
    return unavailable(`Could not read saved definitions: ${error.message || 'local storage unavailable'}. Connect to load definitions before adding assignments.`);
  }
  if (!isDefinitionSet(saved)) {
    return unavailable('No saved definitions are available offline. Connect to load definitions before adding assignments.');
  }
  return fromCache(saved);
}

async function loadSavedDefinitionsAfterServerFailure(serverError) {
  let saved;
  try {
    saved = await cache.getMeta(MANAGED_TAG_DEFINITIONS_CACHE_KEY);
  } catch (cacheError) {
    return unavailable(`Could not load definitions from the server or local storage: ${cacheError.message || serverError.message || 'request unavailable'}.`);
  }
  if (!isDefinitionSet(saved)) {
    return unavailable(`Could not reach the server and no saved definitions are available: ${serverError.message || 'request unavailable'}.`);
  }
  return fromCache(saved);
}

/** Load managed definitions, preserving a cached copy for offline editing. */
export async function loadManagedTagDefinitions(online) {
  if (!online) return loadSavedDefinitionsOffline();

  let definitions;
  try {
    definitions = await api.tagDefinitions.all();
  } catch (serverError) {
    return loadSavedDefinitionsAfterServerFailure(serverError);
  }
  let cacheWarning = '';
  try {
    await cache.setMeta(MANAGED_TAG_DEFINITIONS_CACHE_KEY, definitions);
  } catch (error) {
    cacheWarning = `Definitions loaded, but the offline copy could not be saved: ${error.message || 'local storage unavailable'}.`;
  }
  return { definitions, source: 'server', cacheWarning, error: '' };
}
