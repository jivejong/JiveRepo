// The list or setlist a chart was opened from, carried through the editor so
// that saving a song returns to a chart with the same neighbors.
export function chartContextAfterSave(context, previousId, saved) {
  const { songList = [], setlistId = null, setlistEntry = null } = context || {};
  const refresh = item => {
    // Setlist entries name the song in song_id; song-list rows use id.
    const key = setlistEntry ? 'song_id' : 'id';
    if (String(item[key]) !== String(previousId)) return item;
    return { ...item, [key]: saved.id, title: saved.title, artist: saved.artist };
  };
  return {
    songList: songList.map(refresh),
    setlistId,
    setlistEntry: setlistEntry && refresh(setlistEntry),
  };
}
