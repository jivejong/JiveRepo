# Handoff: the export function, written 2026-12-20

For a new session of Chord_Chart_Manager. The document-ingestion phase (R-118) is closed (L-120) and the tablet check (R-119) is recorded as passed by Jong's report (L-121). Jong wants to add an export function next. It is not designed yet. Read this file, then the engineering log from L-111 to the end (docs/ENGINEERING_LOG.md), then the SPEC sections you need (docs/KICKOFF/SPEC.md, version 1.18; R-057 for the sync feed, R-030 and R-027 for the chart text).

## Where things stand

- **Git** was clean at HEAD `2e1a486f` when this was written; this file, the banner on docs/HANDOFF-ingestion-testing.md and log entry L-122 are the only uncommitted changes. Jong runs every write git command.
- **The library (`chords` database) holds 2,074 songs** from 20 documents, 86 tags, 0 setlists. Jong hand-checked every chart and fixed them in the app's editor (L-111, L-120). The database is the ground truth for what exists; a document import only adds new songs (L-113; `--update-existing` brings the old behavior back).
- **The app is running** on an image rebuilt on 2026-12-20 (L-119). `/healthz` ok, `/api/stats` 2074 / 86 / 0.
- **Tests last run (2026-12-20):** pytest 225 passed on a scratch database; `npm run test:t11` gave 144 unit and 52 browser tests passed (the R-018 test in `tag-editing.spec.js:476` failed in fixture cleanup on 2 of 3 full runs, then passed; it is the known flake of L-040).
- **Newest backup:** `backups/chords-20261220-214344.dump`, taken just before the blank-line update of L-116. There is none since. Take one (`bash scripts/backup.sh --keep 30`, with Jong's yes) before any write to the library.

## What changed late in the last phase, and matters for an export

- **Two stored forms of a chart.** `songs.chart_source` is the plain text the editor shows; `songs.chart_content` is the JSON structure the chart view draws (`{sections:[{label, lines:[...]}]}`). On save the editor's parser (`app/server/chartParser.js parseChartBody`, shared with the browser) rebuilds the structure from the text. 36 songs have a saved text and structure that already disagreed before L-116; an export from the text and one from the structure can differ for them.
- **A blank line before a section label is kept** (L-115, L-116): it is a `spacer` as the last line of the section above, and a blank line in `chart_source`. Every labeled section after the first has one.
- **Plain text shape:** a label is `[Chorus]` on its own line (or `[Chorus] tail`); chords sit on a line above the lyric, aligned by column; inline chords are `{G}word`; a repeat marker is `(Chorus) x2`. `plain_text_chart_body` in `pipeline/chart_parser.py` (line 941) writes this form from the structure, and the editor's parser reads it back.
- **Word headings:** a song in a source document is `Title - Key [(Alt)]<tab>Artist<tab>OriginalKey` with an en dash before the key (SPEC R-090, the heading grammar in docs/HANDOFF-ingestion-testing.md). If an export to Word should be readable by the importer again, it has to follow this and the cleanup rules (R-134). An import of such a file would add nothing for songs the library already holds.

## The export function: where to start

Nothing is decided. Jong only said he would like an export function. **Do not start building. Ask him first**, in one question at a time:

1. What is it for: a backup, printing a chart or a setlist, sharing with a band member, or moving songs to another tool?
2. What goes in: one chart, a setlist, the current search or filter, or the whole library?
3. What format: plain text, Word (.docx, like his source documents), PDF, or JSON?
4. What is shown: chords and lyrics as stored, or in the transposed key and capo he has chosen; the metadata (key, capo, BPM, tags) or just the chart?
5. Where it works: only online from a browser download, or also offline on a tablet from the cache?

Then follow the project's way of working: the decision goes into SPEC.md as a new requirement (the skill `/clean-code-req-chat` applies a change request to the SPEC), README.md and the log, in the same piece of work, before code.

What exists today: `GET /api/export` (app/server/server.js:67, `exportAll` in app/server/db.js:71) is the JSON feed that the tablets pull to refill their cache during sync (R-057). It is not a feature for the user, and older builds cached on devices consume it, so **do not change its response shape**. A user-facing export should be a new route and a new control, and the `.docx` writer would be new code (the pipeline only reads Word).

## Open items carried over (none blocks the export)

- Chord spellings Jong has not decided: `C+4+9` in Samson and Delilah, `F+` and `AG+` in Rime of the Ancient Mariner, a few Barry White rows.
- Unanswered proposals in the log: L-039, L-040, L-041, L-042, L-046, L-049.
- Cherry Bomb has capo 0 in the library; its heading said Capo 4 (the parser stores no capo from a note, SPEC 1.13). The 20-song threshold of the jump strip is not confirmed.
- British.docx still has `Gallows Pole*`; it shows as a held possible rename on every preview and is harmless under add-only imports. ReggaeSka.docx flags One Step Beyond (no_content); the library copy is checked.
- The artist-name reconciliation by SQL that Jong wanted "at the very end" (L-051 and the old handoff list the pairs): ask whether it is done; the log does not say.
- Jong still has to merge docs/EngineeringLog.md into docs/ENGINEERING_LOG.md.
- docs/HANDOFF-ingestion-testing.md is now history. Its batch cycle and the pipeline notes are still right for adding more documents, except that an import only adds songs.

## Tools and test commands

The section "Tools and test commands" of docs/HANDOFF-ingestion-testing.md still applies. In short:

- App suite, from `app/`: `npm run test:t11` (builds the client, unit tests, API tests on `ccm_test`, serial Playwright, checks the live counts are unchanged). Unit tests alone: `npm test`.
- Pipeline tests run in the pipeline image against a scratch database `ccm_loader_c1_<suffix>`; recreate the helper from README "Pipeline tests" if it is gone.
- Rebuild the app after a client or server change, with Jong's yes: `docker compose up -d --build app` in `app/`. It never touches the database.
- Check line endings before patching: some files are CRLF and some LF (for example `app/server/chartParser.js` and `app/src/lib/chartRenderer.jsx` are LF). Ad-hoc patch scripts must write in binary mode or with `newline=''`.

## Working rules for this project

- Work only inside Chord_Chart_Manager.
- Jong runs every write git command and commits only after 6 PM EDT (UTC-4). Give a `git add` line and a commit message with no Co-Authored-By or Claude attribution. Draft the commit message unprompted whenever a reply leaves changes to commit.
- Never run `git commit/push/tag/merge/rebase/reset/revert/cherry-pick/stash/clean/branch -d`, a discarding checkout/restore/switch, or `docker compose down -v`. Never add `.env`, `pipeline/docs/`, `pipeline/parsed_out/` or `backups/` to Git.
- Never commit or print secrets (`.env`, `GEMINI_API_KEY`). Don't send the user's email to external services.
- Never drop, truncate or recreate the `chords` database or the `pgdata` volume. Tests use scratch databases only. Read-only queries on `chords` are fine.
- Ask before any Docker use beyond the test suites, before any live network call (including Gemini), and before changing a documented number (cadence, count, threshold, duration). An approval for one step doesn't carry over to the next. If a "yes" could mean two things, ask again.
- Docs are the source of truth: when behaviour changes, change SPEC.md, README.md and the log in the same piece of work.
- Use `203.0.113.x` for fake IPs in tests.
- Append dated entries to docs/ENGINEERING_LOG.md as work proceeds (L-IDs; the next is L-123).
