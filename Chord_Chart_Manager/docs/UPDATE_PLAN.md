# Update plan: re-importing an edited document

Status: **decisions D1–D5 accepted as recommended (owner, 2026-12-01). Implemented and tested on scratch databases (pytest 177/177, plus a rehearsal on a scratch copy of `Lite.docx`). Not yet rolled out: migration 0005 and the baseline step have not been applied to `chords`.**

Goal: editing a Word document and importing it again updates the songs already in the library,
without losing work done since the last import.

## 1. Today

- The loader only inserts (FR-086). A song matches on title and artist (ignoring case) plus the
  exact document filename. A match is skipped, whatever else changed.
- A respelled title or artist does not match, so it is inserted as a second song.
- The library changes outside the document: edits in the app, and enrichment (year, original key,
  BPM, Genres, Vibes).

## 2. What an import may change

| Managed by the document | Never changed by an update |
| --- | --- |
| Title spelling (a different title or artist is a rename, §4) | Artist (shared rows; matched by identity) |
| Written key, alternate key, capo | Preferred key |
| Original key, BPM, BeatBuddy structure | Release year (the parser does not read one) |
| Chart text (with its parsed structure, as one unit) | Secondary Genres, Vibes |
| Primary Genre, only as in §5 | Setlist entries and their per-gig overrides |
| | Song ID, date added |

A song is updated in place, so it stays in its setlists.

## 3. The merge rule (D1)

The loader remembers what the document said for each song at its last import (the **baseline**).
Each managed field is then compared three ways:

| Document now vs baseline | Library vs baseline | Result |
| --- | --- | --- |
| Same | Anything | Leave the library alone (app edits and enrichment stay) |
| Changed | Same | Update to the document |
| Changed | Changed to the same value | Nothing to do; the baseline moves forward |
| Changed | Changed to a different value | **Conflict**: keep the library, report it |

- A conflict keeps its old baseline, so it is reported on every run until resolved (D5).
- Example: enrichment filled a BPM and the document has none. Document and baseline are both
  blank, so the enriched value stays. If the document later gains a different BPM, that is a
  conflict.
- Removing a value from the document clears it in the library only if the library still holds the
  baseline value.
- The chart is compared as whole text. One character edited in the app, plus any change to that
  chart in the document, is a conflict.
- With no baseline for a field, a blank document value counts as "the document says nothing": the library value stays. A non-blank document value that differs is a conflict.
- A parser change that alters a song's result counts as a document change. It shows in the preview.

## 4. Matching, renames and removed songs

1. **Match** as today, but also ignoring curly versus straight quotes and apostrophes, dash style
   and repeated spaces. A respelled title then updates in place instead of adding a song. An artist
   respelling changes nothing (artist rows are shared; the app never renames one, so a miscased
   artist is corrected in SQL). Two library songs that match one document song still block the batch.
2. **Possible rename** (D2): a new document song, plus a library song from the same document that
   the document no longer has, sharing a title, an artist or the exact baseline chart. The new song
   is **held back**; everything else applies. To resolve it, rename the song in the app to match the
   document and import again, or confirm it is a different song with `-AddHeld`.
3. **Removed songs** (D3): listed in the report, never deleted. Delete them in the app.
4. A song deleted in the app but still in the document is added again, as today.
5. The same title and artist in two different documents still blocks the batch. This plan does not
   change that rule.

## 5. Primary Genre on update (D4)

If a matched song has no primary Genre and the document's Genre (cover page, else filename) matches
a managed Genre, make it primary, adding the assignment if needed. Never replace an existing primary
and never remove a Genre. An unmatched name is reported, as for new songs (FR-114).

## 6. Preview and apply

- Same command: `scripts/import-documents` previews; `-Apply` backs up, then loads and enriches.
- The preview adds: songs to update (changed fields, old and new values), conflicts, held songs,
  songs missing from the document, and an unchanged count.
- Chart text is never printed to the console (FR-085). Chart differences go to
  `parsed_out/update-diff-<UTC stamp>.txt`, which is ignored by Git.
- Inserts and updates commit in one transaction under the existing locks, or not at all. The plan is
  recomputed at apply time, so an app edit made after the preview is respected.
- A second run of an unchanged document changes nothing.
- An update changes the song's version, so an unsynced tablet edit to that song is replaced by the
  server copy. Sync every device first (the script already says so).

## 7. Storage

New migration `0005`, one table; no existing table changes:

`song_import_baselines(song_id PK, references songs, cascade on delete; fields jsonb; recorded_at)`

- A separate table keeps the data out of the song API, which returns every `songs` column.
- It is written on insert and on update, and is included in ordinary backups.
- The app applies the migration when it restarts. The loader stops with a clear message if the table
  is missing.

## 8. The existing 122 songs

They have no baseline. The document they were loaded from still exists:
`pipeline/docs/Lite.docx` matches the SHA-256 recorded at the 2026-10-23 closeout and Suite repair
(`0360d9f2…`). A copy is saved as `backups/baseline-documents/Lite-loaded-0360d9f2.docx`.

One-time step, while the **original** file is in `pipeline/docs`:
`scripts/import-documents -RecordBaseline` parses it and records baselines for matching songs. It
takes a backup first and writes nothing to `songs`. Then replace the file with the edited one and
preview as usual.

A song with no baseline (not matched in that step) is never updated silently: each difference is
reported as a conflict.

## 9. Requirements and code

- REQUIREMENTS: revise FR-086 (insert **and** update) and FR-085 (the plan lists updates); add new
  requirements from FR-116 for §3–§8; add the table to §2.1; update the "insert-only" wording.
- Code: `load_songs.py`, migration `0005`, both import scripts, `pipeline/README.md`. No app server
  or client code changes.

## 10. Tests first, then rollout

Tests (pytest, scratch database):

- every row of the §3 table, for a scalar field and for the chart;
- enriched and app-edited values survive an unchanged re-import;
- a conflict persists across runs, and `-TakeDocument` resolves only the named songs;
- respelled quotes and dashes update in place; a possible rename is held; `-AddHeld` inserts it;
- removed songs are reported and kept; setlist entries survive an update;
- the primary Genre rule;
- baseline recording writes no `songs` row; a missing baseline yields conflicts, not updates;
- dry run writes nothing and prints no chart text; a failure rolls back inserts and updates together.

Rollout, each step asked for first: tests, then a trial on a scratch copy of the library, then
migration and baseline on `chords`, then the first real update.

## 11. Decisions needed

| # | Question | Recommendation | Alternative |
| --- | --- | --- | --- |
| D1 | Who wins when the document and library differ? | Three-way merge (§3) | Document wins: no new table or baseline step, but every re-import reverts app edits in fields the document fills |
| D2 | Possible renames | Hold back and report | Add as new songs and warn |
| D3 | Songs removed from the document | Report only | Delete them, which also removes their setlist entries |
| D4 | Primary Genre on update | Set it when missing | Never touch Genres |
| D5 | Resolving a conflict | `-TakeDocument <song IDs>` takes the document's values for those songs; or edit either side to match | Edit either side only |
