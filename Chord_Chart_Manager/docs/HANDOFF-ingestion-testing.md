# Handoff: ingestion testing (R-118), rewritten 2026-12-18 (late night)

> **Closed 2026-12-20 (L-120).** This file is history: the library now holds 2,074 songs from 20 documents, all hand-checked, and an import only adds new songs. The current handoff is docs/HANDOFF-export.md. The batch cycle, the pipeline notes and the tools section below are still right for adding more documents, apart from the counts and the merge rules (SPEC 1.17, R-095 and R-096).

For a new session picking up the document-ingestion tests of Chord_Chart_Manager. This file replaces the earlier dated handoff and its stack of updates. The detail of each step is in docs/ENGINEERING_LOG.md (L-050 to L-074). The rules the pipeline follows are in docs/KICKOFF/SPEC.md (version 1.14; R-118, R-122, R-114, R-131 to R-134, R-006). Read this file, then the last five or six log entries, then the SPEC sections you need.

## Where things stand

- **Git is clean.** HEAD is `45e4709` ("Engineering log update"). Everything described here is committed except the files in `pipeline/docs/`, `pipeline/parsed_out/` and `backups/`, which are never committed.
- **The library (`chords` database) holds 1,239 songs:** AltPunk 142, British 201, ClassicRock 262, HardRock 133, Lite 125, Pop 192, Soul 184. The app is running on a rebuilt image (L-074) and `/api/stats` reports 1,239 songs, 86 tags, 0 setlists.
- **59 songs are held back** in `pipeline/docs/NeedsFixes.docx` (with `NeedsFixes.origins.json` beside it; leave that file in place). Some carry `DELETE DUPLICATE:` in front of the title: delete that song from NeedsFixes.docx. `pipeline/parsed_out/needs-fixes-report.txt` lists the cause of each one.
- **Loads so far:** Lite (case 1 passed, L-050), ClassicRock (L-051), Pop and Soul (L-066), AltPunk, British and HardRock (L-073). Each real apply took a backup first: the newest are `backups/chords-20261218-135752.dump` (before Pop and Soul) and `backups/chords-20261218-211242.dump` (before AltPunk, British, HardRock).
- **Tests last run:** pytest 220 passed on a scratch database (2026-12-18); the guarded app suite `npm run test:t11` gave 138 unit, 20 API and 50 E2E passed on its second run (the first run had one timing failure in `original-key.spec.js`, not caused by the change).
- **R-118:** the one-document, update, two-document and four-document cases are largely met in effect (seven documents are loaded). What is still needed to close it: an immediate-rerun preview that shows 0 inserts and 0 updates after the last apply (not run yet; it needs Jong's approval), Jong's hand-check of the charts (DEC-19), and NeedsFixes.docx holding no unfixed song.

## What to do next

1. **Ask Jong which of these he wants first. Do not start any of them unprompted.**
   - Rerun preview of the seven documents (read-only on the library, needs Docker, so ask). Expect 0 inserts, 0 updates, about 1,238 unchanged, 1 conflict kept as the library has it, 0 blocking. This closes the "immediate rerun changes nothing" rule.
   - More documents. Jong has about 28 more and adds them to `pipeline/docs`. Use the batch cycle below.
2. **Jong's own jobs (remind him, don't do them):**
   - Sync the tablets (Settings shows 0 pending) before any apply.
   - Look at the new jump strip on a real tablet or phone: touch drag, appearance, the 20-song threshold. It is untested on a touch screen (the E2E uses a mouse click).
   - Hand-check the new charts (AltPunk, British, HardRock, Pop, Soul) and the 262 ClassicRock charts (L-051).
   - Fix or delete the 59 songs in NeedsFixes.docx, then rerun the import so the fixed ones load.
   - Rewrite inline chords as `{D}word` in the 8 loaded songs whose sections are named after chords (6 ClassicRock, 2 Soul: Bad Moon Rising, Magic, Shooting Star, Surrender, American Girl, You Might Think, Shake Your Tailfeather, Sitting On The Dock Of The Bay), in their own documents.
   - Add genres in the app for Bad Romance, Call Me Maybe and Poker Face (Gemini gave nothing usable).
3. **At the very end (Jong's decision, 2026-12-18):** reconcile artist names by SQL. Known spelling pairs: The Cure/Cure, R.E.M./REM, The Clash/Clash (AltPunk), The Kinks/Kinks, The Police/Police (British), plus the older variants listed in L-051 (Cars/The Cars, U2'/U2, and others). An import never updates an artist, so this stays a manual SQL job.
4. **Open decisions:** Cherry Bomb has capo 0 in the library although its heading says Capo 4 (the parser drops a capo note and stores nothing from it, deliberately, SPEC 1.13); whether to keep the 20-song threshold for the jump strip.
5. **Open proposals** in the log that Jong has not answered: L-039 (an unsent queue entry may remain after the final Save of a new song), L-040 (the R-018 offline-export test fails in about 3 of 10 full runs), L-041 (startup migrations run under the 30 s statement timeout), L-042 (SPEC evidence line refs drifted), L-046 (the R-024 title contradicts its statement), L-049. None blocks importing.

## The batch cycle (use it for every new set of documents)

1. Jong puts the new `.docx` files in `pipeline/docs` (original files stay; `.bak` copies are ignored).
2. **Local collision check, read-only, no Docker.** Parse the new documents with `batch_parse.py` on the host, and compare titles and artists against each other and against the library (read-only query on `chords`). The earlier check was `scratchpad/collide.py`, which may be gone; recreate it if needed. Cross-document duplicates and identity collisions block the whole batch at the loader (R-091, R-094), so find them first. A blank artist or title, or a duplicate, is now held back automatically instead (SPEC 1.12).
3. **Real preview** (`scripts/import-documents.sh` in Git Bash, no `--apply`). It builds the pipeline image, parses, rewrites NeedsFixes.docx, and dry-runs the loader. Needs Jong's yes each time. Read the report: inserts, updates, unchanged, conflicts, held renames (possible renames), library songs missing from the document, blocking problems, and the hold-back count.
4. Jong fixes or removes anything blocking, then repeat the preview until it is clean.
5. **Apply** (`--apply`): backup, load, then Gemini enrichment (a live network call, cap 1000 calls per run, `ENRICH_GEMINI_CAP`). Ask first, and name the backup, the load and the Gemini calls in the question. Tablets must be synced first. A "yes" to the preview is not a yes to the apply.
6. Log the preview and the apply in docs/ENGINEERING_LOG.md as you go (next is L-075).

Notes: run the `.sh` script in Git Bash, not Windows PowerShell 5.1 (it aborts on Docker's stderr when `2>&1` is used). In Git Bash set `MSYS_NO_PATHCONV=1` for `docker compose exec` / `docker exec` commands with `/app/...` paths. Do not print `update-diff-<UTC>.txt` beside `songs.json`; it holds lyrics.

## How the pipeline treats a document (short form)

- Each document is cleaned into a working copy under `parsed_out/cleaned` (`pipeline/cleanup.py`, SPEC 1.6 to 1.11, R-134; the original is never changed), then parsed by `chart_parser.py`, then loaded by `load_songs.py`.
- **Heading grammar:** `Title – Key [(Alt)]<tab>Artist<tab>OriginalKey`, with an en dash before the key (cleanup turns a hyphen before a key into an en dash). A BPM as a fourth field ends up in the artist, so remove it. A leading capo note in a field (`(Capo 4)`, `(G) Capo 5`, `Capo 2`) is dropped and not stored. Inline chords are written `{G}word`; a line starting `[G]word` is read as a section label.
- **Hold-back (SPEC 1.5, R-131 to R-133):** a song that fails parsing, has no key, has a blank title or artist, has an artist that does not look like a name, is a duplicate (including one the library holds from another document), or is marked `DELETE DUPLICATE:` is not loaded. It is copied verbatim into NeedsFixes.docx (append-only). Song identity there is `match_key(title), match_key(artist)`. A song in NeedsFixes.docx is skipped in its own document; NeedsFixes is read first. Fix the song in NeedsFixes.docx and rerun; it loads and leaves the list.
- **Merge rules:** managed fields are title spelling, performance key, original key, alt key, capo fret, bpm, bb structure and chart source. Artist is identity and never updated. Preferred key, release year, secondary genres, vibes and setlists are never changed by an import. A document unchanged since its baseline leaves the library alone (app edits and enrichment survive). A change only in the document updates; a change in both is a conflict, the library is kept, and it is reported on every run. A new song that shares a title, artist or chart with a same-document song the document no longer has is held as a possible rename. Songs removed from a document are reported, never deleted.
- Parser warnings block the whole batch. A document that fails to parse is skipped silently, so check `docs_failed` in `pipeline/parsed_out/report.json`.
- Failure causes seen so far, for fixing documents: an en dash or other non-ASCII character in a tab-aligned line; mixed font sizes in a tab-aligned line; a literal `{` or `}`; a line made only of `[...]`; `´` in a lyric line under a tabbed chord row; a parenthesised chord note after a repeat count; a heading separator written as a hyphen where the parser needs the en dash.

## Tools and test commands

- **Pytest** (Docker, scratch database only): the loader tests use `ccm_loader_c1_<suffix>`. Last session's helper was `scratchpad/run_pytest.sh LABEL` (creates the scratch DB, rebuilds the pipeline image, runs pytest, drops and verifies the DB). It is session scratch and may be gone; recreate the steps from the test files and README if so.
- **Host runs of `batch_parse.py`** need a psycopg stub on `PYTHONPATH` (`scratchpad/stubs`) and `PYTHONIOENCODING=utf-8`. They are for local parsing and collision checks only. `python -I` ignores `PYTHONIOENCODING`; use `python -X utf8` for non-ASCII output.
- **App suite:** in `app/`, `npm run test:t11` (builds the client, unit, API on `ccm_test`, serial Playwright with system Chrome). It checks the main `/api/stats` counts are unchanged. Vitest alone: `npx vitest run test/unit/<file>`.
- **App image rebuild** (after client code changes): `docker compose up --build -d app` in `app/`. It recreates only `app-app-1`; it never touches the database or `pgdata`. Tablets pick up the new client the next time they load the app online.
- Mutation checks: name the failing test; exit 1 alone proves nothing.
- Line endings: most files are CRLF, a few are LF (`app/src/lib/songSort.js`, the app tests). Check with `file` before patching. Ad-hoc patch scripts must write in binary mode or with `newline=''`. Tools convert `\uXXXX` escapes and heredocs break on apostrophes: build such characters with `chr()` and write script files with the Write tool.

## Saved references (gitignored, in `backups/baseline-documents/`)

| File | What it is |
| --- | --- |
| `Lite-loaded-0360d9f2.docx` | The originally loaded Lite.docx (SHA-256 `0360d9f2d28df4f39bf6f80ccda289f6c94bdb9ec5c23be9203031f61255cea5`). |
| `songs-original-Lite-20261212.json` | Parse of that document (122 songs; SHA-256 `42c418cc67cd91a31e582cfaf8e030d1c1d0de21b59c1bdbce6109cccd64487f`). |
| `chords-20261212-180214.dump` | Backup of `chords` taken before the baselines were recorded. |

Files in a subfolder of `backups/` are not pruned; `scripts/backup` keeps only the newest 14 top-level dumps. Document backups made by hand: `pipeline/docs/Lite.bak`, `Pop.bak` (the original Pop.docx before its headings were normalised, L-063) and `Soul.bak`.

## Working rules for this project

- Work only inside Chord_Chart_Manager.
- Jong runs every write git command and commits only after 6 PM EDT (UTC-4). Give a `git add` line and a commit message with no Co-Authored-By or Claude attribution. Draft the commit message unprompted whenever a reply leaves changes to commit.
- Never run `git commit/push/tag/merge/rebase/reset/revert/cherry-pick/stash/clean/branch -d`, a discarding checkout/restore/switch, or `docker compose down -v`. Never add `.env`, `pipeline/docs/`, `pipeline/parsed_out/` or `backups/` to Git.
- Never commit or print secrets (`.env`, `GEMINI_API_KEY`). Don't send the user's email to external services.
- Never drop, truncate or recreate the `chords` database or the `pgdata` volume. Tests use scratch databases only. Read-only queries on `chords` are fine.
- Ask before any Docker use beyond the test suites, before any live network call (including Gemini), and before changing a documented number (cadence, count, threshold, duration). An approval for one step doesn't carry over to the next. If a "yes" could mean two things, ask again.
- Docs are the source of truth: when behaviour changes, change SPEC.md, README.md and the log in the same piece of work.
- Use `203.0.113.x` for fake IPs in tests.
- Append dated entries to docs/ENGINEERING_LOG.md as work proceeds (L-IDs; the next is L-075). docs/EngineeringLog.md is superseded; Jong will merge them.
