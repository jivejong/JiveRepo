# Architecture

How Chord Chart Manager stores, renders and syncs charts. The overview is in
the [project README](../README.md#design-and-architecture).

## Chart storage

Charts use dual storage:

- `chart_source` is the text a user edits.
- `chart_content` is the parsed structure used to render and transpose chords.

The browser and server share `app/server/chartParser.js` (the build serves the
same file to the browser), so an offline save can render immediately and
produce the same structure that the server will store. The Python `.docx`
importer has a separate whole-document parser. Charts are stored and edited
only as ordinary chart text. The server returns a song with no `chart_source`
as `null`, and a save whose `chart_source` equals the stored value keeps both
`chart_source` and `chart_content` exactly.

## Chart rendering

Paired chord and lyric rows use the same monospace
character grid, stay unwrapped, and scroll together horizontally. Overlapping
chord labels appear in original order on one row, separated by pipes; each
group starts at its first chord's measured lyric position, noncolliding chords
keep their own measured anchors, and symbols within a group share that first
display anchor while their stored positions are unchanged. Stored columns are
UTF-16 offsets, while the renderer measures the matching rendered grapheme
boundary with a DOM text range rather than assuming one UTF-16 unit equals one
visible `ch`. Range coordinates are converted into the chord row's local CSS
coordinates using its measured rendered-to-layout scale and containing-block
origin, so CSS zoom, row borders, and horizontal scrolling do not change stored
columns. When an old or malformed offset falls inside a surrogate pair or
combining grapheme, the chord is shown at that grapheme's leading edge with a
tooltip and the stored offset is left alone.

An explicit empty chart paragraph is stored as a spacer line and rendered in
normal layout flow, so it counts toward scrolling and element-based height
measurements. Ordinary human-authored chart text also keeps internal blank-line
runs as one spacer; leading and trailing empty lines are dropped, and trailing
spaces on nonblank lyric and raw lines are kept. Chord/lyric pairing does not
cross a blank line. A blank paragraph before a new section stays as the last
line of the section above it and stands in for the automatic section gap, so
the two do not stack; a section with no blank line above it gets the automatic
gap, and a spacer after a section heading stays explicit.

Pipe-separated chord rows that mix chord tokens with separators, annotations, or
repeat text are kept as literal raw-line text so their order and spacing stay
visible. The renderer transposes only clearly recognized chord tokens outside
parenthesized or bracketed annotations. When an older record still has the old
progression structure, it continues to render that stored structure until the
user changes its chart text in Edit and saves; the corrected parser then derives
the new representation. At tablet widths chart content uses the available width
with 12px side padding, and the chart title and metadata rows are pinned
together as one block.

## Song versions and validation

Every song carries an `updated_at` version
token: a UTC timestamp with exactly six fractional digits, compared as exact
strings. A song update or delete must send the token it was based on as
`base_updated_at`; a missing or malformed token, including a three-digit one, is
rejected with 400, and a stale one returns 409 `SONG_VERSION_CONFLICT`. The
check runs while the API holds a row lock. Direct song create and update return
`400 INVALID_TAG_INPUT` for malformed Genre/Vibe input, `422
UNKNOWN_TAG_DEFINITION` for a missing definition, or `422
AMBIGUOUS_TAG_DEFINITION` if normalized lookup matches several rows. A 422 is
validation recovery and does not invoke the server-wins conflict policy.
Definition rows are shared-locked in the song-write transaction until the
assignment joins commit, so a concurrent management deletion cannot slip between
validation and assignment. Genre assignments are read primary first, then by
definition name; full-song reads and the offline export use the same
`is_primary DESC, name` order, so sync and reopen keep the same promotion.

## Migrations

The app runs pending SQL migrations before listening. An empty
database is initialized from `0001_baseline.sql`; a database with application
tables but no recorded migrations stops startup with a diagnostic and is never
adopted. Editing the baseline does not update an existing database, so every
schema change needs the next numbered file. Migration files are plain SQL
named `NNNN_lowercase_name.sql` under `app/db/migrations/`; every `.sql` file in
that directory is a migration candidate. The runner applies each file inside a
transaction it owns, so do not put transaction commands (`BEGIN`, `COMMIT`,
`ROLLBACK`, `SAVEPOINT` and the like) in a migration. It pins its connection to
`public` (with PostgreSQL built-ins resolved from `pg_catalog`), so keep
application objects in `public`. `0002_monotonic_song_version.sql` gives song
updates a strictly increasing microsecond version, including when a writer
waits for a row lock.

## Sync internals

The Songs screen shows matching cached rows as soon as an
online list request starts, then replaces the clean server projection when it
arrives; pending local create, edit, and delete projections stay applied during
that reconciliation. Offline, the list is read directly from IndexedDB. Sync
runs when the app first opens online, when a connection returns, and on **Sync
now**: it pushes queued song creations, updates, and deletions, then queued
setlist changes, pulls a fresh library and setlist snapshot, and replaces the
local cache with it. Web Locks keep two tabs from syncing at once; where a
browser lacks them, sync runs without a cross-tab lock.

Online editor and chart updates use the same queue and acknowledgement path as
offline changes. Each dispatch freezes its payload and local revision; if a
newer edit arrives in flight, the response advances its base token and leaves
the newer edit queued. Each queued write carries a stable operation ID and a
server receipt, so if the server commits but the response is lost, the retry
returns the original result without applying it twice; reusing an ID with a
different body gets 409. Offline-created songs use temporary `local-*` IDs. A
dispatched create keeps its exact payload under its operation ID so a lost
response can be replayed safely, edits made while it is in flight stay queued
as a follow-up update, and acknowledging the create rewrites dependent cached
setlist entries to the server song ID. Deleting a local song with an uncertain
dispatched setlist-entry request is blocked until sync resolves it. A pull keeps
local projections that still have queued work.

An update that changes only some fields omits the untouched categories from its
payload: a metadata-only save sends no Genres or Vibes, while an earlier queued
change to either category stays in the payload. A definitive 422 keeps the
queued operation for correction, and a rejected offline-created song can be
corrected in the editor and retried under a new operation ID, keeping its local
ID, chart, and unrelated metadata. An uncertain network attempt keeps its frozen
payload and is never unfrozen by that correction. A stale song or setlist
version (409) keeps the server version. The editor saves what it shows, with no
merge between editors.
