# Chord Chart Manager — Open questions

Companion to `docs/v1/REQUIREMENTS.md` (same date, same commit `826ce37`). Each question
needs an owner decision. The options are the ones visible in the sources; none has been
chosen. References such as FR-058 and D5 point into `docs/v1/REQUIREMENTS.md`.

Questions are ordered by how much of the cleanup they unblock.

## Owner decisions recorded 2026-10-27

| Question | Decision (owner's words, condensed) | What stays open |
| --- | --- | --- |
| Q1 Users | Mostly one user on one device. At most 4 users/devices; more than 2 is rare. | Q21 |
| Q2 Sync sophistication | "Not that much offline sync." | Q21 (exactly which behaviors to keep) |
| Q3 Enrichment | Bloated. It should be one reusable process for future documents. The current granularity is unnecessary (option B). | Q3 sub-questions (a)–(c) |
| Q4 Full-corpus import | Still the goal (option A). | T14 thresholds (in Q4) |
| Q5 Setlists | Setlists will be used. | Q22 (meaning of "not implemented yet"; offline editing) |
| Q9 Docs in Git | Not yet; they will be pushed to Git later. | None |
| Q21 Offline scope | **A.** Keep offline editing of songs and setlists, with queue, `local-` IDs, push-then-pull, idempotent retries and 409 server-wins. Drop the many-writer extras: two-editor field merge, multi-tab lease fallback, legacy queue migration, 3-digit token handling, per-definition advisory locks. | None |
| Q22 Setlists | **A.** Nothing is missing; they passed user acceptance. The current features are the target, including offline editing (per Q21-A). | None |
| Q23 Enrichment shape | Trigger: per imported document. Review: apply first, review afterwards. Placement: part of the import pipeline. Behavior: same providers (MusicBrainz, AcousticBrainz, Gemini fallback); fill only missing fields. | None |
| Q3(a) One-time logic | Owner is unsure ("part of the code bloat"; recovery IDs "are just for specific song[s]"). The code supports that: `RECOVERY_SONG_IDS` = 735–738/755 for a finished campaign, the `lite-` cohort rule, `convert-factual-trial.cjs` (song 727), and legacy-report ledger seeding. **Treated as removable.** | Confirm at cleanup review |
| Q3(b) $2 Gemini cap | Temporary limit for the Lite campaign, not a standing budget. | Whether any per-run cap replaces it (Q25) |
| Q3(c) Write safety | An ordinary backup before writes is enough; no restore proof. | Q24 (existing redundant backups) |

| Q6 Duplicate songs in a setlist | Allowed. The Add-song UI must stop hiding songs already in the setlist. | None |
| Q7 Anchors and CCM | Chord anchors move with the lyric text, and the user can still reposition them. **Remove the `[[CCM-CHART]]` format.** Read-only check: 0 of 122 songs have NULL or CCM `chart_source`, so no stored chart depends on it. | Q27 (editing mechanism) |
| Q8 Primary Genre | The loader assigns a primary Genre, and the user can change it. | Q26 (where the loader gets it) |
| Q10 External API callers | **A.** Nothing else calls the API. Unused routes may be removed and alias fields consolidated, keeping tablets with queued data working. | None |
| Q11 Filter rule | **A** (revised 2026-10-27 after a misunderstanding): OR within a category, AND across categories. This is the current behavior; only R's wording needs fixing. | None |
| Q12 Tempo filter | No tempo/BPM filter. Remove "tempo" from R. | None |
| Q13 Safety-backup pruning | Not exempt. Impact evaluated below: low. Fix the R wording. | None |
| Q14 Version token on song writes | Owner asked for advice. Recommendation recorded under Q14. | Owner confirmation |
| Q15 Title/artist rules | **C.** Keep the current mixed behavior. | None |
| Q16 Legacy enricher | No GetSongBPM data in the library, so delete `enrich_songs.py` (and its `pipeline/Dockerfile` `COPY` entry), `GETSONGBPM_API_KEY` and the attribution notes. **Keep `MUSICBRAINZ_CONTACT`** (corrected 2026-10-27). MusicBrainz-sourced data **did** reach the library (checked read-only): see Q16. **Update:** the owner wants MusicBrainz and/or AcousticBrainz used if feasible; Codex could not make them work consistently. Feasibility finding under Q16. | Q28 |
| Q26 Primary Genre source | The document's cover page (which carries only the Genre) gives the primary Genre. Without a cover page, the filename is the fallback. | Q26 follow-up (an unmatched name) |
| Q27 Anchor editing | Keep the current behavior. Inline `{chord}` notation moves with the text; chords on a separate chord line are moved by hand. No editor helper. | None |
| Q17 Hosting artifacts | **C.** Keep `docker-compose.prod.yml`, `infra/`, and `VITE_API_URL` as they are. | None |
| Q18 Safety procedures | **B.** Keep AG's hard rules; simplify the rest to a normal test database plus an ordinary backup before bulk writes. | None |
| Q19 Tracker status | T24 and T29–T31 are Done. (TASKS.md was not edited in this read-only pass.) | Update TASKS.md later |
| Q24 Backups and leftovers | Archive them into a gitignored folder. **Not yet done:** it falls outside this read-only phase. | Execution, when authorized |
| Q25 Enrichment limit | Owner asked for cost estimates. Estimates recorded under Q25. | Choice of A/B/C after the estimate |

| Q14 (confirmed) | Owner agrees: song update and delete require `base_updated_at`. **Correction (2026-10-27 review):** the editor's online delete (`EditView.jsx:301`) sends no token, so the client must be fixed in the same change (FR-111). | None |
| Q23(d) / Q16 / Q28 providers | **AcousticBrainz dropped, then MusicBrainz dropped (owner, 2026-10-30)** after two live trials on a scratch copy of `Lite.docx`. AcousticBrainz BPM matched the library for 1 of 8 songs and its key for 3 of 8. MusicBrainz gave wrong years from title variants and covers (4 clearly wrong of 23, 4 more off by one), while a Gemini-only run matched the library for 24 of 25 blanked songs. Gemini now supplies every value in one call per song. Q28 (looser matching) and FR-113 are moot, and the Q16 CC0 question no longer applies. | None |
| Q29 Tag rerun rule | **A.** Enrichment fills a Genre or Vibe category only when the song has no assignment in it, so reruns cannot keep adding tags (FR-103, FR-115). **Revised 2026-10-29 (owner):** the loader now gives most songs a primary Genre (FR-109), which would have blocked Genre enrichment entirely. Vibes stay as above. Genres are added only to a song with no non-primary Genre, up to 3 in total counting the primary. | None |
| Review corrections (2026-10-27) | (1) FR-101 enriches every song from the document (`source_document`), not only newly inserted ones, so reruns work. (2) Keep `MUSICBRAINZ_CONTACT`; it is the MusicBrainz User-Agent contact. Delete only `GETSONGBPM_API_KEY`. (3) Deleting `enrich_songs.py` also needs `pipeline/Dockerfile:12` edited. (4) FR-107: the loader rejects NULL `chart_source`. (5) Pipeline-container prerequisites (Node or Python, `pg_dump`, `GEMINI_API_KEY`) are listed in REQUIREMENTS §3.15. | None |
| Q25 (choice) | **B.** A simple per-run cap on Gemini calls; no durable ledger. | Cap value, set during implementation |
| Q26 (follow-up) | The owner will edit each document beforehand so its cover-page Genre matches an existing managed Genre. If one still doesn't match, the loader keeps its existing behavior: report it and leave it unassigned. No auto-creation. | None |
| Q28 Matching strictness | **A.** Looser matching: MusicBrainz's best-scoring recording for title and artist above a minimum score; tolerate imperfect search pages; earliest release year among matches; Gemini fallback when there is no confident match. The live feasibility check was **not** authorized and was not run. | None |
| Q20 Failing enrichment tests | Archive (not delete) the 6 failing tests, along with the enrichment code they cover. **Not yet done:** it falls outside the read-only phase. | Execution, when authorized |

**All questions are answered.** What remains is execution, deferred until the read-only phase ends:

- archive backups, the leftover scratch database (Q24), and the failing tests (Q20) to gitignored folders;
- update TASKS.md (Q19). *Done: checked 2026-10-29, TASKS.md shows T24 and T29–T31 as Done;*
- fix the README wording (Q11, Q12, Q13). *Done 2026-10-29 in the README merge.*

### Q13 impact evaluation

A restore's safety backup gets the ordinary name `<DB>-YYYYMMDD-HHMMSS.dump`. Pruning
keeps the newest 14 dumps per database, so a safety backup is **not** deleted
immediately. It is deleted once 14 newer backups exist (about two weeks if backups run
daily, longer if they run by hand). The risk is low. It matters only if a bad restore is
discovered more than 14 backups later. The required fix is documentation only: correct
the R sentence "Safety backups are retained without pruning."

---

## Scope and intent

### Q1. Who uses this application?

The sources imply one performer on one tablet, plus the desktop. Nothing states it, and
setlists carry per-entry notes "for a given singer" (schema comment), which hints at a band.

- **A.** One user, one tablet (plus the desktop browser). Multi-device and multi-tab concurrency is an edge case.
- **B.** One user, several devices (for example, two tablets or a phone) editing the same library.
- **C.** Several people (bandmates). Authentication and per-user data become requirements (NFR-004).

*Why it matters:* the answer decides how much of the concurrency machinery is required
rather than incidental: two-editor field merge (FR-065), multi-tab locking with a
lease fallback (FR-067), advisory definition locks, and idempotency receipts.

### Q2. How much offline-sync sophistication do you want to keep?

`src/lib/cache.js` (1,303 lines) and its tests implement FR-056–FR-069. The recorded
decisions (AG) only require offline song and setlist edits with server-wins conflicts.

- **A.** Keep everything as is.
- **B.** Keep the decided behavior (offline queue, `local-` IDs, push-then-pull, 409 server-wins, Settings conflict report). Drop or simplify the extras (two-editor field merge, multi-tab lease fallback, legacy `dirty_songs` migration, 3-digit token handling).
- **C.** Something in between. Please name which behaviors from FR-063 to FR-069 you have actually relied on.

### Q3. What should happen to the enrichment subsystem?

About 8,000 lines of server and script code plus about 400 KB of tests implement Stage B
enrichment. HO says the Lite campaign is Done and "No further Lite acquisition is
pending." Six of its tests currently fail (D6).

- **A.** Keep it as is, fix the 6 failing tests, and reuse it for each future import.
- **B.** Keep the capability (fill missing year/key/BPM/tags from MusicBrainz, AcousticBrainz, and Gemini) but replace the guarded multi-stage CLI with something much smaller.
- **C.** Retire it. Already-applied values stay in the database, and future songs get metadata by hand.
- **D.** Keep only the read-only preview parts.

Sub-questions for A or B:

- (a) Should the one-time logic go: recovery song IDs 735–738/755, the `lite-` cohort rule, `convert-factual-trial.cjs`, and legacy-report ledger seeding?
- (b) Is the $2 Gemini cap a standing budget or a Lite-campaign limit?
- (c) Must applying results always require a fresh pg_dump plus a restore proof to a scratch database, or is an ordinary backup enough?

### Q4. Is the full-corpus import (T14) still the goal?

T14 calls the import of about 2,000 charts from about 30 documents "the project's real
acceptance test" (FR-099). Only `Lite.docx` (122 songs) has been loaded. T14 is
"Waiting on user".

- **A.** Yes, import everything. The parser's Word tab-stop geometry, the diagnostics, and the insert-only loader stay REQUIRED.
- **B.** Yes, but you will clean up the source documents first. Some parser complexity may then be unnecessary.
- **C.** No. New songs will be typed or pasted in the app. The pipeline becomes optional or archival.

If A or B, should T14's thresholds stand as written (stop if more than 5% of songs fail
to parse; at least 95% of 50 hand-checked songs render correctly)?

### Q5. Are setlists actually used?

The live database has **0 setlists** (`/api/stats`). Offline setlist sync (T10) is one
of the largest and most heavily tested features.

- **A.** Yes, they are needed for gigs; keep full offline editing (FR-058).
- **B.** Yes, but editing them online only is fine; offline reading is enough.
- **C.** Not needed now; they could be simplified or removed.

### Q6. Can a song appear twice in one setlist?

The server and schema support it (migration 0003 added entry IDs for that reason), but
the Add-song UI hides songs already in the list (FR-055, D4).

- **A.** Allow duplicates (for example, a reprise). Change the UI.
- **B.** Disallow them. Optionally enforce it on the server too.

### Q7. How should chord anchors behave when lyric text is edited, and do we still need the generated `[[CCM-CHART:2]]` text format?

The tracker records an earlier decision that anchors "should move with edits to preceding
lyric text and be manually adjustable". A later log entry says the structured editor was
removed in favor of the textarea. CCM v2 stores fixed numeric columns (D19). New imports
now store ordinary readable text. CCM text is shown only for rows whose `chart_source`
is NULL.

- **A.** Keep the current behavior: the textarea; ordinary text for human and imported charts; CCM only for legacy NULL-source rows.
- **B.** Convert any remaining NULL-source rows to ordinary text once (with backup), then drop CCM generation and editing. Keep read support only if old exports must stay readable.
- **C.** Revive moving and adjustable anchors as a product goal.

*A read-only count of rows with NULL `chart_source` was not taken in this pass.*

### Q8. Must every song with Genres have a primary Genre?

The loader and enrichment deliberately leave Genres secondary ("no primary is inferred").
The editor and the API promote the first Genre to primary on any save that includes
Genres (FR-018, D7). Sorting by Primary genre treats "no primary" as missing.

- **A.** A primary is optional. Saves should stop auto-promoting.
- **B.** A primary is required whenever a song has Genres. The current auto-promotion is correct, and imported or enriched songs should get one too.
- **C.** Drop the primary concept. It originally meant "which binder the song came from" (schema comment).

---

## Contracts and dead surface

### Q9. Should the project's decision documents be version-controlled?

`docs/` (AGENTS.md, TASKS.md, EngineeringLog, ANDROID_SETUP, these two files) and `infra/`
are in `.gitignore`. Recorded product decisions therefore live only in this working copy,
and README links into `docs/` break in any other checkout (D21).

- **A.** Track a curated subset (for example, AGENTS decisions, ANDROID_SETUP, REQUIREMENTS, OPEN_QUESTIONS). Keep the logs, handoffs, and private evidence ignored.
- **B.** Keep everything ignored, and fix the README links to not point there.
- **C.** Other.

Also: do the 20+ dated handoff, plan, and patch files in `docs/` need to be kept, or can they be archived?

### Q10. Does anything outside this app call the API?

The cleanup candidates in §5 are unused by the client:

- legacy REST setlist routes;
- `GET /api/facets`;
- `POST/DELETE /api/songs/:id/tags`;
- server-side search filters on `GET /api/songs`;
- `GET /api/health`;
- the `chart_written_key`/`default_capo`/`beatbuddy_structure`/`feel`/`genre` alias fields.

- **A.** Nothing else calls the API (no scripts, shortcuts, other devices). Unused routes may be removed and aliases consolidated, as long as tablets with queued data keep working.
- **B.** Something does. Please name it.

### Q11. Which filter rule is intended?

R says "all selected tags must match". The code, the app README, and the accepted T18
work use OR within a category and AND across categories (FR-002, D2).

- **A.** The current OR-within / AND-across behavior. Fix R.
- **B.** Strict AND for every selected tag.

### Q12. Do you want a tempo/BPM filter?

R lists "tempo" among the filters, but none exists (FR-010, D3).

- **A.** Yes. Please give the bucketing (for example, ranges, or slow/medium/fast).
- **B.** No. Remove the word from R.

### Q13. Should restore's safety backups be exempt from pruning?

R says they are kept forever, but they share the normal filename pattern, so the next
default backup's 14-file retention can delete them (FR-091, D5).

- **A.** Exempt them (for example, a distinct name or folder).
- **B.** Normal retention is fine. Fix R.

### Q14. Should song updates and deletes require a version token?

The server applies a song PUT or DELETE with no `base_updated_at` and no conflict check
(FR-070, D8). The client always sends one. Setlist mutations already require it.

- **A.** Require it (400 when missing), matching setlists and AG's server-wins policy.
- **B.** Leave it optional.

**Recommendation (2026-10-27): A, require it on song update and delete.**

- The client already sends `base_updated_at` on every queued update and delete. Q10-A confirms there are no other callers, so nothing that works today breaks.
- *Correction (2026-10-27):* the first bullet holds for queued writes only. The editor's online delete (`EditView.jsx:301`) sends no token and must be fixed alongside the server change.
- It closes the only path where a write can silently overwrite a newer server version, which would contradict the server-wins policy you kept in Q21.
- It makes songs and setlists follow one rule, which simplifies the server code.
- Creates are unaffected (they have no prior version).
- One thing to check during implementation: a tablet still holding a very old queued update without a token would get a 400. The existing 422/400 recovery path keeps it queued for correction rather than losing it.

### Q15. Are the server-side title and artist rules correct?

The server silently stores `"Untitled"` for a missing title and `"Unknown"` for a missing
artist. The loader rejects a blank artist outright (D9, D10).

- **A.** Server rejects a missing title (400); a blank artist becomes "Unknown" everywhere, including the loader.
- **B.** Both are required everywhere.
- **C.** Keep the current mixed behavior.

---

## Legacy and housekeeping

### Q16. Is any GetSongBPM data in the live library, and can the legacy enricher go?

`pipeline/enrich_songs.py` (MusicBrainz + GetSongBPM) is documented as "must not run". It
is unused and untested, but still shipped in the pipeline image and configured in
`.env.example` and Compose. DEPLOY.md requires a visible GetSongBPM backlink if its data
is used (FR-098).

- **A.** No GetSongBPM data is live. Delete `enrich_songs.py`, its env vars, and the attribution notes.
- **B.** Some may be live. A provenance check is needed first, and the backlink becomes a requirement.

**Finding (read-only query of `song_enrichment_runs`, 2026-10-27):**

- Of the 141 song entries in the 18 applied enrichment manifests, 7 used MusicBrainz and/or AcousticBrainz values.
- Five of those songs (727, 728, 729, 730, 733) were deleted in the pre-C1 test-song reset.
- **Two live songs carry such values:** 741 *Big Yellow Taxi* (release year from MusicBrainz) and 759 *Do It Again* (release year from MusicBrainz; key and BPM from AcousticBrainz).
- All other enriched values came from Gemini.
- No GetSongBPM source appears anywhere.

To my knowledge, MusicBrainz core data and AcousticBrainz data are both released as CC0, so no in-app attribution is required. That should be confirmed before release.

**Feasibility of MusicBrainz/AcousticBrainz (2026-10-27).** Evidence: status and reason
codes tallied across the saved run artifacts in `backups/`, plus EngineeringLog entries
for B2–B4, T29 and T32. Status codes are counted per occurrence across all artifact
files, so they show proportions, not distinct songs.

| Failure cause | Evidence | Fault lies with |
| --- | --- | --- |
| **Matcher abstains.** It requires an exact normalized title and credited-artist match, a complete validated search page, exclusion of live/remix/demo markers, and earliest-release-year selection with tie-break lookups. Any incomplete tie lookup makes the whole selection provisional. | Most common outcome: `recording_match_unresolved` ×266 and `recording_identity_unresolved` ×212, versus 7 resolved. Scalar codes `scalar_*_recording_identity_unresolved` ×64. Without an accepted recording, no AcousticBrainz request is made. | Codex's policy |
| **All-or-nothing response validation.** One duplicate MBID or malformed record in a 100-result search discards the whole search. | `incomplete_search_results` ×20; `provider_musicbrainz_invalid_response` ×8; log entries on `duplicate_recording_identity` (2026-10-15/16) | Codex's policy |
| **Network blocked in the agent sandbox.** | Log 2026-10-19: TCP never connected, native code `EACCES`. A dedicated "egress preflight" (`GEMINI_EGRESS_ENVIRONMENT_BLOCKED`) was added because of it. | Execution environment |
| **Transient provider errors.** | `transient_error` ×43; the T32 Gemini-only batch also stopped on transient *Gemini* failures (2026-10-26) | Providers (normal) |
| **AcousticBrainz data.** Submissions conflict with each other, and many recordings have none. | Song 741 left unresolved because "saved evidence conflicts". To my knowledge, AcousticBrainz stopped collecting new data in 2022, so coverage is frozen and favors older or popular recordings. Its live API availability should be re-checked. | Data source limits |

**Conclusion:** feasible. MusicBrainz is a stable, free API, and it should reliably give
release year and Genre-like tags for most popular songs. The failures were mostly the
strict matching policy and the sandbox network, not the service. AcousticBrainz is
worth trying for key/BPM, with lower expectations, with Gemini filling what it can't.
Run outside a network-restricted sandbox. See Q28 for the matching trade-off.

### Q17. Keep any future-hosting artifacts?

AG says "Possible move to OCI Always Free later." The repository carries
`docker-compose.prod.yml` (GCP e2-micro, marked retired in DEPLOY.md), untracked `infra/`
(Kubernetes/Terraform), and a `VITE_API_URL` cross-origin option.

- **A.** Delete them all. Re-derive when a move is decided.
- **B.** Keep `docker-compose.prod.yml` (renamed for a generic Linux host); delete the rest.
- **C.** Keep everything as is.

### Q18. Which of the heavy safety procedures are your requirements, and which were agent caution?

Examples:

- owner-marked scratch databases with run-ID markers;
- main-database fingerprinting during tests;
- the T11 harness refusing an existing `ccm_test`;
- restore proofs before data writes;
- the migration SQL lexer that bans `BEGIN`/`EXECUTE`;
- baseline-adoption validation.

AG's hard rules require only: never drop or truncate `chords` or delete `pgdata`, run destructive tests on a separate database, and keep secrets and copyrighted data out of Git.

- **A.** Keep all of them.
- **B.** Keep AG's hard rules, and simplify the rest to a normal test database plus an ordinary backup before bulk writes.
- **C.** Choose per item.

### Q19. What is the true status of T24 and T29–T31?

TASKS.md shows T24, T29, T30, and T31 as "Review". HANDOFF.md says T24 is Done (the
tracker write was denied) and T29 is Done by your direction (D20). Should the tracker be
corrected to match? Are T30 and T31 accepted?

---

## Follow-ups raised by the 2026-10-27 decisions

### Q21. With "not that much offline sync" and at most 4 devices, which behaviors stay?

AG (2026-10-08) says offline is **required on Android**, for song and setlist changes,
with server-wins conflicts. "Not that much" could mean two different things, so please
pick:

- **A.** Keep offline editing on the tablet. Simplify only the concurrency extras that matter for many simultaneous writers:
  - two-editor field merge (FR-065);
  - multi-tab lease fallback (FR-067);
  - legacy queue-format migration;
  - 3-digit token handling;
  - per-definition advisory locks.

  Keep the queue, `local-` IDs, push-then-pull, idempotent retries and 409 server-wins (FR-056–FR-064).
- **B.** Reduce offline to **read-only**: search, filter, read charts and setlists offline, but make all edits online only. This would drop most of `cache.js` and reverse the AG offline-edit decision.
- **C.** Read offline, plus a small set of offline edits (for example, Save key and setlist entry key/capo only). Please name them.

With up to 4 devices, is server-wins (discard the losing device's change and report it
in Settings) still the right conflict policy?

### Q22. What does "setlists haven't been implemented yet" mean?

Setlists are already built. You can create, rename, date and delete them, add, edit,
reorder and remove entries, open charts with per-entry key/capo overrides, and do all of
it offline (FR-045–FR-058; TASKS T07, T08 and T10 are Done). The live database has
0 setlists only because none have been created.

- **A.** You mean "not used yet". The current features are the target.
- **B.** The current setlist features are missing something you need. Please describe what is missing.
- **C.** You were unaware they exist and want to try them before deciding.

Given Q21, should setlist **editing** work offline (current behavior), or is reading setlists offline enough?

### Q23. What should the reusable enrichment process look like?

To size the replacement for Q3:

- (a) **Trigger:** run per imported document, per batch of new songs, or over "every song still missing data"?
- (b) **Review:** do you want to see a preview of proposed values before anything is written, or apply automatically and review afterwards?
- (c) **Pipeline placement:** should enrichment be part of the import pipeline, or a separate command run after loading?
- (d) **Providers and fields:** keep MusicBrainz + AcousticBrainz + Gemini fallback, and still fill only missing year/key/BPM/Genre/Vibe without overwriting?

### Q24. What should happen to the existing backups and leftover scratch data?

Observed read-only on 2026-10-27:

- PostgreSQL has three databases: `chords` (11 MB), `postgres`, and one leftover scratch database, `ccm_c1_restore_456789abcde04123a456789b` (9.9 MB). Its comment reads "CCM C1 Lite load restore verification". It was left over from a C1 restore proof.
- `backups/` (gitignored) holds 257 items, 176 MB in total:
  - 41 `chords-YYYYMMDD-HHMMSS.dump` files;
  - 19 `main-enrichment-restore-proof*` items;
  - many private enrichment run, preview and checkpoint directories (`lite-*`, `t29-*`, `gemini-*`, `beer-drinkers-*`, `lights-journey-*`, …);
  - the Gemini spend ledger;
  - stray test temp directories (`.cohort-runner-test-*`).

Options:

- **A.** Keep the newest few `chords-*.dump` files (for example, 5). Drop the scratch database. Archive everything else to one zip outside the repo, then delete it.
- **B.** Same as A, but delete the enrichment run artifacts outright (not archived).
- **C.** Keep everything until the enrichment rewrite is finished, then decide.

**Note:** the retained enrichment artifacts are the only provenance record for the values applied to songs (which source and response produced each value). Deleting rather than archiving loses that record. The database's `song_enrichment_runs` table keeps the applied manifests.

### Q25. Should the new per-document enrichment have any request or spend limit?

The $2 cap was temporary (Q3b). A full document can hold about 70 songs, and the import target is about 2,000.

- **A.** No cap. Rely on the provider's own quotas.
- **B.** A simple per-run cap (for example, a maximum number of Gemini calls per document), with no durable ledger.
- **C.** A configurable spend ceiling per run.

**Cost estimate (2026-10-27)**

Inputs:

- **Prices:** the rates pinned in `server/geminiSpendLedger.js` for `gemini-3.1-flash-lite` are $0.25 per million input tokens and $1.50 per million output tokens. They were not re-verified against Google's current price list.
- **Actual usage:** 160 saved Gemini responses under `backups/` average **823 input and 94 output tokens per call**, about **$0.00035 per call**. Some reports may be duplicated across folders. The figure assumes reported output tokens include any thinking tokens Google bills.
- **Worst case per call:** the current hard bounds (16,384 input / 1,024 output tokens) cost **$0.0056 per call**.
- **Calls per song:** at most one Gemini call, and only when data is still missing after MusicBrainz/AcousticBrainz. In the Lite campaign the factual providers failed and nearly every song went to Gemini, so the estimates assume one call per song.
- **Ledger total so far:** 144 calls reserved, $0.81 at worst-case accounting. Actual spend is about **$0.05**.

| Run | Songs | Typical cost | Worst case (bounds) | Run time (MusicBrainz ≥1 s/request) |
| --- | --- | --- | --- | --- |
| Regular: one document | ~67 (corpus average: 2,000 ÷ 30); up to ~122 (Lite size) | **$0.02–$0.04** | $0.38–$0.69 | ~5–10 min typical, ~25 min worst |
| Batch: the remaining corpus | ~1,880 (2,000 − 122 loaded) | **~$0.65** | ~$10.60 | ~2.5 h typical, ~6 h worst (12 factual calls/song) |
| Re-run on songs still missing data | only those songs | proportional | proportional | proportional |

Notes:

- MusicBrainz and AcousticBrainz are free. Their cost is time, because MusicBrainz is limited to one request per second.
- If Google's free tier applies to your API key, Gemini cost may be $0. A paid key's quota or rate limits, not cost, would then be the constraint.
- Even at 5× the observed typical usage, the whole corpus stays under about $3.50.
- **Implication for Q25:** cost is small enough that **B (a simple per-run call cap, with no durable ledger)** is sufficient. A hard ceiling (C) mainly guards against a runaway bug.

### Q26. Where should the loader get the primary Genre?

The parser already records a per-song `primary_genre` from either the document's cover
page (`primary_genre_source: cover_page`) or the document's filename
(`filename_fallback`, the binder name). The current loader deliberately assigns
neither. Options:

- **A.** Cover-page Genre when present, otherwise the filename-derived Genre, provided it matches an existing managed Genre definition.
- **B.** Cover-page Genre only. Songs without one get no primary until enrichment or the user sets one.
- **C.** The first Genre that enrichment adds (enrichment runs right after loading, per FR-101).
- **D.** A Genre named on the command line for the whole document.

Note: a binder name such as "Lite" may not be a managed Genre. Under A, should an unmatched name be skipped, or created as a new definition?

*Decided 2026-10-27: option A (cover page first, filename second).*

**Follow-up still open:** if the cover-page or filename Genre does not match an existing
managed Genre (for example, a file named `Lite.docx`), should the loader:

- **(i)** skip the primary and report it;
- **(ii)** create the Genre definition automatically; or
- **(iii)** stop the load until the name is fixed or mapped?

Also: should a filename be cleaned before matching (strip extension, numbers, underscores)?

### Q28. Can MusicBrainz matching be looser, given you review results afterwards?

Most abstentions came from the strict matcher (see Q16). A looser rule fills far more
songs but can occasionally pick the wrong version (a live take, a later re-recording, or
a cover by another artist with the same title). Since enrichment now applies first and
is reviewed afterwards (Q23), a wrong value is visible and fixable.

- **A.** Looser: take MusicBrainz's best-scoring recording for that title and artist (above a minimum score). Tolerate imperfect search pages. Use the earliest release year among matching recordings. Fall back to Gemini when there is no confident match. *(Recommended.)*
- **B.** Keep a strict rule (exact title and artist, studio only), accepting fewer filled songs and more Gemini use.
- **C.** Middle ground: looser matching, but skip AcousticBrainz key/BPM when its submissions disagree, and let Gemini (or nothing) fill those.

A small live feasibility check (a handful of known songs against MusicBrainz and AcousticBrainz, read-only, run outside a sandbox) would confirm the hit rate before the rewrite. It needs your go-ahead, because it makes external network calls.

### Q27. How should "anchors move with the text, and the user can move them" work in the editor?

With CCM removed, charts are edited as ordinary text in the textarea:

- **Inline chords** (`{G}word`) already move with the text they sit in.
- **Chord-over-lyric** pairs do **not**. The chord line is a separate line, so inserting words in the lyric leaves the chords where they were until the user adjusts the spaces.

The previously built structured chord editor was removed as overengineering.

- **A.** The current textarea is acceptable. Users who want chords to follow edits use inline `{chord}` notation, and moving a chord means editing spaces or brace position.
- **B.** Add a small helper. When a lyric line in a chord-over-lyric pair is edited, shift the chord line's spacing by the same insertion or deletion. Chords can still be moved by hand.
- **C.** A dedicated chord-placement UI (closest to the removed structured editor).

### Q20. Do the 6 failing enrichment tests reflect a bug, or tests left behind by the last commit?

`applyMainSongEnrichmentCli.test.js` fails with "reviewDecision must approve the exact
evidence MBID" on a null-MBID Gemini manifest, and `operatorSongEnrichment.test.js` fails
with `EVIDENCE_INVALID`. The HO closeout reports those flows succeeding live.

- **A.** Treat the code as correct and update the tests.
- **B.** Treat the tests as the spec and fix the code.
- **C.** Moot if Q3 = C.

*Status after Q3/Q23 (2026-10-27):* the enrichment staging these tests cover is being
replaced (FR-101–FR-105), so the failing tests will probably be deleted along with that
code rather than fixed. Confirm, or ask for them to be fixed first so the current tool
stays usable until the replacement exists.

### Q30. Should re-importing an edited document update songs already in the library?

**Answered 2026-12-01.** Yes. Full design: `docs/UPDATE_PLAN.md`. Decisions (all the recommended option):

- **D1.** Three-way comparison of the document, a stored per-song baseline and the library, so app edits and enrichment survive (FR-116, FR-121).
- **D2.** A new song that looks like a rename of a song the document dropped is held back and reported (FR-118).
- **D3.** Songs removed from a document are reported only, never deleted (FR-119).
- **D4.** A song with no primary Genre gets the document's Genre when it matches a managed one; an existing primary is never replaced (FR-120).
- **D5.** Conflicts are settled with `--take-document <song IDs>` (FR-117).

## Codebase audit decisions (2026-12-14)

Source: `docs/KICKOFF/SPEC.audit.md` (19 open questions). The owner accepted every recommendation. Audit IDs (FR-0xx in the audit) are cited as A-FR-0xx because they are numbered separately from REQUIREMENTS.md.

**Standing constraints (owner, 2026-12-14):**

- Keep migration 0005 unchanged. `chords` has applied it, and the app refuses to start if a recorded migration's file is missing.
- Keep update-on-reimport (FR-116 to FR-122, `docs/UPDATE_PLAN.md`); it belongs in SPEC.md.
- Parser stability: any change to `pipeline/chart_parser.py` or the `chart_source` format must keep the output for existing documents byte-identical. Otherwise it needs a `--record-baseline` step from the same document before the next real import, because a changed parse reads as a document change and is applied to songs, or reported as a conflict.

| # | Question | Decision |
| --- | --- | --- |
| Q31 | Out-of-range capo/BPM returns 500 and blocks the queue | Validate in the editor and on the server (400), so the existing 400 server-wins path applies; a 500 is not treated as server-wins. Capo 0–11. BPM: server and database 1–32767 (the loader's range); editor 1–300 (owner, 2026-12-14: no document has a BPM over 300). |
| Q32 | An invalid setlist entry blocks the queue | Both: Add song validates with `buildSetlistEntryPayload` before queueing, and a setlist 400 is server-wins like 409 (discard and report). |
| Q33 | Online New song bypasses the queue | Every create goes through the queue (local ID, then sync). |
| Q34 | Conflict notices never clear | Add a Dismiss control in Settings. |
| Q35 | Loader opens the database before rejecting a blank artist | Move the per-song checks before the connection (code matches README). |
| Q36 | Enrichment adds Genres to a song with none, but no primary | Enrichment marks its first added Genre primary when the song had no Genre. |
| Q37 | Two primary-promotion rules | Settings definition removal uses the editor's rule (primary first, then name order). |
| Q38 | ENRICH_* settings unreachable via Compose | Pass ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES, ENRICH_MAX_VIBES through `docker-compose.yml` with current defaults. |
| Q39 | Song keys unvalidated | Leave as free text. |
| Q40 | `song_enrichment_runs` (migration 0004) unused | Keep the table and its rows as provenance. |
| Q41 | `public/manifest.json` unused | Delete it. |
| Q42 | Settings Server panel and `api.js` comment advise a LAN-IP `VITE_API_URL` | Remove both. |
| Q43 | Authoritative documents | SPEC.md plus the root README; archive HANDOFF.md; reduce `app/README.md` and `pipeline/README.md` to pointers or delete them. |
| Q44 | Dead code | Remove `useSong` refresh, the legacy `tags`/`query` filter params and TagPanel's Tempo/Vibe sort keys; keep the test-only events. |
| Q45 | Timeouts and pool errors | Client requests about 15 s; server pool error listener, 5 s connect timeout, 30 s statement timeout. |
| Q46 | T14 success thresholds | Keep: no duplicates after a second load; at least 95% of 50 hand-checked charts render correctly. |
| Q47 | Physical-tablet checklist | Keep, trimmed to offline items: airplane-mode relaunch, open, transpose, a queued edit, reconnect and sync. |
| Q48 | pytest and T11 API/E2E suites not run in the audit | Run them against a scratch database before SPEC.md is final, and before any parser cleanup. |
| Q49 | `docker-compose.prod.yml` labeled GCP production | Relabel the header as a generic Linux host override; content unchanged. |
