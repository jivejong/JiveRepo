# Follow-up execute: session handoff (2026-12-17)

Working notes for Stage 6. Not a log entry. Delete or fold into the log commit at close-out.

## State

Lock: T1 + existing + idiomatic_pragmatist. Propose mode: the user runs all git writes. No Co-Authored-By trailer.

| Batch | Commit | State |
|---|---|---|
| plan | ef3efab | done |
| docs (FU-001, 009, 010 to 017) | 99fa0ab | done, SPEC 1.2 |
| tests (FU-008, 015, 016, 024 to 029) | 1bd680a | done |
| cleanup (FU-020 to 023) | 3f795ab | done |
| fixes (FU-030 to 037) | not committed at handoff | built and green: 127 unit, 15 API, 48 E2E; SPEC 1.3 |
| FU-019 sub-READMEs | not started | owner approved the move list |
| log L-031 onward | not started | one commit |
| close-out | on "CLOSE OUT" | `followup: close-out` |

Commit the fixes batch first (the git add line and message were in the last reply), then say "next".

## FU-019 plan (app/README.md 433 lines, pipeline/README.md 339 lines)

- Move into the root README: legacy song without chart text opens with an empty editor; an unchanged chart source is omitted from save; the server keeps `chart_content` when the source matches; opening a chart never rewrites the record; loader flags `--add-held` and `--record-baseline`.
- Fix root README "Project documents" (about README.md:1099-1109): docs/ is not ignored; drop the `docs/REQUIREMENTS.md` and `docs/HANDOFF.md` references.
- Cut both sub-READMEs to short pointers.
- Drop stale content: test counts 153/112/177, FR-099/FR-100, "Historical local readiness", `MUSICBRAINZ_CONTACT`, "T14 keeps enrichment off", the "never updated / no update mode" claim, the Artist autocomplete wording that contradicts R-128.

## Findings to log as PROPOSALs in the log commit

1. FU-037 leftover queue entry. After the final successful Save of a new song, an unsent queue entry `{entity:'song', id:<server id>, local_revision:1, sent:false}` can remain, with the cached song's `_sync.operation` = `update`. The server has exactly one song and the redirect exists. Probable cause: the background sync creates the song between unroute and the third Save, so `savePendingSong` queues an update through the redirect path (`cache.js:223-239`). Not confirmed. The R-024 E2E asserts the single server song and single local id, not an empty queue.
2. `tag-editing.spec.js:476` "R-018 offline export ordering" fails intermittently in fixture cleanup (HTTP 409 deleting its own song, a race with the reconnect sync). About 3 of 10 full runs. Passes alone and on rerun. Do not edit the test under FE2.
3. `migrate.js` uses the default pool in `server/db.js`, so startup migrations now carry the 30 s statement timeout (FU-036).
4. SPEC evidence refs have drifted: `cache.js` (after line 1056, off by 8 or more), `tagMutations.js` (after line 50, off by 1), and `offlineSync.test.js:648`, `offline-setlists.spec.js:545` for R-063. Plan one refresh at close-out with its own version bump.
5. SPEC.md:1240 cites `.gitignore:42` for `infra/`; it is at `.gitignore:36`.

## Gaps to carry into CLOSE-OUT

- R-110 (FU-031): `config -q` passed, but the rendered passthrough was not inspected (classifier denied printing rendered config). `enrich_songs.py:96-99` falls back to defaults on an empty value.
- R-121 (FU-036): no tests, by plan (SHOULD at T1). Only `node --check server/db.js` ran for it.
- B12 deviation: fixes batch tests +198 against source +126, about 157%.
- pytest was not rerun after the fixes batch (no `pipeline/` change); last run 184 passed.

## Close-out results table seeds

- Applied: FU-001, 009 to 017, 008 (process rule plus R-123 tag), 015, 016, 020 to 037, and 019 once done.
- Deferred as manual: FU-006, FU-007.
- No edit needed: FU-002, FU-004, FU-005. FU-003 closes with FU-031.
- Dropped: FU-018 (superseded by FU-019).
- Prior CLOSE entry to mark `superseded by L-xxx`.

## Rules that bit this session

- Do not print or grep rendered `docker compose config`; use `config -q`.
- `MSYS_NO_PATHCONV=1` for docker exec paths in Git Bash.
- Patch files in binary mode and check line endings first. `offline-setlists.spec.js` is LF in the working copy; SPEC.md is LF; `.env.example` and `test_pipeline.py` are CRLF; the log is CRLF.
- Focused E2E: `CCM_T11_FOCUSED_E2E_ONLY=1 CCM_T11_E2E_GREP="<name>" npm run test:t11` from `app/`.
- Scratch helpers live in the session scratchpad, which a reboot can clear. Nothing there is needed to resume.
