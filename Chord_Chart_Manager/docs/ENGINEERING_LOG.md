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
Status: open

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
Status: open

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
Status: open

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
Status: open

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
Status: active
