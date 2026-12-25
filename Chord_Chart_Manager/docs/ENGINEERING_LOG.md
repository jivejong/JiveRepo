# Engineering log: Chord_Chart_Manager

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation existing; style unset
Standard: log_standard@2

Note: the earlier prose log is docs/EngineeringLog.md. It has no L-IDs and is to be merged into this log later by the owner.

## L-001 Owner approvals for the trim review

Date: 2026-12-15
Stage: trim
Type: DECISION
What: The owner approved the trim findings in docs/trim/TRIM-REPORT.md section 10, deferred the long-function clarity findings, and declined T-019, TT-013 and TT-014. The owner chose to promote the contrast tests to a requirement (R-127) and to keep an existing artist's spelling on save (R-128).
Why: Tier T1 tests MUST items only, but the owner kept the offline failure-mode tests because queue correctness protects gig use. Contrast and artist spelling were deliberate behavior the SPEC lacked.
Basis: ACTUAL
Evidence: docs/trim/TRIM-REPORT.md section 10, owner instructions of 2026-12-15 ("I approve your recommendations", "Go with A", "Add the fix to the execute step").
Traces: R-006, R-044, R-045, R-020, R-065, R-127, R-128
Status: active

## L-002 Trim work is batched into logical commits on main

Date: 2026-12-15
Stage: trim
Type: PLAN_CHANGE
What: The owner replaced one commit per finding with logical batches, worked on main: SPEC reconciliation, dead code, comments, guards, server and client deduplication, artist spelling, song-loading markers, and test trimming split into 9a to 9d. Batch 8 (T-001 with TT-001) stays one commit above 300 lines because its tests are its orphans.
Why: One commit per finding would give about 50 small commits for one project.
Basis: ACTUAL
Evidence: owner instructions of 2026-12-15 ("We will work in main", "Instead of doing these as one commit at a time, let's make logical batches", "that works").
Traces: L-001
Status: active

## L-003 T11 harness expected migrations 0001 to 0004 only

Date: 2026-12-15
Stage: trim
Type: CHANGE
What: app/test/t11-runner.cjs:124 now expects migrations 0001 to 0005. The assertion had failed the baseline run because 0005 (song_import_baselines) was added after the harness was last edited.
Why: A green baseline is required before any trim edit; the owner approved the one-line repair on 2026-12-15.
Basis: ACTUAL
Evidence: Commit "trim: fix T11 harness expectation for migration 0005"; `npm run test:t11` exit 0 with 159 unit, 9 API and 52 E2E tests passed; pytest 177 passed; docs/trim/BASELINE.md.
Traces: R-124, R-082
Status: active

## L-004 SPEC bumped to 1.1 for the trim decisions

Date: 2026-12-15
Stage: trim
Type: PLAN_CHANGE
What: docs/KICKOFF/SPEC.md moved from 1.0 to 1.1. DC-05 no longer lists the localStorage key ccm-invalidated-song:{id}; R-127 (text and focus contrast) and R-128 (existing artist spelling kept on save) were added, with DEC-20 and a change_log entry.
Why: T-001 removes the invalidation marker, so the device-storage contract had to change first; the contrast tests and the artist rule are deliberate behavior the SPEC lacked.
Basis: ACTUAL
Evidence: Commit "trim: SPEC 1.1 for the trim review decisions"; the SPEC parses as XML with 128 requirements (106 MUST, 22 SHOULD) and no unresolved execution_directives refs.
Traces: L-001, DC-05, R-068, R-127, R-128
Status: active

## L-005 Dead and to_delete code removed (T-003, T-004, T-005, T-006, T-012, T-017, T-018, T-020)

Date: 2026-12-15
Stage: trim
Type: CHANGE
What: Removed the Settings LAN-IP panel, the api.js LAN-IP comment, the useSong refresh callback, app/public/manifest.json, the legacy tags/query filter parameters, the Tempo and Vibe sort keys, the unused exports (categoryTable, definitionError, hasApplicationObjects, prefersFlats, semitonesBetween, canonicalKey; the functions stay because their own files use them), the dead Vibe-to-Feel mapping in hooks.js, and four stale .gitignore patterns. 81 lines deleted, 16 changed.
Why: Six of these are SPEC to_delete items (DEC-13); the rest have no caller. Under T1 unused code is B7 bloat.
Basis: ACTUAL
Evidence: Commit "trim: remove dead and to_delete code (T-003 T-004 T-005 T-006 T-012 T-017 T-018 T-020)"; `npm run test:t11` exit 0 with 159 unit, 9 API and 52 E2E tests passed and main counts unchanged at 122/86/0; `git check-ignore` still ignores pipeline/docs/ and parsed_out/.
Traces: R-001, R-002, R-034, R-044, R-079, R-082, R-017
Status: active

## L-006 Vibe-to-Feel category mapping left in tagMutations.js

Date: 2026-12-15
Stage: trim
Type: PROPOSAL
What: matchesSongTagFilters (app/src/tagMutations.js:49) still maps a selected category "Vibe" to "Feel". No source emits a Vibe filter category, but offlineFilters.test.js:34,57,64 and tagMutations.test.js:84,88 pass one, so removing the mapping means editing acceptance tests.
Why: The trim rules forbid editing tests outside an approved finding (TE4); T-017 covered the hooks.js copy only.
Basis: ACTUAL
Evidence: `grep "category: 'Vibe'" app/test/unit` finds those five lines; getTags and buildCachedTagOptions emit only Genre, Feel and Era.
Traces: T-017, R-002
Status: accepted

## L-007 Stale comments removed and test hooks explained (T-002, U-2)

Date: 2026-12-15
Stage: trim
Type: CHANGE
What: Deleted or corrected comments that described code that no longer exists: the db_ext.js header and getOrCreate note, the transpose.js "shared browser module" line, the ChartView and EditView docblocks, a misplaced comment in cache.js (moved to savePendingSong), and the pglast note in requirements.txt. The three test-only hooks (hooks.js, cache.js, TagDefinitionManager.jsx) now each say the E2E specs wait on them. 13 lines added, 37 deleted; no code changed.
Why: The comments misled readers (B6), and the owner decided on 2026-12-15 to keep the test hooks with a one-line reason (U-2).
Basis: ACTUAL
Evidence: Commit "trim: fix stale comments and explain the test hooks (T-002)"; `npm run test:t11` exit 0 (159 unit, 9 API, 52 E2E) and pytest 177 passed; main counts unchanged at 122/86/0.
Traces: L-001, L-005
Status: active

## L-008 Redundant guards, wrappers and single-value parameters removed (T-009, T-010, T-014, T-015, T-016)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: Removed checks the callers rule out (a repeated version-token validation, a null guard in mapSongOut, a no-op COALESCE, a re-sort of rows the query already orders, a rethrow-only catch, a duplicate cache read in useSetlists); parameters that carried one value (migrate pool option, exactToken required, validateEntryPatch allowed list, getOrCreate table, useSwipe threshold, five SettingsView prop defaults); the makeMutationId pass-through, the ignoreScrollableRowSwipe wrapper and the test:all script (with the README sentence naming it); the Math.random UUID fallback; and the shim that added operation_id to updates queued by older builds. 42 lines added, 57 deleted.
Why: Each breaks B3, B4, B5 or B1 and none can be reached from a supported caller; the owner approved them on 2026-12-15.
Basis: ACTUAL
Evidence: Commit "trim: remove redundant guards, wrappers and single-value parameters (T-009 T-010 T-014 T-015 T-016)"; `npm run test:t11` exit 0 (159 unit, 9 API, 52 E2E) with main counts unchanged at 122/86/0.
Traces: R-040, R-053, R-060, R-065, R-066, R-082
Status: active

## L-009 T-013 held and the songLoading part of T-009 moved to T-001

Date: 2026-12-16
Stage: trim
Type: PLAN_CHANGE
What: T-013 (enrichment Settings fields outage_failures and timeout_seconds) is held because applying it needs edits to three test lines (test_enrichment.py:336, 351, 429) that no approved finding lists. The songLoading.js guards named in T-009 (lines 71-73 and 136) are left for T-001, which rewrites those lines and removes their tests.
Why: Rule TE4 forbids editing tests outside an approved finding; T-001 and TT-001 already own the songLoading.js code and tests.
Basis: ACTUAL
Evidence: test_enrichment.py:84-87 passes outage_failures through Settings(**values); docs/trim/TRIM-REPORT.md T-013 lists "Orphan tests: none".
Traces: T-013, T-009, T-001, R-110, R-111
Status: active

## L-010 Receipt and version-token logic deduplicated (T-011, TC-009, TC-010)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: The two canonical-JSON functions, the operation_id UUID check, the advisory lock with receipt read and hash comparison, and the receipt insert (each written in createSong, updateSongFull and applySetlistMutation) now live once in the new app/server/receipts.js. The version-token SQL expression, written eight times, is now db.js versionTokenSql(column). Request hashes are unchanged, so stored receipts still match.
Why: The same logic stood in three places (CL5) and two utilities were identical (B1); receipts.js has three call sites, so it meets B2.
Basis: ACTUAL
Evidence: Commit "trim: deduplicate receipts and version-token SQL (T-011 TC-009 TC-010)"; `npm run test:t11` exit 0 (159 unit, 9 API, 52 E2E); sha256 of a sample request equals the old canonicalJson hash; main counts unchanged at 122/86/0.
Traces: R-066, R-065, DC-02
Status: active

## L-011 Song version tokens get the same format-only check as setlist tokens (T-021)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: validateVersionToken in db_ext.js no longer checks month, day, leap-year, hour, minute and second ranges; it checks the six-digit UTC format only, as setlistMutations.js already did. A format-valid token with an impossible date now gets 409 (stale version) instead of 400.
Why: Owner decision U-3 (2026-12-15): one rule for both, format only. Tokens come from the server's own to_char, so an impossible date can never match and the server copy wins either way (R-063).
Basis: ACTUAL
Evidence: Commit "trim: check song version tokens by format only (T-021)"; `npm run test:t11` exit 0 (159 unit, 9 API, 52 E2E); the three-digit-token test at t11-api.test.cjs:202 still passes; main counts unchanged at 122/86/0.
Traces: L-001, R-065, R-063
Status: active

## L-012 Enrichment outage threshold and timeout became constants (T-013)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: The Settings fields outage_failures and timeout_seconds, which from_env never set, are now the module constants GEMINI_OUTAGE_FAILURES (3) and GEMINI_TIMEOUT_SECONDS (20) in enrich_songs.py; the unreachable outage_failures validation is gone. Three test lines changed with the owner's approval: two calls stopped passing the default outage_failures=3, and one defaults assertion no longer lists the two removed fields.
Why: Nothing varies either value (B5), and R-110 and R-111 fix them at 3 and 20 s. The owner approved the three test-line edits on 2026-12-16 (answer "yes"), which resolves the hold recorded in L-009.
Basis: ACTUAL
Evidence: Commit "trim: make the Gemini outage threshold and timeout constants (T-013)"; pytest 177 passed on a scratch database that was dropped afterward; test_gemini_requests_use_the_twenty_second_timeout_and_bounds and test_consecutive_gemini_failures_stop_calls_and_report_the_rest still pass; main counts unchanged at 122/86/0.
Traces: L-009, R-110, R-111
Status: active

## L-013 Saving a song keeps an existing artist's spelling (T-022, R-128)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: getOrCreate in db_ext.js now keeps the stored name when a saved song's artist matches an existing artist ignoring case (ON CONFLICT ... SET name = artists.name instead of EXCLUDED.name). Before, saving one song with "foo fighters" renamed the shared artist row, and so every song by that artist. A new API test, R-128, fails on the old code (artist came back lowercase) and passes now.
Why: Owner decision U-4 (2026-12-15), written into the SPEC as R-128 in L-004.
Basis: ACTUAL
Evidence: Commit "trim: keep an existing artist's spelling when a song is saved (T-022)"; `npm run test:t11` exit 0 with 159 unit, 10 API (one new) and 52 E2E tests; the same test failed against the unchanged code in the preceding run; main counts unchanged at 122/86/0.
Traces: L-001, L-004, R-128, R-011
Status: active

## L-014 No way left to correct an artist's casing in the app

Date: 2026-12-16
Stage: trim
Type: PROPOSAL
What: Since L-013, no app action changes an existing artist's name: songs only link to the existing row, and the server has no artist-rename route. docs/UPDATE_PLAN.md:56 says "the app renames them", which was true only through the old save side effect. A misspelled or miscased artist now needs SQL, or a rename feature.
Why: The owner's U-4 decision removes the side effect; whether to replace it was not decided.
Basis: ACTUAL
Evidence: grep of app/server and app/src finds no artist UPDATE and no artist route; docs/UPDATE_PLAN.md:56.
Traces: L-013, R-128
Status: rejected

## L-015 Client and server duplication removed (T-007, TT-002, T-008, TC-011, TC-016 to TC-021)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: The latestRequestGate module is inlined into useSongs and deleted with its unit test; sameEditValue exists once (exported by cache.js); the five queue-reset blocks in cache.js are one resetForResend; the six SetlistView write handlers share runWrite; the three identical localStorage helpers are one deviceStorage(); the client's three name normalizers use tagDefinitionOptions' definitionKey; the redundant feel alias is dropped from the export route and getSongFull (mapSongOut sets it); resolveTagDefinitionSet no longer re-normalizes names; useSync's dirty is now pendingMutations; managedTagDefinitions.js loads through flat functions with the same results and messages. 121 lines added, 228 deleted, plus one 4-line file.
Why: One piece of logic stood in several places (CL5), a single-call-site helper module broke B2, and one name misled readers (CL1). The owner approved these on 2026-12-15.
Basis: ACTUAL
Evidence: Commit "trim: deduplicate client and server helpers (T-007 TT-002 T-008 TC-011 TC-016 to TC-021)"; `npm run test:t11` exit 0 with 158 unit (one orphan test removed), 10 API and 52 E2E tests passed; main counts unchanged at 122/86/0.
Traces: R-006, R-016, R-044, R-045, R-049, R-051, R-053, R-062, R-066, R-068, R-070, DC-02
Status: active

## L-016 Two clarity findings applied in part

Date: 2026-12-16
Stage: trim
Type: PLAN_CHANGE
What: TC-017 left the fourth localStorage helper (songLoading.js resolveStorage) because it reports failure kinds and goes with T-001. TC-019 changed only the client's three copies; the server's cleanDefinitionName stays beside normalizeDefinitionName because their errors differ (400 without a code versus 400 INVALID_TAG_INPUT).
Why: The report's own notes called for these limits; merging would change behavior or touch code T-001 removes.
Basis: ACTUAL
Evidence: docs/trim/TRIM-REPORT.md TC-017 ("3 copies if T-001 applies") and TC-019 ("keep the server's two distinct error codes"); db_ext.js cleanDefinitionName versus tagDefinitionNames.js normalizeDefinitionName.
Traces: L-015, T-001, R-078
Status: active

## L-017 Song-load invalidation markers and storage diagnostics removed (T-001, TT-001, T-009)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: songLoading.js no longer keeps the localStorage marker ccm-invalidated-song:{id}, the in-memory stale-version map, or the eight storage-failure diagnostic builders, and the writer and delete guards named in T-009 are gone. A failed cache write or delete now just shows the server result or none. The race handling (readLatest, selectCurrentSnapshot, the after-delete re-check) is kept. useSong and ChartView lost the loadError state that nothing could set. Ten orphan unit tests were removed. 191 source lines and 258 test lines removed.
Why: These guarded rare IndexedDB and storage failures that T1 does not require handling (B4), and DC-05 no longer lists the key (L-004). The owner approved T-001, TT-001 and the batch exceeding 300 lines on 2026-12-15 and 2026-12-16.
Basis: ACTUAL
Evidence: Commit "trim: remove song-load invalidation markers and storage diagnostics (T-001 TT-001 T-009)"; `npm run test:t11` exit 0 with 148 unit (ten fewer), 10 API and 52 E2E tests passed; chart-cache-open.spec.js still finds no "refreshed chart could not be saved" text; main counts unchanged at 122/86/0.
Traces: L-004, L-009, R-068, DC-05
Status: active

## L-018 Kept song-loading tests still pass an ignored invalidationStorage option

Date: 2026-12-16
Stage: trim
Type: PROPOSAL
What: Seven references in test/unit/songLoading.test.js (the makeStorage helper and invalidationStorage options) now feed an option loadChartSong ignores. The tests pass and assert the same behavior, but the dead argument misleads a reader.
Why: Editing those tests is outside the approved findings (TE4), so I left them.
Basis: ACTUAL
Evidence: `grep -n "invalidationStorage\|makeStorage" app/test/unit/songLoading.test.js` returns 7 lines; songLoading.js no longer reads the option.
Traces: L-017
Status: accepted

## L-019 Tests that tested the wrong thing removed (TT-003, TT-004, TT-006)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: Deleted the three vite-bridge string tests (parserBridge.test.js), the pytest that asserts removed provider names are absent from enrich_songs, and the two E2E tests of the offline-setlists fixture's own teardown. 185 test lines removed; six tests in all (three unit, two E2E, one pytest).
Why: The bridge tests assert a regex helper's output, not that the browser runs the server's parser (B10), and the build already throws on a header mismatch. The provider test reads source text, not behavior, and R-108 is covered by the single-Gemini-call test. The teardown tests test the test fixture and name no requirement (B11).
Basis: ACTUAL
Evidence: Commit "trim: remove tests that tested internals or the fixture (TT-003 TT-004 TT-006)"; `npm run test:t11` exit 0 with 145 unit, 10 API and 50 E2E tests passed; pytest 176 passed on a scratch database that was dropped; main counts unchanged at 122/86/0.
Traces: R-033, R-108, R-124
Status: active

## L-020 Offline-setlists fixture has options only the removed tests used

Date: 2026-12-16
Stage: trim
Type: PROPOSAL
What: In test/e2e/offline-setlists.spec.js the fixture still defines setExportTestIdentity (line 23, no caller) and reads fixture.settleBudgetMs (line 123, nothing sets it now), and the pull-id plumbing (requirePullAfterCreate, targetPullId) may now serve only the default path. The vite.config.js export of bridgeSharedParserSource is also used only inside that file now.
Why: Trimming the fixture is outside the approved findings (TE6).
Basis: ACTUAL
Evidence: `grep -n "settleBudgetMs\|setExportTestIdentity" app/test/e2e/offline-setlists.spec.js` finds only the definition and the one read; `grep -rn bridgeSharedParserSource app` finds only vite.config.js.
Traces: L-019
Status: accepted

## L-021 Dead offline-setlists fixture paths removed (L-020)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: In test/e2e/offline-setlists.spec.js the fixture lost everything only the two deleted teardown tests could reach: setExportIdentity and setExportTestIdentity, the settleBudgetMs override, the requirePullAfterCreate exact-pull gate with its marker-interference probe, the late-commit checks, and the testBodyEnded, cleanupBarrierPassed and fixture.requestEvents/requestSequence properties nothing read. The stale-request settle loop, the exact-ID cleanup and its failure reporting are unchanged. In vite.config.js bridgeSharedParserSource is no longer exported. 133 test lines removed, 5 changed; one comment in cache.js corrected.
Why: The owner accepted proposal L-020 on 2026-12-16 ("Fix L-020"); the paths were unreachable after L-019 (B7).
Basis: ACTUAL
Evidence: Commit "trim: remove dead offline-setlists fixture paths (L-020)"; `npm run test:t11` exit 0 with 145 unit, 10 API and 50 E2E tests passed and the harness confirmed ccm_test dropped and main counts unchanged at 122/86/0; grep finds none of the removed names left in the spec.
Traces: L-019, L-020, R-124
Status: active

## L-022 The sync-pull test hook now has only a unit-test consumer

Date: 2026-12-16
Stage: trim
Type: PROPOSAL
What: Since L-021 no E2E spec observes ccm:test-sync-pull-applied, window.__CCM_TEST_OBSERVE_SYNC_PULL__ or lib.__t10_test_pull_id; only test/unit/offlineSync.test.js (the test that the signal fires after the metadata transactions commit) uses them (cache.js lines 1056-1062). The owner kept the hooks under U-2 because E2E specs depended on them, and that no longer holds for this one.
Why: Removing the hook and its unit test would be a decision beyond the approved findings, so only its comment was made accurate.
Basis: ACTUAL
Evidence: `grep -rn "ccm:test-sync-pull-applied\|__t10_test_pull_id\|__CCM_TEST_OBSERVE_SYNC_PULL" app/src app/test` finds cache.js and offlineSync.test.js only.
Traces: L-001, L-021
Status: accepted

## L-023 Tests for SHOULD requirements removed under tier T1 (TT-008 to TT-012)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: Deleted song-sorting.spec.js and songSort.test.js (R-006), artist-autocomplete.spec.js and artistAutocomplete.test.js (R-020), chart-display-size.spec.js and chartDisplay.test.js (R-045); the pipe-group test in chart-alignment.spec.js (R-028); the cached-unassigned-options test in tagMutations.test.js (R-010) and its unused buildCachedTagOptions import; the five theme-preference unit tests in theme.test.js (R-044). In theme.spec.js the three R-044 tests (System follows the device, invalid stored value, theme tokens on setlist and edit views) were replaced by one test that keeps only their contrast assertions in both themes: focus outline at 3:1, and chart lyric, chord symbol, pipe separator, offline banner, top-bar title and form input at 4.5:1. The danger-text and malformed-anchor tests stay as they were. 970 test lines removed and 28 added; 20 unit tests and 6 E2E tests fewer. The source files (songSort.js, artistAutocomplete.js, chartDisplay.js, theme.js) are unchanged.
Why: All five requirements are SHOULD and T1 tests MUST acceptance criteria only (TE1). The owner approved TT-008 to TT-012 with TT-010 narrowed so the contrast assertions stay for R-127. TT-012 also listed the malformed-anchor test (R-032); it stays because R-127 names malformed-anchor warnings, so only its pipe-group and cached-options parts were dropped. The sort tests that mention offline-created songs do not carry R-072: that MUST is tested at offlineSync.test.js:383-392, which still runs sortSongs.
Basis: ACTUAL
Evidence: `npm run test:t11` exit 0 with 125 unit, 10 API and 44 E2E tests passed; the harness confirmed ccm_test dropped and main counts unchanged at 122/86/0. The new contrast test passed in 2.7 s alongside the two kept R-127 tests. No mutation run was made against the rewritten contrast test.
Traces: R-006, R-010, R-020, R-028, R-032, R-044, R-045, R-072, R-127, L-019
Status: active

## L-024 SPEC test evidence now points at removed tests and moved lines

Date: 2026-12-16
Stage: trim
Type: PROPOSAL
What: Five kind="test" evidence lines in docs/KICKOFF/SPEC.md name files or tests that no longer exist: R-006 (song-sorting.spec.js:4), R-020 (artist-autocomplete.spec.js:4), R-028 (chart-alignment.spec.js:203), R-044 (theme.spec.js:121) and R-045 (chart-display-size.spec.js:5). Two more line numbers moved: chart-alignment.spec.js:251 and :752 (now :203 and :704; SPEC lines 233, 281, 265, 508) and tagMutations.test.js:61 (now :50; SPEC line 49). Remove the five lines and refresh the moved ones, or leave the SPEC alone until close-out.
Why: The SPEC is the source of truth and editing its evidence is a SPEC change, which needs the owner (and a version bump). The SHOULD requirements themselves are unchanged and still kept (DEC-6, DEC-7).
Basis: ACTUAL
Evidence: `grep -n 'kind="test"' docs/KICKOFF/SPEC.md` lines 67, 186, 249, 388, 396; current positions from `grep -n "^test(" app/test/e2e/chart-alignment.spec.js`.
Traces: L-019, L-023
Status: accepted

## L-025 Repeated-rule tests rewritten as tables (TT-015, TT-016, TT-017)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: setlistOverrides.test.js: the seven starting-performance cases are one it.each table of six (the reset-baseline case only mapped the same rule over three entries). test_pipeline.py: nine tab-geometry tests became three parametrized tests (supported layouts map chords to lyric columns, 5 cases; paragraph tab stops change nothing, 2 cases; unsupported layouts block the load, 2 cases), and seven preflight tests became three (direct loader and CLI each reject the same 7 malformed batches, normal and dry-run; one test that two valid artifacts pass). The unsupported-layout test now also checks that validate_parser_diagnostics rejects the mixed-run-size case. The four style-chain and width tests that were already parametrized are unchanged. test_pipeline.py is 111 lines shorter and setlistOverrides.test.js 33; every earlier case is still a case.
Why: The owner approved TT-015 to TT-017 (B11: variations of one rule belong in one table). The report estimated 150 and 100 lines saved; the real saving is smaller because most of those tests were already parametrized and the rest build different fixtures.
Basis: ACTUAL
Evidence: vitest on setlistOverrides.test.js 8 passed; pytest on a scratch database 184 passed (176 before, more because parametrized cases count one each), database dropped and none left; no mutation run against the new tables.
Traces: R-053, R-083, R-084, R-085, L-023
Status: active

## L-026 Test tags renamed from v1 FR-IDs to SPEC R-IDs (TT-005, TT-007)

Date: 2026-12-16
Stage: trim
Type: CHANGE
What: Every FR-nnn and NFR-nnn tag in test titles and pytest comments (270 lines in 35 files) now names the SPEC R-ID it verifies; no assertion changed. The v1 and SPEC numbers differ, so each tag went through a mapping checked against the v1 text and the SPEC's own test evidence. v1 FR to R: 1-12 same; 13-18 to 14-19; 20-21 to 21-22; 23 same; 24-25 to 26-27; 27-31 to 28-32; 32-34 to 34-36; 36-39 to 38-41; 40 to 42; 41-42 to 43; 43 to 44; 45-46 to 46-47; 48-50 to 49-51; 52-54 to 53-55; 56-59 to 57-60; 61-62 to 62-63; 63-64 to 65-66; 66 to 68; 68 to 70; 69 to 72; 71-73 to 74-76; 74-75 to 78-79; 78 to 82; 79-82 to 85-88; 83 to 33 and 90; 84 to 90; 85 to 92; 86 to 91 and 100; 87 to 100; 89-90 to 115-116; 92 to 106; 93 to 108; 101 to 105; 102 to 112; 103 to 108; 104 to 114; 106 to 49; 107 to 90; 109 to 89; 111 to 65; 112 to 110; 114 to 100; 115 to 113; 116-122 to 95, 96, 94, 98, 99, 101, 93. NFR 9 to R-108, 10 to R-124, 11 to R-111, 12 to R-033. The pytest functions the SPEC cites as evidence take exactly the R-IDs that cite them. The contrast tests are tagged R-127 (the malformed-anchor test R-032 and R-127). In songLoading.test.js the dead makeStorage helper, five invalidationStorage options, the onDiagnostic option and the diagnostics assertion that could not fail were removed (17 lines).
Why: The owner approved TT-005 and TT-007 (B11: a test names the requirement it verifies; the v1 numbers no longer resolve in SPEC 1.1). The songLoading edit is the L-018 cleanup left over from L-017.
Basis: ACTUAL
Evidence: `grep -rE "N?FR-[0-9]{3}" app/test pipeline/tests` finds nothing; `npm run test:t11` exit 0 with 124 unit, 10 API and 44 E2E tests passed, ccm_test dropped, main counts unchanged at 122/86/0; pytest 184 passed on a scratch database that was dropped.
Traces: R-127, L-017, L-018, L-023
Status: active

## L-027 Source comments and one gap still use the v1 numbering

Date: 2026-12-16
Stage: trim
Type: PROPOSAL
What: (1) 30 lines in 5 source files (app/server/db_ext.js, app/server/migrationRunner.js, pipeline/enrich_songs.py and two others) cite v1 FR-IDs in comments; the same mapping as L-026 would convert them. (2) No SPEC requirement names Word tab normalization (the 22 tab-geometry pytest cases); they are tagged R-033 and R-090 because those were the nearest, so the SPEC may need a requirement for it. (3) app/README.md still says every test name starts with IDs "from docs/REQUIREMENTS.md".
Why: Comments in product code are outside TT-005, and the README and any SPEC change are close-out or owner work.
Basis: ACTUAL
Evidence: `grep -rEc "N?FR-[0-9]{3}" app/src app/server pipeline/*.py scripts` lists 5 files, 30 lines; `grep -n "tab" docs/KICKOFF/SPEC.md` finds no requirement on Word tab layout.
Traces: L-026
Status: accepted

## L-028 Verification gaps for MUST requirements accepted for a new session

Date: 2026-12-16
Stage: close
Type: DECISION
What: At close-out the owner accepted these gaps as open items for a new session instead of building tests in the trim: no test found for R-025, R-048, R-052, R-061, R-083, R-114 and R-123; R-024, R-110 and R-120 not built; R-049 and R-063 partly built; R-118, R-119 and R-122 manual or process only; R-080 and R-081 covered by runner checks only.
Why: Tests for unbuilt or untested behavior are build work, not trimming, and the manual items cannot be automated.
Basis: ACTUAL
Evidence: owner instruction of 2026-12-16 ("Note the gaps as open items, and we'll address them in a new session"); docs/CLOSE-OUT.md, Open items.
Traces: R-024, R-025, R-048, R-049, R-052, R-061, R-063, R-080, R-081, R-083, R-110, R-114, R-118, R-119, R-120, R-122, R-123
Status: active

## L-029 Five test tags completed and the project README brought up to date

Date: 2026-12-16
Stage: close
Type: CHANGE
What: Added R-IDs the v1 numbering had hidden: R-037 on the setlistOverrides table, R-064 on the offlineSync test for a rejected local create, R-104 on the re-import test, R-109 on the invalid-Gemini-values test (test_three_way_merge_rules already carried R-095). In README.md: the pipeline image installs requirements-test.txt, test names cite docs/KICKOFF/SPEC.md R-IDs, and the validation status shows the 2026-12-16 results (124 unit, 10 API, 44 E2E, 184 pytest) with R-IDs for the unverified items.
Why: Close-out coverage check found four MUST requirements that were tested under another tag; the README items were the doc drift in TRIM-REPORT section 4 plus the counts the trim changed.
Basis: ACTUAL
Evidence: `git diff` of the four test files and README.md; the full suite passed after the edits (T11 exit 0, pytest 184).
Traces: R-037, R-064, R-095, R-104, R-109, L-026
Status: active

## L-030 Close-out of the trim

Date: 2026-12-16
Stage: close
Type: CLOSE
What: Closed out SPEC 1.1 at tier T1. Of 60 findings, 42 were applied, 2 applied in part, 1 kept (TT-007, promoted to R-127), 1 moot, 3 declined and 11 deferred; none blocked. Source fell 353 lines and tests 1,691 (ratio 106% to 95% against a 35% cap).
Why: The owner said CLOSE OUT after the last approved batch.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; final suite T11 exit 0 (124 unit, 10 API, 44 E2E) and pytest 184 passed, scratch databases dropped, main counts unchanged at 122/86/0.
Traces: L-029
Status: superseded by L-047

## L-031 SPEC 1.1 to 1.2: drift fixed, two requirements amended, two added

Date: 2026-12-16
Stage: design
Type: PLAN_CHANGE
What: Fixed the gitignore statements and the R-125 path, refreshed test evidence after the trim, amended R-074 (late category load) and R-076 (409 on a changed definition), and added R-129 (stale editor results) and R-130 (Word tab layout). Requirements now number 130 (108 MUST, 22 SHOULD).
Why: FU-010 to FU-016 record drift and promotion candidates left open by the close-out (L-024, L-027 part 2).
Basis: ACTUAL
Evidence: commit 99fa0ab; SPEC.md change_log 1.2; owner approval "all approved" of 2026-12-16.
Traces: R-074, R-076, R-125, R-129, R-130, L-024, L-027
Status: active

## L-032 Two PROPOSALs closed and UPDATE_PLAN corrected

Date: 2026-12-16
Stage: build
Type: CHANGE
What: L-018 accepted (L-026 removed the dead arguments) and L-014 rejected (SQL is the correction path). UPDATE_PLAN.md no longer says the app renames artists.
Why: FU-001, FU-009 and FU-017 resolve open items with no code change.
Basis: ACTUAL
Evidence: commit 99fa0ab; owner approval "all approved" of 2026-12-16.
Traces: L-014, L-018
Status: active

## L-033 Test tags and new tests for the MUST gaps of L-028

Date: 2026-12-16
Stage: build
Type: CHANGE
What: Tagged R-129, R-130 (ten Word tab tests) and R-061 on existing tests, and added tests for R-123, R-080 R-081, R-083 (404 and 400), R-048 R-052 and R-025 R-061. The R-083 500 half and the R-080 503 half stay untested.
Why: FU-008 and FU-015, FU-016 and FU-024 to FU-029 close the no-test findings the owner accepted for a new session.
Basis: ACTUAL
Evidence: commit 1bd680a: T11 passed 127 unit, 13 API, 45 E2E and pytest 184; mutating the unknown-migration check failed "R-123 refuses a database that records %s", and mutating the EditView sync failure path failed its new test (commit body); owner approval "all approved" of 2026-12-16.
Traces: R-025, R-048, R-052, R-061, R-080, R-081, R-083, R-123, R-129, R-130, L-028
Status: active

## L-034 Four cleanups: Vibe-to-Feel mapping, sync-pull hook, v1 comment IDs, prod compose label

Date: 2026-12-16
Stage: build
Type: CHANGE
What: Removed the Vibe-to-Feel mapping in matchesSongTagFilters and the sync-pull test hook with its only test, converted 33 FR/NFR comment references to R-IDs, and relabeled docker-compose.prod.yml as a generic Linux host override. L-006, L-022 and L-027 are accepted; L-024 is accepted by L-031.
Why: FU-020 to FU-023 resolve four open PROPOSALs with no behavior change.
Basis: ACTUAL
Evidence: commit 3f795ab (+40/-109 over 12 files): T11 passed 126 unit, 13 API, 45 E2E, pytest 184, docker compose config parses; owner approval "all approved" of 2026-12-16.
Traces: L-006, L-022, L-024, L-027, R-062, R-126
Status: active

## L-035 SPEC 1.2 to 1.3: eight requirements built

Date: 2026-12-16
Stage: design
Type: PLAN_CHANGE
What: R-024, R-049, R-063, R-071, R-077, R-110, R-120 and R-121 leave to_build, the R-110 component is reclassed required, DC-12 was updated and evidence refs were added.
Why: The small fixes FU-030 to FU-037 built them (L-036).
Basis: ACTUAL
Evidence: commit bd93742; SPEC.md change_log 1.3; owner approval "all approved" of 2026-12-16.
Traces: R-024, R-049, R-063, R-071, R-077, R-110, R-120, R-121, L-036
Status: active

## L-036 Eight small fixes built under SPEC 1.3

Date: 2026-12-16
Stage: build
Type: CHANGE
What: Add song validates key and capo; Compose passes ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES and ENRICH_MAX_VIBES; capo and BPM ranges are enforced by the server (400) and editor; a setlist push rejected with 400 is discarded; setlist conflict notices can be dismissed; a removed primary Genre promotes the first remaining by name; requests, the pool and statements have timeouts; a new song saved online goes through the queue and a failed save keeps the editor open. Source +126, tests +198 (157%, over the 35% cap of B12).
Why: FU-030 to FU-037 close the not-built and partly-built requirements of L-028.
Basis: ACTUAL
Evidence: commit bd93742 (+343/-75 over 15 files): T11 passed 127 unit, 15 API, 48 E2E; pytest not rerun (no pipeline change; last run 184 passed); owner approval "all approved" of 2026-12-16.
Traces: R-024, R-049, R-063, R-071, R-077, R-110, R-120, R-121, L-028, L-035
Status: active

## L-037 app and pipeline READMEs reduced to pointers

Date: 2026-12-16
Stage: build
Type: CHANGE
What: app/README.md (433 lines) and pipeline/README.md (339) now point at README.md and SPEC.md. README.md gained the empty editor for a legacy song, the unchanged-source omission on save, and the loader flags --take-document, --add-held and --record-baseline, and its Project documents section matches docs/.
Why: FU-019 satisfies R-125: the root README and SPEC.md are the only authoritative documents.
Basis: ACTUAL
Evidence: commit ffc3f23; git diff --check clean, linked anchors exist; owner approval "all approved" of 2026-12-16.
Traces: R-125
Status: active

## L-038 Stale references in README.md repointed

Date: 2026-12-16
Stage: build
Type: CHANGE
What: README.md linked docs/ANDROID_SETUP.md, docs/AGENTS.md and a Stage B handoff under docs/, none of which exist there. They now cite docs/v1/ and backups/handoffs/ as local files, and the layout tree describes docs/ as it is.
Why: The references were noticed under FU-019 (FE2) and the owner asked for them to be fixed.
Basis: ACTUAL
Evidence: commit b0251e5; owner instruction of 2026-12-16 ("Let's fix FE2"); no remaining reference to the old paths.
Traces: R-125, L-037
Status: active

## L-039 A leftover queue entry may remain after the final Save of a new song

Date: 2026-12-16
Stage: build
Type: PROPOSAL
What: After the final successful Save of a new song, an unsent queue entry {entity song, local_revision 1, sent false} can remain and the cached song shows _sync.operation update. The server has one song and the redirect exists, so the likely cause is the background sync creating the song before the third Save, which queues an update through the redirect path (cache.js:223-239).
Why: The R-024 E2E asserts one server song and one local id, not an empty queue.
Basis: SPECULATIVE
Evidence: Observed during the FU-037 work; the cause is not confirmed and no reproduction exists.
Traces: R-024, L-036
Status: open

## L-040 R-018 offline export ordering test fails intermittently in fixture cleanup

Date: 2026-12-16
Stage: build
Type: PROPOSAL
What: app/test/e2e/tag-editing.spec.js:476 fails in about 3 of 10 full runs with HTTP 409 when its cleanup deletes its own song, a race with the reconnect sync. It passes alone and on rerun.
Why: Editing the test was outside FU-037 (FE2); a fix would wait for the sync before cleanup.
Basis: ACTUAL
Evidence: Observed in repeated full T11 runs during this follow-up (2026-12-16).
Traces: R-018, L-036
Status: open

## L-041 Startup migrations now run under the 30 s statement timeout

Date: 2026-12-16
Stage: build
Type: PROPOSAL
What: migrate.js takes the default pool from server/db.js, so a slow migration statement is cancelled after 30 seconds.
Why: FU-036 added statement_timeout to that pool for R-121; a long migration on a large table could fail where it passed before.
Basis: ACTUAL
Evidence: app/server/migrate.js:2 imports the db.js pool; app/server/db.js:15 sets statement_timeout 30000.
Traces: R-121, L-036
Status: open

## L-042 Line references in SPEC evidence have drifted

Date: 2026-12-16
Stage: build
Type: PROPOSAL
What: Refs into cache.js (after line 1056, off by 8 or more) and tagMutations.js (after line 50, off by 1) have moved, as have offlineSync.test.js:648 and offline-setlists.spec.js:545 for R-063. SPEC.md:1262 cites .gitignore:42 for infra/, which is at .gitignore:36.
Why: The fixes batch shifted lines; one refresh with its own version bump keeps the evidence checkable.
Basis: ACTUAL
Evidence: Comparison of SPEC.md evidence refs with the files at HEAD bd93742; `grep -n "infra/" .gitignore` returns line 36.
Traces: R-063, L-036
Status: open

## L-043 R-121 timeouts and the R-110 passthrough have no test

Date: 2026-12-16
Stage: build
Type: PROPOSAL
What: No test covers the R-121 timeouts (only node --check server/db.js ran) or the Compose passthrough of the ENRICH_* keys (docker compose config -q passed, but the rendered values were not inspected). enrich_songs.py:96-99 falls back to its defaults on an empty value.
Why: R-121 is SHOULD at T1, so no test was written; R-110 is MUST.
Basis: ACTUAL
Evidence: FU-031 and FU-036 verification in commit bd93742; no test names R-121.
Traces: R-110, R-121, L-036
Status: accepted

## L-044 Tests for the R-110 passthrough and the R-121 timeouts

Date: 2026-12-16
Stage: build
Type: CHANGE
What: Added a unit test that a request the server never answers fails with TimeoutError after about 15 s, an API test that the pool's statement timeout is 30 s and an idle client error does not throw, and an API test that `docker compose config` hands the three ENRICH_* values to the pipeline service. Added one assertion that empty (unset) Compose values fall back to the Settings defaults.
Why: L-043 found R-110 (MUST) and R-121 (SHOULD) without tests; the 5 s connect timeout of R-121 stays untested because it cannot be observed without an unreachable database.
Basis: ACTUAL
Evidence: owner instruction of 2026-12-16 ("Let's handle R-110 and R-121"); T11 passed 128 unit, 17 API, 48 E2E, and pytest passed 35 of 38 in test_enrichment.py (the 3 scratch-database tests were not run). Mutating the client timeout, the pool error handler, statement_timeout, the ENRICH_GEMINI_CAP key in docker-compose.yml and the .strip() in Settings.from_env each failed the new test for its R-ID (names in the commit body).
Traces: R-110, R-121, L-043
Status: active

## L-045 Tests for the R-080 503, R-083 500 and R-121 connect-timeout gaps

Date: 2026-12-16
Stage: build
Type: CHANGE
What: Added three API tests: /healthz answers 503 db_unavailable and /api/tags answers 500 with only "Internal error" when the pool's queries fail (the in-process app with pool.query stubbed), and the pool gives up connecting after about 5 seconds against a TCP server that never answers. No source changed.
Why: The close-out coverage check found these halves of R-080, R-083 and R-121 untested, and the owner chose to add tests instead of accepting the gaps.
Basis: ACTUAL
Evidence: owner instruction of 2026-12-16 ("lets get tests for them"); T11 passed 128 unit, 20 API, 48 E2E. Mutating the connect timeout to 9 s, the 503 to a 200 and the 500 body to the error message failed the three new tests by name ("R-121 the pool gives up connecting after about 5 seconds", "R-080 the health check answers 503 when the database does not answer", "R-083 an unexpected server error answers 500 JSON without the cause").
Traces: R-080, R-083, R-121, L-043, L-044
Status: active

## L-046 The title of R-024 contradicts its statement

Date: 2026-12-16
Stage: close
Type: PROPOSAL
What: SPEC.md titles R-024 "Online new song bypasses the queue", while its statement and the built behavior say every new song is created through the sync queue, online or offline. The title should read like its statement.
Why: FU-037 built the statement; the old title survived the SPEC 1.3 edit and misleads a reader of the requirement list.
Basis: ACTUAL
Evidence: docs/KICKOFF/SPEC.md:212-214; E2E "R-024 R-060 R-066 a new song saved online is created through the queue and one save retried after a failure creates one server song".
Traces: R-024, L-036
Status: open

## L-047 Close-out of the follow-up

Date: 2026-12-16
Stage: close
Type: CLOSE
What: Closed out Stage 6 at SPEC 1.3 and tier T1 (30 applied, 1 rejected, 0 routed to 2a, 5 deferred and 1 dropped of 37 in FOLLOWUP-PLAN.md). Source rose 44 lines since the trim close-out and tests 277 (ratio 95% to 97% against a 35% cap).
Why: The owner said CLOSE OUT after the last approved items and the three gap tests.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md and docs/followup/FOLLOWUP-PLAN.md; final suite T11 exit 0 (128 unit, 20 API, 48 E2E) and pytest 184 passed, scratch databases dropped, main counts unchanged at 122/86/0.
Traces: L-030, L-045
Status: active

## L-048 Chart text size buttons on every chart

Date: 2026-12-17
Stage: build
Type: CHANGE
What: Amended R-045 (SHOULD) and built two buttons, A- and A+, with the current size label, on every chart. At first they sat under the chart text; at the owner's request (same day) they were moved into the bottom bar with the auto-scroll controls, so they stay on screen while the chart scrolls. They step the same five device-wide sizes (0.85x to 1.15x) that Settings offers, stop at the ends, and write the same localStorage key ccm-chart-size. SPEC is now 1.4 (change-log entry added); README describes the buttons. Added stepChartSize and chartSizeLabel to app/src/lib/chartDisplay.js, a unit test file and an E2E spec.
Why: During import testing (case 1) a Suite Judy chord line 82 columns wide scrolled sideways in a desktop browser at the default size (about 81 columns fit in 736 px at 15 px monospace). Setting a smaller size in Settings fixed it, and the owner asked for the control to be at hand under each chart.
Basis: ACTUAL
Evidence: owner instructions of 2026-12-17 ("We should add something at the bottom of each chart to reduce or increase the size", "Go ahead and edit the spec, do the test and commit"); T11 passed 133 unit, 20 API, 49 E2E on the second run; mutating the clamp in stepChartSize failed "R-045 steps one size smaller or larger and stops at the ends" by name. The E2E mutation was not run. The chart-size tests were removed by the trim (TT-008 to TT-012), so R-045 had no test before this change.
Traces: R-045, L-001
Status: active

## L-049 An offline-setlists E2E test failed once in teardown with an unfinished request

Date: 2026-12-17
Stage: build
Type: PROPOSAL
What: In the first T11 run of the L-048 change, "R-070 R-071 setlist conflicts stay visible after a later unrelated push failure and reload until dismissed" (offline-setlists.spec.js:1114) failed in fixture cleanup: T10 teardown still had one unfinished POST /api/setlists/mutations after its wait budget. The same test passed in the second full run with no other change to setlist code. It looks like a second intermittent failure beside L-040. Proposed: investigate the teardown wait budget if it recurs; no change made.
Why: One failure in two runs does not show a fault in the code under test; the change touched only chart text size.
Basis: ACTUAL
Evidence: first run 47 passed, 2 failed (this test and the new size test, whose own bug was a missing re-open of the song after page.reload()); second run 49 passed.
Traces: R-070, R-071, L-040, L-048
Status: open

## L-050 Import case 1 passed: edited Lite.docx loaded into the real library

Date: 2026-12-17
Stage: build
Type: CHANGE
What: Import case 1 (R-118, DEC-19) ran against the real chords library with scripts/import-documents.sh. Preview of the original Lite.docx: 122 unchanged, 0 changes. Preview of the edited Lite.docx (125 songs) was blocked by four parser failures, all fixed in the document by the owner: Suite Judy Blues Eyes (ordered_chord_token_unresolved, C#m/E2), These Are Days (opening_metadata_conflict on original_key), Upside Down (word_tab_placement_unresolved x2, caused by a curly apostrophe U+2019 in a tab-aligned lyric line that Word AutoCorrect re-curled after the first replacement). A held rename for Mr Tambourine Man appeared when its artist was changed to a two-artist name; the owner changed it back to Byrds, which cleared it. Clean preview: 3 inserts, 6 updates, 116 unchanged, 0 held. Three applies followed (the owner re-edited charts between them): apply 1 loaded 3 new songs (Don't Know Why 857, Gravity 858, Thinking Out Loud 859) and 6 updates (Suite Judy Blues Eyes 824 with performance_key E to G, plus chart-only changes to 762, 818, 843, 845, 855); apply 2 updated charts 824 and 857; apply 3 updated chart 824. Each apply took a verified backup first (chords-20261217-144932, -163636, -174533). Gemini enrichment ran only in apply 1: 6 calls of the 1000 cap. It filled the 3 new songs and blank fields on 3 songs the document had not changed (Big Yellow Taxi 741: BPM, original key, 3 Vibes; Do It Again 759: 3 Vibes; This Land Is Your Land 836: BPM), as the merge rules allow. Applies 2 and 3 made 0 Gemini calls. After each apply the rerun preview showed 0 changes (125 unchanged). The library now holds 125 songs.
Why: R-118 requires four import cases to pass. Case 1 covers an updated version of an already loaded document and the owner's hand-check of every chart in it.
Basis: ACTUAL
Evidence: owner approvals before each apply and the Gemini calls; owner hand-check of every Lite chart on 2026-12-17 (all fine except Don't Know Why, whose chart the owner corrected in the document and reloaded in apply 2; Suite Judy Blues Eyes and Don't Know Why then confirmed good: "the 2 songs look good"); rerun previews 125 unchanged after each apply. Two findings from the check: Suite Judy and She's Always a Woman and Talkin About A Revolution have chord lines 82 columns wide, which scrolled sideways at the default chart size on a desktop browser (handled by L-048); the tablet showed an old client because the app container ran an image built 2026-10-29 (the owner rebuilt it, and the tablet now updates). The artist-field scan found no two-artist entries other than band names. Peter, Paul and Mary is spelled three ways in the library, a known quirk not caused by this import. Cases 2 to 4 are not started. The R-118 tablet and desktop hand-check is the owner's; this entry records it as reported.
Traces: R-118, R-114, R-122, L-048
Status: active

## L-051 Import case: ClassicRock.docx added beside Lite.docx (two documents)

Date: 2026-12-17
Stage: build
Type: CHANGE
What: Second import case of R-118 (two documents in the folder) ran against the real chords library with scripts/import-documents.sh. ClassicRock.docx (262 songs) was added beside the unchanged Lite.docx (125 songs). The first previews were blocked by parser failures, all fixed in the document by the owner over six previews (39, 16, 14, 4, 2, then 0 failures). Causes: en dash (U+2013) and mixed font sizes in tab-aligned lines; literal curly braces in chart text (the app uses them as its own markup); square brackets on lines that read back as section labels; an acute accent (U+00B4) used as an apostrophe in lyric lines paired with tab-aligned chord rows (the parser cannot measure a line with a non-ASCII character); a note in parentheses after a repeat count that holds a chord name; and headings the owner changed from an en dash to a hyphen with Replace All, which made 260 of 262 songs lose their key (the parser needs the en dash in a heading). Clean preview: 262 inserts, 0 updates, 125 unchanged, 0 conflicts, 0 held, 0 identity collisions. Apply took a verified backup (chords-20261217-224428), loaded 262 songs, then ran Gemini enrichment: 262 of 1000 calls, 2 songs not fully enriched. Rerun preview after the apply: 0 changes, 387 unchanged. The library now holds 387 songs.
Why: R-118 requires four import cases to pass. This case covers two documents in the folder and shows that the second document does not disturb the first.
Basis: ACTUAL
Evidence: owner approval before the apply ("run the apply"), given after I listed the artist spellings in the preview; ClassicRock.docx was unchanged between the last preview and the apply, so the load matched the preview. The artist spellings were loaded as they stood: Cars beside The Cars, U2' beside U2, George Throrogood, Golden Earing, Superetramp, three spellings of Traveling Wilburys, John Cougar Mellencamp beside John Mellencamp, and capo notes inside the artist of Cherry Bomb and Midnight Rider. Artist is identity and an import never updates it, so correcting them later means loading the corrected song as a new one and removing the old one by hand. Titles Bobby McGee* and End of the Line* carry a trailing asterisk. The owner's hand-check of the 262 ClassicRock charts is still to do; this case does not pass until it is done and any wrong chart is fixed.
Traces: R-118, R-114, L-050
Status: open

## L-052 Held-back songs and NeedsFixes.docx replace block-the-batch (SPEC 1.5)

Date: 2026-12-17
Stage: design
Type: DECISION
What: SPEC 1.5 adds R-131 (a song that fails parsing is held back and every other song loads), R-132 (held-back songs are copied verbatim into pipeline/docs/NeedsFixes.docx with a plain-text report, append-only) and R-133 (a song in NeedsFixes.docx is skipped in the document it came from, using pipeline/docs/NeedsFixes.origins.json so a retitle inside NeedsFixes.docx does not bring the original back). R-087, R-088, R-090, R-114, R-118 and R-130 were reworded to match. R-091 and R-094 still block the whole batch. The count is now 133 requirements (111 MUST, 22 SHOULD). No code is written yet. Plan: record the output of chart_parser.py for the existing documents, hold songs back in batch_parse.py after parsing (chart_parser.py output stays byte-identical, R-122), add a small module that copies a song's paragraphs verbatim from the Word XML, add pytest tests with synthetic documents, run the pytest suite and T11 on scratch databases first (R-124), then update the README and the handoff.
Why: ClassicRock.docx took six previews to clear about 40 parser failures (39, 16, 14, 4, 2, 0), and 28 more documents are waiting. The owner asked for failing songs to go into a separate document verbatim, to be fixed there and re-ingested.
Basis: ACTUAL
Evidence: owner instructions of 2026-12-17: "Can we ingest a doc, and then send all the failed songs into a new doc verbatim and I can do my corrections there? All future fails can go into that doc, and can be re-ingested after they are fixed"; "The name is right" (NeedsFixes); "on preview"; "If the song is in needfixes, then it's skipped in the original". The origins record file is my addition to the owner's rule; it is there so that fixing an artist typo inside NeedsFixes.docx cannot make the broken original copy reappear. Known edge: a song already in the library from another document that later fails in that document would collide across sources (R-094) once fixed in NeedsFixes.docx; the report names it.
Traces: R-131, R-132, R-133, R-090, R-118, R-122, L-050, L-051
Status: active

## L-053 Held-back songs and NeedsFixes.docx built (R-131 to R-133)

Date: 2026-12-17
Stage: build
Type: CHANGE
What: Built the SPEC 1.5 design. New pipeline/needs_fixes.py (standard library only) cuts a song's top-level Word elements out of document.xml as raw bytes and splices them into NeedsFixes.docx before its final section properties, creating the file from the source package when it is missing. batch_parse.py now holds back every song the loader preflight would reject, skips a song in its own document when NeedsFixes.docx has it (by folded title and artist, or by pipeline/docs/NeedsFixes.origins.json), keeps the origin document's Genre for a song loaded from NeedsFixes.docx, writes parsed_out/needs-fixes-report.txt, and exits 0. Before replacing NeedsFixes.docx it re-parses the staged file and checks that each copied song has the same chart, chart_source, key and warnings as its source; a mismatch, or an open ~$NeedsFixes.docx, stops the run with nothing written. chart_parser.py gained one optional argument that records where each song starts; its output is unchanged. The Dockerfile copies needs_fixes.py. README (new section, three reworded lines), SPEC (evidence for R-131 to R-133, R-133 now also records the Genre) and the handoff were updated. The existing test that expected a failing song in songs.json now expects it in held_back_songs.
Why: Owner request recorded in L-052.
Basis: ACTUAL
Evidence: pytest 194 passed on a scratch database (184 before, 10 new in pipeline/tests/test_needs_fixes.py), the scratch database dropped and verified absent. Mutations: replacing the origins match in the skip rule with False failed test_retitling_a_song_in_needs_fixes_does_not_bring_the_original_back (1 failed, 9 passed); making _song_problems return nothing failed 8 tests including test_a_failing_song_is_held_back_and_the_others_load. batch_parse.py was restored and its hash checked. R-122: a host parse of Lite.docx and ClassicRock.docx with the new code gave a songs.json equal to the one from the last apply, byte for byte once Windows line endings are ignored (4,702,885 bytes, 387 songs). A copy of the real ClassicRock.docx with literal braces added to two songs produced a NeedsFixes.docx of 39 KB holding both, a second run left it byte-identical, and after removing the braces the next run loaded 387 songs with the two from NeedsFixes.docx, their Genre kept. T11 was not rerun because the app is unchanged since its passing run today. Not checked: opening the generated NeedsFixes.docx in Word, and a run inside the Docker pipeline image against the real documents (the owner's next preview does that). Known edge: a song already in the library from another document that later fails there would collide across sources once fixed in NeedsFixes.docx.
Traces: R-131, R-132, R-133, R-090, R-122, R-124, L-052
Status: active

## L-054 Pre-ingestion cleanup step built (R-134)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: SPEC 1.6 adds R-134 and pipeline/cleanup.py. Before parsing, batch_parse.py cleans each document, NeedsFixes.docx included, into a working copy under parsed_out/cleaned and parses that copy; the original is never changed, and NeedsFixes.docx is copied from the cleaned text. The rules are a list of single-character edits applied across Word runs, so fonts, sizes and tabs are untouched: curly braces to brackets; curly apostrophes (U+2018, U+2019) and the acute accent (U+00B4) to a straight apostrophe; a line made only of bracketed chords loses the brackets (a chord inside a lyric line, a lone [G] and a line with any other word are left alone); an en dash to a hyphen except in a song heading; an ellipsis character (U+2026) to three spaced periods. Counts per rule and document go to report.json and the preview. R-132 and R-114 were reworded; the Dockerfile copies cleanup.py; README and the handoff describe the step.
Why: Owner request of 2026-12-18, so that the failure types met in ClassicRock.docx stop costing hand edits. Readings I chose where the request was short: "No n dash in the header" means an en dash is replaced everywhere except a song heading, because replacing the heading en dash made 260 of 262 ClassicRock songs lose their key (the parser needs it); the acute accent was added to the apostrophe rule because it blocked Mysterious Ways; "..." means the ellipsis character only, so three typed periods are left alone; "brackets with only a chord" means a line of nothing but bracketed chords and repeat marks, not a chord marker inside lyrics (158 ClassicRock paragraphs use those and they must keep their place).
Basis: ACTUAL
Evidence: pytest 202 passed on a scratch database (184 before this work, 10 for L-053, 8 new in pipeline/tests/test_cleanup.py), scratch database dropped and verified absent. Mutations: letting the en dash rule touch headings failed test_an_en_dash_becomes_a_hyphen_everywhere_but_a_song_heading; removing the lone-token guard failed test_brackets_that_mark_a_chord_inside_a_lyric_or_a_label_are_kept; cleanup.py restored and hash-checked. Run on copies of the real documents (host, no database): Lite.docx braces 2, apostrophes 168, en dashes 17, ellipses 3; ClassicRock.docx bracket-stripped lines 52, ellipses 180; a second pass makes 0 edits; no song starts failing; 43 songs differ from the last apply (36 in Lite, 7 in ClassicRock, by title and/or chart text), so the next preview will show those as updates. Not checked: a run in the Docker image against the real documents, and opening a cleaned copy in Word (it is a parse-only working copy; NeedsFixes.docx carries cleaned text).
Traces: R-134, R-132, R-114, L-052, L-053
Status: active

## L-055 Title page skipped in the cleanup step (R-134, SPEC 1.7)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: cleanup.py now drops everything before the first song heading from the working copy (skip_title_page), and cover_line() still reads the title page's first plain line as the document's Genre by asking the parser for it on the title page alone, so batch_parse.py passes it to parse_docx as cover_genre. A title page can no longer stop a parse (before, a chord-like row on it failed the whole document with pre_heading_chart_content_unresolved), and the Genre rule R-089 is unchanged. The step runs last in clean_package because it renumbers paragraphs. The report and the preview show title_page_paragraphs per document. SPEC R-134 and the README were extended.
Why: Owner request of 2026-12-18: the first page of the documents is a title page and can be skipped, which is possible because the original is never changed. I kept the Genre reading because skipping the page outright would have changed R-089 for documents whose cover names a managed Genre; say so if the title page should not name a Genre at all.
Basis: ACTUAL
Evidence: pytest 204 passed on a scratch database (202 plus 2 new), dropped and verified absent. Mutation: making skip_title_page do nothing failed test_the_title_page_is_skipped_for_parsing_but_still_names_the_genre and test_a_document_with_no_title_page_loses_nothing_and_a_second_pass_changes_nothing (the document then failed to parse); cleanup.py restored and hash-checked. Real documents: Lite.docx and ClassicRock.docx have no title page (their first paragraph is the first heading), and a host run on copies gave a songs.json byte-identical to the run before this step. Not checked: a real document with a title page, which the owner's next single documents will exercise.
Traces: R-134, R-089, R-122, L-054
Status: active

## L-056 Space-character rule, NeedsFixes title page and one report of exceptions (SPEC 1.8)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: Three changes, from the owner's requests after the first Pop.docx parse. (1) cleanup.py has a new last rule, unusual_spaces: any space character other than a plain space (Unicode category Zs, such as U+00A0, U+2005, U+205F) becomes a plain space, in headings too. (2) A new NeedsFixes.docx starts with a two-line title page (needs_fixes.TITLE_PAGE), so the title page rule never meets the first song; batch_parse.py passes no cover Genre for NeedsFixes.docx, so a song with no origin record falls back to the file name as before. (3) needs-fixes-report.txt is now the one list of what needs hand work: held-back songs with causes, then loaded songs that lack a key or artist (a held-back song is not listed twice), then any title page of more than two lines of text. The title page count in report.json and the preview is now two numbers: title_page_paragraphs (blank ones count) and title_page_text_lines. SPEC R-132 and R-134 and the README were extended; SPEC is 1.8.
Why: Pop.docx held back Come On Eileen (no-break spaces, 550 of them in the document) and Dynamite (U+2005 and U+205F); Lite and ClassicRock have none, so their output is unchanged (R-122). The owner asked whether blank paragraphs were counted in the title page (they are: Pop's title page is one line, "Pop", between 12 blank paragraphs before it and one after), asked for a title page in NeedsFixes so the first song is not skipped, and asked for one file of exceptions. The rule is wider than the three characters seen, on my judgment; say so if only those three should change. The more-than-two-lines warning is my addition, from the owner's statement that a title page is one or two lines: it reports only, and keeps the rule that drops everything before the first recognized heading. That rule can still drop a first song whose own heading the parser does not recognize, including the first song of NeedsFixes.docx after a hand edit; the warning is the guard against that.
Basis: ACTUAL
Evidence: pytest 209 passed on a scratch database (204 plus 5 new), dropped and verified absent. Mutations, each restored and hash-checked: disabling the space rule failed test_a_no_break_space_and_other_unusual_spaces_become_a_plain_space and test_cleaning_lets_a_song_that_a_no_break_space_used_to_block_load; removing TITLE_PAGE failed test_needs_fixes_starts_with_a_two_line_title_page_and_no_song_is_taken_for_it; listing held-back songs twice failed test_the_report_lists_loaded_songs_with_something_missing. Real preview of Lite, ClassicRock and Pop in Docker (nothing applied): unusual_spaces 563 in Pop.docx, title_page_paragraphs 14 with 1 line of text, Come On Eileen now loads, Dynamite is still held back (paired lyric font metrics, lines 4 to 6, so the cause was not only the characters). NeedsFixes.docx was written (12 songs) with its origins record. Not checked: NeedsFixes.docx opened in Word, and the title page rendering as a page.
Traces: R-132, R-134, R-122, L-053, L-055
Status: active

## L-057 Pop.docx headings carry the original key and the BPM, and they load into the artist

Date: 2026-12-18
Stage: test
Type: FINDING
What: The first real preview of Pop.docx (193 inserts proposed, none applied) shows artists such as "Prince F 118", "Toto B 92" and "Meghan Trainor 134". Pop headings are Title - Key, then a tab, the artist, then a tab and the original key, then a tab and the BPM; ClassicRock and Lite headings end after the artist. The parser reads everything after the first tab as the artist, so about 138 of the 205 headings (79 with key and BPM, 33 with BPM only, 26 with an original key only) get a wrong artist, which is the song's identity (R-094) and is never updated by later imports. 61 headings have only the title and key. Four more headings put the artist and key in other orders (Roar, Soul Sister, Take on Me, You Make My Dreams Come True) and are held back; four have no usable dash (Get Outta My Dreams, Man In The Mirror, Mmmbop, St Elmo's Fire) and load without a key.
Why: Found while previewing the document, as the ClassicRock artist spellings were. Applying Pop now would insert 193 songs with wrong artists, which can only be fixed by hand in the app, one song at a time.
Basis: ACTUAL
Evidence: parsed_out/Pop.json and the preview output (artist values printed in the dry run); a field count of the cleaned working copy's headings.
Traces: R-094, R-122, R-134, L-056
Status: open (needs the owner's decision: read the trailing original key and BPM in the parser, which is a SPEC amendment and must leave Lite.docx and ClassicRock.docx output byte-identical, or fix the headings by hand)

## L-058 Heading dash rule in the cleanup step (R-134, SPEC 1.9)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: cleanup.py has a new rule, heading_dash, that works only on song headings: a hyphen (or em dash) with a plain space before it and whitespace after it, followed by a field that is only a key (a note letter, optional accidental and quality, optionally a bracketed alternate key, so G or G (B) or Dm), becomes an en dash. It runs after unusual_spaces and does nothing to a heading that already has an en dash. The body rule it pairs with already existed (en_dash_outside_headings, SPEC 1.6). SPEC R-134 and the README were extended; SPEC is 1.9.
Why: Owner request after the first Soul.docx parse: "an en dash rule for the header, and one for the body". I read the body half as already done and built the header half. The parser needs the en dash between title and key, and a hyphen heading drops the key (the cause of 260 of 262 ClassicRock songs losing keys earlier). I kept it narrow: a hyphen before a name (Heatwave - Martha And The Vandellas) is the artist separator, "Hey - A Love Story" starts with a key letter, and a hyphen that follows a tab would leave the tab in the title (the parser keeps the tab character in the title), so those stay for hand editing. Say if the body half meant something else, such as em dashes or minus signs in body lines.
Basis: ACTUAL
Evidence: pytest 211 passed on a scratch database (209 plus 2 new), dropped and verified absent; two older NeedsFixes report tests had used a hyphen heading as their keyless example and were changed to a heading with no dash. Mutation: converting every hyphen whatever followed it failed test_a_hyphen_between_a_heading_title_and_its_key_becomes_an_en_dash; cleanup.py restored and hash-checked. Real documents, host run on scratch copies (no Docker): Lite.docx and ClassicRock.docx are unchanged by the rule (zero edits, songs.json identical for them), and Soul.docx gets 3 edits, giving Heard it Through the Grapvine its key (Dm, alternate Em), Stop! In the Name of Love and You Cant Hurry Love their key (G). Left for hand editing in Soul.docx: Say You, Say Me and Trying to Live My Life Without You (hyphen after a tab, and the original key ends up in their artist), and the 11 headings written Title - Artist, which load without a key. Not checked: a real Docker preview with this rule.
Traces: R-134, R-122, L-054, L-056
Status: active

## L-059 Soul.docx: three headings fixed and the first real preview (not applied)

Date: 2026-12-18
Stage: test
Type: FINDING
What: At the owner's request I fixed three Soul.docx headings in place (Say You, Say Me and Trying to Live My Life Without You, whose hyphen followed a tab so the original key ended up in the artist, and The Payback, whose artist and original key were typed with a space between them), after copying the file to pipeline/docs/Soul.bak; only word/document.xml differs from the backup. Then ran scripts/import-documents.sh as a preview of Lite, ClassicRock and Soul. Result: 588 songs, 581 to load, 7 held back (Cold Sweat, Funkytown, Shining Star and That's The Way I Like It do not round-trip, Get Ready and Love Train have mixed font sizes in tabbed lines, Reach Out, I'll Be There has slash chords in its heading); 194 proposed inserts (all Soul), 42 updates to Lite and ClassicRock songs from the cleanup, 344 unchanged, 1 conflict kept as the library has it, 0 blocking collisions. NeedsFixes.docx (7 songs) and its origins record were written. The 194 inserts have artists with no key or contamination except: Ooh Child, whose artist reads "/ G Five Stairsteps" (heading key E / G); 9 songs written Title - Artist with no key; Everyday People, which loads as raw lines only; and artist spellings that differ (Huey Piano Smith and Huey with curly double quotes, Earth Wind and Fire, Dr John and Dr. John, Wilson Picket and Pickett, and several the/and/& variants).
Why: Artist is the song's identity and is never updated by a later import, so the remaining oddities are cheaper to fix in Soul.docx before the apply than in the app after. Nothing was applied, enriched or backed up.
Basis: ACTUAL
Evidence: preview exit status 0; parsed_out/report.json, needs-fixes-report.txt and the preview output; Soul.bak against Soul.docx compared member by member. Not checked: Soul.docx and NeedsFixes.docx opened in Word, and the 7 held-back songs' causes beyond the report.
Traces: R-131, R-132, R-134, R-094, L-056, L-058
Status: open (awaiting the owner's fixes to Soul.docx, then the apply decision)

## L-060 Songs with no key or a faulty artist are held back; Everyday People diagnosed (SPEC 1.10)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: batch_parse.py now holds a song back (R-131) when its heading gives no key (heading_key_missing) or its artist does not begin with a letter, a digit or a quote (heading_artist_does_not_start_like_a_name). Held songs go to NeedsFixes.docx like any other and stay held until the heading is fixed there. In Soul.docx this adds Ooh Child and the 9 Title - Artist songs to the 7 already held back. SPEC R-131 and the README were extended; SPEC is 1.10.
Why: Owner decisions on the Soul preview: "Ooh Child gets a skip. No keys get a skip too." The artist test is my way to hold Ooh Child without naming it, and a general rule is a wider net than one title; say so if you would rather skip only that song. I did not change what happens to a song with no artist (R-091 still blocks the batch).
Basis: ACTUAL
Evidence: pytest 212 passed on a scratch database (211, one report test rewritten, one new). Mutation: removing the heading checks failed test_a_song_with_no_key_or_a_faulty_artist_is_held_back_until_it_is_fixed; batch_parse.py restored and hash-checked. Not run: a Docker preview after this change, so NeedsFixes.docx still holds only the 7 songs from the earlier preview.
Traces: R-131, R-132, R-091, L-059
Status: active

## L-061 Everyday People: leading bracket chords read as section labels (open, owner decision needed)

Date: 2026-12-18
Stage: test
Type: FINDING
What: Everyday People loads as 35 raw lines in 35 sections named G because 35 of its lines begin with a bracketed chord, as in [G]word. The parser treats a bracket at the start of a line as a section label (_BRACKET_SECTION_RE), and its inline chord notation is the curly-brace form {G}word (README, chart_parser.parse_inline_brace_line). The same thing already happened to songs in the library: American Girl, Bad Moon Rising, Magic, Shooting Star, Surrender and You Might Think from ClassicRock (sections named after chords, lines stored as raw text), plus Shake Your Tailfeather and Sitting On The Dock Of The Bay in Soul. A trial on scratch copies, not committed, turned every bracketed chord in a line that has words into a brace chord: Everyday People, Shake Your Tailfeather and Sitting On The Dock then parse as lyric lines with real chords and no problems, Lite is untouched, and 7 ClassicRock and 5 Soul songs change; but Magic, Shooting Star and You Might Think (all already in the library) then fail with ordinary_text_roundtrip_mismatch and would be held back.
Why: This matches the owner's guess that the chords need their brackets fixed to become inline chords. It also reverses part of the 1.6 rule that turned braces into brackets (that rule was made because braces had caused round-trip mismatches in ClassicRock), so it was not built.
Basis: ACTUAL
Evidence: scratch-copy parses on the host with a throwaway rule; songs.json section labels across the three documents.
Traces: R-134, R-131, L-054
Status: open (owner decision: fix the Everyday People lines by hand, add a cleanup rule for it, or leave the songs as raw lines)

## L-062 Inline chord braces survive the cleanup; Everyday People loads with its chords (SPEC 1.11)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: The braces_to_brackets rule (SPEC 1.6) now keeps a brace that holds a chord, as in {G}word, in a paragraph that has words of its own, and still converts every other brace, including a row of braced chords (which the bracket rule then tidies). Separately, the artist test added in 1.10 (L-060) now accepts an artist that begins with an opening bracket. SPEC R-134 and R-131, and the README, were updated; SPEC is 1.11.
Why: The owner rewrote Everyday People's chords as {G}word after L-061, and the cleanup turned them back into [G]word (245 braces converted instead of 44), so the song stayed 35 raw lines. My earlier advice to fix it by hand with braces was wrong while that rule stood. This closes the question L-061 left open (the owner had already chosen to write the chords with braces). The artist change is a regression fix: the first version of the test would have held back Cherry Bomb and Midnight Rider, which are already in the library with a capo note in the artist.
Basis: ACTUAL
Evidence: pytest 215 passed on a scratch database, dropped and verified absent (212 plus 3 new). Mutation: making the brace rule keep nothing failed test_the_braces_of_an_inline_chord_in_a_lyric_line_are_kept and test_a_song_written_with_inline_chord_braces_loads_with_its_chords; cleanup.py restored and hash-checked. Host run on scratch copies against the songs.json of the last real preview: the only song that changed is Everyday People (35 raw lines to 34 lyric lines with 99 chords), the 10 songs held back by L-060 are gone from the load, nothing else changed, and Cherry Bomb and Midnight Rider still load. Lite.docx's one brace pair is not a change in any song. Not run: a Docker preview with this code.
Traces: R-134, R-131, L-054, L-060, L-061
Status: active

## L-063 Pop.docx headings normalised to match the other documents

Date: 2026-12-18
Stage: build
Type: CHANGE
What: At the owner's request I edited the headings of pipeline/docs/Pop.docx (the owner's original is kept as pipeline/docs/Pop.bak; only word/document.xml differs). 110 headings lost their trailing BPM field. 11 odd headings were rewritten to the form Title - Key [(Alt)], tab, Artist, optional tab and original key (en dash): Get Outta My Dreams, Lips are Moving, St Elmo's Fire, Who Knew, Man In The Mirror, Mmmbop, Moves Like Jagger (Am(Bm) became Am (Bm)), Poker Face, Roar (artist and key were swapped), and two with the artist in the title field. The original key stays as the third field, as in ClassicRock and Soul. Tabs are untouched elsewhere because the tab runs line the columns up on the page.
Why: L-057 found that the BPM field made the parser read the original key and BPM into the artist. After the edit no Pop artist carries a key or number.
Basis: ACTUAL
Evidence: scratch-copy parse on the host of Lite, ClassicRock, Soul and the edited Pop together: Pop 205 songs, 196 to load, 9 held back (was 12), no blocking collision, no artist with a key or BPM in it, 110 plain BPM removals plus 11 rewrites (121 of 215 Heading1 paragraphs changed; the other 11 are blank).
Traces: R-134, R-131, L-057
Status: open (two guesses and one song need the owner: Soul Sister was Title - Train (E) and Take on Me was Title - Reel Big Fish (G), both read as artist plus key; You Make My Dreams Come True keeps its (G) Capo 4 key field and is held back; the possible duplicates Hey Soul Sister / Soul Sister and Baby One More Time / Hit Me Baby One More Time; the artist typos Sabrina Carpetner and Clean Bandits)

## L-064 Real preview of Lite, ClassicRock, Soul and Pop: blocked by three Pop duplicates

Date: 2026-12-18
Stage: test
Type: TEST
What: Ran scripts/import-documents.sh without --apply on the four documents. The dry run reports blocked: Pop's Born to Run (ClassicRock has it), I'm The Only One (ClassicRock) and I'm Yours (Lite) are cross_source_input_collision, so R-094 stops the whole batch. Nothing was written to the library. NeedsFixes.docx now holds 26 songs (7 earlier Soul songs, 10 more Soul songs from the new hold-back rules, 9 Pop songs).
Why: The owner approved the preview after the Pop heading fix (L-063).
Basis: ACTUAL
Evidence: 376 proposed inserts, 42 updates, 344 unchanged, 1 conflict kept as the library has it, 0 blocking identity collisions, 3 parser/validation failures (the three collisions). Same 42 updates and 387 unresolved categories as the Soul-only preview (L-059 to L-062). Everyday People was not in the update list.
Traces: R-094, R-131, R-132, L-063
Status: open (owner decision: remove the three songs from Pop, or from the other document; then preview again)

## L-065 Second real preview of the four documents: clean

Date: 2026-12-18
Stage: test
Type: TEST
What: After the owner removed Born to Run, I'm The Only One, I'm Yours and Baby One More Time from Pop.docx and corrected the Manchild artist (Carpetner to Carpenter), scripts/import-documents.sh ran again without --apply. The dry run is a normal preview. Nothing was written to the library.
Why: Follow-up to L-064.
Basis: ACTUAL
Evidence: 789 songs parsed, 763 to load, 26 held back and all 26 already in NeedsFixes.docx. 376 proposed inserts, 42 updates, 344 unchanged, 1 conflict kept as the library has it, 0 renames held, 0 missing, 0 blocking collisions, 0 parser/validation failures, 387 unresolved categories (the existing songs, as in L-059). Pop loads 192 songs.
Traces: R-094, R-131, L-063, L-064
Status: closed

## L-066 Applied: Pop and Soul loaded with ClassicRock and Lite (R-118 four-document case)

Date: 2026-12-18
Stage: operate
Type: CHANGE
What: Ran scripts/import-documents.sh --apply with the owner's approval (tablets synced, Gemini enrichment approved). It backed up the database to backups/chords-20261218-135752.dump, loaded the batch (LOAD committed) and enriched the changed songs. The library now holds 763 songs: ClassicRock 262, Lite 125, Pop 192, Soul 184. The 26 held-back songs (Pop 9, Soul 17) stay in pipeline/docs/NeedsFixes.docx and load on a later import once they parse.
Why: The preview in L-065 was clean and the owner said yes to the apply.
Basis: ACTUAL
Evidence: 376 inserts and 42 updates, as previewed. Enrichment: 378 songs changed (the 376 inserts plus Rock This Town and Stray Cat Strut), 385 already complete, 378 Gemini calls of 1000, 11 songs with genres left empty because Gemini gave no usable labels (report parsed_out/enrichment-report-20261218-190418.txt). Read-only queries on chords: 763 songs, none without a performance key, no artist carrying a key or BPM, Everyday People G / original C / 105 BPM / 1968, Manchild by Sabrina Carpenter.
Traces: R-118, R-094, R-131, L-051, L-063 to L-065
Status: open (11 songs have no genres; the owner's hand-check of ClassicRock, Soul and Pop charts is not done; NeedsFixes songs wait for hand fixes)

## L-067 Collision check of AltPunk, British and HardRock before their first import

Date: 2026-12-18
Stage: test
Type: TEST
What: The owner added AltPunk.docx, British.docx and HardRock.docx. I parsed all eight documents on scratch copies (host, no Docker, no database writes) and compared the new songs, with the library read-only, using the loader's own match_key. Results: 479 new songs parsed (AltPunk 154, British 213, HardRock 143 before hold-back), 31 of them held back (AltPunk 10, British 12, HardRock 9), 477 to load after two blank-artist songs. One identity collision with a loaded song: HardRock's Shooting Star by Bad Company is also in ClassicRock (same heading, key A). Two songs load with no artist and would stop the whole batch under R-091: AltPunk's Gold On The Ceiling (key G) and The Middle (key A) have no artist field; the hold-back rules do not catch a blank artist. No collision between the three new documents. Artist spelling variants inside the new documents: The Cure / Cure and R.E.M. / REM and The Clash / Clash (AltPunk), The Kinks / Kinks and The Police / Police (British); artist is never updated after an import, so these would load as two artists each.
Why: The owner asked for a collision check before adding more files.
Basis: ACTUAL
Evidence: scratch parse of all eight documents; scripts/collide.py-style comparison in the scratchpad; library.tsv export (763 songs).
Traces: R-091, R-094, R-131, R-118
Status: open (owner decision on the Shooting Star duplicate, the two blank artists and the five spelling pairs; proposal: hold back a song with a blank artist or title like the other loader-blocking problems)

## L-068 Hold back a blank artist or title and a duplicate song (SPEC 1.12)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: batch_parse.py now holds back a song with no artist (heading_artist_missing) or no title (heading_title_missing), copied to NeedsFixes.docx like the other heading faults, and a duplicate song: the same folded title and artist as a song the library holds from another document, or an earlier copy in the same run (duplicate_song, naming the other copy). A duplicate is copied to NeedsFixes.docx with DELETE DUPLICATE: in front of its title, so the owner sees it is to be deleted (the owner asked for a mark in the heading). The marked copy stays held back there (delete_this_duplicate) and never loads; deleting it from NeedsFixes.docx settles it, because the origins record keeps the copy in its own document skipped. run() takes the library as an optional map; main() reads it from the database (read-only) when DATABASE_URL is set and prints a note when it cannot, so the copy in a new document is the one held back whatever the sort order of the documents (British sorts before ClassicRock, for one). The loader is unchanged and still blocks on a collision it finds itself.
Why: L-067 found two AltPunk songs with no artist that the hold-back rules missed, and the owner asked for the blank-artist and duplicate hold-backs and for a mark in the heading of a duplicate.
Basis: ACTUAL
Evidence: pytest 219 passed on a scratch database, dropped and verified absent (215 plus 4 new). Mutations, each restored and hash-checked: returning no duplicate from _duplicate_of failed test_a_duplicate_song_is_copied_to_needs_fixes_marked_for_deletion, test_a_song_twice_in_one_document_loads_once and test_a_song_already_in_the_library_from_another_document_is_the_one_held_back; not marking the copy failed the same three; turning off the delete_this_duplicate rule failed test_a_duplicate_song_is_copied_to_needs_fixes_marked_for_deletion; turning off the blank-artist check failed test_a_song_with_no_artist_is_held_back_until_it_has_one. Scratch parse of all eight documents with the library: 1239 to load, 59 held back, no duplicate left (the owner removed Shooting Star from HardRock), and the two AltPunk songs and four others without an artist held back.
Traces: R-131, R-091, R-094, L-067
Status: active (the real preview has not run since; the five artist spelling pairs are still open)

## L-069 Real preview of AltPunk, British and HardRock with the other four documents

Date: 2026-12-18
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply on the seven documents plus NeedsFixes.docx. The preview exits 0 (a normal preview, not blocked); nothing was written to the library. The library was consulted for duplicates (no note printed) and no duplicate was found. 59 songs are held back and all 59 are in NeedsFixes.docx: the 26 earlier ones, AltPunk 12, British 12, HardRock 9. The blank-artist songs are among them.
Why: The owner approved the preview after the hold-back change (L-068).
Basis: ACTUAL
Evidence: 1298 songs parsed, 1239 to load; 476 proposed inserts, 0 updates, 760 unchanged, 1 conflict kept as the library has it, 2 held back as possible renames, 2 library songs missing from the document, 0 blocking collisions, 0 parser/validation failures. The two renames are Cherry Bomb and Midnight Rider in ClassicRock.docx: the parser reads the capo note in the heading into the artist ("(Capo 4) John Mellencamp", "(G) Capo 5 Allman Brothers"), while the library songs (ids 900 and 1002) now carry the clean artists John Mellencamp and Allman Brothers, edited in the app at 2026-12-19 00:20 UTC. They are held, not inserted, so an apply is safe, but they would stay held on every run. The five artist spelling pairs are still in the documents.
Traces: R-118, R-094, R-131, L-066 to L-068
Status: open (owner decision on the capo note in the artist, and on the five spelling pairs, before an apply)

## L-070 A capo note in a heading is dropped from the artist (SPEC 1.13)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: parse_title in chart_parser.py now removes a leading capo note ("(Capo 4)", "(G) Capo 5", "Capo 2") from each heading field after the key, so it is no longer part of the artist. The note is not stored: the capo number still comes only from the key pair or the opening metadata, so no capo or alternate key changes in the library. Cherry Bomb and Midnight Rider (ClassicRock) now give John Mellencamp and Allman Brothers, which match the two library songs the owner corrected in the app, so they are no longer held as possible renames. Baby I Love Your Way (British) gives Peter Frampton. test_an_artist_that_starts_with_a_capo_note_in_brackets_is_not_held_back now expects the clean artist. The owner will reconcile artist names at the very end with SQL, so the five spelling pairs wait.
Why: L-069 and the owner's decision to drop the capo note from the artist.
Basis: ACTUAL
Evidence: pytest 220 passed on a scratch database, dropped and verified absent (219 plus the new test_a_capo_note_in_the_heading_is_not_part_of_the_artist). Mutation: leaving the note in the artist failed test_a_capo_note_in_the_heading_is_not_part_of_the_artist and test_an_artist_that_starts_with_a_capo_note_in_brackets_is_not_held_back; file restored and hash-checked. A scratch parse of all documents against the last real preview songs.json: 1239 to load both times and exactly three artists changed (the three named above). Cherry Bomb's heading says Capo 4 but the library has capo 0 for it; that is not touched.
Traces: R-087, R-094, R-131, L-069
Status: active (the real preview has not run since; Cherry Bomb capo in the library is 0)

## L-071 Jump strip beside the song list (SPEC 1.14)

Date: 2026-12-18
Stage: build
Type: CHANGE
What: The Songs list has a strip at its right edge for jumping to the songs under a letter, as the owner asked ("add an alphabet to the scroller on the song list so you can jump to the title/artist/etc that the list is sorted on"). It shows # and A to Z for the Title, Artist, Genre and Vibe sorts (reversed when descending, ? last for songs with no value), decades for Era and months for Date added, in list order. Tap or drag jumps the list so the first song under the entry is at the top; an empty letter is dimmed and goes to the next letter with songs. It shows from 20 songs (a new number, not in the earlier docs; the owner may change it), is hidden while the tag panel is open and below 480 pixels of screen height, and the rows leave room for it. New files: app/src/lib/songIndex.js (entries and jump target), app/src/components/SongIndexRail.jsx; HomeView.jsx, songSort.js (sortValue exported) and index.css changed. Offline behaviour is unchanged because the strip is built from the cached, sorted list. R-006 extended, not a new requirement.
Why: Owner request.
Basis: ACTUAL
Evidence: unit tests test/unit/songIndex.test.js (5, all invented titles): letters with # first, accent and punctuation handling, descending order with ? last, jump from an empty letter in both directions, era and month entries. Mutations, restored and hash-checked: making every title start with # failed 3 tests (R-006 gives a title list one entry per letter..., R-006 follows the list order when it is descending..., R-006 jumps from a letter with no songs...); removing the forward search in jumpTarget failed R-006 jumps from a letter with no songs to the next letter that has some. E2E test/e2e/song-index.spec.js (22 invented songs): the letter E puts Echo at the top of the list, W is dimmed, H puts Hotel at the top, the rows leave room for the strip, and switching to Date added replaces the letters. Guarded run npm run test:t11: second run 138 unit, API tests, and 50 E2E passed, ccm_test dropped and verified, main stats unchanged (763 songs / 86 tags / 0 setlists). The first run passed 49 of 50: original-key.spec.js timed out clicking the Songs tab ("element was detached from the DOM"); it passed in the second run and does not touch the list strip, so I count it as a timing flake, not caused by this change, but it was not investigated further. Not tested on a physical tablet: dragging along the strip on a touch screen is untested (the E2E uses a mouse click), as is the look on a phone.
Traces: R-006, L-070
Status: active (touch drag and appearance need a look on a real device)

## L-072 Real preview after the capo-note change: clean

Date: 2026-12-18
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply on the seven documents plus NeedsFixes.docx after L-070. The preview exits 0 and nothing was written to the library. The two possible renames and the two missing library songs of L-069 are gone: Cherry Bomb and Midnight Rider now match library songs 900 and 1002.
Why: The owner approved the preview to confirm L-070.
Basis: ACTUAL
Evidence: 1298 songs parsed, 1239 to load, 59 held back and all 59 already in NeedsFixes.docx (skipped in their own documents); 476 proposed inserts, 0 updates, 762 unchanged, 1 conflict kept as the library has it, 0 held as renames, 0 missing from the document, 0 blocking collisions, 0 parser/validation failures, 529 unresolved categories (the existing songs without a genre label; 527 before, plus the two matched songs).
Traces: R-118, R-094, L-069, L-070
Status: closed (an apply still needs the owner's go-ahead, synced tablets and Gemini approval; the five artist spelling pairs are left to SQL reconciliation at the end)

## L-073 Applied: AltPunk, British and HardRock loaded (seven documents, 1239 songs)

Date: 2026-12-18
Stage: operate
Type: CHANGE
What: scripts/import-documents.sh --apply with the owner's approval (the owner said yes to the apply, to the backup and to the Gemini enrichment of the new songs; tablets were to be synced). Backup: backups/chords-20261218-211242.dump. LOAD committed. The library now holds 1239 songs: AltPunk 142, British 201, ClassicRock 262, HardRock 133, Lite 125, Pop 192, Soul 184. The 59 held-back songs stay in NeedsFixes.docx.
Why: The preview of L-072 was clean.
Basis: ACTUAL
Evidence: 476 inserts, 0 updates as previewed. Enrichment: 1239 songs in scope, 752 already complete, 484 changed (the 476 new songs and 8 older songs that had no genres), 3 not fully enriched, 487 Gemini calls of the 1000-call run cap (the report is parsed_out/enrichment-report-20261219-022118.txt). Genres are still empty for Bad Romance, Call Me Maybe and Poker Face (Gemini gave no usable labels). Read-only queries on chords: 1239 songs, none without a performance key, no artist containing a capo note.
Traces: R-118, L-066, L-070, L-072
Status: open (3 songs without genres; the owner's hand-check of the new charts; NeedsFixes songs; artist name reconciliation by SQL at the very end; tablets to sync)

## L-074 App image rebuilt with the song list jump strip

Date: 2026-12-18
Stage: operate
Type: CHANGE
What: With the owner's go-ahead, ran docker compose up --build -d app in app/. Only the app container was recreated; the db container and the pgdata volume were untouched.
Why: The jump strip (L-071) is client code, so it reaches the running app only through a rebuilt image.
Basis: ACTUAL
Evidence: app-app-1 healthy after 20 seconds, /healthz ok, /api/stats 1239 songs / 86 tags / 0 setlists, and the served bundle contains the strip's label "Jump in the song list". Tablets pick up the new client when they next load the app online (the service worker updates it); the strip was not looked at on a device.
Traces: R-006, L-071, L-073
Status: closed

## L-075 Collision check of Blues, Celtic, Country, DeadSet and ReggaeSka before their first import

Date: 2026-12-18
Stage: test
Type: TEST
What: The owner added five documents (Blues.docx converted from Blues.doc by the owner, Celtic, Country, DeadSet, ReggaeSka). I parsed all thirteen documents with the real batch_parse.run on scratch copies (host Python, no Docker, no database, nothing written under pipeline/docs; NeedsFixes.docx and its origins file are unchanged). The library was taken from the per-document JSON of the last apply (the 1239 songs of L-073), not queried, so an edit made in the app since then would not show; the real preview reads the library itself. Results: 394 new songs to load (Blues 83, Celtic 28, Country 130, DeadSet 98, ReggaeSka 55) and 51 held back (Blues 12, Celtic 13, Country 15, DeadSet 7, ReggaeSka 4). No identity collision between the new songs or with the library: the five duplicates are held back with DELETE DUPLICATE (DeadSet's Big River and Mama Tried also in Country, Big Boss Man also in Blues, Iko Iko already in the library from Soul; Country's The Gambler twice in its own document). Five songs from NeedsFixes.docx, which the owner edited at 23:00, load as new songs (Funkytown, Reach Out I'll Be There, That's The Way I Like It, Dynamite, Purple Rain). Findings: (1) in a scratch run the NeedsFixes copy check refuses two Blues songs, Howlin For My Darling and You Belong to Me: the copy appended to NeedsFixes.docx parses with a space where the source has a chord letter in a tab-aligned line (a chart_source difference), so run() returns 1 and nothing is written; the same would stop a real preview. The other 10 Blues copies and all held-back songs of the other new documents copy identically. (2) Two Country songs load with a trailing capo note in the artist (Alcohol: "Brad Paisley Capo 2"; Suds in the Bucket: "Sara Evans   Capo 3"); the L-070 rule drops only a leading capo note. (3) ReggaeSka's Your Love has the artist "(Reggae) The Outfield". (4) Celtic has The Pogues and Pogues as two artist spellings.
Why: The owner asked for the next batch of documents; step 2 of the batch cycle.
Basis: ACTUAL
Evidence: scratchpad collide.py, collide2.py (copy check bypassed on the scratch copy only, to finish the run), diag.py and artists.py: 13 documents processed, 0 failed, 1638 songs to load in all (1239 + 394 + 5), 105 held back (59 earlier, 51 new, minus 5 now loading), 0 new-vs-new and 0 new-vs-library collisions. Nothing was changed in the repository (git status clean).
Traces: R-118, R-131, R-132, R-091, R-094
Status: open (owner decisions: the two Blues copies, the two trailing capo notes, the Reggae prefix, the Pogues pair; then the real preview, which needs a yes)

## L-076 Collision check repeated after the owner's fixes, without Blues

Date: 2026-12-18
Stage: test
Type: TEST
What: The owner set Blues aside for now (too many of its songs would go to NeedsFixes.docx), fixed the two trailing capo notes in Country.docx and the "(Reggae)" prefix in ReggaeSka.docx, and left the Pogues/The Pogues pair for the SQL reconciliation at the end. I repeated the L-075 check on scratch copies (host Python, no Docker, no database, nothing written under pipeline/docs) with Blues.docx left out of the scratch copy, because it was still in the folder; the owner will remove it. The NeedsFixes copy check now passes with no bypass, since the two Blues songs it refused are no longer in the run (the cause itself is not fixed; see L-075). Results: 12 documents processed, 0 failed; 312 new songs to load (Celtic 28, Country 130, DeadSet 99, ReggaeSka 55) and 38 held back (Celtic 13, Country 15, DeadSet 6, ReggaeSka 4); the five NeedsFixes.docx songs of L-075 still load, so 317 inserts are expected in a real preview (1556 songs to load, 1239 already in the library). No identity collision between new songs or with the library. No artist with a capo note or genre prefix is left; the only remaining spelling pair is The Pogues / Pogues. Big Boss Man (Jimmy Reed) now loads from DeadSet because its other copy was in Blues; if Blues is added later it will be the held duplicate there, or this one must go. The 6 held-back DeadSet songs include 3 duplicates (Big River and Mama Tried also in Country, Iko Iko in the library from Soul) marked DELETE DUPLICATE. A real preview will append the 38 held-back songs to NeedsFixes.docx and record them in NeedsFixes.origins.json.
Why: The owner's decisions on the L-075 findings.
Basis: ACTUAL
Evidence: scratchpad collide.py (EXCLUDE=Blues.docx) and artists.py: run() returned 0, 1556 to load, 92 held back (54 still in NeedsFixes.docx, 38 new), 0 new-vs-new and 0 new-vs-library collisions, 0 warnings among the new songs, every new song has a key. Library taken from the last apply's per-document JSON, not queried.
Traces: R-118, R-131, R-132, R-094, L-075
Status: open (Blues.docx has since left the folder; the real preview needs a yes)

## L-077 Real preview of Celtic, Country, DeadSet and ReggaeSka with the seven loaded documents

Date: 2026-12-18
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply on the eleven documents plus NeedsFixes.docx, with the owner's approval (Docker build of the pipeline image, parse, dry-run of the loader). The preview exits 0 and nothing was written to the library. The library was consulted for duplicates (no note printed). The run appended the 38 newly held-back songs to pipeline/docs/NeedsFixes.docx (123076 to 167100 bytes) and recorded them in NeedsFixes.origins.json (11054 to 18050 bytes), as designed; no source document was changed. Blues.docx was set aside by the owner and is not in the run. The five songs the owner fixed in NeedsFixes.docx (Funkytown, Reach Out I'll Be There, That's The Way I Like It, Dynamite, Purple Rain) load as inserts from NeedsFixes.docx.
Why: The owner approved the preview after the collision checks of L-075 and L-076.
Basis: ACTUAL
Evidence: 1648 songs parsed, 1556 to load, 92 held back (54 still failing in NeedsFixes.docx, 38 new: Celtic 13, Country 15, DeadSet 6, ReggaeSka 4) and 59 skipped in their own documents because NeedsFixes.docx has them; 317 proposed inserts (Celtic 28, Country 130, DeadSet 99, ReggaeSka 55, NeedsFixes 5), 0 updates, 1238 unchanged, 1 conflict kept as the library has it, 0 held as renames, 0 library songs missing from the document, 0 blocking identity collisions, 0 parser/validation failures, 0 documents failed. 629 unresolved categories: the genre labels ClassicRock 262, AltPunk 142 and Lite 125 (the 529 of L-072), DeadSet 99 and NeedsFixes 1 (Reach Out I'll Be There, which has no genre of its own); the new songs get their genres from enrichment, as the earlier documents did.
Traces: R-118, R-131, R-132, L-075, L-076
Status: open (an apply needs the owner's go-ahead, synced tablets, and approval of the backup, the load and the Gemini enrichment; the Pogues/The Pogues pair and Blues remain open)

## L-078 Fixes for the body problems left in NeedsFixes.docx, tested on scratch copies

Date: 2026-12-18
Stage: test
Type: TEST
What: After the owner's fixes to Country.docx, DeadSet.docx, ReggaeSka.docx and NeedsFixes.docx (23:27 to 23:41), a scratch parse (host Python, no Docker, no database; Blues left out) loads 1589 songs (33 more than in L-077) and holds back 53, all in NeedsFixes.docx. 12 of them lack a key, an artist or a clean artist in the heading (the owner's job); one, Something to Talk About (Bonnie Raitt), is now a duplicate of the library song from ClassicRock.docx and is to be deleted from NeedsFixes.docx. The other 40 fail in the body, and for each I tested a fix on a scratch copy of the cleaned working file and re-parsed it. 26 are text edits that make the song parse with no warning: an intro or note line with words, doubled hyphens or bars (Cold Sweat, Shining Star, I Got a Feeling, Every Morning, Semi Charmed Life, Love Walks In, Spirit of the Radio, Roll With It, My Own Worst Enemy); a bracket or parenthesis around chords in a chord line (Fool In The Rain, Help, True Colors, It Don't Come Easy, Misunderstanding, Janies Got a Gun, Be My Baby Tonight, On The Road Again, Stagger Lee, When I'm 64); a chord token the parser cannot read, such as two chords run together or an unknown chord (Footloose, Steal My Kisses, U + Ur Hand, Crazy Little Thing Called Love, I Got My Mind Set On You, Rock N Roll Ain't Noise Pollution, Fly By Night). Semi Charmed Life also has "Outro:Verse 2", which the plain-text re-read takes as a new section named Verse 2. 7 are paragraph indentation on a chord line and its lyric line (Rio, Good, Liar, Under The Bridge, Pinball Wizard, Be My Lover, Smokin in the Boy's Room): removing the indent clears each. 6 are mixed font sizes: for Love Train, Foolish Heart and No Woman No Cry one uniform size in the song's lines clears it; for Learn to Fly, Shout it Out Loud and Blame It On Your Heart the cause is the BB: line under the title, where one uniform size clears it. Get Ready (mixed sizes in 6 tabbed chord lines, no explicit sizes found in the file) has no tested fix. Nothing under pipeline/docs was changed.
Why: The owner asked for help with the fixes outside the heading.
Basis: ACTUAL
Evidence: scratchpad collide.py (EXCLUDE=Blues.docx), diag3.py, batchfix.py and fmtfix.py on the cleaned working copy of NeedsFixes.docx; each tested song re-parsed with 0 warnings after its edit. Text edits were made at paragraph level in a copy, so run formatting there differs from an edit made in Word; the real edit has to be made in Word and re-checked by the preview.
Traces: R-118, R-131, R-132, L-077
Status: open (the owner applies the fixes in NeedsFixes.docx, then a preview; Get Ready has no known fix; the NeedsFixes copy check for Blues is still open)

## L-079 Bracket, chord-token and font-size fixes applied to NeedsFixes.docx

Date: 2026-12-18
Stage: operate
Type: CHANGE
What: At the owner's request I applied the tested fixes of L-078 groups "brackets and parentheses around chords", "chords the parser cannot read" and "mixed font sizes" to pipeline/docs/NeedsFixes.docx. Before writing, I confirmed that no ~$NeedsFixes.docx lock file existed and that the file was unchanged since 23:41, and kept the original as pipeline/docs/NeedsFixes.bak (same SHA-256 prefix db17695e0a5c). The edits were made in word/document.xml only, inside the existing runs so run formatting is kept, and each one had to match the same number of times in the real file as in the tested copy before anything was written (26 checks, all matched). Text: Fool In The Rain, Help, True Colors, It Don't Come Easy, Misunderstanding, Janies Got a Gun, Be My Baby Tonight, On The Road Again (2 edits), Stagger Lee (the Bb A Ab group on 2 lines), When I'm 64, Footloose (2 lines), Steal My Kisses, U + Ur Hand, Crazy Little Thing Called Love, I Got My Mind Set On You (6 chords), Rock N Roll Ain't Noise Pollution, Fly By Night (D/F#/Di to D/F# D and /Gi to /G, a guess that the i is a typo). Sizes: Love Train (10 paragraphs to one size), Foolish Heart (4), No Woman No Cry (21), and the BB: line of Learn to Fly, Shout it Out Loud and Blame It On Your Heart (explicit sizes removed). Not done yet: the intro and note lines (9 songs), the indentation fixes (7 songs), Get Ready (no tested fix), and the heading faults and the duplicate (the owner's).
Why: The owner asked for these groups to be done, and the others to follow.
Basis: ACTUAL
Evidence: the edited file passes a zip test, document.xml is well-formed, only word/document.xml differs from the backup, and a scratch parse of it (host Python, no Docker, Blues left out) gives 1612 songs to load against 1589 before, 30 held back against 53: 23 songs now parse with no warning (Be My Baby Tonight, Blame It On Your Heart, Crazy Little Thing Called Love, Fly By Night, Fool In The Rain, Foolish Heart, Footloose, Help, I Got My Mind Set On You, It Don't Come Easy, Janies Got a Gun, Learn to Fly, Love Train, Misunderstanding, No Woman No Cry, On The Road Again, Rock N Roll Ain't Noise Pollution, Shout it Out Loud, Stagger Lee, Steal My Kisses, True Colors, U + Ur Hand, When I'm 64); no song that already loaded changed, and none newly fails. Not opened in Word, so how the lines look there is unchecked.
Traces: R-118, R-132, L-078
Status: open (the remaining 30 songs: 13 for the owner's headings, 9 intro/note lines, 7 indentation, Get Ready; then a real preview)

## L-080 Indentation fixes applied to NeedsFixes.docx

Date: 2026-12-19
Stage: operate
Type: CHANGE
What: The owner made their own fixes (NeedsFixes.docx saved at 00:26) and asked me to handle the indentation faults. I removed the direct paragraph indent (w:ind) from the flagged chord lines of Rio, Good, Liar, Under The Bridge, Pinball Wizard, Be My Lover and Smokin in the Boy's Room, 11 paragraphs in all, the same number per song as in the test of L-078. No lock file existed and the file was unchanged since the dry run; the version before this edit is kept as pipeline/docs/NeedsFixes-before-indent.bak (the version before L-079 is NeedsFixes.bak).
Why: The owner asked for the indentation issue to be handled.
Basis: ACTUAL
Evidence: only word/document.xml differs, the zip test passes and the XML is well-formed. Scratch parses (host Python, no Docker, no database): 1630 songs to load before and 1637 after; the seven songs now parse with no warning, no song that already loaded changed and none newly fails. 5 songs are still held back: Get Ready (mixed font sizes, no tested fix), My Own Worst Enemy (the intro line "Intro: G --- D - C" is unchanged; "Intro: G - D - C" parsed clean in the L-078 test), Beautiful Girls (no key or artist), Wide Open Spaces- G (no key), Something to Talk About (duplicate of the ClassicRock copy in the library). Among the songs new to the library there are no duplicates; Huey "Piano" Smith is spelled with quotes and the library has Huey Piano Smith, and The Pogues / Pogues is still a pair. Not opened in Word.
Traces: R-118, R-132, L-078, L-079
Status: open (a real preview needs the owner's yes; about 398 inserts expected)

## L-081 Scratch parse after the owner's last fixes: one song held back

Date: 2026-12-19
Stage: test
Type: TEST
What: The owner made further fixes (NeedsFixes.docx saved at 01:13). A scratch parse (host Python, no Docker, no database, nothing written under pipeline/docs) gives 1641 songs to load and 1 held back: Beautiful Girls, which has no artist and no key. Get Ready, My Own Worst Enemy and Wide Open Spaces now load from NeedsFixes.docx, and Something to Talk About loads again from ClassicRock.docx, where the library has it. No other song changed, and there are no duplicate title and artist pairs. Huey "Piano" Smith is still spelled with quotes (the library has Huey Piano Smith).
Why: The owner asked for their fixes to be checked.
Basis: ACTUAL
Evidence: collide.py on scratch copies: 1637 to load before, 1641 after; 402 more songs than the 1239 in the library, so about 402 inserts are expected in a real preview. The library was taken from the per-document JSON of the last preview, not queried.
Traces: R-118, R-131, R-133, L-080
Status: open (the real preview needs the owner's yes)

## L-082 Real preview with every song loading; 40 moved songs would lose their document genre

Date: 2026-12-19
Stage: test
Type: FINDING
What: scripts/import-documents.sh without --apply, with the owner's approval of the Docker run, after the owner fixed Beautiful Girls (and the quotes in Huey Piano Smith). The preview exits 0, nothing was written to the library and NeedsFixes.docx was not changed: no song is held back and 403 inserts are proposed. 40 of the 92 songs loading from NeedsFixes.docx carry the genre label "NeedsFixes", which matches no tag, instead of their own document's genre. Cause: batch_parse.py looks up a moved song's genre in NeedsFixes.origins.json by its folded title and artist, so a song whose title or artist was fixed in NeedsFixes.docx no longer matches its record (the skip of the original copy still works, because that record keeps the old identity). R-133's verification reads as if a retitled song keeps its Genre, so this looks like a gap between the spec and the code. All 40 match back to exactly one origin record by title: Celtic 13, Country 10, Soul 4, AltPunk 3, British 3, HardRock 3, ReggaeSka 3, DeadSet 1. An import does not change the primary genre of a song already loaded, so this has to be settled before an apply. Proposal: add an entry to NeedsFixes.origins.json under each new title and artist with the original document and genre, keeping the old entries; no code change now. A code fix for the lookup is a separate decision.
Why: The owner approved the preview.
Basis: ACTUAL
Evidence: 12 documents processed, 0 failed; 1642 songs to load, 0 held back, 94 skipped in their own documents; 403 proposed inserts (NeedsFixes 92, Celtic 28, Country 129, DeadSet 99, ReggaeSka 55), 0 updates, 1238 unchanged, 1 conflict kept as the library has it, 0 held as renames, 0 missing, 0 blocking collisions, 0 parser/validation failures; 679 unresolved genre categories (Alt/Punk 151, ClassicRock 262, Lite 125, DeadSet 101, NeedsFixes 40). The match back to origin records was read-only.
Traces: R-118, R-133, L-077, L-081
Status: open (owner decision on the origins records; then an apply needs the owner's go-ahead, synced tablets and approval of the backup, the load and the Gemini enrichment)

## L-083 Genre records for the 40 retitled songs, and the origins record says why a song was rejected (SPEC 1.15)

Date: 2026-12-19
Stage: build
Type: CHANGE
What: With the owner's approval I added 40 records to pipeline/docs/NeedsFixes.origins.json (97 to 137), one under the new title and artist of each moved song of L-082, with its original document and genre; the old records are kept, and the file as it was is NeedsFixes.origins.json.bak. A scratch parse then gives 1642 songs to load, 0 held back, no song from NeedsFixes.docx without a document genre, and the same songs and charts as the preview of L-082. At the owner's request, batch_parse.py now also writes, under reasons, why a song was held back into the record it makes when it copies the song to NeedsFixes.docx. The text is the same as in the needs-fixes report and holds no chart text. It is written only when the song is copied: the records that already exist have none, a song that cannot be copied has no record (its cause is in the report), and a later run does not update the reasons. R-133, the SPEC version (1.15) and README.md are updated to match. The genre lookup gap of L-082 is not fixed in code.
Why: The owner approved the records and asked that a rejected song carry its reason in the JSON; I read "the json" as NeedsFixes.origins.json.
Basis: ACTUAL
Evidence: pytest 221 passed on the scratch database ccm_loader_c1_1219012825, dropped and verified absent (220 plus test_the_origins_record_says_why_a_song_was_held_back). Mutation: removing the reasons line failed that test; batch_parse.py was restored and hash-checked, the image rebuilt and the test passed again. The chords database was not touched.
Traces: R-132, R-133, L-082
Status: open (a code fix for the genre lookup is undecided; an apply needs the owner's go-ahead, synced tablets and approval of the backup, the load and the Gemini enrichment)

## L-084 Applied: Celtic, Country, DeadSet, ReggaeSka and the fixed songs loaded (1642 songs)

Date: 2026-12-19
Stage: operate
Type: CHANGE
What: scripts/import-documents.sh --apply with the owner's approval of the backup, the load and the Gemini enrichment; the owner said the tablets were synced. Backup: backups/chords-20261219-013334.dump. LOAD committed. The library now holds 1642 songs: AltPunk 142, British 201, Celtic 28, ClassicRock 262, Country 129, DeadSet 99, HardRock 133, Lite 125, NeedsFixes 92, Pop 192, ReggaeSka 55, Soul 184. No song is held back. Blues is still set aside by the owner.
Why: The preview of L-082 was clean and the genre records were settled (L-083).
Basis: ACTUAL
Evidence: 403 inserts, 0 updates, 1238 unchanged, 1 conflict kept as the library has it, 0 blocking, 0 parser/validation failures. Enrichment: 1642 songs in scope, 1236 already complete, 405 changed, 10 not fully enriched (9 release years, 4 BPM, and the genre answer for Poker Face), 406 Gemini calls of the 1000-call run cap (report parsed_out/enrichment-report-20261219-064018.txt). Read-only checks: 1642 songs, none without a performance key, none without any genre, 643 without a primary genre (document labels that are not genre tags, mostly ClassicRock, AltPunk, Lite and DeadSet); /api/stats 1642 songs, 86 tags, 0 setlists. Artist spellings to reconcile by SQL at the end, found by comparing names (in addition to L-051 and the handoff list): Brooks & Dunn / Brooks and Dunn; Earth Wind and Fire / Earth, Wind and Fire; Grateful Dead / Grateful Dead Grateful Dead; KC & The Sunshine Band / KC and the Sunshine Band; Martha & the Vandellas / Martha and the Vandellas; Outfield / The Outfield Reggae Version; Pogues / The Pogues / Pgoues; Police / The Police; Red Hot Chili Peppers / Red HHot Chili Peppers / Red Hot Chlii Peppers; Toots & The Maytals / Toots and the Maytals; Zac Brown / Zac Brown Band.
Traces: R-118, R-094, L-082, L-083
Status: open (immediate-rerun preview not run; the owner's hand-check of the new charts; artist spellings; Blues and the NeedsFixes copy check of L-075)

## L-085 Immediate-rerun preview changes nothing (R-118)

Date: 2026-12-19
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply again, right after the apply of L-084, with the owner's approval. Nothing was written to the library, and NeedsFixes.docx and NeedsFixes.origins.json were byte-identical before and after. The immediate-rerun rule of R-118 is met for the eleven documents and NeedsFixes.docx.
Why: R-118 requires an immediate rerun to change nothing.
Basis: ACTUAL
Evidence: exit 0; 12 documents processed, 0 failed; 1642 songs to load, 0 held back, 94 skipped in their own documents; 0 proposed inserts, 0 updates, 1641 unchanged, 1 conflict kept as the library has it, 0 held as renames, 0 missing from the document, 0 blocking collisions, 0 parser/validation failures, 643 unresolved genre categories (the songs without a primary genre of L-084).
Traces: R-118, L-084
Status: open (what remains for R-118: the owner's hand-check of the loaded charts, DEC-19)

## L-086 Spot check passed; jump strip drag works on the tablet

Date: 2026-12-19
Stage: test
Type: TEST
What: The owner spot-checked the loaded charts in the desktop browser and on a tablet: they look good, and dragging along the jump strip works on the tablet. This was a spot check, not the check of every chart that R-118 and DEC-19 require, so the hand-check stays open. The owner will load the remaining documents first and hand-check all the charts together; four files were added to the folder for the next batch.
Why: Records what has been checked and what has not.
Basis: ACTUAL
Evidence: Owner's report, 2026-12-19.
Traces: R-118, L-071, L-085
Status: open (hand-check of every loaded chart; next batch)

## L-087 Local check of the next batch: Blues, Jazz, Metal and Oldies

Date: 2026-12-19
Stage: test
Type: TEST
What: The four new documents parsed on the host with batch_parse.run, against the last parse of the loaded documents standing in for the library. No Docker, no database, nothing written to pipeline/docs. 220 new songs would load and 11 would be held back: two duplicates of DeadSet songs (Big Boss Man, Good Lovin), headings without a key or artist (Pride And Joy, Five Foot Two, Mack the Knife, Zoot Suit Riot, Dragula, Enter Sandman), and three charts the parser cannot place (Hoochie Coochie Man, Rime of the Ancient Mariner, I Fought the Law). The copy check that stopped the Blues batch before (L-075) passes now. In Blues, the heading of Black Magic Woman shares a paragraph with its chart and uses a hyphen, so the song is read as part of Hoochie Coochie Man; the library already has it from ClassicRock. Oldies Mony Mony has lines that start with a bracketed chord, which are read as section labels. One Jazz artist carries a BPM.
Why: Finds problems before the Docker preview, which appends held songs to NeedsFixes.docx.
Basis: ACTUAL
Evidence: run() returned 0; 16 documents, 0 failed; 1862 to load, 11 held back, 94 skipped in their own documents. New songs to load: Blues 92, Jazz 21, Metal 60, Oldies 47.
Traces: R-118, R-131, R-132, L-075, L-086
Status: open (owner's fixes; preview not run)

## L-088 Owner's fixes to the next batch, and two indents removed from Metal.docx

Date: 2026-12-19
Stage: test
Type: CHANGE
What: The owner fixed the problems of L-087 in the documents and asked for the indentation to be done for them. The first-line indent was removed from the two chord lines near the end of Rime of the Ancient Mariner in pipeline/docs/Metal.docx (word/document.xml only; the file before the edit is Metal-before-indent.bak beside it). A second local parse then held back only Mack the Knife and Zoot Suit Riot, whose headings still have no artist. Mony Mony still has lines that start with a bracketed chord.
Why: The parser cannot place chords in an indented tab-aligned line.
Basis: ACTUAL
Evidence: run() returned 0; 1869 to load, 2 held back; new songs to load Blues 94, Jazz 22, Metal 63, Oldies 48; no artist spelling or odd-artist findings.
Traces: R-118, R-132, L-087
Status: open (two Jazz artists and Mony Mony; preview not run)

## L-089 Mony Mony held after the braces change

Date: 2026-12-19
Stage: test
Type: TEST
What: The owner added the two Jazz artists and changed Mony Mony to inline chords. The local parse now holds back only Mony Mony. The advice of L-087 to use braces did not say that a chord with no word after it cannot take them: the trailing chord groups written with braces do not read back the same, and a line holding one chord alone is still read as a section label. Square brackets on the trailing groups, and the lone chord written plain, were the forms to use.
Why: Records the cause and corrects the advice.
Basis: ACTUAL
Evidence: run() returned 0; 1870 to load, 1 held back; new songs to load Blues 94, Jazz 24, Metal 63, Oldies 47. A scratch copy with square brackets on the trailing groups and the lone chord plain parsed Mony Mony with no warnings and no section named after a chord.
Traces: R-118, R-132, L-087, L-088
Status: open (Mony Mony; preview not run)

## L-090 Mony Mony fixed in Oldies.docx; the local parse holds nothing back

Date: 2026-12-19
Stage: test
Type: CHANGE
What: At the owner's request, seven paragraphs of Mony Mony in pipeline/docs/Oldies.docx were changed (word/document.xml only; the file before the edit is Oldies-before-braces.bak beside it): the six trailing chord groups from braces to square brackets, and the lone chord written plain. The local parse of Blues, Jazz, Metal and Oldies now holds nothing back.
Why: The form tested in L-089.
Basis: ACTUAL
Evidence: run() returned 0; 1871 to load, 0 held back; new songs to load Blues 94, Jazz 24, Metal 63, Oldies 48; no section named after a chord and no artist findings in the four documents.
Traces: R-118, R-132, L-089
Status: open (Docker preview not run)

## L-091 Preview of the Blues, Jazz, Metal and Oldies batch is clean

Date: 2026-12-19
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply, with the owner's approval. Nothing was written to the library, and NeedsFixes.docx and NeedsFixes.origins.json were byte-identical before and after. No song is held back and nothing blocks the load. The 87 new Metal and Jazz songs would have no primary genre, because their document labels are not genre tags, as with the four labels of L-084.
Why: The preview compares the batch with the library itself before the apply.
Basis: ACTUAL
Evidence: exit 0; 16 documents processed, 0 failed; 1871 songs to load, 0 held back, 94 skipped in their own documents; 229 proposed inserts, 0 updates, 1641 unchanged, 1 conflict kept as the library has it, 0 held as renames, 0 missing from the document, 0 blocking collisions, 0 parser/validation failures, 730 unresolved genre categories (643 before, plus 63 Metal and 24 Jazz).
Traces: R-118, R-094, L-090
Status: open (apply not run)

## L-092 Applied: Blues, Jazz, Metal and Oldies loaded

Date: 2026-12-19
Stage: test
Type: TEST
What: scripts/import-documents.sh --apply, with the owner's approval and the tablets synced. 229 songs were inserted and no song was held back; the library holds 1871 songs from 16 documents. Gemini enrichment followed. Read-only checks afterwards found no song without a key or without a genre, and 730 without a primary genre. Two Jazz songs loaded with a wrong artist, which the local check of L-087 to L-090 did not catch: Shake Rattle & Roll as Blues and Caldonia as Blues Louis Jordan, because the style word sits before the tab in those headings. Other spellings for the SQL pass: Elvis and Elvis Presley; Freddie King and Freddy King; Howlin Wolf and Howling Wolf; Pgoues, Pogues and The Pogues; Ozzy Osborne, Richie Valens, Royal Crown Review and Leslie Gore. 21 artist rows have no songs (earlier test data and corrected names). The loader matches a song to the library by title and artist name, so an artist renamed only in the library makes a later import hold that song as a possible rename; the document heading has to change with it.
Why: Completes the load of the batch.
Basis: ACTUAL
Evidence: exit 0; backup backups/chords-20261219-050451.dump; LOAD committed; 229 inserts, 0 updates, 1641 unchanged, 1 conflict kept, 0 held, 0 blocking; enrichment 1871 in scope, 1632 already complete, 232 changed, 8 not fully enriched, 239 of 1000 Gemini calls; 699 artists with songs; pipeline/load_songs.py _plan and _rename_candidates.
Traces: R-118, R-094, L-091
Status: open (immediate-rerun preview; hand-check of every loaded chart; two Jazz artists; artist spellings)

## L-093 Rerun preview after the Jazz corrections changes nothing (R-118)

Date: 2026-12-19
Stage: test
Type: TEST
What: The owner corrected the two Jazz songs of L-092 in the documents and in the app: Caldonia is now by Louis Jordan, and the Jazz copy of Shake Rattle & Roll is gone, leaving the Big Joe Turner song from Blues.docx. scripts/import-documents.sh without --apply then proposed no change. Nothing was written to the library, and NeedsFixes.docx and NeedsFixes.origins.json were byte-identical before and after. The library holds 1870 songs, the same number the documents give. No song of the 16 documents is waiting for a fix.
Why: R-118 requires a rerun to change nothing.
Basis: ACTUAL
Evidence: exit 0; 16 documents processed, 0 failed; 1870 to load, 0 held back, 94 skipped in their own documents; 0 proposed inserts, 0 updates, 1869 unchanged, 1 conflict kept as the library has it (Fast Car, Lite.docx, chart text), 0 held as renames, 0 missing from the document, 0 blocking collisions, 0 parser/validation failures, 729 unresolved genre categories.
Traces: R-118, R-094, L-092
Status: open (what remains for R-118: the owner's hand-check of every loaded chart; artist spellings by SQL)

## L-094 Artists added to Trad.docx and Kids.docx, and the local check of the last four documents

Date: 2026-12-19
Stage: test
Type: CHANGE
What: The owner added Trad, Holiday, TV and Kids and asked for Traditional and Childrens to be added as the artist where those documents have none. A tab and the artist were appended to 38 headings of pipeline/docs/Trad.docx and 26 of Kids.docx (word/document.xml only; the files before the edit are Trad-before-artists.bak and Kids-before-artists.bak beside them). A local parse of Trad, Holiday and Kids holds back seven songs: two duplicates (Thriller of Pop, When The Saints Go Marching In of Jazz), America the Beautiful with no artist, Oh Christmas Tree and Rockin Around The Christmas Tree with no readable key, and Last Christmas and Take Me Out To The Ball Game with chart text the parser does not read. TV stops the run: the copy of Happy Days to NeedsFixes.docx does not parse like its source, the fault of L-075. Five TV charts fail: Happy Days, Muppet Show Theme, New Girl In Town, Take Down and This is What It Sounds Like. Fixes for Happy Days, the other four TV charts, Last Christmas and Take Me Out were tried on scratch copies and each cleared its warnings; none was made to the documents.
Why: Finds problems before the Docker preview.
Basis: ACTUAL
Evidence: run() returned 1 with TV (copy check), 0 without it; without TV, 2009 to load, 7 held back, new songs to load Holiday 75, Kids 27, Trad 37.
Traces: R-118, R-131, R-132, L-075
Status: open (owner's fixes; preview not run)

## L-095 Fixes to the last four documents; the local parse holds nothing back

Date: 2026-12-19
Stage: test
Type: CHANGE
What: The owner made their fixes and asked for the ones listed as L-094's. pipeline/docs/TV.docx, Trad.docx and Holiday.docx were edited (word/document.xml only; the files before the edit are the -before-fixes.bak files beside them): in TV a stray tab above the first chords of Happy Days, Ab+ to Abaug in Muppet Show Theme, the indent of two chord lines of New Girl In Town, Cyrillic letters in Take Down and a long dash in This is What It Sounds Like; in Trad F# with a degree sign to F#dim7 in Take Me Out To The Ball Game; in Holiday the brackets of two chords in Last Christmas and the dash before the key of Rockin Around The Christmas Tree. The local parse of Trad, Holiday, TV and Kids now holds nothing back and the NeedsFixes copy check passes.
Why: Clears the problems of L-094 before the Docker preview.
Basis: ACTUAL
Evidence: run() returned 0; 2075 to load, 0 held back, 95 skipped in their own documents; new songs to load Holiday 79, Kids 27, TV 61, Trad 38; no artist spelling finding.
Traces: R-118, R-132, L-094
Status: open (Docker preview not run)

## L-096 Preview of the Trad, Holiday, TV and Kids batch is clean

Date: 2026-12-19
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply, with the owner's approval. Nothing was written to the library, and NeedsFixes.docx and NeedsFixes.origins.json were byte-identical before and after. No song is held back and nothing blocks the load. The 126 new TV, Trad and Kids songs would have no primary genre, because their document labels are not genre tags.
Why: The preview compares the batch with the library itself before the apply.
Basis: ACTUAL
Evidence: exit 0; 20 documents processed, 0 failed; 2075 songs to load, 0 held back, 95 skipped in their own documents; 205 proposed inserts, 0 updates, 1869 unchanged, 1 conflict kept as the library has it (Fast Car), 0 held as renames, 0 missing from the document, 0 blocking collisions, 0 parser/validation failures, 855 unresolved genre categories (729 before, plus 61 TV, 38 Trad and 27 Kids).
Traces: R-118, R-094, L-095
Status: open (apply not run)

## L-097 Applied: Trad, Holiday, TV and Kids loaded

Date: 2026-12-19
Stage: test
Type: TEST
What: scripts/import-documents.sh --apply, with the owner's approval. 205 songs were inserted and no song was held back; the library holds 2075 songs from 20 documents. Gemini enrichment followed. Read-only checks afterwards found no song without a key or without a genre, and 855 without a primary genre. 64 songs are not fully enriched, mostly traditional, holiday and children's songs for which Gemini gave no release year.
Why: Completes the load of the batch.
Basis: ACTUAL
Evidence: exit 0; backup backups/chords-20261219-135726.dump; LOAD committed; 205 inserts, 0 updates, 1869 unchanged, 1 conflict kept, 0 held, 0 blocking; enrichment 2075 in scope, 1862 already complete, 206 changed, 64 not fully enriched, 213 of 1000 Gemini calls.
Traces: R-118, R-094, L-096
Status: open (immediate-rerun preview; hand-check of every loaded chart; artist spellings by SQL)

## L-098 Rerun preview after the last load changes nothing (R-118)

Date: 2026-12-19
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply, right after the apply of L-097, with the owner's approval. Nothing was written to the library, and NeedsFixes.docx and NeedsFixes.origins.json were byte-identical before and after. The library holds 2075 songs, the same number the 20 documents give, and no song is waiting for a fix.
Why: R-118 requires an immediate rerun to change nothing.
Basis: ACTUAL
Evidence: exit 0; 20 documents processed, 0 failed; 2075 to load, 0 held back, 95 skipped in their own documents; 0 proposed inserts, 0 updates, 2074 unchanged, 1 conflict kept as the library has it (Fast Car, Lite.docx, chart text), 0 held as renames, 0 missing from the document, 0 blocking collisions, 0 parser/validation failures, 855 unresolved genre categories.
Traces: R-118, R-094, L-097
Status: open (what remains for R-118: the owner's hand-check of every loaded chart; artist spellings by SQL)

## L-099 Artist names cleaned by SQL: leading The removed and double spellings merged

Date: 2026-12-19
Stage: test
Type: CHANGE
What: At the owner's request the chords database was changed by SQL, in one transaction after a backup. A leading The was removed from every artist name, and clear double spellings and typing errors were merged or corrected (Howlin Wolf, Freddie King, Traveling Wilburys, Elvis Presley, Ozzy Osbourne and others). 103 songs have a new artist name; artist rows emptied by a merge were deleted; no song was added or removed. The Blues copy of Smokestack Lightning keeps the spelling Howling Wolf, because merging it would put the DeadSet copy and the Blues copy under one title and artist, which blocks every later import. The documents were not changed: until their headings match, an import holds these songs as possible renames. The old and new name of each song are in backups/artist-rename-20261219.tsv (not in Git).
Why: The owner wants artists filed without The, and one spelling per artist.
Basis: ACTUAL
Evidence: backup backups/chords-20261219-142052.dump; transaction committed with its own checks; afterwards 2075 songs, 689 artists with songs, none starting with The, Smokestack Lightning twice (Howlin Wolf from DeadSet, Howling Wolf from Blues).
Traces: R-118, R-094, R-128, L-092, L-098
Status: open (document headings; Smokestack Lightning; hand-check of every loaded chart)

## L-100 Smokestack Lightning: the Blues copy kept, the DeadSet copy removed

Date: 2026-12-19
Stage: test
Type: CHANGE
What: On the owner's decision the DeadSet copy of Smokestack Lightning was removed from the library and from pipeline/docs/DeadSet.docx, and the Blues copy took the spelling Howlin Wolf in the library and in its Blues.docx heading; the Howling Wolf artist row, now empty, was deleted. The Blues chart has lyrics only, in the document as in the library; the removed DeadSet chart began with Em G and is kept in the backups. The documents before the edit are DeadSet-before-smokestack.bak and Blues-before-smokestack.bak beside them.
Why: One copy of the song, without two documents sharing a title and artist.
Basis: ACTUAL
Evidence: backup backups/chords-20261219-143801.dump; transaction committed with its own checks; 2074 songs; the host parser finds the song in Blues.docx only.
Traces: R-118, R-094, L-099
Status: open (the other document headings of L-099; hand-check of every loaded chart)

## L-101 Hand-check finding: E7s4 in 1999 stops its lines transposing

Date: 2026-12-19
Stage: test
Type: BUG
What: During the hand-check the owner found that 1999 writes E7s4 for E7sus4. The app does not read E7s4 as a chord, and a chord line holding it is left unchanged by a transpose, with no warning. The 28 occurrences in pipeline/docs/Pop.docx were changed to E7sus4, keeping the column positions (the file before the edit is Pop-before-1999.bak beside it). The library still has the old chart until an import. A search of the library with the app's own rule found 297 songs with at least one chord line that a transpose does not fully move; the causes include other short spellings (As4, G7+, Cad9, EmMaj7), words mixed into chord lines and box-drawing bar characters. The list is in pipeline/parsed_out/chord-spellings.txt (not in Git).
Why: Records a chart fault found by the hand-check and how far it may reach.
Basis: ACTUAL
Evidence: app/server/chartParser.js transposeDecoratedRawLines; a test line with E7s4 came back unchanged and the same line with E7sus4 was transposed; a local parse of the edited Pop.docx reads the 1999 verse chords with no warnings.
Traces: R-118, L-100
Status: open (import of the 1999 change; the other songs in the list)

## L-102 Short chord spellings written out in the documents

Date: 2026-12-19
Stage: test
Type: CHANGE
What: At the owner's request, 95 short chord spellings that neither the app nor the parser reads were written out in 11 documents (word/document.xml only, chord lines and bracketed chords): s4 and s2 as sus4 and sus2, ad9 as add9, ma7 as maj7, a trailing + as aug, 7+ as 7#5, mMaj7 as mmaj7, 7-9 as 7b9, and +5 and +9 after a 7 or 9 as #5 and #9, and F+9 as Faug9 (the owner's reading). This is apart from the 28 E7s4 of 1999 (L-101). The files before the edit are the -before-spellings.bak files beside them. A local parse before and after shows the same 2074 songs, none held back, 17 charts changed, and only spelling and newly readable chord lines differing. Forms left for the owner: C+4+9, F+/AG+ (two chords run together) and the other causes listed in L-101. The library keeps the old charts until an import.
Why: Those lines did not transpose.
Basis: ACTUAL
Evidence: parse comparison on copies before the write and again after it; 0 songs lost or held; changed songs include none whose artist was renamed in L-099.
Traces: R-118, L-099, L-101
Status: open (import; the owner's hand-check)

## L-103 Document headings match the renamed artists

Date: 2026-12-19
Stage: test
Type: CHANGE
What: At the owner's request the artist field of 104 song headings in 16 documents was changed to the names of L-099 (word/document.xml only; the files before the edit are the -before-headings.bak files beside them). One of them, He's Gone in DeadSet.docx, had its artist typed twice, which is why the library had Grateful Dead Grateful Dead; the second copy was removed. Two records of NeedsFixes.origins.json took the new artist key, so their songs stay skipped in their own documents (the file before is NeedsFixes.origins-before-headings.bak). A local check with the loader's identity of title, artist and document then matched every library song to a heading.
Why: With the old headings an import would hold these songs as possible renames and skip their chart changes.
Basis: ACTUAL
Evidence: host parse against the library as read from the database: 2074 library songs, 2074 parsed, 0 held back, 95 skipped, 0 unmatched on either side.
Traces: R-118, R-094, L-099
Status: open (import of the chart changes of L-101 and L-102; the owner's hand-check)

## L-104 Applied: the chart spelling fixes

Date: 2026-12-19
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply and then with --apply, each with the owner's approval and the tablet at 0 pending. 20 charts were updated (1999 and those of L-102), no song was added and none was held as a rename, so the headings of L-103 match the library. Gemini enrichment followed. The library holds 2074 songs; no chart has E7s4 and no artist name starts with The.
Why: Puts the hand-check fixes in the library.
Basis: ACTUAL
Evidence: preview and apply each 0 inserts, 20 updates, 2053 unchanged, 1 conflict kept (Fast Car), 0 held, 0 missing, 0 blocking; backup backups/chords-20261219-154529.dump; LOAD committed; enrichment 2074 in scope, 27 changed, 38 not fully enriched, 64 of 1000 Gemini calls.
Traces: R-118, R-094, L-101 to L-103
Status: open (the owner's hand-check)

## L-105 Songs can be changed without touch in a desktop browser

Date: 2026-12-19
Stage: test
Type: BUG
What: The owner found that a desktop browser has no way to move to the next or previous song: the app listened for touch swipes only, and the neighbor titles at the bottom of a chart were plain text. The titles are now buttons, and the right and left arrow keys move to the next and previous song. The keys are ignored with a modifier held, on key repeat, in text fields and on a chart row that scrolls sideways. R-040 and README.md say so; no requirement was added. The running app has the change only after its image is rebuilt.
Why: A chart could be left only through the song list.
Basis: ACTUAL
Evidence: npm test 141 passed; npm run test:t11 passed with 51 browser tests, including a new one for the keys and both titles; ccm_test dropped and the live /api/stats counts unchanged (2074 songs).
Traces: R-040, R-029
Status: open (rebuild of the running app; the owner's check on the desktop)

## L-106 The running app rebuilt with the desktop navigation

Date: 2026-12-19
Stage: test
Type: CHANGE
What: With the owner's approval the app container was rebuilt and restarted with docker compose up -d --build app, so the running app has the change of L-105. The database container stayed running.
Why: The client is built into the image.
Basis: ACTUAL
Evidence: build and start exited 0; /healthz ok; /api/stats 2074 songs, 86 tags, 0 setlists; the served script holds the new button labels.
Traces: R-040, L-105
Status: open (the owner's check on the desktop)

## L-107 Next and previous were lost after saving an edit

Date: 2026-12-19
Stage: test
Type: BUG
What: The owner found that after editing a chart and saving, the next and previous song no longer work. Saving reopened the chart with an empty song list, and in a setlist it also dropped the setlist and its entry, so the chart opened with the song's own key and capo instead of the setlist's. The editor now carries the list or setlist through and the saved chart returns to it, with the saved title and id in place (app/src/lib/chartContext.js). A new song still has no neighbors. README.md and the R-040 verification say so; no requirement was added. The running app has the change only after its image is rebuilt.
Why: The editor had to be left through the song list to move on.
Basis: ACTUAL
Evidence: npm run test:t11, second run: 144 unit tests and 52 browser tests passed, including a new one that saves an edit and then moves both ways; live /api/stats counts unchanged (2074 songs). The first run had 51 passed and 1 failed: the R-018 ordering test in tag-editing.spec.js, in its fixture cleanup (HTTP 409 deleting its own song in ccm_test); it passed unchanged in the second run, so it looks timing dependent.
Traces: R-040, R-007, L-105
Status: open (rebuild of the running app; the intermittent cleanup failure; the owner's check)

## L-108 The running app rebuilt with the list kept after a save

Date: 2026-12-19
Stage: test
Type: CHANGE
What: With the owner's approval the app container was rebuilt and restarted with docker compose up -d --build app, so the running app has the change of L-107. The database container stayed running.
Why: The client is built into the image.
Basis: ACTUAL
Evidence: build and start exited 0; /healthz ok; /api/stats 2074 songs, 86 tags, 0 setlists.
Traces: R-040, L-107
Status: open (the owner's check)

## L-109 Section names one size larger

Date: 2026-12-20
Stage: test
Type: CHANGE
What: At the owner's request the section names on a chart (Intro, Chorus, Bridge and so on) went from 11px to 12px (.chart-section-label in app/src/index.css). Like before, the size does not follow the chart text size setting. The running app has the change only after its image is rebuilt.
Why: The owner wants the names easier to see.
Basis: ACTUAL
Evidence: npm run test:t11: 144 unit tests and 52 browser tests passed; ccm_test dropped and the live /api/stats counts unchanged (2074 songs).
Traces: R-029, R-045
Status: open (rebuild of the running app; the owner's check)

## L-110 The running app rebuilt with the larger section names

Date: 2026-12-20
Stage: test
Type: CHANGE
What: With the owner's approval the app container was rebuilt and restarted with docker compose up -d --build app, so the running app has the change of L-109. The database container stayed running.
Why: The client is built into the image.
Basis: ACTUAL
Evidence: build and start exited 0; /healthz ok; /api/stats 2074 songs, 86 tags, 0 setlists; the served style sheet gives .chart-section-label 12px.
Traces: R-029, L-109
Status: open (the owner's check)

## L-111 Hand-check: songs A to D look good

Date: 2026-12-20
Stage: test
Type: TEST
What: The owner reports having gone through every song from A to D (over 100) and that they look good. Most faults met can be fixed in the app's editor, and no widespread parsing fault has turned up.
Why: Records the progress of the hand-check of the loaded charts (DEC-19).
Basis: ACTUAL
Evidence: the owner's report; no run or read of the library was made for this entry.
Traces: R-118, L-104
Status: open (the hand-check of the remaining songs)

## L-112 Backup after the first hand-check edits

Date: 2026-12-20
Stage: test
Type: CHANGE
What: With the owner's approval the database was backed up with scripts/backup.sh --keep 30, so the edits made in the app during the hand-check are in a backup.
Why: Those edits are in the database only, not in the Word documents.
Basis: ACTUAL
Evidence: backups/chords-20261220-104027.dump, 3006405 bytes, exit 0.
Traces: R-118, L-111
Status: resolved

## L-113 Imports add new songs only; the library is the record of existing ones

Date: 2026-12-20
Stage: test
Type: CHANGE
What: At the owner's decision (half of the loaded charts hand-checked, fixes made in the app's editor) an import no longer changes any song already in the library. The loader (pipeline/load_songs.py) counts a matched song as left as it is, whatever its document says: no update, no conflict, no baseline write, no update-diff file. The earlier behavior stays behind --update-existing (-UpdateExisting in import-documents), which --take-document now needs. --enrich reads and fills only the songs the load inserted (pipeline/enrich_songs.py takes a list of song ids), makes no request and writes no report when it inserted none, and with --update-existing covers every song of the documents as before; the owner chose new songs only. Held renames, removed-song reports, collisions and the NeedsFixes steps are unchanged. A song renamed in the app is held back as a possible rename at the next import instead of being added again; a song deleted in the app returns as a new song while its document still has it. README.md, SPEC.md (R-092, R-093, R-095, R-096, R-099, R-101, R-104, R-105, R-114, version 1.16 and 1.17) and the import scripts say so; no requirement was added. SPEC change log 1.16 also records the R-040 changes of L-105 and L-107, which had no entry.
Why: The owner's fixes live in the database only; a later import must not overwrite them.
Basis: ACTUAL
Evidence: pipeline tests 224 passed, run twice in a scratch database that was dropped afterwards (the first attempt of the helper script ended without output and did not repeat); a new test loads a changed document with two edited songs and one new song and finds only the new song written; the update tests now run with --update-existing; a new CLI test refuses --take-document without it. Not run: a preview or apply against the library.
Traces: R-092, R-093, R-095, R-096, R-097, R-099, R-101, R-104, R-105, R-114, R-118, L-111
Status: open (a preview on the real documents, with the owner's approval, to see that it reports 0 updates)

## L-114 Preview of the add-only import on the real documents

Date: 2026-12-20
Stage: test
Type: TEST
What: scripts/import-documents.sh without --apply, with the owner's approval, to see the change of L-113 on the 20 documents. 0 updates, 0 conflicts and 0 inserts; 2073 existing songs left as they are, none of them written. One song is held as a possible rename: the document heading is Gallows Pole* in British.docx and the library title is Gallows Pole (song 1698), which the owner changed in the app. The same song is the one library song missing from its document. The database was not changed and no update-diff file was written.
Why: Confirms that imports no longer reach the owner's edits.
Basis: ACTUAL
Evidence: preview exit 0; 20 documents, 0 failed, 2074 to load; counts 0 inserts, 0 updates, 2073 left as they are, 0 conflicts, 1 held, 1 missing, 0 baselines to record, 0 blocking, 0 unresolved, 0 failures.
Traces: R-092, R-095, R-097, R-118, L-113
Status: open (the Gallows Pole heading: remove the asterisk in British.docx, or leave it held)

## L-115 Keep the blank line before a section label

Date: 2026-12-20
Stage: build
Type: CHANGE
What: While hand-checking, the owner found that the import removed the blank line before a section label such as [CHORUS]; they had put it back by hand in Joy To The World. Both parsers (app/server/chartParser.js newSection and pipeline/chart_parser.py start_section) no longer drop it: it stays as the last line of the section above, so it is in chart_content and in the plain text. Nothing adds a blank line the text lacks. The renderer (app/src/lib/chartRenderer.jsx, app/src/index.css) gives a section that ends in a spacer no extra gap (class chart-section-ends-with-spacer); the old rule that removed the gap above a section whose first line was a spacer is gone, because it hid the gap in front of the label. SPEC.md R-030 and README.md amended (SPEC version 1.18).
Why: The documents have a blank line before most labels and the app showed none; the owner wants it kept on import and added to the songs already loaded.
Basis: ACTUAL
Evidence: pipeline tests 225 passed (scratch database dropped); npm test 144 passed; npm run test:t11 52 browser tests passed on the third run (ccm_test dropped, live counts 2074/86/0). The first run had two failures and the second one: chart-alignment.spec.js:203 still expected the old gap rule (first run only; fixed with the change), and tag-editing.spec.js:476 failed in its fixture cleanup in both runs (HTTP 409 deleting its own song in ccm_test, as in L-107); it passed on the third run. Tests changed: chartParser.test.js (R-030), test_pipeline.py (spacing test, new label-break test), chart-alignment.spec.js (three spacer counts, gap expectations, blank-above check).
Traces: R-030, R-118, L-111
Status: open (the one-time update of the songs already in the library, and a rebuild of the app, each need the owner's go-ahead)

## L-116 Blank line before every section label, added to the library

Date: 2026-12-20
Stage: test
Type: CHANGE
What: With the owner's approval, backups/chords-20261220-214344.dump (3,030,201 bytes) was taken, then a one-time update gave the songs already loaded the blank line before each section label: if the text already had one it was left alone, otherwise one was added to chart_source, and the section above got a closing spacer in chart_content. 1,668 of 2,074 songs changed (7,168 blank lines added to the text, 7,210 spacers to the structure; the difference is labels whose text already had the blank, and 36 songs whose saved text and structure already disagreed). One transaction, guarded by each song's modified time and the checksum of its text; UPDATE 1668, COMMIT. Each label that follows another label (1,249) got the blank too. The script is not kept in the repository (scratchpad only).
Why: L-115; the owner wants the break before every section, as in the documents.
Basis: ACTUAL
Evidence: before the update every song's planned text parsed to the expected structure, removing the added blanks gave back the old text exactly, and 0 failures; after it, a fresh export planned 0 further changes; 2,074 songs, live /api/stats 2074 songs / 86 tags / 0 setlists; Joy To The World (id 969) first section now ends in a spacer.
Traces: R-030, R-118, L-115
Status: open (the app still runs the old code until it is rebuilt; a save in the old editor drops the new spacer from the structure)

## L-117 Rebuild of the app for the blank line before a section label

Date: 2026-12-20
Stage: test
Type: TEST
What: With the owner's approval, docker compose up -d --build app from app/ so the running app uses the parser and chart view of L-115 on the library updated in L-116.
Why: Until then a save in the old editor would have dropped the new spacer from the structure.
Basis: ACTUAL
Evidence: build exit 0; the container reached healthy; /healthz ok; /api/stats 2074 songs / 86 tags / 0 setlists; the served stylesheet has chart-section-ends-with-spacer; the container's server/chartParser.js holds the new newSection.
Traces: R-030, R-118, L-115, L-116
Status: closed

## L-118 The blank line before a label looked like two lines

Date: 2026-12-20
Stage: build
Type: CHANGE
What: After the rebuild of L-117 the owner saw the break before a section label as two line breaks. Cause: every chart row carries a 12px bottom margin, and the blank line (a spacer 1.4em tall) came on top of it, about 34px. app/src/index.css now cancels that margin for the spacer that ends a section (.chart-section-ends-with-spacer > .chart-spacer:last-child, margin-top of minus var(--space-3)), so the gap from the last text to the label is one spacer tall (about 22px). Blank lines inside a section are unchanged.
Why: The owner wants the break to look like the one blank line in the document.
Basis: ACTUAL
Evidence: npm run test:t11 passed: 144 unit and 52 browser tests, ccm_test dropped, live counts 2074/86/0. The first run failed my new measurement in chart-alignment.spec.js (it measured the wrapper box, which already holds the row margin); the test now measures from the last text to the label and expects one spacer's height, within 1.5px. Not yet rebuilt.
Traces: R-030, L-115, L-117
Status: open (a rebuild needs the owner's go-ahead, then the owner's look at the desktop and the tablet)

## L-119 Rebuild of the app for the one-line gap

Date: 2026-12-20
Stage: test
Type: TEST
What: With the owner's approval, docker compose up -d --build app from app/ so the running app has the change of L-118.
Why: The owner saw two line breaks before a section label; the fix is in the stylesheet.
Basis: ACTUAL
Evidence: build exit 0; the container reached healthy; /healthz ok; /api/stats 2074 songs / 86 tags / 0 setlists; the served stylesheet (assets/index-weLobm6O.css) has the margin-top rule for the spacer that ends a section.
Traces: R-030, L-118
Status: open (the owner's look at the desktop and the tablet)

## L-120 R-118 accepted by the owner: every loaded chart hand-checked

Date: 2026-12-20
Stage: test
Type: DECISION
What: The owner reported that every song in the library has been hand-checked and corrected in the app's editor, and called the document-ingestion testing done. The library holds 2,074 songs from 20 documents, none with an empty chart. The preview of L-114 showed 0 held back, 0 blocking and 0 parser failures; 95 songs are skipped in their own documents because they were fixed and loaded from NeedsFixes.docx. Left as they are: the Gallows Pole heading in British.docx (a held possible rename, harmless under add-only imports) and the flag on One Step Beyond in ReggaeSka.docx (no_content; the library copy has been checked by the owner).
Why: R-118 passes when every chart from each loaded document is hand-checked and renders correctly and NeedsFixes.docx holds no unfixed song.
Basis: ASSUMED (the hand-check is the owner's own report; nothing here re-checks the charts)
Evidence: the owner's statement on 2026-12-20; library counts above read from the database; L-111, L-114.
Traces: R-118, R-114, DEC-19, L-111, L-114
Status: closed for R-118. R-119 (physical tablet acceptance) is a separate requirement and is not recorded here.

## L-121 Tablet checked by the owner (R-119)

Date: 2026-12-20
Stage: test
Type: DECISION
What: The owner confirmed that R-118 was the requirement they meant in L-120, and said they have also checked the app on the tablet. They did not list the checklist steps (airplane-mode relaunch, open a cached chart, transpose, an offline edit that queues, reconnect and sync with 0 pending), so this entry records the owner's report and not a step-by-step result. Through this testing the owner synced the tablets to 0 pending before each apply and checked charts on the tablet.
Why: R-119 asks for the trimmed tablet checklist to pass on the physical tablet.
Basis: ASSUMED (the owner's report; nothing here ran on a tablet)
Evidence: the owner's statement on 2026-12-20.
Traces: R-119, R-118, L-120
Status: closed by the owner's report; reopen if a checklist step was not run

## L-122 Ingestion phase closed; handoff for the export function

Date: 2026-12-20
Stage: close
Type: CLOSE
What: At the owner's request the document-ingestion phase is closed. Added docs/HANDOFF-export.md (state of the library and app, what changed late in the phase that matters for an export, the questions to put to the owner before designing one, open items carried over, tools and rules) and a banner on docs/HANDOFF-ingestion-testing.md saying it is history. The owner wants an export function in a new session; nothing about it is decided.
Why: The next session starts cold and must not guess what the export should be.
Basis: ACTUAL
Evidence: the owner's statement on 2026-12-20; library 2,074 songs / 86 tags / 0 setlists; pytest 225, npm run test:t11 144 unit and 52 browser passed on the last run.
Traces: R-118, R-119, L-120, L-121
Status: closed

## L-123 Export function designed; SPEC 1.19 and README, no code

Date: 2026-12-20
Stage: design
Type: DECISION
What: The owner answered, one question at a time, what the export is for and what it holds. One Word file, to edit, send to others and load into the app again. Selection: the entire library, or one kind (Genres, artists, Vibes, setlists) with several values, optionally filtered by one other kind with several values; a song passes the filter if it matches any of its values. Chords in the written key from the editor's text; a visible details block (capo, saved key, BPM, year, BeatBuddy structure, Genres, Vibes) under each heading; setlists in play order with each entry's key, capo and note, other selections sorted by title. Export screen under Settings, new route, online only. Reload through scripts/import-documents adds new songs only and restores all song details, not setlists. Written as SPEC 1.19 (R-135 to R-138, DEC-21, DC-02) and a README section marked not built. Choices added while writing, which the owner has not been asked about: the route is POST /api/export/docx; the chart is in Courier New; Entire library takes no filter; an empty selection makes no file; the importer creates missing Genre and Vibe definitions for an export file (needed for the empty-library reload, and against R-100 as it stood); for an export file a song already in the library is skipped instead of held back as a duplicate or blocking the batch (needed for add-only reload).
Why: The owner wants an export; the project records the design before code.
Basis: ACTUAL
Evidence: the owner's answers on 2026-12-20. Importer behavior read in SPEC R-089, R-094, R-100, R-131 and R-134; no migration seeds Genres or Vibes. Nothing was run and the database was not read.
Traces: R-135, R-136, R-137, R-138, R-089, R-094, R-100, R-131, R-134, DEC-21
Status: open (owner's look at the SPEC text and the added choices; then the build plan. Open for the build: how the importer recognizes an export file, the exact layout of the details block, which .docx writer to use, and how cleanup leaves exported chart text alone)

## L-124 Build plan for the export drafted

Date: 2026-12-20
Stage: design
Type: CHANGE
What: At the owner's request the build plan is drafted in docs/PLAN-export.md: a read-only measurement of the library (slice 0), then writer, reader, loader rules, route, screen and acceptance, one commit each. It proposes three choices for the owner: the docx npm package as a new server dependency; a separate reader for export files that takes chart text as it stands, without the R-134 cleanup or the Word tab handling; and held-back export songs listed but not copied to NeedsFixes.docx, which would need a sentence in R-132.
Why: The design (L-123) left the file format, the reader and the writer open.
Basis: ACTUAL
Evidence: read of chart_parser.py, batch_parse.py, load_songs.py, server.js, db.js, api.js, EditView.jsx and the ignore rules. Nothing was run against the database or Docker.
Traces: R-135, R-136, R-137, R-138, R-132, R-134, L-123
Status: open (the owner's approval of the plan and of its three choices)

## L-125 Loading an export back into the app is dropped

Date: 2026-12-20
Stage: design
Type: DECISION
What: The owner removed the reload requirement before any code. SPEC 1.20 takes out R-138 and the exceptions 1.19 added to R-089, R-094, R-100, R-131 and R-134 (137 requirements, 115 MUST, 22 SHOULD). README and docs/PLAN-export.md follow: the plan loses the export reader and the loader rules, and two of the three choices of L-124 lapse; the docx dependency is still to be approved. The other export decisions of L-123 are unchanged. README warns not to put an export in the importer's documents folder, because it would be read as a source document.
Why: An import only adds new songs, so reloading would complicate the importer for little use.
Basis: ACTUAL
Evidence: the owner's statement on 2026-12-20. The README warning follows from R-131 and was not tried.
Traces: R-135, R-136, R-137, DEC-21, L-123, L-124
Status: open (the owner's approval of the revised plan)

## L-126 Plan approved; setlist exports show each song as played

Date: 2026-12-20
Stage: design
Type: DECISION
What: The owner approved the build plan of L-124 as revised by L-125, including the docx dependency, with one change: a setlist export shows each chart in the key as played. Read as what the chart screen opens with from the entry (entry key, else saved key, else written; entry capo, else saved capo), the definition offered when the key was first asked about. SPEC 1.21 (R-136, DEC-21), README and the plan follow. Added while writing, not asked: the heading of a setlist page gives the played key, the saved key is left off those pages, and the transposed chart is built from the structure the chart screen draws with app/transpose.js. The plan gains a slice for this.
Why: A setlist handed to the band should read as it is played.
Basis: ACTUAL
Evidence: the owner's statement on 2026-12-20; setlistOverrides.js, ChartView.jsx and transpose.js read.
Traces: R-135, R-136, R-054, DEC-21, L-123, L-125
Status: closed

## L-127 Slice 0: count of the library before the export is built

Date: 2026-12-20
Stage: build
Type: TEST
What: Read-only count over GET /api/export of the running app, with the owner's approval. 2,074 songs: none without stored text, none with a character a Word file cannot hold, none without a written key, none with a carriage return, one with a tab. Lines wider than 80 columns in 166 songs, than 90 in 50, than 100 in 13, than 120 in 2; the longest line is 171 columns.
Why: A song with no stored text would export with no chart, and a missing written key would be taken as C in a setlist export. Neither case exists. Wide lines would wrap in Word and break chord alignment, which matters for the page layout in slice 1.
Basis: ACTUAL
Evidence: two GET requests to 127.0.0.1:3000/api/export; nothing written to the database; no chart text printed or saved.
Traces: R-136, L-126
Status: open (the owner picks the font size or page direction on the slice 1 sample)

## L-128 Wide songs print in a smaller font

Date: 2026-12-20
Stage: design
Type: DECISION
What: The owner decided that a chart line wider than 90 characters makes the font smaller, and chose that the whole song shrinks until its widest line fits, with no smallest size, rather than stopping at 8 point or shrinking only the wide lines. SPEC 1.22 (R-136), README and the plan follow. Added while writing: chart text is 10 point on a portrait page, the size steps are half points, and the side margins are a little under half an inch so that 90 characters fit.
Why: A wrapped line puts chords over the wrong words (L-127).
Basis: ACTUAL
Evidence: the owner's statement and answer on 2026-12-20; widths from L-127. The fit was calculated from the Courier New cell width and not yet seen in Word.
Traces: R-136, L-127
Status: open (check on the slice 1 sample in Word)

## L-129 Slice 1: the Word export writer

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's go-ahead, installed docx 9.18.0 (MIT) in app/server and added app/server/exportDocx.js (songs in, .docx out, written key, songs in the order given) with app/test/unit/exportDocx.test.js. Nothing calls it yet. Choices made in the code, for the owner to see on the sample: headings in Calibri 14 pt bold, the details block in 9 pt grey, spell check off on chart lines, tabs laid out on 8-column stops as on the chart screen, leading and trailing blank lines of a chart dropped, characters XML cannot hold dropped.
Why: Slice 1 of docs/PLAN-export.md.
Basis: ACTUAL
Evidence: npm test 150 passed (22 files), twice. A first full run reported all 22 files failed with no tests run; its cause was not captured and it did not recur. A sample of four made-up songs was opened read-only in Word by automation: the two wide lines sit on one line each at 6.5 pt. A library-sized export of made-up data (2,074 songs of 60 lines) took 1.2 s and peaked at about 730 MB of memory. The dev compose file sets no memory limit; docker-compose.prod.yml, which nothing invokes, limits the app to 256 MB. npm reported 2 vulnerabilities (1 moderate, 1 high) after the install; which packages was not checked. The app image was not rebuilt, so the package is not yet proven on its Node 22.
Traces: R-136, L-127, L-128
Status: open (the owner's look at the sample)

## L-130 The owner approves the sample; slice 1 done

Date: 2026-12-21
Stage: build
Type: DECISION
What: The owner looked at the slice 1 sample of made-up songs and said it looks good. No change was asked for. The plan marks slice 1 done.
Why: Slice 1 is done when the owner approves the look.
Basis: ASSUMED (the owner's report)
Evidence: the owner's statement on 2026-12-21.
Traces: R-136, L-129
Status: closed

## L-131 Slice 2: setlist pages in the key as played

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's go-ahead added app/server/chartAsPlayed.js (one setlist entry's chart as text lines: the screen's own app/transpose.js and app/src/setlistOverrides.js choose the key and transpose; the layout follows chartRenderer.jsx in character columns) and buildSetlistDocx in exportDocx.js (setlist name as Heading 1, songs in play order, played key in the heading, no alternate or saved key, the entry's note). The runtime image now copies package.json, transpose.js and src/setlistOverrides.js so the server can load them. Choices made in the code: repeat markers and section labels are written as the editor writes them ("(Chorus) x2", not the screen's "Chorus ×2"); a row the screen flags as not or partly transposed gets those words in brackets; chords that only touch after growing stay touching, as on the screen. A setlist's gig date and notes are not written; R-136 does not ask for them. Nothing calls the writer yet.
Why: Slice 2 of docs/PLAN-export.md (R-136).
Basis: ACTUAL
Evidence: npm test 158 passed (23 files), 8 of them new. A sample of one made-up setlist was built with plain Node and its text read back. The layout was checked against the renderer's code, not against a browser rendering; that comparison is added to slice 4. Not run: an image build, so the new COPY lines and the loading of the ES modules on Node 22 are unproven. The library holds 0 setlists, so no real setlist was exported.
Traces: R-136, R-028, R-054, L-126
Status: open (the image rebuild; the browser comparison in slice 4)

## L-132 Slice 3: the export route and the selection

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's go-ahead added app/server/exportSelection.js (which songs an export holds, R-135) and POST /api/export/docx in server.js. A setlist selection prints in the order the app lists setlists; a setlist the filter empties is left out. A request that is malformed gets 400, one that matches no song 422, and one naming a setlist that no longer exists 404. SPEC 1.23 records the request format in DC-02. The .docx reading helper of the tests moved to app/test/docxRead.cjs so the unit and API tests share it. GET /api/export is unchanged. No screen calls the route yet.
Why: Slice 3 of docs/PLAN-export.md.
Basis: ACTUAL
Evidence: npm run test:t11 passed: 164 unit, 21 API and 52 browser tests; ccm_test dropped; live counts 2074 / 86 / 0. Not measured: the route against the real library. Two earlier npm test runs on 2026-12-21 (one during slice 1, one during this slice) failed every test file before running any test, with "Cannot read properties of undefined (reading 'config')"; the reruns passed and the cause is not known.
Traces: R-135, R-136, R-137, DC-02, L-129
Status: open (the screen; the app rebuild; the unexplained test start failure)

## L-133 Slice 4: the Export screen

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's go-ahead added app/src/views/ExportView.jsx, opened from Settings as Export to Word: the entire library or one kind with several values, an optional filter of another kind, and a search box over each list. It downloads the file and says which changes are still waiting to sync. Choices made in the code: changing what is exported clears the values and the filter; the screen asks GET /healthz whether the server answers, because the service worker can serve the /api/ lists from its cache when it does not; the download keeps the 15 s request limit of R-121. The Vite dev server now forwards /healthz. The README says the export is built and not yet accepted.
Why: Slice 4 of docs/PLAN-export.md (R-137).
Basis: ACTUAL
Evidence: npm run test:t11 passed: 164 unit, 21 API and 55 browser tests; ccm_test dropped; live counts 2074 / 86 / 0. The three new tests (app/test/e2e/export.spec.js) also passed five runs in a row. They cover download and filtering, offline, an unreachable server, an unsent edit, and a setlist page compared line by line with the chart screen, chords placed by where they are drawn. A first version of the setlist test failed in three of its runs with a blank chart screen; the cause is L-134, and the test now blocks that one song-list request. Not run: the tests with a service worker active (they block it), a tablet, the running app.
Traces: R-135, R-136, R-137, R-121, L-131, L-134
Status: open (the app rebuild and acceptance, slice 5)

## L-134 Found: opening a setlist removes the charts from the cached songs

Date: 2026-12-21
Stage: build
Type: DEFECT
What: app/src/views/SetlistView.jsx saves the rows of GET /api/songs to the offline cache with cacheSongs, which replaces each record. Those rows carry no chart_content or chart_source. This is older code, not part of the export. After a setlist is opened online, cached songs have no chart until the next sync, so a chart opened offline is blank. If the save lands while a chart is loading, the chart stays blank online too. A record holding an unsent edit is replaced as well.
Why: Seen while testing slice 4.
Basis: ACTUAL
Evidence: A temporary browser test on ccm_test, then removed. After a sync the cached song had its chart; after opening the setlist it had none, and offline the chart screen drew no chart. With a BPM edit queued, the setlist screen put the old BPM back in the cache and dropped the pending mark; the queued change still reached the server after reconnecting. Not tried: a queued change to chart text, or the running app.
Traces: R-057, R-025
Status: open (not fixed; needs the owner's decision)

## L-135 Fixed: the setlist screen no longer removes cached charts

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's go-ahead fixed L-134. cacheSongs now only adds records the cache does not have. SetlistView fetches the full library, with charts, when the server lists a song the device has not cached, and otherwise writes nothing. One difference on screen: the song picker shows the cached title and artist, so a song renamed on another device keeps its old name there until the next sync. The export test dropped its block on the song list.
Why: R-057 requires cached songs to keep their charts.
Basis: ACTUAL
Evidence: The new browser test (app/test/e2e/setlist-cache.spec.js) failed on the old code, with the cached song left without its chart, and passes now. npm run test:t11 passed: 165 unit, 21 API and 56 browser tests; ccm_test dropped; live counts 2074 / 86 / 0. The new test and the export tests passed five more runs. The running app still has the old code until its rebuild; until then, Sync now restores the charts, and opening a setlist online removes them again.
Traces: R-057, R-025, L-134
Status: open (reaches the tablet with the app rebuild)

## L-136 App rebuilt with the export screen and the setlist cache fix

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's yes, rebuilt and restarted the app container (slice 5, first step): docker compose up -d --build --no-deps app. The database container was not recreated and no migration was pending.
Why: Client changes reach the running app only through an image rebuild.
Basis: ACTUAL
Evidence: Container healthy; /healthz answered ok. An empty export request was refused with 400, so the route is live and no song was read by it (the refusal in the app log is that request). The served bundle holds the export screen texts. The server loaded the shared client modules inside the image on a made-up empty chart. Before and after: 2074 songs, 46 genres, 40 vibes, 0 setlists, 5 migrations. Not yet checked: an export of the library, and the tablet.
Traces: L-133, L-135
Status: open (acceptance export not run)

## L-137 Every song starts on a new page

Date: 2026-12-21
Stage: build
Type: DECISION
What: After looking at an export in Word, the owner asked for a page break after each song. Page breaks had been out of scope in the plan. SPEC 1.24 (R-136), README and the plan follow. The writer sets "page break before" on each song heading except the first of the file, so the file has no blank page at the end and a song longer than a page still runs on. In a setlist export each setlist title after the first also starts a page, and the first song of a setlist stays under its name.
Why: One song to a page makes the file easier to print and to send song by song.
Basis: ACTUAL
Evidence: The owner's request. New unit test in test/unit/exportDocx.test.js; it fails when the song break is switched off (expected the second and third song to start pages, got none) and passes with it. The test reader (test/docxRead.cjs) now reports newPage. npm run test:t11 passed: 166 unit, the API tests and 56 browser tests; ccm_test dropped; live counts 2074 songs / 46 genres / 40 vibes / 0 setlists. The running app has the old writer until the app container restarts (the server folder is mounted, so no rebuild is needed).
Traces: R-136, L-128, L-136
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-138 Slice 5: the whole library exported

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's yes, restarted the app container (no rebuild; the server folder is mounted) so it runs the writer with page breaks (L-137), then had the running app write one export of the entire library and checked the file against the database with read-only queries. The file is in the session scratch folder, outside the repository, for the owner to open in Word.
Why: Slice 5 of docs/PLAN-export.md: every song in the file with its chart, and the time against the app's 15 second limit.
Basis: ACTUAL
Evidence: POST /api/export/docx {kind: all} answered 200 in 2.1 seconds with a 1,352,536 byte file, against the 15 second limit. The file holds 2074 song headings (2074 songs in the database, every title matched), 2073 page breaks before headings, none before the first song and none anywhere else. It holds 91,686 non-blank chart lines, the same as the database; no song is without chart lines. 50 songs are printed smaller, down to 5 point. Live counts after: 2074 songs / 46 genres / 40 vibes / 0 setlists. Not checked: how the file looks in Word, its page count, the tablet, a setlist export of real setlists (there are none).
Traces: R-135, R-136, R-137, L-136, L-137
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-139 Chords are bold in the Word file

Date: 2026-12-21
Stage: build
Type: DECISION
What: The owner asked for the chords to be bold in the Word files. SPEC 1.25 (R-136), README and the plan follow. A chart line is split into runs and each chord is a bold run. A chord is: each chord of a row of chords as the importer's chord-row rule (decoratedChordAnalysis in chartParser.js) finds them, else every word of a line that is a chord symbol ("C G7 Am", or a lone "G"), else an inline {C} marker, braces included. Setlist pages use the same rule on their text. Courier New Bold has the same advance as the regular face, so the 90 column fit and the chord columns are unchanged.
Why: Chords stand out from the lyrics on paper.
Basis: ACTUAL
Evidence: New unit tests in test/unit/exportDocx.test.js (bold chord rows, markers, a lone chord, no bold for lyrics such as "Am I the one" and "Baby Baby", a setlist page, the same size in a shrunk song); the first fails when chordSpans returns nothing. Read-only probe of all 2074 charts (108,592 lines): the importer's rule bolds 24,923 chord rows (753 of them hold words as well, such as "Intro: G C D" or "(harp solo)", and only their chords are bold); it left out single-space rows such as "C G7 C", so the all-chords rule was added, which bolds 6,789 more lines (357 distinct, mostly a lone chord over a lyric). Not bolded and probably chords: a few rows such as "( G C G C )", "D C G Intro" and "(C#  D)   F". No lyric line was found bolded in the samples read; the probe is not a full read of the file.
Traces: R-136, L-137, L-138
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-140 Whole library exported again, with bold chords

Date: 2026-12-21
Stage: build
Type: CHANGE
What: With the owner's yes, restarted the app container (no rebuild) and had the running app write one more export of the entire library, with the page breaks (L-137) and the bold chords (L-139). The file is in the session scratch folder, outside the repository.
Why: The owner looks through the file in Word to close slice 5.
Basis: ACTUAL
Evidence: npm run test:t11 passed first: 168 unit, the API tests and 56 browser tests. The export answered 200 in 3.6 seconds with a 1,515,050 byte file (15 second limit). It holds 2074 song headings, 2073 page breaks before headings, 91,686 non-blank chart lines (as in the database, L-138), and 99,418 bold runs, all in chart paragraphs; no heading, detail line or other paragraph has a bold run. Live counts after: 2074 songs / 46 genres / 40 vibes / 0 setlists. Not checked: how it looks in Word.
Traces: R-135, R-136, L-138, L-139
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-141 Anti-orphan rule: a song 1 to 3 lines over one page is set one point smaller

Date: 2026-12-21
Stage: build
Type: DECISION
What: The owner asked that a song which would leave 1 to 3 lines at the end on a second page have its font reduced by one so that it fits on one page. The owner answered two questions: only a song one page plus 1 to 3 lines is changed (not the last page of a longer song), and "by one" is one point (10 to 9). SPEC 1.26 (R-136), README and the plan follow. The writer works out how many chart lines the first page holds (the page body, less the heading, the details block with its empty line, and for a setlist the title above) and sets the chart one point smaller when the song is over by 1 to 3 lines; a song already smaller for a wide line goes one point below its own size. Also fixed on the way: an empty chart line took its height from the paragraph mark, which stayed at the style's 10 point, so in a shrunk song the blank lines stayed full height; the mark now has the song's size (this also changes the 50 wide songs, whose blank lines get shorter).
Why: A last page of one to three lines is a waste of paper and hard to read on a stand.
Basis: ACTUAL
Evidence: Measured in Word on this computer (a hidden copy of Word started and closed by the session, and the files read-only): the model of where a page breaks agreed with Word's line count for all 42 combinations of chart size 3 to 9.5 point and 0, 2 or 4 detail lines, and for 60 lines at 10 point with no details block, 59 as the first song of a file and 57 / 55 under a setlist title. The first measurements found three corrections: Word leaves out the heading's space before at the top of a page except on the file's first page; Word uses the larger of the title's space after and the heading's space before; the empty-line height above. Whole library built with the rule and counted by Word: 2464 pages against 2711 with the rule off. 247 songs were set one point smaller, each now on one page; Word and the model agree on whether each of the 2074 songs fits one page; no two-page song has 1 to 3 lines on its second page. One song of 3 pages still ends with 1 to 3 lines on its last page; by the owner's choice it is left alone. New unit tests in test/unit/exportDocx.test.js; each of four changes to the writer (rule off, empty-line mark, setlist title, first song of the file) makes one fail. The unit file twice reported "no tests" with "Cannot read properties of undefined (reading 'config')" for several runs in a row, then passed on every rerun, as in L-132; the cause is still unknown. npm run test:t11 passed: 173 unit, the API tests and 56 browser tests; ccm_test dropped; live counts 2074 songs / 86 tags / 0 setlists. The running app has the old writer until its container restarts.
Traces: R-136, L-137, L-139, L-140
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-142 Whole library exported with the anti-orphan rule

Date: 2026-12-22
Stage: build
Type: CHANGE
What: With the owner's yes, restarted the app container (no rebuild) and had the running app write one more export of the entire library, with page breaks, bold chords and the anti-orphan rule (L-137, L-139, L-141). The file is in the session scratch folder, outside the repository.
Why: The owner looks through the file in Word to close slice 5.
Basis: ACTUAL
Evidence: npm run test:t11 passed first (173 unit, the API tests, 56 browser). The export answered 200 in 4.1 seconds with a 1,571,063 byte file (15 second limit). It holds 2074 song headings, 2073 page breaks and 91,686 non-blank chart lines (as in the database). Word, started hidden and closed by the session, counted 2464 pages for this file: 1699 songs on one page, 364 on two, 9 on three, 1 on four, 1 on six. 247 songs are one point smaller; Word and the page model agree on whether each song fits one page; no two-page song has 1 to 3 lines on its second page; one song of three pages still does, by the owner's choice. Live counts after: 2074 songs / 46 genres / 40 vibes / 0 setlists. Not checked: the file by eye in Word, the tablet.
Traces: R-135, R-136, L-138, L-140, L-141
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-143 Anti-orphan rule widened from 3 lines to 7

Date: 2026-12-22
Stage: build
Type: DECISION
What: After further analysis the owner widened the rule of L-141 from 1 to 3 lines to 1 to 7 lines: reduce the body of the song by one font size, headers and metadata unchanged. SPEC 1.27 (R-136), README and the plan follow. The chart was already the only part resized, so that part needed no change. One point smaller gains 7 lines of a page at 10 point (6 with four detail lines), so a song 7 lines over can still not fit; the writer now shrinks only when one point is enough to put the whole song on its first page, and leaves it alone otherwise, because a smaller song that still spills is worse than either. The owner has not been asked about that guard.
Why: The owner found a last page of up to seven lines still not worth a page.
Basis: ACTUAL
Evidence: Unit tests updated (limit 7, and the guard: with four detail lines a song of 63 lines is shrunk and one of 64 is not); setting the limit back to 3 fails four tests, and removing the guard fails the guard test. Whole library built and counted by Word (a hidden Word started and closed by the session): 2296 pages, against 2464 at 3 lines and 2711 with no rule. 415 songs are one point smaller, each now on one page; Word and the page model agree on whether each of the 2074 songs fits one page; no two-page song has 1 to 7 lines on its second page, and the guard held back no song of the library. Five songs of three or more pages still end with 1 to 7 lines on the last page, by the owner's choice of scope. npm run test:t11 did NOT pass: 174 unit and 21 API tests passed, and 55 of 56 browser tests; ccm_test dropped; live counts unchanged. The one failure is tag-editing.spec.js R-018 "offline export ordering", in its fixture cleanup (HTTP 409 deleting its own song). The trace shows the cause: after the test sets the browser online, the app's sync sends its queued edit (PUT) about 3 ms after the cleanup has read the song and 6 ms before the cleanup deletes it, so the delete's version is stale. That test does not use the Word export. It failed on 5 reruns on its own and once more with the last committed exportDocx.js put back (and restored byte for byte afterwards), so this change is not the cause; it passed in every full run earlier (the last about 25 minutes before), and what changed in the timing is unknown. Not fixed. The running app has the old writer until its container restarts.
Traces: R-136, L-141, L-142
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-144 Fixed: the R-018 browser test no longer races the app's sync

Date: 2026-12-22
Stage: build
Type: CHANGE
What: With the owner's go-ahead fixed the failure recorded in L-143. In tag-editing.spec.js, the test "R-018 offline export ordering ..." now waits, after setting the browser online, until the app's queue of unsent edits is empty, before it returns and the fixture cleanup starts. No product code changed. Also, with the owner's yes, restarted the app container (no rebuild), so the running app now has the 7-line rule of L-143; the whole library was not exported again.
Why: The app sends its queued edit as soon as it is online. The cleanup read the song, the push landed about 3 ms later, and the cleanup's delete then carried a stale version (HTTP 409).
Basis: ACTUAL
Evidence: Before the change the test failed on 6 of 6 runs (5 alone, 1 in the full run) and failed once more with the last committed exportDocx.js; after it, 5 of 5 runs alone passed (about 5 s each) and npm run test:t11 passed: 174 unit, 21 API and 56 browser tests; ccm_test dropped; live counts 2074 songs / 86 tags / 0 setlists. Why the timing changed between 23:55 and 00:25 is still unknown; the fix removes the dependence on it for this test. The same pattern (going online as the last step, then cleanup) may exist in other tests of that file; they have passed so far and were not changed.
Traces: R-018, L-143
Status: closed

## L-145 Whole library exported with the 7-line rule

Date: 2026-12-22
Stage: build
Type: CHANGE
What: With the owner's yes, had the running app (restarted with the 7-line rule in L-144) write one export of the entire library. The file is in the session scratch folder, outside the repository.
Why: The owner looks through the file in Word to close slice 5.
Basis: ACTUAL
Evidence: The export answered 200 in 3.8 seconds with a 1,602,006 byte file (15 second limit). It holds 2074 song headings, 2073 page breaks, 91,686 non-blank chart lines (as in the database) and 99,418 bold runs, all in chart paragraphs. Word, started hidden and closed by the session, counted 2296 pages for this file: 1867 songs on one page, 196 on two, 9 on three, 1 on four, 1 on six. 415 songs are one point smaller; Word and the page model agree on whether each of the 2074 songs fits one page; no two-page song has 1 to 7 lines on its second page; five songs of three or more pages still do, outside the owner's scope. Live counts after: 2074 songs / 46 genres / 40 vibes / 0 setlists. Not checked: the file by eye in Word, the tablet.
Traces: R-135, R-136, L-142, L-143, L-144
Status: closed (the owner looked through the whole-library export in Word and found it fine, L-146)

## L-146 Slice 5 accepted: the whole-library export read well in Word

Date: 2026-12-22
Stage: build
Type: CHANGE
What: The owner exported the whole library, looked through the file in Word, and said it looks fine. Slice 5 of docs/PLAN-export.md is closed: README.md loses "not accepted yet" and its paragraph about being built on made-up songs only, the plan row is marked done, SPEC 1.28 takes R-135, R-136 and R-137 out of to_build, and the open statuses of L-137 to L-145 are closed. Before the look, the owner also corrected in the editor the two charts that the wide-line rule had set at 5 and 5.5 point (Foggy Dew, line 17 of 55, 171 characters; Schnitzelbank Song, line 67, 155 characters): each had a chord row or a verse run together on one line. The songs set at 8 to 9.5 point were looked at and are fine.
Why: The plan names the owner's look through the file in Word as the end of the slice.
Basis: ACTUAL
Evidence: After the edits the live library (read-only, GET /api/export) has natural chart sizes 8 pt: 6 songs, 8.5 pt: 5, 9 pt: 11, 9.5 pt: 26, 10 pt: 2026, none smaller. The owner's look was at a file exported by the owner, not the file of L-145; the session did not make or open it. Not checked: the tablets picking up the new client build; a setlist export of real setlists (none exist); other machines and fonts in Word. The code and the data were not changed by this entry.
Traces: R-135, R-136, R-137, L-137, L-145
Status: closed

## L-147 README restructured; internals moved to two new documents

Date: 2026-12-25
Stage: build
Type: CHANGE
What: At the owner's request, README.md was reordered to the readme-tighten default structure. Chart rendering, song version, migration and sync detail moved to docs/ARCHITECTURE.md; cleanup, held-back song, loader and parser detail moved to docs/IMPORT.md. With the owner's yes, the validation status now gives the latest logged results (174 unit, 21 API, 56 browser, 225 pytest; R-118 and R-119 accepted) and the migration example is 0006. Stale history and links to git-ignored files were removed; Configuration, Skills and Attribution sections were added. Section links in app/README.md and pipeline/README.md follow.
Why: The README was long, had out-of-date status and did not follow the default structure.
Basis: ACTUAL
Evidence: A script check found every relative link and anchor in the five documents resolving and none pointing at an ignored file. No tests were run; the counts are those of L-144 and the 2026-12-20 pytest result. SPEC evidence references to README line numbers were not updated (see L-042).
Traces: R-125, L-042, L-104, L-120, L-121, L-144
Status: closed
