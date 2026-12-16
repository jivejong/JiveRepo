/**
 * Load a chart from IndexedDB first, then refresh it from the server when the
 * browser reports a connection. A pending local mutation remains authoritative
 * while a background GET is in flight.
 */
export async function loadChartSong(id, {
  online,
  readCached,
  resolveId,
  fetchRemote,
  deleteCachedIfUnchanged,
  writeCachedIfUnchanged,
  onCached,
  onRemote,
}) {
  // IndexedDB resolves a successful miss to undefined, while the conditional
  // writer represents absence as null. A failed read leaves `cached` undefined,
  // so the conditional write declines and the server copy is shown uncached.
  let cached;
  try {
    cached = (await readCached(id)) ?? null;
  } catch { /* handled by the undefined snapshot above */ }
  if (cached?._sync?.operation === 'delete') {
    onCached?.(null);
    return null;
  }
  if (cached) onCached?.(cached);
  if (!online || cached?._sync || String(id).startsWith('local-')) return cached;

  try {
    const remote = await fetchRemote(await resolveId(id));
    // Any intervening cache change wins over this older in-flight snapshot,
    // including an acknowledged update whose queue marker has been cleared.
    const latest = await readLatest(readCached, id);
    const safe = selectCurrentSnapshot(cached, latest);
    if (!safe.applyRemote) {
      onCached?.(safe.song);
      return safe.song;
    }

    let persisted = false;
    try {
      persisted = await writeCachedIfUnchanged(id, cached, remote);
    } catch { /* the response is still shown, just not cached */ }
    if (persisted) {
      // The atomic write protects the snapshot up to its commit. A different
      // tab can still edit or remove the record before this continuation runs;
      // prefer that newer cache state before publishing the accepted response.
      const afterPersist = await readLatest(readCached, id);
      const current = selectCurrentSnapshot(remote, afterPersist);
      if (!current.applyRemote) {
        onCached?.(current.song);
        return current.song;
      }
      onRemote?.(remote);
      return remote;
    }

    // The cache may have changed after the pre-write comparison. Preserve that
    // state; never turn a failed conditional write into an unconditional put.
    const afterWrite = await readLatest(readCached, id);
    const current = selectCurrentSnapshot(cached, afterWrite);
    if (afterWrite.available && !current.applyRemote) {
      onCached?.(current.song);
      return current.song;
    }
    onRemote?.(remote);
    return remote;
  } catch (error) {
    if (error?.status === 404) return handleNotFound(id, cached, { readCached, deleteCachedIfUnchanged, onCached });

    // A failed request is not evidence of deletion. Still honor cache changes
    // made while it was in flight, including a delete tombstone or removal.
    const latest = await readLatest(readCached, id);
    const safe = selectCurrentSnapshot(cached, latest);
    if (!safe.applyRemote) onCached?.(safe.song);
    return safe.applyRemote ? cached : safe.song;
  }
}

// The server no longer has this chart. The 404 describes the request-start
// snapshot, so any cache change since then is newer local knowledge and wins.
async function handleNotFound(id, cached, { readCached, deleteCachedIfUnchanged, onCached }) {
  const latest = await readLatest(readCached, id);
  if (!latest.available) {
    onCached?.(cached);
    return cached;
  }
  if (latest.song?._sync) {
    const pending = latest.song._sync.operation === 'delete' ? null : latest.song;
    onCached?.(pending);
    return pending;
  }
  if (latest.song && (!cached || !sameSnapshot(cached, latest.song))) {
    onCached?.(latest.song);
    return latest.song;
  }
  if (latest.song) {
    try { await deleteCachedIfUnchanged(id, cached); } catch { /* the chart is shown as gone either way */ }
    const afterDelete = await readLatest(readCached, id);
    if (afterDelete.available && afterDelete.song
        && (!sameSnapshot(afterDelete.song, cached) || afterDelete.song._sync)) {
      const current = afterDelete.song._sync?.operation === 'delete' ? null : afterDelete.song;
      onCached?.(current);
      return current;
    }
  }
  onCached?.(null);
  return null;
}

async function readLatest(readCached, id) {
  try { return { available: true, song: await readCached(id) || null }; }
  catch { return { available: false, song: null }; }
}

function sameSnapshot(left, right) {
  // IndexedDB returns structured clones of the same persisted plain record.
  // Exact serialization detects all fields without timestamp coercion.
  return JSON.stringify(left) === JSON.stringify(right);
}

function selectCurrentSnapshot(initial, latestState) {
  if (!latestState.available) return { applyRemote: !initial, song: initial };
  const latest = latestState.song;
  if (latest?._sync?.operation === 'delete') return { applyRemote: false, song: null };
  if (latest?._sync) return { applyRemote: false, song: latest };
  if (initial && !latest) return { applyRemote: false, song: null };
  if (latest && (!initial || !sameSnapshot(initial, latest))) {
    return { applyRemote: false, song: latest };
  }
  return { applyRemote: true, song: latest };
}
