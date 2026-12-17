# Close-out: Chord_Chart_Manager

Date: 2026-12-16
SPEC version: 1.1
Tier: T1

Suite at HEAD plus the close-out edits: `npm.cmd run test:t11` exit 0 (124 unit, 10 API, 44 E2E passed, 0 failed, 0 skipped; scratch database dropped; main counts unchanged at 122 songs / 86 tags / 0 setlists); pytest 184 passed on a scratch database that was dropped.

## Baseline vs final

Measured the same way as BASELINE.md (`git ls-files` extensions, tests being app/test, pipeline/tests and the two runner configs); the method reproduces the baseline's 12,736 and 13,477 at commit 6d0f431.

| Measure | Baseline | Final |
| --- | --- | --- |
| Tests passed (Vitest unit) | 159 (21 files) | 124 (17 files) |
| Tests passed (API integration) | 9 | 10 |
| Tests passed (Playwright E2E) | 52 | 44 |
| Tests passed (pytest) | 177 | 184 |
| Failed / skipped | 0 / 0 | 0 / 0 |
| Runtime, `npm run test:t11` end to end | about 225 s | 234 s in the close-out run (176 s in the run before it); within run-to-run noise |
| Runtime, pytest | 2.5 s | 2.4 s |
| Coverage | no tool installed | no tool installed |
| Source lines | 12,736 (11,448 without app/src/index.css) | 12,383 (11,095), net -353 |
| Test lines | 13,477 | 11,786, net -1,691 |
| Test-to-source ratio | 106% (B12 cap 35%) | 95%; the cap is not met (see Not touched) |
| Files in Chord_Chart_Manager/ | 142 | 137 (the count includes the new trim docs and log) |
| Dependencies | app 2 runtime, 6 dev; server 2 runtime; pipeline 1 runtime, 1 test | unchanged |
| Deepest call chain | about 6 levels (syncWithServer, pushPendingSongs, acknowledgeSongUpdate, transact, openDb) | unchanged; all five functions still in cache.js |
| Main database after the runs | 122 / 86 / 0 | 122 / 86 / 0 |

The API count rose by one (the R-128 test) and the pytest count rose because parametrized cases count one each.

## Requirement coverage

One row per active R-ID (128: 106 MUST, 22 SHOULD). "What verifies it" is the test title or pytest function whose title or comment names the R-ID; at most two are shown. R-IDs without a test are listed as open items, not as passes.

| R-ID | Priority | Title | What verifies it | Result |
| --- | --- | --- | --- | --- |
| R-001 | MUST | Text search | clears prior search rows for a successful empty cache projection while the ...; clears the final matching cached row when a pending delete arrives during a... (+2 more) | pass |
| R-002 | MUST | Filter combination | combined category filters work from cache offline and chart swipe follows f...; online filters overlay pending create, edit, and delete projections until a... (+3 more) | pass |
| R-003 | MUST | Genre filter scope | filters cached pending edits and local songs with online-equivalent OR/AND ...; keeps secondary genres and equal names in different categories distinct | pass |
| R-004 | MUST | Same-name Genre and Vibe stay distinct | keeps secondary genres and equal names in different categories distinct | pass |
| R-005 | MUST | Era derivation | derives Era from an exact release year and leaves missing years unset; uses OR within each selected category, AND across categories, and derives E... | pass |
| R-006 | SHOULD | Song sorting | sorts offline primary Genre changes and explicit clears from the cached pro... | pass |
| R-007 | MUST | Chart navigation follows visible order | combined category filters work from cache offline and chart swipe follows f... | pass |
| R-008 | SHOULD | Filter reset controls | category All clears one filter category, Clear all clears every one, and ro... | pass |
| R-009 | MUST | Song row key badge | category All clears one filter category, Clear all clears every one, and ro... | pass |
| R-010 | SHOULD | Filter option source | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-011 | MUST | Editable song fields | a delayed editor save cannot override Back or a newer editor session; song, tag, setlist, and entry API contract on migrated ccm_test | pass |
| R-012 | MUST | Editor requires a title | the editor refuses an empty title and the bottom navigation is hidden on ch... | pass |
| R-013 | SHOULD | Server title and artist defaults | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-014 | MUST | Release year range | release year, R-066 song-create replay, R-049 repeated setlist song | pass |
| R-015 | MUST | Era is read-only | derives Era from an exact release year and leaves missing years unset | pass |
| R-016 | MUST | Assignments only from managed definitions | Genre and Vibe edits work offline and stale sync keeps the server version; EditView uses assigned chips and existing definitions with stable primary p... (+8 more) | pass |
| R-017 | MUST | Server validation of assignments | a rejected offline create is corrected in EditView and creates exactly one ...; existing definitions reject unknown/ambiguous assignment atomically and loc... (+2 more) | pass |
| R-018 | MUST | Primary Genre editing rules | EditView uses assigned chips and existing definitions with stable primary p...; offline export ordering promotes the first name-ordered secondary and re-ad... (+2 more) | pass |
| R-019 | SHOULD | Implicit primary on save | preserves the selected primary genre while normalizing assignments | pass |
| R-020 | SHOULD | Artist autocomplete | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-021 | MUST | Song delete | deleting a persisted song offline queues and acknowledges the delete after ...; cancels an unsent local song create and its queued edits on delete (+1 more) | pass |
| R-022 | MUST | Unchanged chart preserved | chart anchors and colliding labels stay visible through unchanged, edited a...; offline metadata save preserves legacy structure, then chart edit syncs and... (+3 more) | pass |
| R-023 | MUST | Reading never writes | an ordinary chart is unchanged by opening it and by a metadata-only save | pass |
| R-024 | MUST | Online new song bypasses the queue | none | not built (SPEC to_build, absent at review); no test |
| R-025 | MUST | Online edits go through the queue | none found | gap (open item) |
| R-026 | MUST | Chart rendering | chart anchors and colliding labels stay visible through unchanged, edited a... | pass |
| R-027 | MUST | Chart text recognition | online save preserves decorated chord order through storage, API, transpose...; saving a legacy decorated source refreshes structure, then reload renders a... (+8 more) | pass |
| R-028 | SHOULD | Overlapping chord labels | chart anchors and colliding labels stay visible through unchanged, edited a... | pass |
| R-029 | MUST | Non-wrapping paired rows | ignores navigation gestures originating in horizontally scrollable paired rows; keeps the existing chart-line guard and permits rows without horizontal ove... | pass |
| R-030 | MUST | Blank lines | ordinary chart blanks survive online and offline save, sync, and reopen; preserves normalized internal blank lines in ordinary chart text (+1 more) | pass |
| R-031 | MUST | Chart header | chart metadata stays below title while scrolling and remains usable across ...; shows assigned genres with primary first, then secondary assignments (+2 more) | pass |
| R-032 | SHOULD | Malformed chord anchors | chart anchors and colliding labels stay visible through unchanged, edited a...; malformed-anchor warnings remain visible and themed in Light and Dark (+1 more) | pass |
| R-033 | MUST | Parser parity and UTF-16 columns | parses the ordinary plain-text body shape emitted by DOCX ingestion; matches the shared Python ordered-row recognition and chord spans (+28 more) | pass |
| R-034 | MUST | Transpose | preserves chord quality while moving root and slash bass; spells flat target keys with flats (+2 more) | pass |
| R-035 | MUST | Capo | derives conventional displayed and sounding keys | pass |
| R-036 | MUST | Conservative transposition | online save preserves decorated chord order through storage, API, transpose...; saving a legacy decorated source refreshes structure, then reload renders a... (+6 more) | pass |
| R-037 | MUST | Starting key and reset | resolves %s | pass |
| R-038 | MUST | Save key | keeps song-list saves on the song preference fields | pass |
| R-039 | MUST | Original key isolation | Original key stays separate from transposition, capo, and setlist overrides | pass |
| R-040 | MUST | Swipe navigation | cached charts open promptly on song selection, swipe, and browser-offline n...; ignores navigation gestures originating in horizontally scrollable paired rows (+1 more) | pass |
| R-041 | SHOULD | Bottom navigation hidden | the editor refuses an empty title and the bottom navigation is hidden on ch... | pass |
| R-042 | MUST | Auto-scroll controls | auto-scroll is manual, timed, continues through manual scrolling, and is cl...; keeps the documented speed range, step, and default (+4 more) | pass |
| R-043 | MUST | Auto-scroll behavior | auto-scroll is manual, timed, continues through manual scrolling, and is cl...; treats an active 10-second frame gap as suspended time, then resumes normally (+5 more) | pass |
| R-044 | SHOULD | Theme | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-045 | SHOULD | Chart text size | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-046 | MUST | Create setlist | trims the name and preserves a date-only value without conversion; rejects blank names and invalid calendar dates | pass |
| R-047 | MUST | Edit setlist metadata | clears optional date and notes; rejects blank names and invalid calendar dates | pass |
| R-048 | MUST | Delete setlist | none found | gap (open item) |
| R-049 | MUST | Add entry, duplicates allowed | the add-song picker offers a song already in the setlist, online and offline; release year, R-066 song-create replay, R-049 repeated setlist song (+3 more) | partial: add-song key and capo validation not built (picker test only) |
| R-050 | MUST | Key override validation | a setlist key override must be a supported key name; validates key names and capo range | pass |
| R-051 | MUST | Reorder | song, tag, setlist, and entry API contract on migrated ccm_test | pass |
| R-052 | MUST | Remove entry | none found | gap (open item) |
| R-053 | MUST | Edit entry | keeps omitted fields omitted and trims only the supplied note; clears key, capo, and note independently with null (+1 more) | pass |
| R-054 | MUST | Entry overrides when performing | resolves %s | pass |
| R-055 | MUST | Save to setlist | Original key stays separate from transposition, capo, and setlist overrides; saves setlist context to the specific setlist entry | pass |
| R-056 | SHOULD | Setlist list order | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-057 | MUST | Offline cache | cached song list appears before an unreachable online request and on browse...; successful new-song save caches the first chart open for a later offline re... | pass |
| R-058 | MUST | Offline song changes | ordinary chart blanks survive online and offline save, sync, and reopen; offline metadata save preserves legacy structure, then chart edit syncs and... (+6 more) | pass |
| R-059 | MUST | Offline setlist changes | stale setlist sync discards the whole local aggregate and shows the server ...; a server-deleted song dependency conflicts without retaining the queued entry (+10 more) | pass |
| R-060 | MUST | Temporary local IDs | a lost song-create response replays its frozen body and maps dependent setl...; online editing of a pending local song preserves its ID redirect and later ... (+5 more) | pass |
| R-061 | MUST | Sync triggers | none found | gap (open item) |
| R-062 | MUST | Push then pull | keeps frozen category payload and base token during an in-flight update, th...; rebases edits made while an earlier offline revision awaits acknowledgement (+6 more) | pass |
| R-063 | MUST | Server wins | stale setlist sync discards the whole local aggregate and shows the server ...; a server-deleted song dependency conflicts without retaining the queued entry (+6 more) | partial: setlist 400 as server-wins not built (song path tested) |
| R-064 | MUST | Rejected local create stops sync | keeps a queued local create when the server rejects it with 400 | pass |
| R-065 | MUST | Version tokens | an online editor delete of a current song removes it from the server and th...; an online editor delete of a stale song keeps the server version and report... (+3 more) | pass |
| R-066 | MUST | Idempotent writes | a lost song-create response replays its frozen body and maps dependent setl...; a lost song-update response replays its receipt and preserves a newer edit ... (+4 more) | pass |
| R-067 | SHOULD | Delete of a missing song | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-068 | MUST | Cache-first display | cached charts open promptly on song selection, swipe, and browser-offline n...; cached song list appears before an unreachable online request and on browse... (+20 more) | pass |
| R-069 | SHOULD | One sync at a time across tabs | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-070 | MUST | Settings sync panel | setlist conflicts stay visible after a later unrelated push failure and reload | pass |
| R-071 | SHOULD | Conflict notices are cumulative | none | not built (SPEC to_build, absent at review); no test |
| R-072 | MUST | Offline creation time | keeps a real offline creation timestamp through cache edits and replaces it...; uses server created_at when a newer edit lands during an in-flight create, ... | pass |
| R-073 | SHOULD | Later editor save wins | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-074 | MUST | Manage definitions | late category load cannot update a different management view; Settings manages Genre and Vibe definitions with explicit assignment decisions | pass |
| R-075 | MUST | Definition changes are online-only | Settings manages Genre and Vibe definitions with explicit assignment decisions | pass |
| R-076 | MUST | Delete an in-use definition | Settings manages Genre and Vibe definitions with explicit assignment decisions; song, tag, setlist, and entry API contract on migrated ccm_test (+1 more) | pass |
| R-077 | SHOULD | Primary after definition removal | none | not built (SPEC to_build, absent at review); no test |
| R-078 | MUST | Definition names | definition names are unique per category ignoring case and whitespace runs | pass |
| R-079 | MUST | Installable offline shell | the production app shell loads | pass |
| R-080 | MUST | Health check | t11-runner.cjs asserts main /healthz is 200 after each run | partial: runner check, no named test |
| R-081 | MUST | Library stats | t11-runner.cjs and t11MainCounts.test.js check /api/stats totals | partial: runner check, no named test |
| R-082 | MUST | Migrations at startup | does not begin listening when migration startup fails; sorts numbered SQL files and rejects malformed names or sequence gaps (+5 more) | pass |
| R-083 | MUST | API error shape | none found | gap (open item) |
| R-084 | SHOULD | SPA fallback | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-085 | MUST | Batch parse outputs | test_parser_extracts_metadata_and_song_boundaries; test_batch_report_surfaces_tab_diagnostic_without_lyrics | pass |
| R-086 | MUST | Song boundaries | test_only_effective_outline_headings_start_songs; test_nonheading_bold_and_tabs_do_not_create_song_boundaries (+7 more) | pass |
| R-087 | MUST | Alternate-key headings | test_parenthesized_heading_key_sets_capo_without_becoming_artist; test_parenthesized_heading_key_with_incompatible_quality_is_blocking (+1 more) | pass |
| R-088 | MUST | Opening metadata | test_opening_metadata_is_bounded_and_separate_from_performance_key; test_opening_original_key_bpm_accepts_bounded_separator_spacing (+3 more) | pass |
| R-089 | MUST | Primary Genre provenance | test_scratch_database_genres_beside_a_primary_respect_the_total_limit_and_k...; test_batch_report_surfaces_tab_diagnostic_without_lyrics (+2 more) | pass |
| R-090 | MUST | Loader preflight | a legacy NULL-source chart is returned as null and stays NULL through no-op...; parses the ordinary plain-text body shape emitted by DOCX ingestion (+37 more) | pass |
| R-091 | MUST | Per-song validation blocks the batch | test_ambiguous_artist_resolution_is_explicit | pass |
| R-092 | MUST | Dry-run preview | test_direct_loader_preflight_rejects_before_sql; test_reimport_updates_only_what_the_document_changed_and_keeps_app_edits_an... | pass |
| R-093 | MUST | Chart diff file | test_chart_differences_go_to_a_private_file_and_an_unchanged_run_writes_none | pass |
| R-094 | MUST | Song matching | test_match_key_ignores_case_quote_and_dash_style_and_spacing | pass |
| R-095 | MUST | Three-way update | test_three_way_merge_rules | pass |
| R-096 | MUST | Conflicts and take-document | test_three_way_merge_rules; test_a_conflict_keeps_its_baseline_and_a_taken_or_equal_field_moves_it_forward (+2 more) | pass |
| R-097 | MUST | Held renames | test_a_respelled_title_updates_in_place_and_a_new_title_is_held_as_a_possib... | pass |
| R-098 | MUST | Removed songs | test_songs_removed_from_a_document_are_reported_and_never_deleted | pass |
| R-099 | MUST | Primary Genre on update | test_a_missing_primary_genre_is_set_from_the_document_and_an_existing_one_i... | pass |
| R-100 | MUST | Inserts and categories | test_insert_only_loader_preview_skip_collisions_atomicity_and_concurrency; test_ambiguous_artist_resolution_is_explicit | pass |
| R-101 | MUST | Import baselines | test_a_missing_baseline_table_is_reported_with_the_fix; test_record_baseline_refuses_options_that_change_songs (+1 more) | pass |
| R-102 | MUST | Atomic load | test_a_failure_rolls_back_updates_and_inserts_together | pass |
| R-103 | MUST | Suppressed error details | test_cli_jsonb_failure_suppresses_chart_content_context | pass |
| R-104 | MUST | Import advances versions | test_reimport_updates_only_what_the_document_changed_and_keeps_app_edits_an... | pass |
| R-105 | MUST | Enrichment scope | test_loader_enriches_only_when_asked_and_only_after_a_committed_load; test_scratch_database_fills_only_gaps_for_the_run_documents_and_rerun_is_a_... | pass |
| R-106 | MUST | Fill only gaps | test_only_missing_fields_are_asked_for_and_kept; test_unknown_duplicate_and_excess_labels_are_dropped (+4 more) | pass |
| R-107 | MUST | Enrichment label rules | test_a_song_whose_only_genre_is_its_primary_gets_secondary_genres_up_to_thr... | pass |
| R-108 | MUST | Gemini request content | test_a_song_with_every_gap_needs_one_gemini_call_and_no_other_provider; test_a_song_with_a_secondary_genre_or_any_vibe_gets_no_new_labels (+9 more) | pass |
| R-109 | MUST | Gemini value validation | test_invalid_gemini_values_are_not_kept | pass |
| R-110 | MUST | Enrichment limits | test_gemini_cap_stops_calls_and_reports_the_remaining_songs; test_without_a_gemini_key_gaps_are_reported_and_nothing_is_sent (+3 more) | not built (SPEC to_build, absent at review); no test |
| R-111 | MUST | Provider bounds | test_gemini_requests_use_the_twenty_second_timeout_and_bounds; test_an_oversized_gemini_request_is_not_sent (+2 more) | pass |
| R-112 | MUST | Enrichment report | test_the_report_distinguishes_no_usable_labels_from_an_unusable_answer; test_the_key_appears_only_in_its_header_and_never_in_the_report | pass |
| R-113 | MUST | Rerun is a no-op when complete | test_a_complete_song_makes_no_requests; test_only_missing_fields_are_asked_for_and_kept (+1 more) | pass |
| R-114 | MUST | One-command import | none found | gap (open item) |
| R-115 | MUST | Backup | backup writes a verified ccm_test archive and keeps the newest; restore ref... | pass |
| R-116 | MUST | Restore | backup writes a verified ccm_test archive and keeps the newest; restore ref... | pass |
| R-117 | SHOULD | Safety backups follow normal retention | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-118 | MUST | Full corpus imported | four end-to-end import cases; run by hand, not run in this trim | open: manual, not verified |
| R-119 | MUST | Physical tablet acceptance | physical tablet checklist; not run | open: manual, not verified |
| R-120 | MUST | Song capo and BPM ranges | none | not built (SPEC to_build, absent at review); no test |
| R-121 | SHOULD | Request timeouts and pool resilience | none | not built (SPEC to_build, absent at review); no test |
| R-122 | MUST | Parser output stability | process rule (before/after parse comparison); no automated check | open: manual, not verified |
| R-123 | MUST | Applied migrations are immutable | none found | gap (open item) |
| R-124 | MUST | Full test run before changes | rejects missing URL, stale isolation flag, and main-stack URL before writes; requires the server identity to confirm the scratch database (+2 more) | pass |
| R-125 | SHOULD | Authoritative documents | none | not built (SPEC to_build, absent at review); no test |
| R-126 | SHOULD | Production compose label | none | not built (SPEC to_build, absent at review); no test |
| R-127 | MUST | Text and focus contrast | chart text, top bar, form input, offline banner and focus outline meet cont...; danger text meets contrast on effective surfaces in Light and Dark (+3 more) | pass |
| R-128 | MUST | Existing artist spelling is kept | an artist name that matches an existing artist ignoring case keeps the exis... | pass |

## Trim results

60 findings: 42 applied, 2 applied in part, 1 kept (promoted), 1 moot, 3 declined, 11 deferred. None was blocked. The earlier report TRIM-REPORT.md is the only one.

| Finding | Subject | Result | Commit or reason |
| --- | --- | --- | --- |
| T-001 | Song-load invalidation markers and storage diagnostics | applied | 2f16db2 |
| T-002 | Stale or false comments | applied | 1f5f499 |
| T-003 | Settings Server panel advising a LAN-IP VITE_API_URL (SPEC to_delete) | applied | e0f5d26 |
| T-004 | useSong refresh callback (SPEC to_delete) | applied | e0f5d26 |
| T-005 | Static app/public/manifest.json (SPEC to_delete) | applied | e0f5d26 |
| T-006 | Legacy `tags` and `query` filter parameters (SPEC to_delete) | applied | e0f5d26 |
| T-007 | latestRequestGate.js single-call-site module | applied | 6c3d16d |
| T-008 | Duplicate sameEditValue | applied | 6c3d16d |
| T-009 | Redundant guards the callers rule out | applied | 69bb2f6 and 2f16db2 (the songLoading part moved to T-001) |
| T-010 | Parameters with one value | applied | 69bb2f6 |
| T-011 | Duplicate canonical JSON serializer | applied | bfc68cb |
| T-012 | LAN-IP setup comment in api.js (SPEC to_delete) | applied | e0f5d26 |
| T-013 | Enrichment Settings fields that nothing varies | applied | 9940f0f (three test lines edited with approval) |
| T-014 | Pass-through wrappers | applied | 69bb2f6 |
| T-015 | Math.random UUID fallback | applied | 69bb2f6 |
| T-016 | Legacy queue shim adding operation_id to old queued updates | applied | 69bb2f6 |
| T-017 | Unused exports and dead `Vibe` category branches | applied | e0f5d26 (the exports only; the functions are used internally) |
| T-018 | Stale .gitignore patterns | applied | e0f5d26 |
| T-019 | Pre-lock definition read in mutateTagDefinition | declined | owner kept the pre-lock read |
| T-020 | TagPanel Tempo and Vibe sort keys (SPEC to_delete) | applied | e0f5d26 |
| TT-001 | songLoading tests for invalidation markers and storage diagnostics | applied | 2f16db2 |
| TT-002 | Unit test of the latestRequestGate helper | applied | 6c3d16d |
| TT-003 | parserBridge string-transform test | applied | 81f8f8f |
| TT-004 | Source-text test for removed providers | applied | 81f8f8f |
| TT-005 | Every test names a superseded v1 FR-ID | applied | f1392ad (mapping in log L-026) |
| TT-006 | Fixture-teardown self-tests | applied | 81f8f8f (fixture cleanup cc443e2) |
| TT-007 | Danger-text contrast tests and their helper | kept | promoted to R-127; tests kept and retagged, f1392ad |
| TT-008 | Tests for R-006 (SHOULD), song sorting | applied | 9795131 |
| TT-009 | Tests for R-020 (SHOULD), artist autocomplete | applied | 9795131 |
| TT-010 | Tests for R-044 (SHOULD), theme | applied | 9795131 (narrowed: contrast assertions kept for R-127) |
| TT-011 | Tests for R-045 (SHOULD), chart text size | applied | 9795131 |
| TT-012 | Test cases for R-028, R-032 and R-010 (SHOULD) | applied | 9795131 (the malformed-anchor test kept for R-127) |
| TT-013 | songLoading race and 404 failure-mode cases | declined | owner kept the songLoading failure-mode tests |
| TT-014 | offlineSync in-flight and lost-response failure-mode cases | declined | owner kept the offlineSync failure-mode tests |
| TT-015 | setlistOverrides cases for one rule | applied | 3d5f600 |
| TT-016 | Pipeline tab-geometry cases | applied | 3d5f600 (smaller saving than estimated: most cases were already parametrized) |
| TT-017 | Pipeline preflight rejection cases | applied | 3d5f600 |
| TC-001 | parse_songs is 502 lines | deferred | owner deferral |
| TC-002 | Other long chart_parser.py functions | deferred | owner deferral |
| TC-003 | Long loader and batch functions | deferred | owner deferral |
| TC-004 | JS parser parseChartBody and decoratedChordAnalysis | deferred | owner deferral |
| TC-005 | Long server write functions | deferred | owner deferral |
| TC-006 | loadChartSong is 178 lines | moot | loadChartSong shrank with T-001 (2f16db2) |
| TC-007 | EditView.save is 128 lines and builds the local projection three times | deferred | owner deferral (do with R-024) |
| TC-008 | Save-locally-then-sync sequence repeated | deferred | owner deferral (do with R-024) |
| TC-009 | Receipt and UUID logic repeated | applied | bfc68cb |
| TC-010 | Version timestamp format repeated | applied | bfc68cb |
| TC-011 | Queue-operation reset block repeated | applied | 6c3d16d |
| TC-012 | IndexedDB multi-request barrier repeated in two styles | deferred | owner deferral |
| TC-013 | queueSetlistMutation is 82 lines, nested 5 levels | deferred | owner deferral |
| TC-014 | ChartView.saveTransposition is 73 lines | deferred | owner deferral (do with R-024) |
| TC-015 | chartRenderer measurement and lyric line | deferred | owner deferral |
| TC-016 | SetlistView handler boilerplate | applied | 6c3d16d |
| TC-017 | localStorage access helper written four times | applied in part | 6c3d16d; the songLoading copy was removed by T-001 instead (L-016) |
| TC-018 | feel and genre aliases computed in three places | applied | 6c3d16d |
| TC-019 | Definition-name normalization repeated | applied in part | 6c3d16d; the server copy left (L-016) |
| TC-020 | resolveTagDefinitionSet normalizes each name three times | applied | 6c3d16d |
| TC-021 | Names that do not say what they hold | applied | 6c3d16d |
| T-021 | Calendar checks in the song version-token validator | applied | ac98977 |
| T-022 | Saving a song respells the shared artist row | applied | bbd857e |

## Not touched, and why

- Deferred by the owner: TC-001 to TC-005 (long parser, loader and server functions; high risk under R-122 and R-033), TC-007, TC-008 and TC-014 (to be done with R-024), TC-012, TC-013 and TC-015.
- Declined by the owner: T-019 (pre-lock read in mutateTagDefinition), TT-013 and TT-014 (failure-mode tests guarding the offline queue). These and the SHOULD tests that were kept are why the test ratio is 95% against a 35% cap; removing more would mean removing acceptance tests.
- TC-017 and TC-019 are applied only in part (log L-016).
- EVIDENCED units kept (report section 3): the navigation session token in App.jsx, the late-category-load guard in TagDefinitionManager.jsx and the definition-race 409s in mutateTagDefinition.
- SPEC components kept by owner decision DEC-13: the VITE_API_URL override, docker-compose.prod.yml, the ENRICH_* settings, infra/, and the unused song_enrichment_runs table.
- UNKNOWN items from the review, all answered on 2026-12-15: U-1 (drop the invalidation marker; T-001), U-2 (keep the test hooks with a comment; but see L-022), U-3 (format-only version tokens; T-021), U-4 (keep an existing artist's spelling; T-022, R-128), U-5 (apply the tier to SHOULD tests, keep failure-mode tests).
- Code the review did not trace: none recorded.

## Open items

Verification gaps for MUST requirements, accepted by the owner on 2026-12-16 for a new session:

- No test found: R-025 (online edits go through the queue), R-048 (delete setlist), R-052 (remove entry), R-061 (sync triggers), R-083 (API error shape, 500 hidden), R-114 (import-documents), R-123 (applied migrations immutable; the runner tests cover bookkeeping only).
- Not built and not tested (SPEC to_build, absent at review): R-024, R-110 and R-120 (MUST); R-071, R-077, R-121, R-125 and R-126 (SHOULD). Partly built: R-049 (no key and capo validation on Add song) and R-063 (setlist 400 not server-wins).
- Manual or process only: R-118, R-119, R-122.
- Runner checks only, no named test: R-080, R-081.
- The coverage search used test tags, titles and keyword searches of test bodies, not a full trace; "none found" means none found.

Open PROPOSAL entries in docs/ENGINEERING_LOG.md (owner answers needed):

- L-006: the Vibe to Feel mapping in tagMutations.js kept for the unit tests.
- L-014: after T-022 no app path corrects an artist's casing, while docs/UPDATE_PLAN.md:56 says the app renames them.
- L-018: the dead invalidationStorage and diagnostics arguments in songLoading.test.js were removed in L-026; the status is still open for the owner to set.
- L-022: the sync-pull test hook has only a unit-test consumer; remove it and its unit test?
- L-024: five SPEC test-evidence lines name removed tests and several line numbers moved.
- L-027: 30 comment lines in 5 source files cite v1 FR-IDs; no SPEC requirement names Word tab normalization.

Promotion candidates (report section 3, still open): the navigation session token (add to R-011 or a new SHOULD), the late category load guard (R-074), and the definition-race 409s (R-076). The artist-casing candidate was answered by R-128.

Doc drift:

- SPEC constraint at line 1144 and component "docs/ (gitignored)" at line 1234 are wrong: docs/ is tracked and only docs/v1/ is ignored.
- SPEC R-125 names docs/HANDOFF.md, which moved to docs/v1/HANDOFF.md.
- SPEC DC-12 says both "Compose passes only GEMINI_API_KEY" and that it passes ENRICH_* (R-110); the second is the to_build target.
- app/README.md (the app-level file, not the project README) still reports 153 unit and 112 pytest tests from 2026-10-29 and says test names cite `docs/REQUIREMENTS.md`; pipeline/README.md and app/README.md still state usage that R-125 wants removed.
- docs/EngineeringLog.md is superseded by docs/ENGINEERING_LOG.md; the owner will merge the logs.
- Fixed in the project README at close-out: the pipeline image installs requirements-test.txt, test names cite SPEC R-IDs, and the validation status shows the final counts.

## Gate report

<gate_report stage="close_out" date="2026-12-16">
  <check n="1" result="pass">The suite is green at HEAD: T11 exit 0 (124 unit, 10 API, 44 E2E) and pytest 184, both run after the last test and README edits.</check>
  <check n="2" result="gap-accepted">Not every active R-ID has verification at T1 depth: 7 MUST items have no test found, 3 MUST items are not built (R-024, R-110, R-120) and 2 are partly built (R-049, R-063), 3 are manual or process only, and 2 rest on runner checks. The owner accepted these as open items on 2026-12-16.</check>
  <check n="3" result="pass">Baseline and final were measured by the same method, which reproduces the baseline numbers at commit 6d0f431.</check>
  <check n="4" result="pass">All 60 findings have a result above; every applied finding is named in a CHANGE entry (L-003 to L-027; TT-009, TT-011, TC-018 and TC-020 through the ranges in L-015 and L-023).</check>
  <check n="5" result="pass">Every unapplied code finding (T-019, TC-001 to TC-005, TC-007, TC-008, TC-012 to TC-015, and the two partial TC items) appears under Not touched, and why.</check>
  <check n="6" result="pass">No past log entry changed except its Status (L-020, set to accepted on the owner's instruction).</check>
  <check n="7" result="pass">README.md was updated in the sections the code and the report's doc drift invalidated; it documents no non_goals or later items. The README still contains older, unchecked sections outside those.</check>
  <summary>All approved findings are applied (42 applied, 2 in part, 1 kept, 1 moot, 3 declined, 11 deferred, 0 blocked). Source fell 353 lines and tests 1,691; the ratio is 95% against a 35% cap, which cannot be met without removing acceptance tests. The suite is green with main data unchanged. Open: MUST verification gaps (R-025, R-048, R-052, R-061, R-083, R-114, R-123), unbuilt SPEC items (R-024, R-120 and others), manual items R-118, R-119 and R-122, six open proposals, the deferred TC findings and SPEC doc drift. These go to a new session.</summary>
</gate_report>
