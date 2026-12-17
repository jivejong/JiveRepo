# Follow-up plan: Chord_Chart_Manager

Repo HEAD: 6570161
Tier: T1
SPEC version: 1.1
Open items: 37
Dispositions: hygiene 9, spec 7, doc 3, cleanup 10, small_fix 8, route_to_2a 0

Files used: docs/CLOSE-OUT.md, docs/KICKOFF/SPEC.md, docs/ENGINEERING_LOG.md, docs/trim/TRIM-REPORT.md, README.md, app/README.md, pipeline/README.md, docs/UPDATE_PLAN.md, and the code files cited per item. No AGENTS.md, DESIGN.md or PLAN.md exists. No earlier follow-up plan existed, so FU numbering starts at FU-001.

Mapping notes (the Type and Disposition lists have no exact fit for some items):
- Verification gaps from L-028 are typed PROPOSAL; the log accepted them as open items.
- "Add a test for behavior that is already built" is classed `cleanup` (no observable behavior changes).
- CLOSE-OUT has no separate "unanswered questions" list; owner questions sit inside the open PROPOSALs and are repeated under Questions for the user.
- Line numbers in CLOSE-OUT for SPEC doc drift (1144, 1234) were stale; the lines are 1157 and 1247 at HEAD.

## 1. Summary

| Disposition | Count | Est. lines |
| --- | --- | --- |
| hygiene | 9 | 0 (log, CLOSE-OUT and SPEC bookkeeping only) |
| spec | 7 | about 90 (SPEC.md only) |
| doc | 3 | about 250 (mostly deletions in READMEs) |
| cleanup | 10 | about 330 (of which about 200 are new tests) |
| small_fix | 8 | about 600 across 8 commits, source and tests |
| route_to_2a | 0 | FU-037 was reclassified to small_fix on 2026-12-16 |

SPEC version bump: yes. FU-012 (evidence refresh) and FU-013 to FU-016 (promotions and amendments) would be one change set; I recommend one bump to 1.2 with one change_log entry (precedent: L-004). The follow-up execute stage decides the grouping.

Observed at HEAD, differs from CLOSE-OUT:
- L-018 is already satisfied (L-026 removed the dead arguments).
- R-077 is built, not absent: db_ext.js:522-527 sets a new primary on remove-mode delete, but picks the lowest genre_id, not "primary first, then name order".
- R-071 is half built: appendConflictNotices (cache.js:954) accumulates; no Dismiss control exists anywhere in app/src.
- R-120: neither db_ext.js:199-203 nor EditView.jsx:155-158 checks capo or BPM; only release year is checked.
- R-110: app/docker-compose.yml:57-58 passes DATABASE_URL and GEMINI_API_KEY only.

## 2. Follow-up items

### FU-001 Close L-018 (dead invalidationStorage arguments)

Source: L-018
Type: PROPOSAL
Disposition: hygiene
What: Seven references to a dead `invalidationStorage` option in songLoading.test.js were proposed for removal.
Current state: `grep invalidationStorage|makeStorage app/test/unit/songLoading.test.js` returns nothing at HEAD. L-026 removed them (17 lines). Already satisfied.
Recommended action: close (set L-018 Status to accepted on the owner's instruction, citing L-026)
Proposed SPEC change: none
Target files: docs/ENGINEERING_LOG.md (Status line only)
Risk: Low: bookkeeping
Lines: 0

### FU-002 Defer the merge of the two engineering logs

Source: CLOSE-OUT Doc drift ("docs/EngineeringLog.md is superseded")
Type: DOC_DRIFT
Disposition: hygiene
What: docs/EngineeringLog.md (5,533 lines, no L-IDs) is superseded by docs/ENGINEERING_LOG.md; the owner said they will merge.
Current state: both files exist; ENGINEERING_LOG.md line 8 says the merge is the owner's.
Recommended action: close as owner-owned; keep it in CLOSE-OUT as deferred
Proposed SPEC change: none
Target files: none
Risk: Low: no change
Lines: 0

### FU-003 Close the DC-12 contradiction after R-110 is built

Source: CLOSE-OUT Doc drift (DC-12)
Type: DOC_DRIFT
Disposition: hygiene
What: DC-12 says both "Compose passes only GEMINI_API_KEY" and that Compose passes ENRICH_*.
Current state: SPEC.md:1122-1127. The first statement is true at HEAD (docker-compose.yml:57-58); the second is the R-110 build target. Not a drift to fix by itself.
Recommended action: close once FU-031 lands; FU-031 carries the DC-12 edit. If the owner declines FU-031, replace the second sentence with "target, not built" instead.
Proposed SPEC change: none here (see FU-031)
Target files: none here
Risk: Low: bookkeeping
Lines: 0

### FU-004 R-119 physical tablet acceptance stays manual

Source: CLOSE-OUT Open items (manual or process only)
Type: PROPOSAL
Disposition: hygiene
What: R-119 has a checklist that has not been run on a tablet.
Current state: no automated check possible; CLOSE-OUT coverage row says "physical tablet checklist; not run".
Recommended action: close as deferred; the owner runs the checklist on a device
Proposed SPEC change: none
Target files: none
Risk: Low: no change
Lines: 0

### FU-005 R-122 parser output stability stays a process rule

Source: CLOSE-OUT Open items (manual or process only)
Type: PROPOSAL
Disposition: hygiene
What: R-122 is a before/after parse comparison with no automated check.
Current state: no test names R-122.
Recommended action: close as deferred; the owner runs the comparison before parser changes (TC-001 to TC-004 stay deferred under it)
Proposed SPEC change: none
Target files: none
Risk: Low: no change
Lines: 0

### FU-006 R-118 four import cases stay manual

Source: CLOSE-OUT Open items (manual or process only)
Type: PROPOSAL
Disposition: hygiene
What: R-118 (four end-to-end import cases) was run by hand and not re-run in the trim.
Current state: needs the Compose pipeline image and source documents; no automated check.
Recommended action: close as deferred; the owner runs it with Docker
Proposed SPEC change: none
Target files: none
Risk: Low: no change
Lines: 0

### FU-007 R-114 one-command import has no test

Source: CLOSE-OUT Open items (no test found)
Type: PROPOSAL
Disposition: hygiene
What: scripts/import-documents.ps1 and .sh (parse and preview by default; with apply, back up first, then load and enrich) have no test.
Current state: scripts/import-documents.ps1 and .sh exist; no test file or test title names R-114. A real test needs Docker and a scratch database.
Recommended action: close as deferred to a manual check (same class as R-118), unless the owner authorizes a Docker-based test (see Questions)
Proposed SPEC change: none
Target files: none
Risk: Low: no change
Lines: 0

### FU-008 R-123 migrations immutable has no test

Source: CLOSE-OUT Open items (no test found)
Type: PROPOSAL
Disposition: hygiene
What: Nothing checks that applied migration files 0001 to 0005 are unchanged.
Current state: migrationRunner.js:112-125 fails on an unknown recorded version, a name mismatch, or a non-prefix sequence. It stores no checksum, so an edited file with the same name passes. The R-123 verification ("runner reports no unknown or mismatched recorded migration") is what the runner tests already cover.
Recommended action: close as a process rule (like R-122) unless the owner wants a checksum guard, which would be new behavior and goes to 2a (see Questions)
Proposed SPEC change: none
Target files: none
Risk: Low: no change
Lines: 0

### FU-009 Decide L-014: no way to correct an artist's casing

Source: L-014
Type: PROPOSAL
Disposition: hygiene
What: Since L-013 no app action renames an artist; a miscased artist needs SQL.
Current state: `grep "UPDATE.*artists" app/server` finds only the ON CONFLICT ... SET name = artists.name clause (db_ext.js:114); no artist route exists. Still open.
Recommended action: reject (record that SQL is the correction path; fix the doc in FU-017). A rename feature would be new scope and go to 2a.
Proposed SPEC change: none
Target files: docs/ENGINEERING_LOG.md (Status line only)
Risk: Low: bookkeeping
Lines: 0

### FU-010 Fix SPEC statements that docs/ is gitignored

Source: CLOSE-OUT Doc drift (SPEC.md constraint and component)
Type: DOC_DRIFT
Disposition: spec
What: Two SPEC lines say docs/ is gitignored; only docs/v1/ is.
Current state: SPEC.md:1157 ("... .env, docs/ and infra/ are gitignored") and SPEC.md:1247 (component ref "docs/ (gitignored)", evidence ".gitignore:41"). `git check-ignore -v docs/v1` shows `.gitignore:37:docs/v1/`; docs/CLOSE-OUT.md is not ignored.
Recommended action: fix doc
Proposed SPEC change: SPEC.md:1157 replace "docs/ and infra/ are gitignored" with "docs/v1/ and infra/ are gitignored" (check that infra/ is still ignored before writing); SPEC.md:1247 replace ref "docs/ (gitignored)" with "docs/ (tracked except docs/v1/)" and evidence ".gitignore:37". No R-ID change.
Target files: docs/KICKOFF/SPEC.md
Risk: Low: wording
Lines: 3

### FU-011 Fix the HANDOFF path in R-125

Source: CLOSE-OUT Doc drift (R-125 names docs/HANDOFF.md)
Type: DOC_DRIFT
Disposition: spec
What: R-125 names docs/HANDOFF.md, which moved to docs/v1/HANDOFF.md.
Current state: SPEC.md:1037; `ls docs/HANDOFF.md` fails, docs/v1/HANDOFF.md exists and is gitignored. The "archived" part is already true.
Recommended action: fix doc
Proposed SPEC change: R-125 statement: "docs/HANDOFF.md SHOULD be archived" becomes "docs/v1/HANDOFF.md stays archived". The verification sentence is unchanged.
Target files: docs/KICKOFF/SPEC.md
Risk: Low: wording
Lines: 1

### FU-012 Refresh SPEC test evidence after the trim

Source: L-024
Type: PROPOSAL
Disposition: spec
What: Five kind="test" evidence lines name deleted files or tests; several line numbers moved.
Current state: confirmed at HEAD. Deleted files: song-sorting.spec.js:4 (SPEC.md:67, R-006), artist-autocomplete.spec.js:4 (:186, R-020), chart-display-size.spec.js:5 (:396, R-045), theme.spec.js:121 (:388, R-044; the file now holds R-127 tests at lines 49, 86 and 203). chart-alignment.spec.js:203 (:249, R-028) names the removed pipe-group test. Moved: chart-alignment.spec.js:251 (:233, :281) and :752 (:265, :508), tagMutations.test.js:61 (:49). The log gives the new positions as :203, :704 and :50; re-derive with `grep -n "^test(" app/test/e2e/chart-alignment.spec.js` before writing.
Recommended action: promote to SPEC (edit evidence)
Proposed SPEC change: delete the five dead evidence lines; update the moved refs; add a change_log entry with the version bump (see Summary). No requirement text changes.
Target files: docs/KICKOFF/SPEC.md
Risk: Low: evidence lines only
Lines: about 14

### FU-013 Amend R-074: a late category load does not replace the view

Source: CLOSE-OUT Promotion candidates (late category load guard)
Type: PROMOTE
Disposition: spec
What: The guard in TagDefinitionManager.jsx (a late load for one category cannot update a different management view) is behavior with no R-ID.
Current state: guard present in app/src/components/TagDefinitionManager.jsx (a test hook there reports the load result); test at app/test/e2e/tag-management.spec.js:8 is already titled "R-074 late category load cannot update a different management view". Not in SPEC.
Recommended action: promote to SPEC
Proposed SPEC change: append to R-074 statement: "A category list that finishes loading after the user has switched to another category MUST NOT replace the visible list." Append to R-074 verification: "Given Manage Genres opened and then Manage Vibes before the Genres request returns, the Genres result does not change the Vibes view." Evidence: the existing test line.
Target files: docs/KICKOFF/SPEC.md
Risk: Low: the test already exists under this tag
Lines: 3

### FU-014 Amend R-076: definition-race 409s

Source: CLOSE-OUT Promotion candidates (definition-race 409s)
Type: PROMOTE
Disposition: spec
What: mutateTagDefinition answers 409 for races other than the affected-count check, and R-076 states only the count check.
Current state: db_ext.js:465 ("Definition changed while this action was being prepared. Reload and retry."), :482 and :494 answer 409. R-076 verification mentions only "409 if it changed" for the count. No test names the non-count races (the tag-management.spec.js tests do not cover them; confirm at execute).
Recommended action: promote to SPEC
Proposed SPEC change: append to R-076 statement: "A rename or delete whose definition or assignments changed since the action was prepared MUST answer 409 and change nothing." Append to R-076 verification: "Given a definition renamed or deleted by another session after this one loaded it, the second action answers 409 and the server copy is unchanged." Adding a test for it is a separate follow-up if the owner wants one (T1 tests MUST criteria, and R-076 is MUST).
Target files: docs/KICKOFF/SPEC.md
Risk: Low: wording; Medium if the owner also wants the test (about 40 lines)
Lines: 3

### FU-015 New requirement R-129: stale editor results are ignored

Source: CLOSE-OUT Promotion candidates (navigation session token)
Type: PROMOTE
Disposition: spec
What: App.jsx's navigation session token keeps a late editor save from overriding Back or a newer editor session.
Current state: App.jsx:53-86 (`navigationSession`, `advanceNavigationSession`); tested at tag-editing.spec.js:782, titled "R-011 a delayed editor save cannot override Back or a newer editor session"; R-011's verification does not name it. No R-129 exists.
Recommended action: promote to SPEC as a new requirement (the other option in CLOSE-OUT is to amend R-011)
Proposed SPEC change: add `R-129` SHOULD, title "Stale editor results are ignored", statement "A save or load result that arrives after the user pressed Back or opened another editor session MUST NOT change the visible screen.", verification "Given an editor save in flight, when the user presses Back or opens another song before it returns, then the late result does not navigate or replace the open editor." Evidence: App.jsx:53-86 and the E2E test. Requirement count becomes 129 or more (see FU-016). Retag the one test title from R-011 to R-129 (one line).
Target files: docs/KICKOFF/SPEC.md, app/test/e2e/tag-editing.spec.js
Risk: Low: SHOULD, behavior unchanged
Lines: 12

### FU-016 New requirement R-130: Word tab layout in the parser

Source: L-027 part 2
Type: PROMOTE
Disposition: spec
What: About 22 pytest cases on Word tab geometry (tab stops, style chains, Courier New cell widths) have no requirement of their own.
Current state: SPEC.md:1230 lists the tab-stop geometry as an "incidental" component under R-086; no requirement names it; the tests are tagged R-033 and R-090 as the nearest fit. `grep -n tab docs/KICKOFF/SPEC.md` finds no requirement.
Recommended action: promote to SPEC, or amend R-086 instead (see Questions)
Proposed SPEC change: add `R-130` MUST, title "Word tab layout", statement "The parser MUST map each chord in a tabbed Word paragraph to the lyric column it sits over, ignore paragraph tab stops that do not move a chord, and block the load, with a diagnostic, for tab layouts it cannot map.", verification "Given a document with supported tab layouts, each chord lands on its lyric column; given a paragraph tab stop that moves nothing, the parse is unchanged; given an unsupported layout (for example mixed run sizes), the batch is blocked with a diagnostic." Evidence: test_pipeline.py's three parametrized tab tests. Retag them to R-130 (3 lines). The statement is drafted from the test titles in L-025; the owner should confirm the wording matches intent.
Target files: docs/KICKOFF/SPEC.md, pipeline/tests/test_pipeline.py
Risk: Medium: touches parser-area test tags (R-122); tags only, no assertions
Lines: 14

### FU-017 Correct "the app renames them" in UPDATE_PLAN.md

Source: L-014
Type: DOC_DRIFT
Disposition: doc
What: UPDATE_PLAN.md says the app renames artists, which was true only through the removed save side effect.
Current state: docs/UPDATE_PLAN.md:55-56 ("An artist respelling changes nothing (artist rows are shared; the app renames them).").
Recommended action: fix doc (depends on FU-009 reject)
Proposed SPEC change: none
Target files: docs/UPDATE_PLAN.md
Risk: Low: wording
Lines: 1

### FU-018 Fix stale counts and the REQUIREMENTS reference in app/README.md

Source: CLOSE-OUT Doc drift; L-027 part 3
Type: DOC_DRIFT
Disposition: doc
What: app/README.md reports 153 unit and 112 pytest tests (2026-10-29) and says test names cite docs/REQUIREMENTS.md.
Current state: app/README.md:415-423 at HEAD. Final counts are 124 unit, 10 API, 44 E2E, 184 pytest, and test names cite SPEC R-IDs. README.md:1104 also mentions docs/REQUIREMENTS.md; the root README was updated by the owner at close-out, so verify that line before touching it.
Recommended action: fix doc, unless FU-019 is approved (then this is superseded)
Proposed SPEC change: none
Target files: app/README.md (and README.md:1104 if still wrong)
Risk: Low: wording
Lines: about 8

### FU-019 Reduce app/README.md and pipeline/README.md to pointers (R-125)

Source: CLOSE-OUT Doc drift (usage R-125 wants removed); R-125 listed as not built
Type: PROPOSAL
Disposition: doc
What: R-125 (SHOULD) wants the two sub-READMEs reduced to pointers or removed so the root README and SPEC.md are the only authoritative documents.
Current state: app/README.md is more than 420 lines; pipeline/README.md carries usage. Neither is a pointer. R-125's verification: no other document states requirements or usage that differ from SPEC.md or README.md.
Recommended action: fix doc: replace each with a short pointer to the root README section; delete the rest after checking nothing unique is lost (see Questions)
Proposed SPEC change: none beyond FU-011
Target files: app/README.md, pipeline/README.md
Risk: Medium: deletes usage text; anything not in the root README is lost
Lines: about 600 deleted, 10 added

### FU-020 Remove the Vibe-to-Feel category mapping (L-006)

Source: L-006
Type: PROPOSAL
Disposition: cleanup
What: matchesSongTagFilters maps a selected category "Vibe" to "Feel", but no source emits a Vibe filter category.
Current state: app/src/tagMutations.js:50 still has the mapping. Tests pass `Vibe` at offlineFilters.test.js:34, 57, 64 and tagMutations.test.js:73, 77 (the log said 84 and 88; moved). getTags and buildCachedTagOptions emit Genre, Feel, Era.
Recommended action: cleanup: delete the mapping and change those five test inputs to `Feel` (needs the owner's approval to edit tests, per TE4)
Proposed SPEC change: none
Target files: app/src/tagMutations.js, app/test/unit/offlineFilters.test.js, app/test/unit/tagMutations.test.js
Risk: Low: the tests prove the same filtering with the real category name
Lines: 8

### FU-021 Remove the sync-pull test hook (L-022)

Source: L-022
Type: PROPOSAL
Disposition: cleanup
What: The `ccm:test-sync-pull-applied` event, `__CCM_TEST_OBSERVE_SYNC_PULL__` flag and `__t10_test_pull_id` have only a unit-test consumer.
Current state: cache.js:1056-1062 emits it; only offlineSync.test.js:719-752 reads it. No E2E spec uses it. The unit test checks the hook's own signal, not an R-ID behavior (B10, B11).
Recommended action: cleanup: remove the hook and its unit test(s) (see Questions)
Proposed SPEC change: none
Target files: app/src/lib/cache.js, app/test/unit/offlineSync.test.js
Risk: Low: no requirement is verified by the removed test; the other offlineSync tests stay
Lines: about 45 deleted

### FU-022 Convert v1 FR-IDs in source comments to R-IDs (L-027 part 1)

Source: L-027 part 1
Type: PROPOSAL
Disposition: cleanup
What: 30 comment lines in 5 source files cite v1 FR/NFR numbers that no longer resolve.
Current state: `grep -rEc "N?FR-[0-9]{3}"`: EditView.jsx 1, db_ext.js 4, migrationRunner.js 1, enrich_songs.py 14, load_songs.py 10. Same mapping as L-026 applies (FR-111 to R-065, FR-063 to R-065, FR-021 to R-022, FR-078 to R-082, FR-101 to R-105, and so on). Comments only.
Recommended action: cleanup: rewrite the tags using the L-026 mapping; where a comment only restates the code, delete it (B6)
Proposed SPEC change: none
Target files: app/src/views/EditView.jsx, app/server/db_ext.js, app/server/migrationRunner.js, pipeline/enrich_songs.py, pipeline/load_songs.py
Risk: Low: comments only; run the full suite after
Lines: 30

### FU-023 Relabel docker-compose.prod.yml as a generic Linux host override (R-126)

Source: CLOSE-OUT Open items (not built, SHOULD)
Type: PROPOSAL
Disposition: cleanup
What: The prod override's header names GCP e2-micro; R-126 wants a generic label with settings unchanged.
Current state: app/docker-compose.prod.yml:1 ("PRODUCTION (GCP e2-micro Always Free)") and line 8 ("e2-micro's ~1 GB RAM").
Recommended action: cleanup: reword the header comment; change no service setting. `git diff` must show comment lines only.
Proposed SPEC change: none (R-126 stays; move it out of to_build)
Target files: app/docker-compose.prod.yml
Risk: Low: comments only
Lines: 3

### FU-024 Name R-080 and R-081 in the runner checks

Source: CLOSE-OUT Open items (runner checks only)
Type: PROPOSAL
Disposition: cleanup
What: /healthz (R-080) and /api/stats (R-081) are checked by t11-runner.cjs and t11MainCounts.test.js but no test title names the R-ID.
Current state: server.js:29 and :61 serve both; the runner asserts them; no title or message carries R-080 or R-081.
Recommended action: cleanup: put the R-ID in the assertion message or test title of each check. If the runner check is not a "test", add one API test per route in t11-api.test.cjs (about 15 lines each) instead.
Proposed SPEC change: none
Target files: app/test/t11-runner.cjs, app/test/unit/t11MainCounts.test.js (or app/test/integration/t11-api.test.cjs)
Risk: Low
Lines: 4 to 30

### FU-025 Test R-048: delete a setlist

Source: CLOSE-OUT Open items (no test found)
Type: PROPOSAL
Disposition: cleanup
What: No test names R-048.
Current state: `grep -rE "\bR-048\b" app/test pipeline/tests scripts` returns nothing. The behavior is built (invariant in SPEC). Confirm the confirmation prompt and cascade in SetlistView and the server before writing.
Recommended action: cleanup: one test named for R-048 (E2E for confirmation, API for "entries removed, songs stay"), through observable behavior
Proposed SPEC change: none
Target files: app/test/integration/t11-api.test.cjs or an existing E2E setlist spec
Risk: Low: if the test finds a bug, stop and report (it would then be a small_fix or 2a item)
Lines: about 30

### FU-026 Test R-052: remove an entry closes the position gap

Source: CLOSE-OUT Open items (no test found)
Type: PROPOSAL
Disposition: cleanup
What: No test names R-052.
Current state: `grep` for R-052 in tests returns nothing; behavior built.
Recommended action: cleanup: one API or unit test: remove the middle entry of three and read positions 1, 2
Proposed SPEC change: none
Target files: app/test/integration/t11-api.test.cjs or app/test/unit/setlistMutations tests
Risk: Low
Lines: about 20

### FU-027 Test R-061: sync triggers

Source: CLOSE-OUT Open items (no test found)
Type: PROPOSAL
Disposition: cleanup
What: No test names R-061 (sync on start, on reconnect, on Sync now, after each online change).
Current state: hooks.js:17-18 listens for online and offline; no test names R-061. Some E2E tests (offline-to-online) probably cover parts without the tag.
Recommended action: cleanup: first find existing tests that already prove each of the four triggers and tag them R-061; add one test for any trigger no test proves
Proposed SPEC change: none
Target files: app/test/e2e/* (tags, plus at most one new test)
Risk: Low to Medium: E2E timing
Lines: 5 to 40

### FU-028 Test R-025: online edits go through the queue

Source: CLOSE-OUT Open items (no test found)
Type: PROPOSAL
Disposition: cleanup
What: No test names R-025.
Current state: no R-025 tag in tests. The R-058 and R-062 tests exercise the queue offline; the online edit, Save key and delete paths are unproven by name. Behavior built (EditView.jsx save, ChartView.saveTransposition).
Recommended action: cleanup: one E2E test: online edit with the server unreachable keeps the change queued and shows the error; reuse an existing fixture
Proposed SPEC change: none
Target files: app/test/e2e/ (existing offline spec)
Risk: Medium: depends on how the existing fixtures simulate an unreachable server; if the behavior is wrong, stop and report
Lines: about 40

### FU-029 Test R-083: API error shape

Source: CLOSE-OUT Open items (no test found)
Type: PROPOSAL
Disposition: cleanup
What: No test checks that API errors are JSON and that a 500 hides its message.
Current state: server.js:136-140 builds the shape; tests check non-500 errors indirectly only. Forcing a 500 through the real server needs an input that makes the server throw without mocking the project's own modules (B10).
Recommended action: cleanup: one API test for the JSON shape of a 404 and a 400; for the 500 case, find an input that really fails (for example a database error the API test harness can trigger); if none exists, report and keep the 500 half as untested
Proposed SPEC change: none
Target files: app/test/integration/t11-api.test.cjs
Risk: Medium: the 500 half may not be reachable without a mock
Lines: about 25

### FU-030 Add key and capo validation to Add song (R-049)

Source: CLOSE-OUT Open items (partly built)
Type: PROPOSAL
Disposition: small_fix
What: R-049 says Add song MUST validate key and capo before queueing; it does not.
Current state: SetlistView.jsx:162 sends `Number(entry.capo_fret)` with no range check; the server validates (setlistMutations.js:148-160), so a bad value reaches the queue and fails at sync. Test at offline-setlists.spec.js:572 covers the picker only.
Recommended action: implement small_fix: validate key name and capo 0 to 11 in the Add song handler (reuse the validator the entry editor uses, R-050), show an error, queue nothing
Proposed SPEC change: none; R-049 is already specific. Move R-049 out of to_build (bookkeeping, see Summary).
Target files: app/src/views/SetlistView.jsx, one E2E or unit test named R-049
Risk: Low: client-side check mirrors the server's
Lines: about 50
Boundary check: no dependency; no new component or contract; under 300 lines; one criterion exists (Given key override H or capo 12, an error shows and nothing is queued).

### FU-031 Pass ENRICH_* through the Compose pipeline service (R-110)

Source: CLOSE-OUT Open items (not built, MUST); doc drift DC-12
Type: PROPOSAL
Disposition: small_fix
What: R-110 requires ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES and ENRICH_MAX_VIBES to be settable through Compose; the pipeline service passes only DATABASE_URL and GEMINI_API_KEY.
Current state: app/docker-compose.yml:56-58; enrich_songs.py:94-109 reads the three variables; the cap and 3-failure stop are tested (test_gemini_cap_stops_calls_and_reports_the_remaining_songs).
Recommended action: implement small_fix: add the three variables to the pipeline service environment with the same defaults the code uses, and list them in app/.env.example
Proposed SPEC change: DC-12: delete the parenthetical "Compose passes only GEMINI_API_KEY" and the closing sentence that describes the ENRICH_* pass-through as a target; state instead that Compose passes GEMINI_API_KEY and the three ENRICH_* variables. Reclass the "speculative" component for the ENRICH_* settings (SPEC.md:1236) as required by R-110. R-110 text unchanged.
Target files: app/docker-compose.yml, app/.env.example, docs/KICKOFF/SPEC.md
Risk: Low: passthrough only. Verification needs `docker compose config`; Docker use needs the owner's go-ahead (see Questions).
Lines: about 12
Boundary check: no dependency; no new component; one existing R-ID with a Given/When/Then; under 300 lines.

### FU-032 Capo and BPM range validation (R-120)

Source: CLOSE-OUT Open items (not built, MUST)
Type: PROPOSAL
Disposition: small_fix
What: R-120: editor accepts capo 0 to 11 and BPM 1 to 300; server answers 400 for capo outside 0 to 11 or BPM outside 1 to 32767.
Current state: db_ext.js:199-203 and :297-302 (updateSongFull, deleteSong) have no capo or BPM check; EditView.jsx:155-158 checks release year only. A bad value reaches the database and, via the queue, can be a 500 instead of a 400. The queued-400 path already discards in favor of the server (cache.js:851-854).
Recommended action: implement small_fix: server check in create and update (400 with a message naming the field), editor check before save; tests: one API table (capo 12, BPM 0, BPM 40000 give 400) and one editor E2E (capo 12 shows an error)
Proposed SPEC change: none; R-120 is specific. Move it out of to_build.
Target files: app/server/db_ext.js, app/src/views/EditView.jsx, app/test/integration/t11-api.test.cjs, one E2E spec
Risk: Low: checked read-only on the main database on 2026-12-16 (122 songs): BPM 70 to 176, capo 0 to 5, none outside the R-120 ranges, so no existing song becomes uneditable
Lines: about 80
Boundary check: no dependency; no new component or contract; under 300 lines; criterion exists.

### FU-033 Setlist 400 is server-wins (R-063)

Source: CLOSE-OUT Open items (partly built)
Type: PROPOSAL
Disposition: small_fix
What: A queued setlist operation answered 400 should discard that setlist's queued work, keep the server copy, record a conflict notice and continue.
Current state: the song path does it (cache.js:851-854: 400, 404, 409 are server-wins). The setlist path discards on 409 and 404 only (to be confirmed in the setlist push code near cache.js:873-881); a 400 stops the queue.
Recommended action: implement small_fix: in pushPendingSetlists (cache.js:1011-1012) change `if (error.status !== 404 && error.status !== 409) throw error;` to also accept 400, reusing the existing discard path; one unit test in offlineSync.test.js named R-063 (setlist 400)
Proposed SPEC change: none; R-063's verification already states it. Move R-063 out of to_build.
Target files: app/src/lib/cache.js, app/test/unit/offlineSync.test.js
Risk: Medium: sync queue code; the stale-setlist tests must stay green
Lines: about 30
Boundary check: no dependency; no new component; under 300 lines; criterion exists.

### FU-034 Dismiss control for conflict notices (R-071)

Source: CLOSE-OUT Open items (not built, SHOULD)
Type: PROPOSAL
Disposition: small_fix
What: R-071 says conflict notices persist until the user dismisses them in Settings.
Current state: appendConflictNotices (cache.js:954-968) accumulates and persists in meta `last_sync_conflicts`; useSync reads it (hooks.js:266). No Dismiss control exists (`grep -i dismiss app/src` is empty).
Recommended action: implement small_fix: Settings Dismiss button that clears `last_sync_conflicts`; no test needed at T1 (SHOULD), but one E2E assertion is cheap if an existing conflict spec can be extended
Proposed SPEC change: none; R-071 is specific. Move it out of to_build.
Target files: app/src/lib/cache.js, app/src/hooks.js, app/src/views/SettingsView.jsx
Risk: Low
Lines: about 40
Boundary check: no dependency; no new component; under 300 lines; criterion exists.

### FU-035 Primary Genre after definition removal uses name order (R-077)

Source: CLOSE-OUT Open items (not built, SHOULD)
Type: PROPOSAL
Disposition: small_fix
What: R-077 says the first remaining Genre "by primary-then-name order" becomes primary after a remove-mode delete.
Current state: built differently. db_ext.js:522-527 picks `min(genre_id)`, which is creation order, not name order. CLOSE-OUT called it absent. No test.
Recommended action: implement small_fix: pick by lowest name (`ORDER BY g.name`) in that UPDATE, or amend R-077 to say "oldest remaining Genre" (see Questions)
Proposed SPEC change: either none (code matches the SPEC), or R-077 statement "...the first remaining Genre by name order SHOULD become primary" replaced with "the oldest remaining Genre (lowest id) SHOULD become primary", if the owner prefers the current behavior.
Target files: app/server/db_ext.js, or docs/KICKOFF/SPEC.md
Risk: Low: SHOULD; affects only songs that lose their primary
Lines: about 6
Boundary check: no dependency; no new component; under 300 lines; criterion exists.

### FU-036 Client and server request timeouts (R-121)

Source: CLOSE-OUT Open items (not built, SHOULD)
Type: PROPOSAL
Disposition: small_fix
What: R-121: client requests time out after about 15 s; server handles idle pool errors and uses a 5 s connect timeout and a 30 s statement timeout.
Current state: api.js:15-31 `fetch` has no timeout or AbortController; db.js:10-12 `new Pool({ connectionString })` sets none and has no `pool.on('error')` handler.
Recommended action: implement small_fix: AbortSignal.timeout(15000) in request(); Pool options connectionTimeoutMillis 5000 and statement_timeout 30000; `pool.on('error', log)`. T1 tests SHOULD items only if cheap; none required.
Proposed SPEC change: none; R-121 is specific. Move it out of to_build.
Target files: app/src/lib/api.js, app/server/db.js
Risk: Medium: a 15 s limit could cut off a slow first library load on a poor tablet connection (the queue retries, but the error will show); the 30 s statement timeout also applies to the export route
Lines: about 15
Boundary check: no dependency; no new component; under 300 lines; criterion exists.

### FU-037 R-024: every new song goes through the sync queue

Source: CLOSE-OUT Open items (not built, MUST); TC-007, TC-008, TC-014 ("do with R-024")
Type: PROPOSAL
Disposition: small_fix (reclassified from route_to_2a on 2026-12-16; the owner chose to settle it in this session, and the closer read below shows it fits the boundary)
What: R-024 requires every new song to be saved locally with a local ID and created through the queue, online or offline.
Current state: EditView.jsx:164-229. When online, a song that is not an offline-created draft takes `api.songs.create(...)` directly (the `else` at about :217). The pieces R-024 needs already exist in the same function: `cache.makeLocalSongId()` and `cache.savePendingSong` (offline branch, :222-250), and the save-then-`syncWithServer`-then-`getRedirectedSongId` sequence for an offline draft saved while online (:166-185). A failed sync after an online create today shows an error and creates nothing locally.
Recommended action: implement small_fix: for a new song while online, build the same local create record the offline branch builds (local ID, operation create, operation_id), then run the existing offline-draft branch (save, sync now, redirect to the server ID). If the sync fails, the song stays queued with its local ID and the editor shows the error. Keep a reference to the saved local record so a second Save in the same editor updates it instead of creating another local song (otherwise a retry after a failure would queue a duplicate). Tests: one E2E, online with POST /api/songs aborted: save, the song appears in the list with a local ID and no server row exists; restore the route, sync, exactly one server song exists and the local ID redirects to it (R-024, R-060, R-066). Run the existing R-017 rejected-create and R-057 first-open-offline tests unchanged.
Proposed SPEC change: none; R-024's statement and verification already say this. Remove R-024 from to_build in the commit that builds it. TC-007, TC-008 and TC-014 are trim findings and stay deferred; they can be done later through /clean-code-trim-execute and are not part of this FU.
Target files: app/src/views/EditView.jsx, one E2E spec (offline-setlists.spec.js or the song-create spec)
Risk: Medium: main write path; a 422 on create now leaves a queued local record; the owner chose to keep the editor open with the inline error (Question 11)
Lines: about 100 (about 30 source, about 70 test)
Boundary check: no dependency; no new component and no new data contract; well under 300 lines; one existing R-ID with an observable Given/When/Then. All four conditions hold.

## 2a. Owner decisions (2026-12-16)

Approved for execute: all items with Risk Low, with the recommended action as written, plus the answers below.

- FU-008: process rule, no checksum guard; also tag the runner test that covers the unknown or mismatched recorded migration with R-123.
- FU-009: reject L-014; SQL is the correction path. FU-017 follows.
- FU-015: new R-129, priority MUST (not SHOULD), so its test is not a T1 trim candidate.
- FU-016: new R-130 MUST, wording as given in chat on 2026-12-16 (verification names the two reason codes read from test_pipeline.py:899-995). About 9 or 10 tab-test tags change from "R-033 R-090" to "R-130", comments only.
- FU-018: dropped (superseded by FU-019). FU-019 approved in two steps: list what the sub-READMEs hold that the root README lacks, get the owner's approval of that list, move it, then reduce both files to pointers.
- FU-020 and FU-021: approved as recommended (FU-020 edits five test inputs from Vibe to Feel; FU-021 removes the hook and its unit test).
- FU-035: change the code to name order; the SPEC stays as written.
- SPEC: one bump to 1.2 for FU-010 to FU-016 (and fix R-128 in to_build). Moving other items out of to_build is bookkeeping with no bump; each rides in the commit that builds the item and gets a CHANGE entry.
- FU-031: `docker compose config` only, no containers started. FU-006 and FU-007: deferred as manual; they are exercised at the next real Lite.docx update.
- FU-030, FU-031, FU-034, FU-035 are Low and approved with the above.

Second round (2026-12-16): approved FU-027, FU-028, FU-029, FU-032, FU-033 and FU-036 as recommended. FU-029 is limited to the 404 and 400 error-shape test; the 500 half is recorded as not tested at T1. FU-027 is tag-first (tag the existing "Sync now" and reconnect tests with R-061; add a test only for a trigger no test proves). FU-036 limits the 30 s statement timeout to the app's own pool. FU-014's optional test is not included.
FU-037 (R-024): the owner chose to handle it in this followup, not through 2a. Reclassified to small_fix (see its entry). The read-only check for FU-032 was run on the main database and is recorded there.
Question 11 answered 2026-12-16: on a 422 for an online create, stay in the editor with the inline error; the song stays queued and a second Save updates the same local record.

## 3. Out of scope

Trim findings (T-xxx, TT-xxx, TC-xxx) and trim UNKNOWN items were excluded; run /clean-code-trim-review and /clean-code-trim-execute for trimming.

## 4. Questions for the user

1. FU-006, FU-007: you must authorize any Docker run. May the execute stage use Docker for FU-031's `docker compose config` check, or should it only read the files? Do you accept R-114 and R-118 as manual checks?
2. FU-008: is R-123 a process rule (recommended), or do you want a checksum guard on migrations 0001 to 0005 (new behavior, goes to 2a)?
3. FU-009: reject L-014 (SQL is the correction path), or ask for an artist rename feature (goes to 2a)?
4. FU-015: new R-129 SHOULD (recommended) or an amendment of R-011?
5. FU-016: new R-130 MUST for Word tab layout (recommended), or amend R-086? Does the drafted wording match your intent?
6. FU-018, FU-019: do you want R-125 done (sub-READMEs reduced to pointers)? If yes, FU-018 is dropped. Should the execute stage first list anything in app/README.md and pipeline/README.md that the root README lacks?
7. FU-020: may the execute stage edit the five test inputs from `Vibe` to `Feel` (this edits acceptance tests)?
8. FU-021: remove the sync-pull hook and its unit test (recommended), or keep it?
9. FU-035: change the code to name order (matches the SPEC), or change R-077 to creation order?
10. (answered) SPEC bookkeeping: should moving an item out of to_build (R-049, R-063, R-071, R-077, R-110, R-120, R-121, R-126, and R-128, which L-013 already built) bump the SPEC version, or ride along with the 1.2 bump for FU-012 to FU-016?

11. (answered: stay in the editor) FU-037: when a new song is saved online and the server rejects it with 422 (unknown or ambiguous Genre or Vibe), the editor should stay open with the inline error as it does today, and the song stays queued locally so a second Save updates the same record. Confirm, or choose the alternative: leave the editor, show the song in the list flagged as rejected, and correct it from there (the R-017 offline behavior). Recommendation: stay in the editor.

## 5. Gate report

<gate_report stage="followup_review" date="2026-12-16">
  <check n="1" result="pass">All open items appear as FU entries: the six open PROPOSALs (L-006, L-014, L-018, L-022, L-024, L-027 in three parts), the three promotion candidates, the five doc-drift items, and the L-028 verification gaps (FU-004 to FU-008, FU-023 to FU-037). No trim finding was pulled in. L-027 part 3 and the app/README drift are one entry (FU-018).</check>
  <check n="2" result="pass">Every entry has all fields and a Current state checked against files at HEAD 6570161; four items differ from CLOSE-OUT (L-018 satisfied, R-077 built differently, R-071 half built, SPEC line numbers moved).</check>
  <check n="3" result="pass">FU-013 to FU-016 and the small_fix items carry the exact SPEC wording or state that the R-ID already holds it.</check>
  <check n="4" result="pass">Eight small_fix items each have a boundary check against the four conditions. R-024 was first classed route_to_2a; a closer read of EditView.jsx showed the needed pieces already exist, and the owner chose to settle it here, so it is small_fix.</check>
  <check n="5" result="pass">Ten questions are listed above; each names its FU.</check>
  <check n="6" result="pass">Only docs/followup/FOLLOWUP-PLAN.md was written.</check>
  <summary>37 open items triaged: hygiene 9, spec 7, doc 3, cleanup 10, small_fix 8, route_to_2a 0. Eight behavioral items fit small_fix (R-024, R-049, R-063, R-071, R-077, R-110, R-120, R-121); none needs 2a. Eleven questions were answered on 2026-12-16; all eleven are answered (Question 11, FU-037: stay in the editor on a rejected create). FU-001 shows an item already satisfied at HEAD. Test-only gaps (FU-025 to FU-029) may uncover real bugs; the execute stage stops and reports if so.</summary>
</gate_report>
