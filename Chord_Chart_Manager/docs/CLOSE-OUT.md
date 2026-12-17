# Close-out: Chord_Chart_Manager

Date: 2026-12-16
Follow-up: 2026-12-16 - updated by Stage 6 (see Follow-up results)
SPEC version: 1.3
Tier: T1

Suite at HEAD after the follow-up (2026-12-16): `npm.cmd run test:t11` exit 0 (128 unit, 20 API, 48 E2E passed, 0 failed, 0 skipped; scratch database dropped; main counts unchanged at 122 songs / 86 tags / 0 setlists); pytest 184 passed on a scratch database that was dropped. At the end of the trim: 124 unit, 10 API, 44 E2E and pytest 184.

## Baseline vs final

Measured the same way as BASELINE.md (`git ls-files` extensions, tests being app/test, pipeline/tests and the two runner configs); the method reproduces the baseline's 12,736 and 13,477 at commit 6d0f431.

| Measure | Baseline | Final |
| --- | --- | --- |
| Tests passed (Vitest unit) | 159 (21 files) | 128 (18 files) |
| Tests passed (API integration) | 9 | 20 |
| Tests passed (Playwright E2E) | 52 | 48 |
| Tests passed (pytest) | 177 | 184 |
| Failed / skipped | 0 / 0 | 0 / 0 |
| Runtime, `npm run test:t11` end to end | about 225 s | unit 15.6 s, API 14.6 s, E2E 5.2 min in the last Stage 6 run (the trim close-out run took 234 s end to end); the rise was not investigated |
| Runtime, pytest | 2.5 s | 2.4 s |
| Coverage | no tool installed | no tool installed |
| Source lines | 12,736 (11,448 without app/src/index.css) | 12,427 (11,139), net -309 |
| Test lines | 13,477 | 12,064, net -1,413 |
| Test-to-source ratio | 106% (B12 cap 35%) | 97%; the cap is not met (see Not touched) |
| Files in Chord_Chart_Manager/ | 142 | 140 (the count includes the trim and follow-up docs and logs) |
| Dependencies | app 2 runtime, 6 dev; server 2 runtime; pipeline 1 runtime, 1 test | unchanged |
| Deepest call chain | about 6 levels (syncWithServer, pushPendingSongs, acknowledgeSongUpdate, transact, openDb) | not re-measured in Stage 6; FU-037 changed the new-song save path in EditView |
| Main database after the runs | 122 / 86 / 0 | 122 / 86 / 0 |

The API count rose by one at the trim (the R-128 test) and the pytest count rose because parametrized cases count one each. Stage 6 added 10 API tests, 4 unit tests net (the R-123 cases are parametrized; one sync-pull test was removed) and 4 E2E tests.

## Requirement coverage

One row per active R-ID (130: 108 MUST, 22 SHOULD). "What verifies it" is the test title or pytest function whose title or comment names the R-ID; at most two are shown. R-IDs without a test are listed as open items, not as passes.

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
| R-024 | MUST | Online new song bypasses the queue | R-024 R-060 R-066 a new song saved online is created through the queue and ... | pass |
| R-025 | MUST | Online edits go through the queue | R-025 R-061 an online edit that cannot reach the server stays queued with t... | pass |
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
| R-048 | MUST | Delete setlist | R-048 R-052 removing an entry closes the position gap and deleting a setlis... | pass |
| R-049 | MUST | Add entry, duplicates allowed | R-049 the add-song picker offers a song already in the setlist, online and ...; R-049 Add song rejects an unsupported key or capo and queues nothing (+4 more) | pass |
| R-050 | MUST | Key override validation | a setlist key override must be a supported key name; validates key names and capo range | pass |
| R-051 | MUST | Reorder | song, tag, setlist, and entry API contract on migrated ccm_test | pass |
| R-052 | MUST | Remove entry | R-048 R-052 removing an entry closes the position gap and deleting a setlis... | pass |
| R-053 | MUST | Edit entry | keeps omitted fields omitted and trims only the supplied note; clears key, capo, and note independently with null (+1 more) | pass |
| R-054 | MUST | Entry overrides when performing | resolves %s | pass |
| R-055 | MUST | Save to setlist | Original key stays separate from transposition, capo, and setlist overrides; saves setlist context to the specific setlist entry | pass |
| R-056 | SHOULD | Setlist list order | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-057 | MUST | Offline cache | cached song list appears before an unreachable online request and on browse...; successful new-song save caches the first chart open for a later offline re... | pass |
| R-058 | MUST | Offline song changes | ordinary chart blanks survive online and offline save, sync, and reopen; offline metadata save preserves legacy structure, then chart edit syncs and... (+6 more) | pass |
| R-059 | MUST | Offline setlist changes | stale setlist sync discards the whole local aggregate and shows the server ...; a server-deleted song dependency conflicts without retaining the queued entry (+10 more) | pass |
| R-060 | MUST | Temporary local IDs | a lost song-create response replays its frozen body and maps dependent setl...; online editing of a pending local song preserves its ID redirect and later ... (+5 more) | pass |
| R-061 | MUST | Sync triggers | R-021 R-058 R-061 deleting a persisted song offline queues and acknowledges...; R-061 R-065 an online editor delete of a current song removes it from the s... (+2 more) | pass |
| R-062 | MUST | Push then pull | keeps frozen category payload and base token during an in-flight update, th...; rebases edits made while an earlier offline revision awaits acknowledgement (+6 more) | pass |
| R-063 | MUST | Server wins | R-059 R-063 stale setlist sync discards the whole local aggregate and shows...; R-059 R-063 a server-deleted song dependency conflicts without retaining th... (+7 more) | pass |
| R-064 | MUST | Rejected local create stops sync | keeps a queued local create when the server rejects it with 400 | pass |
| R-065 | MUST | Version tokens | an online editor delete of a current song removes it from the server and th...; an online editor delete of a stale song keeps the server version and report... (+3 more) | pass |
| R-066 | MUST | Idempotent writes | a lost song-create response replays its frozen body and maps dependent setl...; a lost song-update response replays its receipt and preserves a newer edit ... (+4 more) | pass |
| R-067 | SHOULD | Delete of a missing song | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-068 | MUST | Cache-first display | cached charts open promptly on song selection, swipe, and browser-offline n...; cached song list appears before an unreachable online request and on browse... (+20 more) | pass |
| R-069 | SHOULD | One sync at a time across tabs | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-070 | MUST | Settings sync panel | setlist conflicts stay visible after a later unrelated push failure and reload | pass |
| R-071 | SHOULD | Conflict notices are cumulative | R-070 R-071 setlist conflicts stay visible after a later unrelated push fai... | pass |
| R-072 | MUST | Offline creation time | keeps a real offline creation timestamp through cache edits and replaces it...; uses server created_at when a newer edit lands during an in-flight create, ... | pass |
| R-073 | SHOULD | Later editor save wins | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-074 | MUST | Manage definitions | late category load cannot update a different management view; Settings manages Genre and Vibe definitions with explicit assignment decisions | pass |
| R-075 | MUST | Definition changes are online-only | Settings manages Genre and Vibe definitions with explicit assignment decisions | pass |
| R-076 | MUST | Delete an in-use definition | Settings manages Genre and Vibe definitions with explicit assignment decisions; song, tag, setlist, and entry API contract on migrated ccm_test (+1 more) | pass |
| R-077 | SHOULD | Primary after definition removal | R-077 removing a song's primary Genre promotes the remaining Genre that com... | pass |
| R-078 | MUST | Definition names | definition names are unique per category ignoring case and whitespace runs | pass |
| R-079 | MUST | Installable offline shell | the production app shell loads | pass |
| R-080 | MUST | Health check | R-080 R-081 the health check answers ok and the stats report the library to...; R-080 the health check answers 503 when the database does not answer | pass |
| R-081 | MUST | Library stats | R-080 R-081 the health check answers ok and the stats report the library to... | pass |
| R-082 | MUST | Migrations at startup | does not begin listening when migration startup fails; sorts numbered SQL files and rejects malformed names or sequence gaps (+5 more) | pass |
| R-083 | MUST | API error shape | R-083 API errors are JSON with an error message; R-083 an unexpected server error answers 500 JSON without the cause | pass |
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
| R-110 | MUST | Enrichment limits | R-110 Compose passes the enrichment limits from the environment to the pipe...; test_gemini_cap_stops_calls_and_reports_the_remaining_songs (+4 more) | pass |
| R-111 | MUST | Provider bounds | test_gemini_requests_use_the_twenty_second_timeout_and_bounds; test_an_oversized_gemini_request_is_not_sent (+2 more) | pass |
| R-112 | MUST | Enrichment report | test_the_report_distinguishes_no_usable_labels_from_an_unusable_answer; test_the_key_appears_only_in_its_header_and_never_in_the_report | pass |
| R-113 | MUST | Rerun is a no-op when complete | test_a_complete_song_makes_no_requests; test_only_missing_fields_are_asked_for_and_kept (+1 more) | pass |
| R-114 | MUST | One-command import | none (manual check, FU-007) | open: manual, not verified |
| R-115 | MUST | Backup | backup writes a verified ccm_test archive and keeps the newest; restore ref... | pass |
| R-116 | MUST | Restore | backup writes a verified ccm_test archive and keeps the newest; restore ref... | pass |
| R-117 | SHOULD | Safety backups follow normal retention | none | not tested at T1 (SHOULD; dropped by TT-008 to TT-012 or never tested) |
| R-118 | MUST | Full corpus imported | four end-to-end import cases; run by hand, not run in this trim | open: manual, not verified |
| R-119 | MUST | Physical tablet acceptance | physical tablet checklist; not run | open: manual, not verified |
| R-120 | MUST | Song capo and BPM ranges | R-120 the editor refuses a capo or BPM outside the allowed range and saves ...; R-120 song create and update answer 400 for a capo or BPM outside the allow... | pass |
| R-121 | SHOULD | Request timeouts and pool resilience | R-121 the pool bounds each statement at 30 seconds and survives an idle cli...; R-121 the pool gives up connecting after about 5 seconds (+1 more) | pass |
| R-122 | MUST | Parser output stability | process rule (before/after parse comparison); no automated check | open: manual, not verified |
| R-123 | MUST | Applied migrations are immutable | R-123 refuses a database that records %s | pass |
| R-124 | MUST | Full test run before changes | rejects missing URL, stale isolation flag, and main-stack URL before writes; requires the server identity to confirm the scratch database (+2 more) | pass |
| R-125 | SHOULD | Authoritative documents | document review: app/README.md and pipeline/README.md are pointers and README.md holds the usage (ffc3f23, b0251e5); no test | pass (inspection) |
| R-126 | SHOULD | Production compose label | file inspection: docker-compose.prod.yml reads as a generic Linux host override (3f795ab); no test | pass (inspection) |
| R-127 | MUST | Text and focus contrast | chart text, top bar, form input, offline banner and focus outline meet cont...; danger text meets contrast on effective surfaces in Light and Dark (+3 more) | pass |
| R-128 | MUST | Existing artist spelling is kept | an artist name that matches an existing artist ignoring case keeps the exis... | pass |
| R-129 | MUST | Stale editor results are ignored | R-129 a delayed editor save cannot override Back or a newer editor session | pass |
| R-130 | MUST | Word tab layout | test_curly_apostrophe_tabbed_lyric_keeps_blocking_warning_without_proven_me...; test_supported_mixed_tabs_normalize_to_plain_text_without_blocking (+1 more) | pass |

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

## Follow-up results

37 items in docs/followup/FOLLOWUP-PLAN.md (the only plan): 30 applied, 1 rejected, 0 routed to 2a, 5 deferred, 1 dropped. None was blocked. Three changes outside the plan were made on the owner's instruction and are listed after the table. Log entries L-031 to L-047.

| Item | Subject | Result | Commit or reason |
| --- | --- | --- | --- |
| FU-001 | Close L-018 (dead invalidationStorage arguments) | applied | 99fa0ab (L-018 accepted) |
| FU-002 | Defer the merge of the two engineering logs | deferred | the owner merges docs/EngineeringLog.md into docs/ENGINEERING_LOG.md; no edit |
| FU-003 | Close the DC-12 contradiction after R-110 is built | applied | bd93742 (the DC-12 edit came with FU-031) |
| FU-004 | R-119 physical tablet acceptance stays manual | deferred | manual: the owner runs the checklist on a device; no edit |
| FU-005 | R-122 parser output stability stays a process rule | deferred | process rule: the owner runs the before/after parse comparison; no edit |
| FU-006 | R-118 four import cases stay manual | deferred | manual: the owner runs the four import cases with Docker |
| FU-007 | R-114 one-command import has no test | deferred | manual check; a Docker-based test was not authorized |
| FU-008 | R-123 migrations immutable has no test | applied | 1bd680a (R-123 unit test of a refused migration history; no checksum guard) |
| FU-009 | Decide L-014: no way to correct an artist's casing | rejected | 99fa0ab (L-014 rejected; SQL is the correction path) |
| FU-010 | Fix SPEC statements that docs/ is gitignored | applied | 99fa0ab |
| FU-011 | Fix the HANDOFF path in R-125 | applied | 99fa0ab |
| FU-012 | Refresh SPEC test evidence after the trim | applied | 99fa0ab (the refs have drifted again; see L-042) |
| FU-013 | Amend R-074: a late category load does not replace the view | applied | 99fa0ab |
| FU-014 | Amend R-076: definition-race 409s | applied | 99fa0ab |
| FU-015 | New requirement R-129: stale editor results are ignored | applied | 99fa0ab (SPEC) and 1bd680a (test tag) |
| FU-016 | New requirement R-130: Word tab layout in the parser | applied | 99fa0ab (SPEC) and 1bd680a (test tags) |
| FU-017 | Correct "the app renames them" in UPDATE_PLAN.md | applied | 99fa0ab |
| FU-018 | Fix stale counts and the REQUIREMENTS reference in app/README.md | dropped | superseded by FU-019 |
| FU-019 | Reduce app/README.md and pipeline/README.md to pointers (R-125) | applied | ffc3f23 |
| FU-020 | Remove the Vibe-to-Feel category mapping (L-006) | applied | 3f795ab |
| FU-021 | Remove the sync-pull test hook (L-022) | applied | 3f795ab |
| FU-022 | Convert v1 FR-IDs in source comments to R-IDs (L-027 part 1) | applied | 3f795ab |
| FU-023 | Relabel docker-compose.prod.yml as a generic Linux host override (R-126) | applied | 3f795ab |
| FU-024 | Name R-080 and R-081 in the runner checks | applied | 1bd680a |
| FU-025 | Test R-048: delete a setlist | applied | 1bd680a |
| FU-026 | Test R-052: remove an entry closes the position gap | applied | 1bd680a |
| FU-027 | Test R-061: sync triggers | applied | 1bd680a |
| FU-028 | Test R-025: online edits go through the queue | applied | 1bd680a |
| FU-029 | Test R-083: API error shape | applied | 1bd680a |
| FU-030 | Add key and capo validation to Add song (R-049) | applied | bd93742 |
| FU-031 | Pass ENRICH_* through the Compose pipeline service (R-110) | applied | bd93742 |
| FU-032 | Capo and BPM range validation (R-120) | applied | bd93742 |
| FU-033 | Setlist 400 is server-wins (R-063) | applied | bd93742 |
| FU-034 | Dismiss control for conflict notices (R-071) | applied | bd93742 |
| FU-035 | Primary Genre after definition removal uses name order (R-077) | applied | bd93742 |
| FU-036 | Client and server request timeouts (R-121) | applied | bd93742 |
| FU-037 | R-024: every new song goes through the sync queue | applied | bd93742 |

Outside the plan (owner instructions of 2026-12-16):

- Stale references in README.md repointed to docs/v1/ and backups/handoffs/ (L-038): b0251e5.
- Tests for R-110 and R-121 (L-043, L-044): 7226236.
- Tests for the R-080 503, R-083 500 and R-121 connect-timeout gaps (L-045): 99ab214.
- Log commits: 772dff8 (L-031 to L-043), d40c983 (L-044), 0a164d3 (L-045); the follow-up commits are ef3efab (plan), 99fa0ab, 1bd680a, 3f795ab and bd93742 (batches).

## Not touched, and why

- Deferred by the owner: TC-001 to TC-005 (long parser, loader and server functions; high risk under R-122 and R-033), TC-007, TC-008 and TC-014 (to be done with R-024), TC-012, TC-013 and TC-015.
- Declined by the owner: T-019 (pre-lock read in mutateTagDefinition), TT-013 and TT-014 (failure-mode tests guarding the offline queue). These and the SHOULD tests that were kept are why the test ratio is 95% against a 35% cap; removing more would mean removing acceptance tests.
- TC-017 and TC-019 are applied only in part (log L-016).
- EVIDENCED units kept (report section 3): the navigation session token in App.jsx, the late-category-load guard in TagDefinitionManager.jsx and the definition-race 409s in mutateTagDefinition.
- SPEC components kept by owner decision DEC-13: the VITE_API_URL override, docker-compose.prod.yml, the ENRICH_* settings, infra/, and the unused song_enrichment_runs table.
- UNKNOWN items from the review, all answered on 2026-12-15: U-1 (drop the invalidation marker; T-001), U-2 (keep the test hooks with a comment; but see L-022), U-3 (format-only version tokens; T-021), U-4 (keep an existing artist's spelling; T-022, R-128), U-5 (apply the tier to SHOULD tests, keep failure-mode tests).
- Code the review did not trace: none recorded.

## Open items

Verification gaps for MUST requirements (the owner accepted these on 2026-12-16 and deferred them in the follow-up plan):

- No test: R-114 (the import-documents scripts; a manual check, FU-007).
- Manual or process only: R-118 (FU-006), R-119 (FU-004), R-122 (FU-005).
- SHOULD requirements with no T1 test: R-010, R-013, R-020, R-044, R-045, R-056, R-067, R-069, R-073, R-084 and R-117.
- The coverage search used test tags, titles and keyword searches of test bodies, not a full trace; "none found" means none found.

Open PROPOSAL entries in docs/ENGINEERING_LOG.md (owner answers needed):

- L-039: an unsent queue entry can remain after the final Save of a new song (unconfirmed; the R-024 test passes).
- L-040: `tag-editing.spec.js:476` "R-018 offline export ordering" fails in about 3 of 10 full runs in its fixture cleanup (HTTP 409, a race with the reconnect sync).
- L-041: startup migrations run under the 30 s statement timeout, because migrate.js uses the default pool.
- L-042: SPEC evidence line refs have drifted (cache.js, tagMutations.js, two test refs) and SPEC.md cites `.gitignore:42` for `infra/`, which is at line 36; one refresh with its own version bump.
- L-046: the title of R-024 in SPEC.md ("Online new song bypasses the queue") contradicts its statement.

Deferred (see Not touched, and why): TC-001 to TC-005, TC-007, TC-008, TC-012 to TC-015.

Doc drift:

- docs/EngineeringLog.md is superseded by docs/ENGINEERING_LOG.md; the owner will merge the logs (FU-002).

## Gate report

<gate_report stage="close_out" date="2026-12-16">
  <check n="1" result="pass">The suite is green at HEAD: T11 exit 0 (128 unit, 20 API, 48 E2E, 0 skipped) and pytest 184 on a scratch database, run after the last test edits; the edits after it are documentation only.</check>
  <check n="2" result="gap-accepted">Every active R-ID has a named test or a documented inspection except R-114 (no test) and R-118, R-119 and R-122 (manual or process), which the owner deferred in FU-004 to FU-007, and 11 SHOULD items not tested at T1.</check>
  <check n="3" result="pass">Measures were taken at HEAD by the baseline method, which reproduces the trim's source figures exactly and its test figure within one line at 6570161; the baseline column is unchanged.</check>
  <check n="4" result="pass">All 37 FU items have a result under Follow-up results, and every applied change has a log entry (L-031 to L-045).</check>
  <check n="5" result="pass">Open items lists only the deferred, manual and new proposed items.</check>
  <check n="6" result="pass">No past log entry changed except its Status (L-006, L-014, L-018, L-022, L-024, L-027, L-030, L-043).</check>
  <check n="7" result="pass">README.md matches the code for the sections Stage 6 changed (Compose passthrough, ranges, new-song save, Dismiss, timeouts, validation status) and documents no non_goals or later items. Older sections outside those were not rechecked.</check>
  <summary>Stage 6 resolved 37 open items: 30 applied, 1 rejected, 5 deferred, 1 dropped. SPEC is 1.3 with 130 requirements. All MUST items the close-out listed as unbuilt or untested now have named tests, except R-114, R-118, R-119 and R-122, which stay manual. Tests rose to 128 unit, 20 API and 48 E2E; the ratio is 97% against a 35% cap. Open: five proposals (L-039 to L-042, L-046), the deferred TC findings and the log merge.</summary>
</gate_report>
