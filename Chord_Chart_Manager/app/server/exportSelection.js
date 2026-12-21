/*
 * exportSelection.js — which songs an export holds (SPEC R-135).
 *
 * A request is { kind: "all" }, or
 * { kind, values, filter?: { kind, values } } with kind "genre", "artist",
 * "vibe" or "setlist". Genres, artists and vibes are named; setlists are
 * given by id. Values on one side combine with OR, the two sides with AND.
 */
const KINDS = ["genre", "artist", "vibe", "setlist"];

const refuse = (status, code, message) => Object.assign(new Error(message), { status, code });
const invalid = (message) => refuse(400, "INVALID_EXPORT", message);

function parseSide(side, label) {
  if (!KINDS.includes(side?.kind)) throw invalid(`The ${label} kind must be ${KINDS.join(", ")}`);
  const { kind, values } = side;
  const fits = kind === "setlist"
    ? (value) => Number.isSafeInteger(value) && value > 0
    : (value) => typeof value === "string" && value.trim() !== "";
  if (!Array.isArray(values) || !values.length || !values.every(fits)) {
    throw invalid(`The ${label} needs at least one ${kind === "setlist" ? "setlist id" : "name"}`);
  }
  return { kind, values: new Set(values) };
}

function parseExportRequest(body) {
  if (body?.kind === "all") {
    if (body.filter) throw invalid("The entire library takes no filter");
    return { kind: "all" };
  }
  const selection = parseSide(body, "selection");
  const filter = body.filter ? parseSide(body.filter, "filter") : null;
  if (filter?.kind === selection.kind) throw invalid("The filter must be of another kind");
  return { ...selection, filter };
}

// The setlists a request reads, whether it selects or filters by them.
function setlistIds(request) {
  return [request, request.filter].flatMap((side) => (side?.kind === "setlist" ? [...side.values] : []));
}

const HAS = {
  genre: (song, names) => song.genres.some((genre) => names.has(genre.name)),
  vibe: (song, names) => song.vibes.some((name) => names.has(name)),
  artist: (song, names) => names.has(song.artist),
};

function matcher({ kind, values }, setlists) {
  if (kind !== "setlist") return (song) => HAS[kind](song, values);
  const ids = new Set(setlists.filter((setlist) => values.has(setlist.id))
    .flatMap((setlist) => setlist.songs.map((entry) => entry.song_id)));
  return (song) => ids.has(song.id);
}

// The Songs screen's title order (app/src/lib/songSort.js).
const collator = new Intl.Collator(undefined, { sensitivity: "base", numeric: true });
const byTitle = (a, b) => collator.compare(a.title, b.title) || a.id - b.id;

/*
 * songs: as GET /api/export gives them. setlists: the ones setlistIds() names,
 * as GET /api/setlists/:id gives them, in the order to print them.
 * Returns { songs } or, for a setlist selection, { setlists }.
 */
function pickExport(request, songs, setlists = []) {
  const passes = request.filter ? matcher(request.filter, setlists) : () => true;
  const nothing = () => refuse(422, "EXPORT_EMPTY", "No songs match this selection");

  if (request.kind === "setlist") {
    const byId = new Map(songs.map((song) => [song.id, song]));
    const sections = setlists.filter((setlist) => request.values.has(setlist.id)).map((setlist) => ({
      name: setlist.name,
      entries: setlist.songs
        .filter((entry) => byId.has(entry.song_id) && passes(byId.get(entry.song_id)))
        .map(({ song_id: id, transposed_key, capo_fret, notes }) =>
          ({ song: byId.get(id), transposed_key, capo_fret, notes })),
    })).filter((section) => section.entries.length);
    if (!sections.length) throw nothing();
    return { setlists: sections };
  }

  const selected = request.kind === "all" ? () => true : matcher(request, setlists);
  const picked = songs.filter((song) => selected(song) && passes(song)).sort(byTitle);
  if (!picked.length) throw nothing();
  return { songs: picked };
}

module.exports = { parseExportRequest, setlistIds, pickExport };
