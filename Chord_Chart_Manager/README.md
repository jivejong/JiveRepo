# Chord Chart Manager

A chord-chart library for rehearsal and live performance, for anyone who has
a ton of chord charts they want to manage. It keeps songs searchable, renders chords above lyrics, transposes charts without changing the lyrics, and organizes songs into ordered setlists.

## Contents

- [Description](#description)
- [Design and architecture](#design-and-architecture)
- [Quick start](#quick-start)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Usage](#usage)
- [Tests](#tests)
- [Layout](#layout)
- [Skills and technologies demonstrated](#skills-and-technologies-demonstrated)
- [Notes](#notes)
- [Attribution](#attribution)

## Description

The project is the complete local stack for a tablet-friendly chart library: a
React/Vite progressive web app (PWA), an Express API, PostgreSQL, and a Python
pipeline for importing `.docx` chart collections. After an online sync, the PWA
can open cached charts without a network connection.

- Search the library by song title or artist.
- Filter songs by Genre, Vibe, and Era, and sort the list several ways.
- Create, edit, and delete songs from the browser.
- Render sectioned chord charts with chords aligned above lyrics.
- Transpose a chart by half-step or whole-step and change its capo setting.
- Save a preferred performance key and default capo without rewriting the
  chart's source text.
- Scroll a chart automatically at an adjustable speed while playing.
- Build dated setlists, add performance notes, and arrange the running order.
- Move directly to the next or previous song while performing.
- Choose a Light, Dark, or System theme and one of five chart text sizes.
- Manage the shared Genre and Vibe definitions.
- Cache songs and setlists for offline use, including queued offline song and
  setlist changes that sync when the connection returns.
- Export the library, or part of it, to a Word file.

## Design and architecture

The production Docker image builds the Vite client into `dist/` and serves it
from the same Express process that owns `/api`. Same-origin routing is important
to the PWA's offline behavior. The service worker caches the application shell
and a NetworkFirst API cache with a four-second network timeout; IndexedDB holds
songs, setlists, and sync metadata. A client request that gets no answer fails
after 15 seconds. The server's database pool waits 5 seconds to connect, allows
each statement 30 seconds, and logs an error on an idle client instead of
exiting.

- **Dual chart storage.** `chart_source` is the text you edit; `chart_content`
  is the parsed structure used to render and transpose chords.
- **One parser for browser and server.** Both use `app/server/chartParser.js`,
  so an offline save renders immediately. The Python importer has its own
  whole-document parser.
- **Versioned writes.** Every song carries an `updated_at` token, and a stale
  write gets 409. The server version wins.
- **Queued sync.** Online and offline edits use the same queue, and each write
  has an operation ID, so a retry is not applied twice.
- **Migrations.** The app applies them before it starts listening.

Details are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Quick start

From `Chord_Chart_Manager/app`:

```bash
docker compose up --build -d
docker compose ps
```

Open <http://localhost:3000>. The first build can take a few minutes. Both the
app and database should report as healthy before you begin using it.
The app applies pending database migrations before it starts listening. A
database that already has application tables but no recorded migrations
prevents startup with a diagnostic; it is never adopted.

### Add some songs

A new database is empty. Populate it in either of these ways:

1. Open **Songs**, select **New**, and enter a song manually.
2. Import a collection of Word documents with the [data pipeline](#import-a-docx-library).

PostgreSQL stores its data in the Docker volume named `pgdata`, so songs remain
available across container restarts and ordinary `docker compose down` calls.

### Run the client and API outside the app container

Start PostgreSQL and run the app migration command before starting the API
outside its container. Then use two terminals. The server also runs pending
migrations automatically before listening.

With the repository's Compose database, host tools connect through loopback at
`localhost:15432` by default (`DB_PORT` in `app/.env`); containers continue to
use the internal `db:5432` address.

Terminal 1, from `app/server`:

```bash
npm install
DATABASE_URL=postgresql://chords:chords@localhost:15432/chords PORT=3001 npm start
```

Terminal 2, from `app`:

```bash
npm install
npm run dev
```

Open <http://localhost:5173>. Vite proxies relative `/api` requests to port 3001. In PowerShell, set environment variables with `$env:DATABASE_URL = '...'`
and `$env:PORT = '3001'` before running `npm start`.

## Requirements

To run the application:

- Docker Desktop, or Docker Engine with the Compose plugin
- A current web browser

For development outside the containers:

- Node.js (the app image uses Node 22)
- Python 3.10 or newer, if you run the pipeline on the host
- Google Chrome, for the Playwright tests

## Configuration

An `.env` file is optional for local use because Compose supplies development
defaults. Run the following from `app/` only when you need local overrides and
`app/.env` does not already exist. Preserve an existing `.env`; do not overwrite
it.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

On macOS or Linux, run `test -f .env || cp .env.example .env` from `app/`.

| Setting in `app/.env` | Default  | What it sets                                           |
| --------------------- | -------- | ------------------------------------------------------ |
| `POSTGRES_USER`       | `chords` | Database role                                          |
| `POSTGRES_PASSWORD`   | `chords` | Database password (`.env.example` holds a placeholder) |
| `POSTGRES_DB`         | `chords` | Database name                                          |
| `DB_PORT`             | `15432`  | Host port for PostgreSQL, on loopback                  |
| `APP_PORT`            | `3000`   | Host port for the app, on loopback                     |
| `GEMINI_API_KEY`      | empty    | Required for enrichment only                           |
| `ENRICH_GEMINI_CAP`   | `1000`   | Most Gemini calls per run                              |
| `ENRICH_MAX_GENRES`   | `3`      | Most Genres per song, counting the primary             |
| `ENRICH_MAX_VIBES`    | `3`      | Most Vibes per song                                    |

Never commit `app/.env`. Changing the password here does not change it in an
existing database volume; see
[Database credential mismatches](#database-credential-mismatches).

## Usage

The bottom navigation has three areas:

- **Songs** searches and browses the chart library.
- **Setlists** prepares and opens performance running orders.
- **Settings** shows connectivity, sync status, queued changes, conflicts, and
  library totals, and holds the appearance, text-size, Genre/Vibe
  management and Export to Word controls.

The bottom navigation is hidden while reading or editing a chart to maximize
the available screen space. Use the back arrow to return.

### Find a song

On the **Songs** screen:

1. Type part of a title or artist into the search box.
2. Select **Filter** to show the available tag categories.
3. Select one or more tags to narrow the results. Tags selected within one
   category (Genre, Vibe, or Era) are alternatives, so a song matches if it has
   any of them; the categories combine, so a song must match every category
   that has a selection. A Genre filter matches a song's primary or any
   secondary Genre; a Vibe filter matches any assigned Vibe. A Genre and a Vibe
   with the same name remain separate filters. A song with no release year
   matches no Era.
4. The **All** control beside a category clears only that category; **Clear
   all** removes every active filter.
5. Select a song row to open its chart.

Filtering runs on the device against the cached library, so it works the same
online and offline.

Sort the list by title (default), date added, artist, primary Genre, Era, or the
alphabetically first Vibe. The adjacent direction control reverses the selected
order, and songs missing that value always stay last. The sort choice is stored
on the device and works offline; chart navigation follows the visible order. A
song created offline is sorted by its real local creation time until it syncs;
after that it uses the server's creation time.

With 20 or more songs in the list, a strip of letters runs down the right edge.
Tap a letter, or drag along the strip, to jump to the first song under it. The
strip follows the sort: letters for title, artist, genre and vibe (reversed when
the list is descending, with ? last for songs with no value), decades for era
and months for date added. A letter with no songs is dimmed and jumps to the
next one that has some. The strip is hidden while the filter panel is open and
on short screens.

The badge at the right of each row shows the chart's written key and, when set,
its default capo fret. Era is read-only and derived from the release year by
decade; enter a year to add an Era when one is not already available.

### Read and transpose a chart

The chart screen shows the song title, artist, performance key, capo, BPM, and
BeatBuddy structure when those values are available. The Key/BPM/BeatBuddy row
stays pinned directly below the title while the chart scrolls; long BeatBuddy
values stay within the row.

- Use **−½** or **+½** to move one semitone.
- Use **−1** or **+1** to move one whole step.
- Use the capo **−** and **+** controls to select frets 0 through 11.
- When a capo is active, the key badge shows the written key and sounding key.
- Use the reset arrow to discard unsaved key/capo adjustments.
- Select **Save key** to make the displayed key and capo the song's defaults.

Saving a key stores `preferred_key` and `default_capo`. It does not rewrite the
chart text; transposition is applied while the chart is rendered. The song's
original key is displayed separately and is never changed by transposition,
capo, or setlist overrides.

Only clearly recognized chord tokens transpose. Prose, section labels,
tablature, and annotations in parentheses or brackets are left unchanged.

When a chart is open, swipe left for the next song and right for the previous
song, including while following a setlist. The neighboring titles at the bottom
of the chart show where each swipe will go. Saving an edit returns to the chart
in the same list or setlist. In a desktop browser, select one of
those titles or press the right arrow key for the next song and the left arrow
key for the previous one.

Paired chord and lyric rows never wrap; on narrow screens they scroll together
horizontally, and a horizontal swipe that starts on such a row scrolls it
instead of changing songs. When chord labels would overlap, they appear in
their original order on one row, separated by pipes.

**Auto-scroll.** Charts open with auto-scroll paused. Use **Start** and
**Pause** to move the chart at a steady speed; **Slower** and **Faster** adjust
the rate from 5 to 40 CSS pixels per second in 5-pixel steps, and each chart
opens at 10. Auto-scroll works offline and keeps running when you scroll by
hand, continuing from the new position. It stops at the bottom, and a hidden
page pauses it until you press **Start** again. A frame delay over 1,000 ms is
treated as suspended time, so the selected speed resumes on the next frame
without a catch-up jump. Horizontal panning and left/right song navigation stay
available.

### Create or edit a song

Select **New** on the Songs screen to create a chart. To change an existing
song, open it and select the pencil icon.

The editor supports:

- title (required) and artist;
- written key and original key;
- default capo (0 to 11) and BPM (1 to 300);
- a release year, which must be a whole number from 1 to 32767;
- Genres and Vibes;
- a short BeatBuddy arrangement description; and
- the editable chart body.

**Genres and Vibes.** Each category has its own autocomplete field, backed by
the shared managed definitions. Only choosing an existing suggestion adds an
assignment; typing alone never does. If the definition list is unavailable,
assigned chips can still be removed but additions are disabled. One Genre is the
song's primary Genre. Removing it promotes the first remaining Genre (primary
first, then by name), removing every Genre clears the primary, and adding a
secondary Genre keeps the selected primary. Genres and Vibes can be edited
offline too.

**Artist.** The Artist field suggests case-insensitive prefix matches from the
songs cached on the device, including pending and locally created songs, so it
works offline. Typing remains ordinary free text, and a new artist name is
always valid. Use the arrow keys and Enter to choose a suggestion, Escape to
close the list, or tap one on a touch screen.

**Chart text.** The simplest chart format uses bracketed section names followed
by a chord line and lyric line. Spacing in the chord line controls where chords
appear:

```text
[Verse 1]
G             C
This is the first lyric line

[Chorus]
G        D       Em      C
Sing the chorus together
(Chorus) x2
```

Inline chord notation is also supported and can be easier to edit on a phone or
tablet. Inline chords move with the text they sit in; chords on a separate
chord line stay where they are until you change the spacing:

```text
[Verse]
{G}This is a {C}lyric with {D}inline chords
```

Chord-only progressions such as `G C D 4x`, bare section names such as `Bridge`,
and guitar-tab lines are also recognized. Blank lines inside a chart show as
spacing, including the one before a section label such as `[Chorus]`. Save the song and review the rendered chart to confirm that ambiguous
source spacing was interpreted as intended.

A new song is created through the sync queue, online or offline. If an online
Save fails, the editor stays open with the error and the song stays queued, so
saving again updates that song instead of creating a second one. The editor
refuses a capo outside 0 to 11 and a BPM outside 1 to 300.

Saving without changing the chart text keeps the stored chart exactly: the app
leaves an unchanged chart source out of the save, and the server keeps the stored
structure when the source matches. Opening a chart never changes its record. A
song that has no chart text opens with an empty editor, and saving only its other
fields keeps its stored chart. Saving with an empty title is refused.

Deleting a song is permanent once it reaches the server. The editor asks for
confirmation first, and a song created offline and deleted before its first
sync is never sent to the server.

### Build and use a setlist

Setlist changes work offline too: they are saved on the device and sent at
the next sync.

1. Open **Setlists** and select **+**.
2. Enter a name and, optionally, a gig date and notes.
3. Open the new setlist and select **Add song**.
4. Choose a song and optionally record a key override, capo override, and
   performance note. A song can appear in a setlist more than once. An invalid
   key or capo shows an error and nothing is added.
5. Use the up/down controls to change the order, or the trash control to remove
   a song from the setlist.
6. Select a song row to open its chart. Swipe left and right to follow the
   setlist order.
7. Choose **Edit setlist** to change its name, gig date, or notes. Clear the
   date or notes by leaving those fields blank; the name is required, and the
   date is a date only.
8. Choose **Delete setlist** and confirm to remove the setlist and its entries.
   Songs remain in the library.
9. Use the edit control beside an entry to change its key, capo, and
   performance note in place. A key override must be a supported key name (C
   through B, with `#` or `b`, and an optional `m`); blank key/capo fields clear
   those overrides and restore the song defaults, and capo `0` is an explicit
   override.

The setlist row displays its saved key/capo override and performance note.
Opening an entry applies its key/capo overrides, with each missing field
falling back to the song's preferred key or default capo. Adjust the chart and
choose **Save to setlist** to update that entry only; the song's defaults and
chart source are unchanged.

### Settings

- **Appearance.** Choose **Light**, **Dark**, or **System**. The default is
  System, which follows the device's color-scheme setting while the app is
  open. The choice is stored in this browser on this device, works offline, and
  is not synced. If browser storage is unavailable, the app falls back to System
  for the session. Themes change colors only, so chart alignment and
  auto-scroll positioning are preserved.
- **Chart text size.** Choose **-2 Smallest**, **-1 Smaller**, **Default**,
  **+1 Larger**, or **+2 Largest**. Each step changes chart text by 7.5% (0.85×
  to 1.15× across the range) and is saved on this device. Smaller text can show
  more at once but does not guarantee that a whole song fits without scrolling.
  Chords and lyrics scale together. Every chart also has **A−** and **A+**
  buttons in the bar with the auto-scroll controls that move one size at a time;
  they change the same setting.
- **Manage Genres / Manage Vibes.** Opens one category at a time and lists the
  shared definitions with their current song counts. Names are unique within a
  category, ignoring case and runs of whitespace; a Genre and a Vibe may share a
  name. Creating, renaming, reassigning, and deleting definitions need a
  connection, because they change shared data; offline, the list is shown from
  the last successful load with those controls disabled. Deleting an in-use
  definition requires choosing either to remove those assignments or to
  reassign them to another definition in the same category, then confirming the
  affected-song count. Era is derived from the release year and is not a
  definition. A change advances the version of every affected song, so stale
  queued edits follow the normal server-wins rule. If the server change worked
  but the cache refresh did not, Settings says to run **Sync now**.
- **Sync status.** Connectivity, last-synced time, pending changes, conflicts,
  and library totals, plus **Sync now**.
- **Export to Word.** See [Export to Word](#export-to-word).

### Export to Word

**Settings → Export to Word** downloads one Word file, to edit or send to
someone. You choose:

- **What goes in.** The entire library, or a selection of one kind (Genres,
  artists, Vibes or setlists) with as many values as you like.
- **A filter, if wanted.** Values of one other kind. A song passes if it matches
  any of them. For example, Blues and Jazz filtered by Beach and Dance gives the
  Blues and Jazz songs that are Beach, Dance or both.

Each song has its heading, a visible block with capo, saved key, BPM, year,
BeatBuddy structure, Genres and Vibes, and the chart in its written key, as the
editor shows it, sorted by title.

A setlist export is different: it keeps the play order, and each chart is in the
key you play it in, as the chart screen opens it from the setlist. That is the
entry's key, else your saved key, else the written key. The heading shows that
key, the block shows the capo and the entry's note, and the saved key is left
out.

The page is portrait, with chart text at 10 point. A song with a line longer
than 90 characters is printed smaller, all of it, so that no line wraps. Every
song starts on a new page; a setlist export also starts each setlist on a new
page, with its first song under its name.

A song that would run only 1 to 7 lines onto a second page has its chart printed
one point smaller instead, so that it stays on one page; a song already printed
smaller for a wide line goes one point below that size. The heading and the
details keep their size. A song that runs 8 or more lines over, or that would
still not fit one point smaller, keeps its size and carries on to the next page. The server works out where Word
breaks the page from the fonts and agrees with Word's own count on this
computer, but another program, or a computer without Calibri or Courier New, may
break a page one line differently.

Chords are bold: every chord on a row of chords, and each `{C}` marker inside
a line. Words, section labels and notes are plain. The bold is the same width
as the plain letters, so the chords stay over their words. A row that cannot
be told from words, such as `( G C G C )`, may stay plain.

Export needs a connection. The download button is off while the device is offline
or the server cannot be reached. Edits still waiting to sync are not in the file,
and the screen says how many there are.

The app cannot load the file back, and it is not a backup; use the database
backups for that. Do not put an export in the importer's documents folder: the
importer would read it as a source document, take the details block for chart
text and hold back the songs the library already has.

### Offline use and synchronization

For dependable offline use, open the app while online before leaving for a gig
and confirm a recent **Last synced** time under **Settings**. Use **Sync now** if
you want to refresh immediately. The sync downloads the complete song library
and setlist collection into IndexedDB in that browser profile.

Once cached, you can work offline as follows:

| Action                                            | Offline behavior         |
| ------------------------------------------------- | ------------------------ |
| Search, filter, sort, and read cached songs       | Available                |
| Read cached setlists                              | Available                |
| Create, edit, delete, or save a song key/capo     | Saved locally and queued |
| Create or change a setlist or its entries         | Saved locally and queued |
| Create, rename, or delete a Genre/Vibe definition | Requires a connection    |
| Export to Word                                    | Requires a connection    |

When connectivity returns, the app automatically pushes queued song and setlist
changes and then downloads a fresh server snapshot. You can also trigger that
process from **Settings**.

If the same existing song or setlist was changed on both the tablet and the
server, the server version wins. Settings reports that the tablet change was
replaced, and the notice stays visible after a later sync failure or reload
until you select **Dismiss** in Settings.
An offline creation receives a temporary local ID until its first successful
sync. If two editors are open on the same song, the later save replaces the
earlier one; they are not merged.

The app shell can be installed from the browser's PWA/install menu. For
tailnet-only tablet access over trusted HTTPS, follow
`docs/v1/ANDROID_SETUP.md` (a local file, ignored by
Git). Direct LAN HTTP is not the tablet setup: service workers require a
trusted HTTPS origin away from `localhost`.

### Import a `.docx` library

The Python 3.10 pipeline converts Word chord charts to JSON, and its loader
adds them to the database. New songs are inserted and enriched. A song already in
the library (same title, artist and source document) is left exactly as it is:
once a song is loaded, the library is the record of it, and everything you change
in the app stays. Songs are never deleted. Duplicate identities and
same-title/artist entries from another source stop the batch for review. To have
a changed document update its songs, run the import with `--update-existing`; see
[Re-importing an edited document](#re-importing-an-edited-document).

Enrichment is optional and runs only when `load_songs.py` is given `--enrich`
(see [Enrichment](#enrichment)). Without that flag the loader never calls an
outside provider or infers missing metadata.

#### Set up

The recommended workflow uses the Python 3.10 Compose service. You need Docker
with Compose and source `.docx` files in `pipeline/docs/`. The image
installs `requirements-test.txt` (the runtime `requirements.txt` plus pytest)
and the container reaches the database through the service name
`db`, so no database address is needed. The app owns the schema: start the app
once before running the pipeline against a fresh volume, because the pipeline
does not define or apply a schema.

Run these commands from `app/`. Build the one-shot pipeline image and check it:

```bash
docker compose --profile pipeline build pipeline
docker compose run --rm pipeline python --version
```

The second command should report Python 3.10.x. Compose starts the database
dependency when a pipeline command needs it. The image contains the pipeline
code and Python dependencies, so rebuild it after changing a pipeline script or a
requirements file. `pipeline/docs/` and `pipeline/parsed_out/` are bind-mounted
to `/pipeline/docs` and `/pipeline/parsed_out`.

Optionally, run the pipeline from host Python 3.10 or newer instead. Create a
virtual environment and install `requirements.txt` (`psycopg` is needed only by
`load_songs.py`; the parsers use the Python standard library). Host Python
reaches this repository's Compose database through the loopback-published port
`localhost:15432` (`DB_PORT` in `app/.env`); the internal `db:5432` address works
only inside Compose. Parsing and loading need no API credentials.

```bash
python -m venv .venv
# Activate .venv for your shell, then:
pip install -r requirements.txt
```

#### Import steps

1. Put source `.docx` files in `pipeline/docs/`.
2. Optionally inspect one document. `chart_parser.py` prints a JSON array to
   standard output:

   ```bash
   docker compose run --rm pipeline python chart_parser.py docs/Sample.docx
   ```

3. Parse the corpus:

   ```bash
   docker compose run --rm pipeline \
     python batch_parse.py docs -o parsed_out --per-doc
   ```

   The outputs are `parsed_out/songs.json` (combined song records),
   `parsed_out/report.json` (failures, flagged songs, and corpus statistics),
   and per-document output with `--per-doc`. Use `--strict` to make the command
   fail if any document fails.

4. Review `pipeline/parsed_out/report.json`, especially failures and flagged
   songs, against the source documents before continuing.
5. Dry-run the database load:

   ```bash
   docker compose run --rm pipeline \
     python load_songs.py parsed_out/songs.json --dry-run
   ```

6. Review the complete preview. Only after a fresh backup of the target
   database (see [Backup and restore](#backup-and-restore)) and explicit
   authorization for that exact load, insert the reviewed data:

   ```bash
   docker compose run --rm pipeline \
     python load_songs.py parsed_out/songs.json
   ```

`--database-url URL` selects a database instead of `DATABASE_URL`; confirm the
target before any apply.

**One command.** `scripts/import-documents.ps1` (or `.sh`) runs steps 3 to 5
and stops: it parses `pipeline/docs`, then prints the dry-run preview, and
changes nothing. After you have reviewed the preview, run it again with
`-Apply` (`--apply` for the shell version). That takes a backup, loads the new
songs and enriches them in one run. If the backup fails, nothing is loaded. Songs
already in the library are not changed; `-UpdateExisting` (`--update-existing`)
turns the update behaviour back on.

#### Cleanup and held-back songs

Each document is cleaned into a working copy under `parsed_out/cleaned` before
it is parsed; your document is never changed. A song the parser cannot read, or
a duplicate, is held back instead of blocking the batch: it is copied into
`pipeline/docs/NeedsFixes.docx` and listed in
`parsed_out/needs-fixes-report.txt`. Fix it there in Word, run the preview
again, and it loads like any other song. Leave
`pipeline/docs/NeedsFixes.origins.json` in place.

The cleanup rules, what gets a song held back, how the loader matches songs and
how the parser reads Word documents are in [docs/IMPORT.md](docs/IMPORT.md).

#### Enrichment

`load_songs.py --enrich` runs after a committed load, over the songs that load
added. Songs already in the library are not read or changed, so a field you
cleared on purpose stays empty; a load that adds no songs makes no requests and
writes no report. With `--update-existing` it runs over **every** song whose
`source_document` is in that `songs.json`. A rerun fills only
what is still missing, so a complete document makes no requests and no changes.

- **What it fills.** Only a missing `release_year`, `original_key` or `bpm`,
  Vibes only when the song has none (at most 3), and Genres only when the song
  has no non-primary Genre, up to 3 Genres in total counting the primary (so a
  song with only its primary Genre can gain 2). Populated values, existing
  assignments, the primary Genre and chart text are never changed. New
  assignments use only existing definitions. A song for which Gemini returns no
  extra Genre is asked again on a rerun.
- **Where values come from.** Gemini (`gemini-3.1-flash-lite`) only, in one
  call per song that fills every gap at once. Key and BPM vary between Gemini
  runs, so treat them as suggestions and review the report.
- **What is sent.** Only the title and artist, the names of the missing fields
  and the existing Genre and Vibe names. Never chart text or lyrics.
- **Limits.** At most `ENRICH_GEMINI_CAP` Gemini calls per run (default 1000);
  songs left over are reported as not enriched, and a rerun picks them up.
  After 3 failed requests in a row Gemini is skipped for the rest of the run.
- **Report.** Each run writes `enrichment-report-<UTC time>.txt` next to
  `songs.json` (in `pipeline/parsed_out/`) listing what was filled and what was
  left and why. Nothing reads it back.
- **Before you run it.** Enrichment writes directly with no preview, so take a
  backup first (the import script does) and sync every device until Settings
  shows 0 pending: enrichment changes `updated_at`, and a queued tablet edit to
  the same song would be replaced by the server copy.

Settings, in `app/.env` (never commit it): `GEMINI_API_KEY` is required; without
it enrichment makes no request and the report says so. Optional:
`ENRICH_GEMINI_CAP` (default 1000), `ENRICH_MAX_GENRES` (3) and
`ENRICH_MAX_VIBES` (3). The pipeline Compose service passes all four; an empty
value means the default.

Keep real `.docx` files, generated song JSON, database dumps, and secrets out
of source control. The song files can contain copyrighted lyrics, and they are
ignored by Git.

#### Re-importing an edited document

By default a re-import changes no song already in the library: it adds the songs
that are new in the documents and reports the rest as left as they are. The
library is the record of those songs, so fix a chart in the app's editor, not in
the Word document. Two things follow. A song you rename in the app (a different
title or artist) no longer matches its document heading, so the import holds the
document's copy back as a possible rename instead of adding a duplicate; leave it
held, or remove it from the document. A song you delete in the app comes back at
the next import while its document still has it, as a new song; delete it from
the document too.

To update songs from an edited document instead, run the import with
`-UpdateExisting` (`--update-existing`). Edit the Word document, keep its
filename, and run the import again. For each song already in the library, the
loader compares three things per field: what the document says now, what it said
at the song's last import (the _baseline_, stored in `song_import_baselines`), and
what the library holds.

| Document now vs baseline | Library vs baseline          | Result                                             |
| ------------------------ | ---------------------------- | -------------------------------------------------- |
| Same                     | Anything                     | Library left alone (app edits and enrichment stay) |
| Changed                  | Same                         | Updated to the document                            |
| Changed                  | Changed to the same value    | Nothing to do                                      |
| Changed                  | Changed to a different value | **Conflict**: library kept, reported every run     |

- **Fields the document manages:** title spelling, written key, alternate key,
  capo, original key, BPM, BeatBuddy structure, and the chart text. Preferred
  key, release year, secondary Genres, Vibes and setlists are never changed. A
  song with no primary Genre gets the document's Genre when it matches a managed
  one.
- **Conflicts:** `-TakeDocument 12,45` (`--take-document` in the shell script and
  in `load_songs.py`, which needs `--update-existing`) takes the document's values
  for those song IDs only. Or edit either side until they agree.
- **Renames:** a new song that shares a title, an artist or the chart with a song
  the document no longer has is held back and reported. Rename the song in the
  app and import again, or pass `-AddHeld` (`--add-held`) to add it as a new
  song.
- **Removed songs** are listed and never deleted. Delete them in the app.
- **Existing songs** (loaded before baselines existed) need a one-time
  `-RecordBaseline` (`--record-baseline`) run while the originally loaded
  document is still in
  `pipeline/docs`. It changes no song. Without it, a differing non-blank
  document value is reported as a conflict instead of being applied.
- Migration 0005 creates the baseline table; restart the app so it is applied
  before the first import.
- Sync every device first: an update changes the song's version, so a queued
  tablet edit to the same song is replaced by the server copy.

### Backup and restore

Run the backup script from any working directory; it locates
`app/docker-compose.yml` relative to itself and writes validated custom-format
dumps to the project-root `backups/` directory.

- The default target is the Compose `POSTGRES_DB` (normally `chords`).
- Each database has its own timestamped `DATABASE-YYYYMMDD-HHMMSS.dump`
  sequence.
- A successful backup requires `pg_dump` success, a nonempty file, and a
  successful `pg_restore --list`.
- The default retention is 14 backups per database; only files matching that
  database's exact timestamped pattern are pruned.

```powershell
.\scripts\backup.ps1
.\scripts\backup.ps1 -Database ccm_backuptest -Keep 7
```

```bash
./scripts/backup.sh
./scripts/backup.sh --database ccm_backuptest --keep 7
```

Restore requires an explicit confirmation because it replaces objects in the
selected database. It first validates the archive and creates a separate safety
backup. If that backup fails, restore stops.

Safety backups use the ordinary timestamped name, so they fall under the normal
retention (the newest 14 per database) and are pruned once newer backups exist.
Copy one elsewhere if it must be kept longer.

```powershell
.\scripts\restore.ps1 -Path .\backups\chords-20261009-120000.dump -Force
.\scripts\restore.ps1 -Path .\backups\ccm_backuptest-20261009-120000.dump -Database ccm_backuptest -Force
```

```bash
./scripts/restore.sh --file ./backups/chords-20261009-120000.dump --yes
./scripts/restore.sh --file ./backups/ccm_backuptest-20261009-120000.dump --database ccm_backuptest --yes
```

To schedule a backup, use one of these. They are examples only; no scheduled job
is created.

- Windows Task Scheduler action:
  `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\path\to\Chord_Chart_Manager\scripts\backup.ps1"`
- Linux cron entry:
  `0 2 * * * /path/to/Chord_Chart_Manager/scripts/backup.sh >> /path/to/backup.log 2>&1`

### Start, stop, and inspect the local stack

Run these commands from `app/`:

```bash
# Start an existing installation
docker compose up -d

# Stop containers without deleting the database
docker compose down

# Follow application logs
docker compose logs -f app

# Check the app and database-backed statistics
curl http://localhost:3000/healthz
curl http://localhost:3000/api/stats
```

`/healthz` returns 200 `{"status":"ok"}` when the database answers, and 503
otherwise; `/api/stats` returns the song, tag-definition, and setlist counts.

After changing React source or client dependencies, rebuild the app image:

```bash
docker compose up --build -d
```

Server source is bind-mounted in the local Compose configuration, but a server
code change still requires an app-container restart.

Do not run `docker compose down -v` unless you intend to delete the local
PostgreSQL database. The app applies migrations before listening. Run them
explicitly inside the running app container with
`docker compose exec app npm --prefix /app/server run migrate`.

## Tests

The client and the production server use separate lockfiles, and Docker installs
them with `npm ci`. Unit tests are in `app/test/unit/`, API tests in
`app/test/integration/`, and Playwright tests in `app/test/e2e/`. From `app/`,
install the locked dependencies and run the unit tests:

```powershell
npm.cmd ci
npm.cmd --prefix server ci
npm.cmd test
```

The guarded full command builds the client, runs the unit tests and the
scratch-database API tests, then runs the serial Playwright suite against a
harness server backed by a task-owned `ccm_test` database. It requires the local
PostgreSQL settings from `app/.env`, refuses to run if `ccm_test` already
exists, creates and migrates `ccm_test`, and drops only the database it created.
It then checks that the main app is healthy and its `/api/stats` counts are
unchanged. Playwright uses the installed system Chrome (`channel: chrome`), so
install Chrome first. Run the command twice consecutively to check
repeatability:

```powershell
npm.cmd run test:t11
```

Raw Playwright and API integration runs
refuse to start outside the isolated harness, so browser fixtures cannot write
to the live `chords` database. Recorded browser coverage is serial installed
system Chrome; parallel execution and bundled Chromium remain unverified, and
no automated test runs on a physical tablet. On Windows systems where PowerShell blocks `npm.ps1`,
use `npm.cmd` and `npx.cmd`; on macOS or Linux use `npm`.

Dependency checks:

```bash
npm audit
cd server
npm audit --omit=dev
```

**Pipeline tests.** The pipeline image installs the small test-only dependency
set from `requirements-test.txt` (currently pytest). For each run, choose a
unique database name matching `ccm_loader_c1_<suffix>`, verify that exact name is
absent, create it under the active Compose database role, and record a
task-specific comment on it. Initialize only that database with the app's
migration runner, then run pytest from `app/`:

```bash
docker compose exec -T db psql -U chords -d postgres -c "CREATE DATABASE $PIPELINE_TEST_DATABASE"
docker compose exec app npm --prefix /app/server run migrate -- --database "$PIPELINE_TEST_DATABASE"
docker compose run --rm --no-deps -e PIPELINE_TEST_DATABASE="$PIPELINE_TEST_DATABASE" pipeline pytest -q
```

Rebuild the pipeline image first if you changed a pipeline file. The parser
tests build a synthetic `.docx` in a temporary directory from invented text. The
loader integration test checks all application tables and sequences across
read-only preview, insert/skip, collision, atomic rollback, and concurrent
loads. The guard refuses names outside the `ccm_loader_c1_` prefix. Afterward,
drop only the database you created, after checking its comment and confirming it
is gone, and never point the test at `chords`.

Every test name (or, for pytest, the comment above it) starts with the
requirement IDs it covers (R-IDs), from `docs/KICKOFF/SPEC.md`.

### Validation status

Latest results in the [engineering log](docs/ENGINEERING_LOG.md):

- 2026-12-22: `npm.cmd run test:t11` passed 174 unit tests, 21 API integration
  tests and 56 serial Playwright tests against a scratch `ccm_test` database,
  which was dropped afterwards. The live song and tag counts were unchanged.
- 2026-12-20: the pipeline image passed 225 pytest tests.

Checked by hand:

- The full corpus import (R-118) was accepted by the owner, with every loaded
  chart hand-checked.
- The physical tablet check (R-119) passed by the owner's report. The checklist
  steps were not listed individually.
- The import script has run with `--apply` against the main library, enrichment
  included. It (R-114) still has no automated test.
- The whole-library Word export was looked through in Word and accepted. A
  setlist export of real setlists has not been checked.

## Layout

```text
Chord_Chart_Manager/
├── app/                           React PWA, Express API, database, and Compose
│   ├── src/
│   │   ├── App.jsx                    navigation and view routing
│   │   ├── hooks.js                   data loading, gestures, and sync state
│   │   ├── tagMutations.js            tag normalization and filter matching
│   │   ├── setlistMutations.js        setlist edit validation
│   │   ├── setlistOverrides.js        key/capo override resolution
│   │   ├── setlistQueue.js            queued setlist mutations
│   │   ├── views/
│   │   │   ├── HomeView.jsx           song search/filter/create
│   │   │   ├── ChartView.jsx          chart, transpose, capo, swipe
│   │   │   ├── EditView.jsx           song create/edit/delete
│   │   │   ├── SetlistListView.jsx    setlist list/create
│   │   │   ├── SetlistView.jsx        setlist songs and ordering
│   │   │   ├── SettingsView.jsx       sync status, appearance, definitions
│   │   │   └── ExportView.jsx         Export to Word
│   │   ├── components/                tag panel, definition manager, artist field
│   │   └── lib/
│   │       ├── api.js                 HTTP client
│   │       ├── cache.js               IndexedDB and mutation queue
│   │       ├── songLoading.js         cache-first song loading
│   │       ├── chartParser.js         browser adapter for shared parser
│   │       ├── chartRenderer.jsx      structured chart renderer
│   │       └── autoScroll.js, chartDisplay.js, theme.js, songSort.js, ...
│   ├── server/
│   │   ├── server.js                  Express routes and static host
│   │   ├── db.js                      list and export queries
│   │   ├── db_ext.js                  song writes, definitions, setlist reads
│   │   ├── setlistMutations.js        setlist writes and receipts
│   │   ├── receipts.js                operation receipts for queued writes
│   │   ├── tagDefinitionNames.js      definition-name normalization and lookup
│   │   ├── exportDocx.js              Word file writer
│   │   ├── exportSelection.js         which songs an export holds
│   │   ├── chartAsPlayed.js           setlist charts in the key played
│   │   ├── migrate.js, migrationRunner.js   migrations
│   │   └── chartParser.js             shared text-to-structure parser
│   ├── db/migrations/                 canonical baseline and numbered SQL migrations
│   ├── test/unit/                     Vitest unit tests
│   ├── test/integration/              API tests against the scratch ccm_test database
│   ├── test/e2e/                      Playwright browser tests
│   ├── Dockerfile
│   └── docker-compose.yml
├── pipeline/                      .docx parser and database loader
│   ├── batch_parse.py                 parse a folder of .docx files
│   ├── chart_parser.py                the .docx parser
│   ├── cleanup.py                     cleanup rules run before parsing
│   ├── needs_fixes.py                 held-back songs and NeedsFixes.docx
│   ├── load_songs.py                  database loader: insert, update, baselines (--enrich)
│   ├── enrich_songs.py                per-document metadata enrichment
│   └── tests/                         pytest suites
├── scripts/                       backup, restore and import-documents scripts
├── docs/                          spec, decisions, engineering log, close-out records
├── infra/                         proposed Kubernetes/Terraform design (untracked)
└── README.md                      this guide
```

## Skills and technologies demonstrated

- **Offline-first web app:** React, Vite, a PWA service worker, IndexedDB, and a
  replay-safe mutation queue with version conflicts.
- **API and data:** Express, PostgreSQL, numbered SQL migrations and row
  locking.
- **Document processing:** a standard-library Python parser for `.docx` layout,
  and Word file generation in Node.
- **LLM use with limits:** Gemini enrichment that fills only missing fields,
  never sends lyrics, and caps its calls.
- **Testing and operations:** Vitest, Playwright, pytest, Docker Compose, and
  validated backup and restore scripts.

## Notes

### Security and deployment boundary

The application currently has no login or per-user permissions. Anyone who can
reach it can view and modify the library. Keep the local instance on a trusted
machine/network unless authentication and production hardening are added.

The verified deployment is local Docker Compose; the host ports for the app and
database bind to loopback only. Cloud, Kubernetes, Terraform, and the split
nginx/API topology are out of scope; see `docs/v1/AGENTS.md` → Recorded
decisions (a local file, ignored by Git). No infrastructure implementation is
part of this project phase.

A tablet deployment must keep the client and relative `/api` routes on one
trusted HTTPS origin, because service workers need HTTPS except on `localhost`.
A separate tablet cannot use the secure-context exception by visiting
`http://<computer-ip>:3000`. For the tailnet-only setup, follow
`docs/v1/ANDROID_SETUP.md`: Compose publishes both the app and PostgreSQL on
loopback, and Tailscale Serve proxies only the app.

### Database credential mismatches

The app connects to the Compose database at `db:5432`; this internal service
address is independent of the host-published PostgreSQL port. Changing a
password in `app/.env` does not change the password stored for a role in an
initialized PostgreSQL volume. Container environment changes take effect only
after recreating the affected container; restarting it alone does not apply new
environment values. Never delete or recreate the database volume to resolve a
credential mismatch.

### Troubleshooting

#### The app opens but there are no songs

This is normal for a new database. Create a song in the UI or run the pipeline
loader. Check the current count with `curl http://localhost:3000/api/stats`.

#### Adding a database schema change

Migrations run before the API starts listening. Add the next numbered plain SQL
file under `app/db/migrations/` (for example, `0006_add_song_field.sql`), then
restart or rebuild the app. See
[Migrations](docs/ARCHITECTURE.md#migrations) for the file rules, and
[Start, stop, and inspect](#start-stop-and-inspect-the-local-stack) to run them
explicitly. Never recreate the PostgreSQL volume to apply schema changes.

#### Offline charts are missing

Reconnect, open **Settings**, run **Sync now**, and confirm that **Last synced**
updates before going offline. Cache data belongs to the current browser profile;
private browsing, site-data clearing, and a different browser do not share it.

#### A tablet can open the LAN address but cannot install the app

Plain HTTP is a secure-context exception only on `localhost`. Serve the app and
API together over trusted HTTPS for a real tablet deployment.

#### A queued tablet edit disappeared after sync

Check the conflict notice in **Settings**. If another client updated that song
after the tablet cached it, synchronization deliberately keeps the newer server
copy.

### Project documents

These live in `docs/`:

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): chart rendering, song
  versions, migrations and sync internals.
- [`docs/IMPORT.md`](docs/IMPORT.md): cleanup rules, held-back songs, the loader
  and the parser.
- [`docs/KICKOFF/SPEC.md`](docs/KICKOFF/SPEC.md): the requirements (R-IDs) and
  their acceptance criteria. It is the authority for what the application does.
- [`docs/OPEN_QUESTIONS.md`](docs/OPEN_QUESTIONS.md): the owner's decisions.
- [`docs/ENGINEERING_LOG.md`](docs/ENGINEERING_LOG.md): the change history since
  the spec; [`docs/EngineeringLog.md`](docs/EngineeringLog.md) holds the earlier
  history.
- [`docs/CLOSE-OUT.md`](docs/CLOSE-OUT.md), `docs/trim/` and `docs/followup/`:
  the close-out report and the trim and follow-up records.

`docs/v1/` is ignored by Git and holds the earlier working documents (recorded
decisions, tablet setup, handoffs and task lists) on the machine that made them.

## Attribution

Copyright (c) 2026 Jong Lee. Released under the [MIT License](license). Song
charts and lyrics you import are not part of this project or its license.
