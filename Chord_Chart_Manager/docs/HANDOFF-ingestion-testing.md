# Handoff: ingestion testing (R-118), written 2026-12-16

For a new session picking up the document-ingestion tests of Chord_Chart_Manager. Read this, then docs/KICKOFF/SPEC.md (R-118, R-122, R-114), then docs/UPDATE_PLAN.md if you need the update design. No code or docs were changed while this was written.

## Update 2026-12-17 (read this first; it supersedes the parts below where they differ)

- The library now holds 387 songs: Lite's 125 (edited Lite.docx loaded, case 1 passed, L-050) and 262 from ClassicRock.docx (loaded with Lite unchanged, L-051). Jong's hand-check of the 262 ClassicRock charts is still open. Some artist spellings loaded as they stood (Cars beside The Cars, U2' beside U2, and others listed in L-051); artist is never updated by an import.
- **Songs that fail parsing no longer block the batch** (SPEC 1.5, R-131 to R-133, L-052). They are held back, copied verbatim into `pipeline/docs/NeedsFixes.docx` on every preview, fixed there by Jong, and loaded on the next run; a song in NeedsFixes.docx is skipped in its own document. `parsed_out/needs-fixes-report.txt` lists each cause. Leave `pipeline/docs/NeedsFixes.origins.json` in place. Cross-document duplicates and identity collisions still block the whole batch.
- **Cleanup before parsing** (SPEC 1.6, R-134, L-054). Every document is cleaned into a working copy under `parsed_out/cleaned` before it is parsed; the original is never changed. Rules live in `pipeline/cleanup.py`: braces to brackets, curly apostrophes (and the acute accent) to a straight one, brackets removed from a line made only of bracketed chords, an en dash to a hyphen except in a song heading, an ellipsis character to `. . .`, and the title page (everything before the first song heading) is dropped, with its first plain line still read as the Genre (SPEC 1.7, L-055). On the current documents the next preview will show 43 updates caused only by this step (36 songs of Lite.docx, 7 of ClassicRock.docx; titles lose curly apostrophes, some chord rows lose brackets). They are expected, not a fault. Applying them needs Jong's approval like any apply.
- The remaining R-118 case is four documents in the folder. Jong has 28 more documents; a batch of four is that case. Keep ClassicRock.docx and Lite.docx in the folder.
- Test results now: pytest 204 passed on a scratch database; T11 133 unit, 20 API, 49 E2E passed (2026-12-17, before the pipeline change; the app was not touched).
- Failure causes seen so far, for fixing documents: an en dash or other non-ASCII character in a tab-aligned line; mixed font sizes in a tab-aligned line; literal `{` or `}`; a line made only of `[...]`; `´` in a lyric line under a tabbed chord row; a note in parentheses holding a chord name after a repeat count; heading separators changed from an en dash to a hyphen (the parser needs the en dash).

## Goal

Run the four R-118 import cases against the real `chords` library with `scripts/import-documents`, in this order:

1. An updated `Lite.docx` (same filename as the one already loaded).
2. One other single document.
3. Two documents.
4. Four documents.

The full ~2,000-chart corpus is under `later` in the SPEC, not part of these cases.

Pass rule for each case (R-118, DEC-19):

- No error.
- The dry run shows the expected inserts, updates and unchanged songs.
- An immediate rerun changes nothing.
- Songs from earlier cases are unchanged unless their document changed.
- Every chart from each loaded document is hand-checked by Jong. An incorrect chart is recorded and fixed before the case passes.

## Where things stand (2026-12-16)

- The trim and follow-up are finished (SPEC 1.3, docs/CLOSE-OUT.md, docs/ENGINEERING_LOG.md). HEAD is `917dc30`. The working tree was clean.
- Update-on-reimport is built (`eab6c93`): the loader inserts new songs and updates existing ones by a three-way comparison of the document, the stored baseline and the library (R-094 to R-101).
- On `chords` (since 2026-12-12): migration 0005 is applied, and `song_import_baselines` holds 122 baselines recorded from the original Lite.docx. There are 122 songs, all from `Lite.docx`; no song has changed since.
- **R-122 is satisfied.** `pipeline/chart_parser.py` and `pipeline/batch_parse.py` have no diff since `eab6c93`. On 2026-12-16 a fresh host parse of the original Lite.docx equalled `backups/baseline-documents/songs-original-Lite-20261212.json` as data (122 songs, canonical JSON equal; only the line endings differed, CRLF from Windows). No re-baseline is needed. If the parser is ever changed again, rerun the comparison, or run `--record-baseline` from the same documents before the next real import.
- Other pipeline changes since `eab6c93`: comment relabels (v1 FR-IDs to R-IDs), the enrichment timeout (20 s) and outage threshold (3) became constants with the same values, and Compose now passes `ENRICH_GEMINI_CAP`, `ENRICH_MAX_GENRES` and `ENRICH_MAX_VIBES` to the pipeline service (R-110). Migrations 0001 to 0005 are untouched.
- Last recorded test results: pytest 184 passed on a scratch database; app 128 unit, 20 API, 48 E2E passed.

## Saved references (gitignored, in `backups/baseline-documents/`)

| File | What it is |
| --- | --- |
| `Lite-loaded-0360d9f2.docx` | The originally loaded Lite.docx. SHA-256 `0360d9f2d28df4f39bf6f80ccda289f6c94bdb9ec5c23be9203031f61255cea5`, identical to `pipeline/docs/Lite.docx` as of 2026-12-16. |
| `songs-original-Lite-20261212.json` | Parse of that document (122 songs). SHA-256 `42c418cc67cd91a31e582cfaf8e030d1c1d0de21b59c1bdbce6109cccd64487f`. |
| `chords-20261212-180214.dump` | Backup of `chords` taken just before the baselines were recorded. |

Files in a subfolder of `backups/` are not pruned. `scripts/backup` keeps only the newest 14 `<db>-YYYYMMDD-HHMMSS.dump` files at the top level.

## Next steps

1. **Preview the original document against `chords`** (needs Docker and database access, so ask first). Run `scripts/import-documents.sh` in Git Bash with no `--apply`; that is a dry run. Expect 122 unchanged, 0 updates, 0 conflicts, 0 inserts. Expect about 121 "unresolved Genre" lines, because the document Genre `Lite` is not a managed Genre. That is known and harmless.
2. **Case 1.** Jong swaps the edited `Lite.docx` into `pipeline/docs` and syncs the tablet. Then:
   - Preview. Read the report: updates, conflicts, held renames, removed songs. The chart diff goes to `update-diff-<UTC>.txt` beside songs.json (private; it holds lyrics, so don't print it).
   - Jong decides on any conflicts (`--take-document IDS`) or held renames (`--add-held`).
   - Apply with `--apply`. This takes a backup first, loads, then runs Gemini enrichment (a live network call, `gemini-3.1-flash-lite`, cap 1000 calls per run).
   - Rerun the preview: it must change nothing.
   - Jong hand-checks every Lite chart (DEC-19).
3. Cases 2 to 4, each with its own approval, as above.

Windows PowerShell 5.1 aborts on Docker's stderr output when `2>&1` is used; run the `.sh` script in Git Bash. In Git Bash, set `MSYS_NO_PATHCONV=1` for `docker compose exec` commands that take `/app/...` paths.

## What to expect from the merge rules

- Managed fields: title spelling, performance_key, original_key, alt_key, capo_fret, bpm, bb_structure, chart_source (chart_content is derived).
- Artist is identity and is never updated. Preferred key, release year, secondary Genres, Vibes and setlists are never changed by an import.
- Document unchanged since the baseline: the library is left alone, so app edits and enrichment survive. Changed only in the document: update. Changed in both, differently: a conflict; the library is kept and the conflict is reported on every run until resolved.
- A new song that shares a title, artist or chart with a same-document song the document no longer has is held back as a possible rename.
- Songs removed from a document are reported only, never deleted.
- A song with no primary Genre gets the document's Genre if it is a managed Genre; an existing primary is never replaced.
- Across documents, the same title and artist in two different documents blocks the whole batch (matters for cases 2 to 4). Parser warnings also block the whole batch. A document that fails to parse is skipped silently, so check `docs_failed` in `pipeline/parsed_out/report.json`.

## Known limits

- A new song whose artist differs from an existing artist row only by quote style still creates a second artist row (artists are resolved with `lower()`).
- Open proposals in docs/ENGINEERING_LOG.md that Jong has not answered: L-039 (an unsent queue entry may remain after the final Save of a new song), L-040 (the R-018 offline-export test fails in about 3 of 10 full runs), L-041 (startup migrations run under the 30 s statement timeout), L-042 (SPEC evidence line refs drifted), L-046 (the R-024 title in SPEC contradicts its statement). None blocks import testing.
- R-114 (the import scripts), R-118 and R-119 (the tablet checklist) are manual and unverified. docs/EngineeringLog.md is superseded by docs/ENGINEERING_LOG.md; Jong will merge them.

## Working rules for this project

- Work only inside Chord_Chart_Manager.
- Jong runs every write git command and commits only after 6 PM EDT (UTC-4). Give a `git add` line and a commit message with no Co-Authored-By or Claude attribution. Draft the commit message unprompted whenever a reply leaves changes to commit.
- Never run `git commit/push/tag/merge/rebase/reset/revert/cherry-pick/stash/clean/branch -d`, a discarding checkout/restore/switch, or `docker compose down -v`. Never add `.env`, `pipeline/docs/`, `pipeline/parsed_out/` or `backups/` to Git.
- Never commit or print secrets (`.env`, `GEMINI_API_KEY`). Don't send the user's email to external services.
- Never drop, truncate or recreate the `chords` database or the `pgdata` volume. Tests use scratch databases only (`ccm_test` for the app suite, `ccm_loader_c1_<suffix>` for pytest). Read-only queries on `chords` are fine.
- Ask before any Docker use beyond the test suites, before any live network call (including Gemini), and before changing a documented number (cadence, count, threshold, duration). An approval for one step doesn't carry over to the next.
- Use `203.0.113.x` for fake IPs in tests.
- Append dated entries to the engineering log as work proceeds (docs/ENGINEERING_LOG.md uses L-IDs; the next is L-047 or later, so check the last entry).
- On Windows, ad-hoc patch scripts must write in binary mode or with `newline=''` (the repo uses CRLF). Tools convert `\uXXXX` escapes and heredocs break on apostrophes: build such characters with `chr()` and use script files.

## Update 2026-12-18 (Pop.docx)

- Pop.docx was added as the third document. A real preview ran (nothing applied). Cleanup now also turns any unusual space character into a plain space (SPEC 1.8, L-056), and a new NeedsFixes.docx starts with a two-line title page. NeedsFixes.docx and NeedsFixes.origins.json were written with 12 Pop songs, then deleted on 2026-12-18 at the owner's request, and Pop.docx was taken out of pipeline/docs to be normalized (its headings carry the original key and BPM).
- **Do not apply yet.** Pop headings are Title - Key, then artist, original key and BPM, each after a tab. The parser puts the original key and BPM into the artist ("Prince F 118"), which is the song's identity (L-057). Open decision: teach the parser the two trailing columns, or fix the headings by hand.
- needs-fixes-report.txt in pipeline/parsed_out is the one list of exceptions: held-back songs with causes, loaded songs with a missing key or artist, and long title pages.
- The preview also shows 42 updates to Lite and ClassicRock songs from the cleanup, as expected, and one conflict kept as the library has it.

## Update 2026-12-18 (Soul.docx)

- Soul.docx is the document in pipeline/docs beside Lite and ClassicRock. A local parse (no Docker, no preview yet) gave 201 songs, 7 held back, and a one-line title page. Cleanup got a heading rule (SPEC 1.9, L-058): a hyphen before a key in a heading becomes an en dash.
- Hand fixes left in Soul.docx before any apply: the headings of Say You, Say Me and Trying to Live My Life Without You (hyphen after a tab, so the original key ends up in the artist), the 11 headings written Title - Artist (no key), and several artists spelled two ways. A real preview of Lite, ClassicRock and Soul ran on 2026-12-18 (L-059): 194 inserts, 42 cleanup updates, 7 held back in a new NeedsFixes.docx; nothing was applied. Three headings were fixed in place (Soul.bak is the backup).
- Songs with no key, and songs whose artist does not start like a name (Ooh Child), are now held back and copied to NeedsFixes.docx (SPEC 1.10, L-060); the preview that followed was run before this and needs repeating. Everyday People loads as raw lines because its lines start with [G]word, which the parser reads as a section label; inline chords use {G}word. See L-061 for the decision still open.
- Everyday People was rewritten with inline chords as {G}word. Cleanup now keeps those braces (SPEC 1.11, L-062), so it loads as lyric lines with chords. Write inline chords with braces; a line starting [G]word is read as a section label. Six ClassicRock songs and two Soul songs that were loaded with section labels named after chords (Bad Moon Rising, Magic, Shooting Star, Surrender, American Girl, You Might Think, Shake Your Tailfeather, Sitting On The Dock Of The Bay) still show that fault; they need the same rewrite in their own document.

- 2026-12-18 (later): Pop.docx is back in pipeline/docs with its headings normalised (L-063): BPM removed, 11 odd headings rewritten, original kept as Pop.bak. A scratch parse gave 205 songs, 196 to load, 9 held back, no blocking collision. Not yet previewed in Docker and nothing is loaded from Pop.

- 2026-12-18 (evening): The four documents are applied (L-066). Library: 763 songs (ClassicRock 262, Lite 125, Pop 192, Soul 184); backup backups/chords-20261218-135752.dump. 26 songs wait in NeedsFixes.docx (Pop 9, Soul 17). 11 new songs have no genres (Gemini gave no usable labels). Next: the owner's hand-check of the new charts, fixing the NeedsFixes songs and rerunning the import, and the chord-named sections in 8 songs.
- 2026-12-18 (later still): AltPunk, British and HardRock are in the folder, not yet imported (L-067). The hold-back now also catches a song with no artist or title and a duplicate song, including one the library already holds from another document (SPEC 1.12, L-068). A duplicate goes to NeedsFixes.docx with DELETE DUPLICATE: in front of its title; delete that song there. Open: artist spellings The Cure/Cure, R.E.M./REM, The Clash/Clash (AltPunk), The Kinks/Kinks, The Police/Police (British).
- 2026-12-18 (night): a capo note in a heading is dropped from the artist (SPEC 1.13, L-070), so Cherry Bomb and Midnight Rider match the library songs the owner corrected in the app. Artist name reconciliation (the five spelling pairs and the older variants) is left to SQL at the very end, by the owner's decision.
- 2026-12-18 (night): the Songs list now has a jump strip at its right edge (SPEC 1.14, L-071, R-006). Test results: pytest 220 passed on a scratch database; T11 138 unit, 20 API, 50 E2E passed on the second run (the first run had one timing failure in original-key.spec.js).
- 2026-12-18 (late night): AltPunk, British and HardRock are applied (L-073). Library: 1239 songs (AltPunk 142, British 201, ClassicRock 262, HardRock 133, Lite 125, Pop 192, Soul 184); backup backups/chords-20261218-211242.dump. 59 songs wait in NeedsFixes.docx. Genres are empty for Bad Romance, Call Me Maybe and Poker Face. Next: hand-check, fix NeedsFixes songs, then the artist name reconciliation by SQL.
