# Trim review: Chord_Chart_Manager

Repo HEAD: b63fa7838bd6df23db3297d5706c1609ed4a1f85 (last commit touching this project: 92da9fa)
Scope: full
Tier: T1 (docs/KICKOFF/SPEC.md `<tier>`)
SPEC version: 1.0 (reconciled_truth, 2026-12-14)
Log: present (docs/EngineeringLog.md), in a pre-standard format: dated prose entries, no L-IDs, no Status or Basis fields
Lines: source 12,736 (11,448 without app/src/index.css), tests 13,477, ratio 106% (118% without CSS)

Inputs used: docs/KICKOFF/SPEC.md, docs/KICKOFF/SPEC.audit.md (for its component evidence), docs/EngineeringLog.md, docs/UPDATE_PLAN.md, docs/OPEN_QUESTIONS.md (cited by the SPEC), README.md, app/README.md, pipeline/README.md, git log, all tracked source and tests. Not found: DESIGN.md, PLAN.md, AGENTS.md at the project root (docs/v1/AGENTS.md is superseded and ignored by git), CHANGELOG, ADRs. docs/v1/REQUIREMENTS.md was read only to map the FR-IDs used in test names. Skipped: node_modules, dist, backups/, .env.
Tools: vulture, knip, ts-prune and depcheck are not installed, so none was installed or run. Evidence comes from ripgrep/grep reference counts, a Python AST scan of pipeline/*.py (function length and reference counts) and `git log -S`. The test suite and the build were not run (TR1); no coverage report exists.

## 1. Summary

| Classification | Count | Notes |
| --- | --- | --- |
| REQUIRED | 58 source files | Trace to R-IDs through SPEC `<components>`, commit messages and evidence refs; some hold SUSPECT parts listed below |
| EVIDENCED | 3 units | App.jsx navigation session token (8b7b924), TagDefinitionManager late-load guard (1115e2f), mutateTagDefinition race 409s (8b7b924); see §3 |
| SUSPECT | 20 code findings (2 whole files, 18 sub-file units) | T-001 to T-020; 6 are SPEC `to_delete` items still present |
| UNKNOWN | 5 | §8 |
| Test findings | 17 | TT-001 to TT-017 |
| Clarity findings | 21 | TC-001 to TC-021, on REQUIRED code |

Estimated lines removable: code about 316 (T findings), tests about 2,470 (TT findings). After all of them, tests would be about 11,000 lines against 12,400 source lines (about 89%). B12's 35% cap (4,458 lines) cannot be met without removing ACCEPTANCE tests, so the ratio is reported and the review stops there (test_budget rule).

Tier used: T1. Tier rules applied: validate at boundaries, trust internal data; no retries; config as constants or CLI arguments; tests only for the acceptance criteria of MUST items.

Pass 1 index: 126 active R-IDs (104 MUST, 22 SHOULD); 13 data contracts; 5 non_goals; 1 later item; 6 to_delete items, all 6 still present; 15 to_build items; 141 invariants_to_preserve refs (128 R-IDs and DC-IDs). DESIGN.md is absent. The SPEC's 19 DEC decisions all name an R-ID or a component. 0 log entries meet TR4 (§7).

## 2. Code findings

### T-001 Song-load invalidation markers and storage diagnostics

Location: app/src/lib/songLoading.js:1-2,19,37-51,101-108,156-168,194-295
What: A localStorage marker (`ccm-invalidated-song:{id}`), an in-memory `knownStaleVersions` map and 8 diagnostic builders hide a cached chart whose IndexedDB removal failed after a 404 or a failed conditional write, and they separately report access, unavailable, read and write storage failures.
Rule: tier (T1: trust internal data, no defensive handling of internal storage failure modes); B4
Why suspect: R-068 requires cache-first display, then reconciliation. No R-ID mentions a failed IndexedDB delete or write, storage-access failure kinds or invalidation markers. `rg "ccm-invalidated|knownStaleVersions" app/src` finds only songLoading.js. DC-05 lists the localStorage key as existing device storage, so removing it changes DC-05; see U-1.
Created by: 2ded8b2
Blast radius: hooks.js useSong (sole caller); DC-05 text; 31 references in test/unit/songLoading.test.js
Risk: High: it touches a data-contract key and R-068's cache-first path
Action: simplify (blocked until U-1 is answered)
If wrongly removed: R-068
Orphan tests: songLoading.test.js cases at lines 24, 237, 271, 300, 328, 365, 383, 404, 426, 473 (TT-001)
Lines: 150

### T-002 Stale or false comments

Location: app/server/db_ext.js:1-15; app/transpose.js:1-3; app/src/views/ChartView.jsx:16-29; app/src/views/EditView.jsx:39-42; app/src/lib/cache.js:174-176; app/server/db_ext.js:120; pipeline/requirements.txt:3-6
What: The comments describe things that no longer hold: setlist CRUD living in db_ext (it is in setlistMutations.js), "kept separate so tested read paths stay untouched", a "shared browser module" for transpose, a capo spinner and a dirty flag in ChartView, an online editor that "saves to server", a comment on sameEditValue that belongs to savePendingSong, "get-or-create for tag writes" (only artists use it) and pglast.
Rule: B6
Why suspect: `rg "add/remove/reorder|setlist" app/server/db_ext.js` finds no setlist write function; there is no browser transpose module (`rg -l "transposeChord" app` lists only transpose.js, ChartView.jsx and tests); `rg "getOrCreate\(" app/server` shows only "artists"; `rg pglast` finds only requirements.txt.
Created by: eaa985b (initial snapshot) and later drift
Blast radius: none (comments only)
Risk: Low: no behavior
Action: simplify (delete, or rewrite as a one-line why)
If wrongly removed: none
Orphan tests: none
Lines: 20

### T-003 Settings Server panel advising a LAN-IP VITE_API_URL (SPEC to_delete)

Location: app/src/views/SettingsView.jsx:171-185
What: A Settings panel tells the user to set VITE_API_URL to a LAN IP.
Rule: B1 (SPEC execution_directives to_delete; DEC-13)
Why suspect: Listed in SPEC to_delete. It contradicts README.md:752-768 and the same-origin constraint.
Created by: eaa985b
Blast radius: none (static markup)
Risk: Low: static text
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 15

### T-004 useSong refresh callback (SPEC to_delete)

Location: app/src/hooks.js:176-189,191 (`refresh` in the return value)
What: useSong returns a `refresh` callback that duplicates the effect's load call.
Rule: B7 (SPEC to_delete; DEC-13)
Why suspect: `rg "useSong\(" app/src` finds one consumer, ChartView.jsx:35, which destructures `{ song, loading, loadError, setSong }` only.
Created by: eaa985b
Blast radius: hooks.js only
Risk: Low: no consumer
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 15

### T-005 Static app/public/manifest.json (SPEC to_delete)

Location: app/public/manifest.json:1-14
What: A static web manifest that nothing serves or references.
Rule: B7 (SPEC to_delete; DEC-13)
Why suspect: `rg "manifest.json" app --glob '!node_modules' --glob '!dist'` returns no reference in index.html, vite.config.js, src or test; VitePWA generates the served manifest (vite.config.js:56-71, DC-13).
Created by: eaa985b
Blast radius: none
Risk: Low: unreferenced; DC-13 is the generated manifest
Action: delete
If wrongly removed: R-079
Orphan tests: none
Lines: 14

### T-006 Legacy `tags` and `query` filter parameters (SPEC to_delete)

Location: app/src/tagMutations.js:37,39-52 (`names` set),63,83-85,93; app/src/lib/cache.js:1110-1112
What: filterSongList and matchesSongTagFilters accept a legacy comma-list `tags` filter and a `query` alias; searchCached forwards both.
Rule: B7 (SPEC to_delete; DEC-13)
Why suspect: The only caller chain, HomeView.jsx:14-17 through hooks.js:70,101,110, passes `q` and `tag_filters`. `rg "tags:|query:" app/src` finds no caller passing either.
Created by: de3edba
Blast radius: tagMutations.js, cache.js searchCached, unit tests calling matchesSongTagFilters with two arguments (unaffected)
Risk: Low: no caller
Action: delete
If wrongly removed: R-001, R-002
Orphan tests: none
Lines: 10

### T-007 latestRequestGate.js single-call-site module

Location: app/src/lib/latestRequestGate.js:1-14; app/src/hooks.js:10,64
What: A 14-line module holding a generation counter, used by one hook.
Rule: B2
Why suspect: `rg createLatestRequestGate app/src` lists one call site, hooks.js:64, and DESIGN.md does not exist to name it. Its other user is a unit test.
Created by: 863b04c
Blast radius: hooks.js useSongs; test/unit/songLoading.test.js:5,52
Risk: Low: local refactor inside one hook
Action: inline
If wrongly removed: R-068
Orphan tests: songLoading.test.js "FR-066 ignores stale asynchronous list projections after a newer request starts" (TT-002)
Lines: 10

### T-008 Duplicate sameEditValue

Location: app/src/views/EditView.jsx:17-26; app/src/lib/cache.js:177-186
What: The same deep-equality function is defined twice.
Rule: B1 (duplicate utility)
Why suspect: The two bodies are identical; `rg "function sameEditValue" app/src` returns 2.
Created by: unknown
Blast radius: EditView.jsx, cache.js
Risk: Low: pure function
Action: simplify (keep one, export it)
If wrongly removed: R-022, R-025
Orphan tests: none
Lines: 10

### T-009 Redundant guards the callers rule out

Location: app/server/db_ext.js:31 (sameVersion re-validates the token already validated at :227 and :342),107 (mapSongOut null guard); app/server/db.js:177 (`COALESCE(pg.name, NULL)`),257-259 (re-sorts genres the query already orders by is_primary DESC); app/src/lib/cache.js:548 (`.catch(error => { throw error; })`); app/src/lib/songLoading.js:71-73,136 (typeof and existence checks on writers the only caller always passes); app/src/hooks.js:251-255 (offline path reads getCachedSetlists twice)
What: Checks, no-op catches and re-sorts for states internal callers cannot produce.
Rule: B4
Why suspect: Callers traced by grep: `rg "mapSongOut" app/server` shows every call passes a row (getSongFull returns null before :397); `rg "sameVersion\(" app/server` shows each call follows validateVersionToken; `rg "loadChartSong\(" app/src` shows one caller, hooks.js:146, passing both writers; db.js:231 already orders by `sg.is_primary DESC`.
Created by: unknown (several commits)
Blast radius: those functions only
Risk: Low: no reachable behavior change
Action: delete
If wrongly removed: R-065, R-068
Orphan tests: none
Lines: 10

### T-010 Parameters with one value

Location: app/server/migrate.js:16-18 (`options.pool` never passed); app/server/setlistMutations.js:23-24 (exactToken `required`, always true),67 (validateEntryPatch `allowed`, always the same 3 fields); app/server/db_ext.js:121 (getOrCreate `table`, always "artists"); app/src/hooks.js:26 (useSwipe `threshold`, only caller passes the default 60); app/src/views/SettingsView.jsx:7-8 (5 default props; App.jsx:202-214 always passes them)
What: Parameters and defaults that carry one value today.
Rule: B5
Why suspect: Call sites found by grep: `rg "runMigrations\(" app` (server.js:149 passes none; t11-runner.cjs:123 passes `database`); `rg "exactToken\(|validateEntryPatch\(|getOrCreate\(|useSwipe\(" app/server app/src`; `rg "<SettingsView" -A12 app/src/App.jsx`.
Created by: unknown
Blast radius: those functions; no external interface (`npm run migrate -- --database` keeps working)
Risk: Low: same behavior
Action: simplify
If wrongly removed: R-040, R-053, R-082
Orphan tests: none
Lines: 8

### T-011 Duplicate canonical JSON serializer

Location: app/server/db_ext.js:150-154 (canonicalJson); app/server/setlistMutations.js:15-21 (stableJson)
What: Two identical canonical-JSON functions back the receipt request hashes.
Rule: B1 (duplicate utility)
Why suspect: Identical bodies; `rg "function (canonicalJson|stableJson)" app/server` returns 2.
Created by: cfaa7d8
Blast radius: receipt hashing for songs and setlists
Risk: Low: identical output, so stored request_hash values still match
Action: simplify (keep one)
If wrongly removed: R-066
Orphan tests: none
Lines: 7

### T-012 LAN-IP setup comment in api.js (SPEC to_delete)

Location: app/src/lib/api.js:8-12
What: A note tells the reader to set VITE_API_URL to a LAN IP on port 3001.
Rule: B6 (SPEC to_delete; DEC-13)
Why suspect: Listed in SPEC to_delete; it contradicts api.js:14-17 and README.md:752-768.
Created by: eaa985b
Blast radius: none
Risk: Low: comment
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 5

### T-013 Enrichment Settings fields that nothing varies

Location: pipeline/enrich_songs.py:85-86,91-92
What: `outage_failures` and `timeout_seconds` are dataclass fields with a validation branch, but from_env never sets them.
Rule: B5
Why suspect: `rg "outage_failures|timeout_seconds" pipeline` shows that from_env (:104-109) does not read them and that tests pass only the default (test_enrichment.py:336,351 pass `outage_failures=3`). SPEC R-110 and R-111 fix them at 3 and 20 s.
Created by: ad6793e
Blast radius: Enricher (:369,376); test_enrichment.py:336,351,429
Risk: Low: constants keep the same values
Action: simplify (module constants)
If wrongly removed: R-110, R-111
Orphan tests: none (test_settings_defaults_and_environment's assertion on these two values goes)
Lines: 5

### T-014 Pass-through wrappers

Location: app/src/lib/cache.js:86 (makeMutationId forwards to mutationId); app/src/views/ChartView.jsx:102-104 (ignoreScrollableRowSwipe forwards to shouldIgnoreChartRowSwipe); app/package.json:13 (`test:all` runs `npm run test:t11`)
What: Functions and a script whose body only forwards to another call.
Rule: B3
Why suspect: Bodies read directly; `rg "test:all" -g '!node_modules'` finds no other reference in app, scripts or README.
Created by: unknown
Blast radius: EditView.jsx:235,260 and tests (makeMutationId: 6 test references)
Risk: Low: same calls
Action: inline
If wrongly removed: R-040, R-066
Orphan tests: none
Lines: 5

### T-015 Math.random UUID fallback

Location: app/src/lib/cache.js:79-83
What: When crypto.randomUUID is missing, a Math.random UUID is made instead.
Rule: B4
Why suspect: The SPEC constraint "service worker needs a secure origin" (SPEC constraints, api.js:18) and DEC-1 (Tailscale HTTPS) mean every supported origin is a secure context, where randomUUID exists in Chrome. No R-ID covers insecure origins.
Created by: cfaa7d8
Blast radius: every queue operation ID and local ID
Risk: Low: on an insecure origin it would now throw, where before it produced weaker IDs
Action: delete
If wrongly removed: R-060, R-066
Orphan tests: none
Lines: 4

### T-016 Legacy queue shim adding operation_id to old queued updates

Location: app/src/lib/cache.js:683-686
What: The shim adds operation_id to a frozen song-update payload queued by an older client build.
Rule: B1
Why suspect: No R-ID or DC-05 field covers pre-operation_id queue entries. The owner removed the comparable legacy queue migration in ad47b26 ("Drop the legacy dirty_songs queue migration"). Such a payload now gets 400 and is discarded as server-wins (R-063).
Created by: f33b90e
Blast radius: markSongUpdateDispatched only
Risk: Low: affects only a device holding an unsynced update from before operation_id was required
Action: delete
If wrongly removed: R-066
Orphan tests: none
Lines: 4

### T-017 Unused exports and dead `Vibe` category branches

Location: app/server/tagDefinitionNames.js:81-87 (categoryTable, definitionError exported); app/server/migrationRunner.js:162 (hasApplicationObjects exported); app/transpose.js:23,62,108 (prefersFlats, semitonesBetween, canonicalKey exported); app/src/tagMutations.js:55 and app/src/hooks.js:211 (`category === 'Vibe' ? 'Feel'`)
What: Exports nothing imports, and branches mapping a `Vibe` option category that no source emits.
Rule: B7
Why suspect: `rg "categoryTable|definitionError|hasApplicationObjects|prefersFlats|semitonesBetween|canonicalKey" app --glob '!node_modules'` finds only the defining files. getTags (db_ext.js:419-421) and buildCachedTagOptions (tagMutations.js:109-111) emit only Genre, Feel and Era, the same evidence as SPEC to_delete item TagPanel.jsx:24.
Created by: unknown
Blast radius: none
Risk: Low: unreferenced
Action: delete
If wrongly removed: R-002, R-034
Orphan tests: none
Lines: 4

### T-018 Stale .gitignore patterns

Location: .gitignore:23-24 (`pipeline/docs/*.docx`, `!pipeline/docs/Sample.docx`), :27-28 (`songs.enriched.json`, `enrich_cache.json`)
What: Patterns for deleted enrichment artifacts, plus a negation that has no effect: `pipeline/docs/` is ignored as a whole (.gitignore:42), and git does not support trailing comments, so the line's `# keep only…` text is part of the pattern.
Rule: B7 (unused patterns; BD11 hygiene exempts only the minimal stack patterns)
Why suspect: `rg "songs.enriched|enrich_cache" pipeline scripts app --glob '!node_modules'` returns nothing (the writers went in 3e8df95 and 6f65c9d); `git check-ignore -v pipeline/docs/Sample.docx` matches the later `pipeline/docs/` rule.
Created by: unknown
Blast radius: none
Risk: Low: the secrets rules (.env) are untouched; the public-repo constraint still holds because `pipeline/docs/` stays ignored
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 4

### T-019 Pre-lock definition read in mutateTagDefinition

Location: app/server/db_ext.js:479-480,503-506
What: It reads the definition, then locks it FOR UPDATE and compares the name to return 409 "Definition changed while this action was being prepared".
Rule: B4
Why suspect: The FOR UPDATE read at :499-500, in the same transaction, already returns the committed current row, so the earlier read guards only a rename racing within one request. R-076 requires the expected_song_count 409 only (:532-536, kept). NFR-015 / SPEC non_goal: concurrency beyond 4 devices is out of scope.
Created by: 8b7b924
Blast radius: definition rename and delete API; tag-management.spec.js
Risk: Medium: a race that now gets 409 would apply against the latest name
Action: simplify (single locked read)
If wrongly removed: R-076
Orphan tests: none
Lines: 6

### T-020 TagPanel Tempo and Vibe sort keys (SPEC to_delete)

Location: app/src/components/TagPanel.jsx:24
What: The category order lists `Tempo` and `Vibe`, which no data source emits.
Rule: B7 (SPEC to_delete; DEC-13)
Why suspect: Listed in SPEC to_delete; categories come only from getTags and buildCachedTagOptions (Genre, Feel, Era).
Created by: eaa985b
Blast radius: TagPanel ordering only
Risk: Low: those keys never match
Action: delete
If wrongly removed: R-002
Orphan tests: none
Lines: 1

## 3. Promotion candidates

- Navigation session token (app/src/App.jsx:53-58, onSaved/onBack checks; 8b7b924): a delayed editor save cannot override Back or a newer editor session. It is tested (tag-editing.spec.js:782) but not in R-011's verification. Add it to R-011 or as a new SHOULD.
- Late category load guard (app/src/components/TagDefinitionManager.jsx:25 isCurrent; 1115e2f): a slow Genre load cannot overwrite the Vibe view. It is tested (tag-management.spec.js:8) but R-074 does not state it.
- Definition race 409s other than T-019 (db_ext.js:511-524 "Assignments changed while this action was being prepared"; 8b7b924): R-076 states only the expected-count 409.
- Danger-text contrast in Light and Dark (theme.spec.js:276-392): deliberate accessibility behavior, but R-044 does not state a contrast requirement. Promote it, or accept TT-007.
- Artist name casing on save (db_ext.js:121-130 `ON CONFLICT DO UPDATE SET name = EXCLUDED.name`): saving a song can respell a shared artist row; see U-4.

## 4. Doc drift

- SPEC to_build items not yet in code (expected, since nothing has been built since SPEC 1.0). Verified absent: R-024 (EditView.jsx:235 still POSTs a new song directly); R-049 (SetlistView.jsx:168-189 addSong does not validate key or capo); R-063 (cache.js:1034 treats only 404 and 409 as server-wins for setlists); R-071 (`rg -i dismiss app/src` finds nothing); R-077 (db_ext.js:564-567 promotes `min(genre_id)`, not name order); R-110 (docker-compose.yml:56-58 passes only GEMINI_API_KEY); R-120 (db_ext.js:199-200,299-301 do not range-check capo or BPM); R-121 (api.js:27 fetch has no timeout; db.js:167-169 Pool has no error listener or timeouts); R-125 (app/README.md and pipeline/README.md still state usage); R-126 (docker-compose.prod.yml:1 still names "GCP e2-micro"). Not verified: R-091, R-107, R-118, R-119, R-124.
- README.md:350,365 say the pipeline image installs requirements.txt; pipeline/Dockerfile:10 installs requirements-test.txt (DEC-17, audit X-18; still uncorrected).
- SPEC constraint "Source .docx, parsed output, dumps, backups/, .env, docs/ and infra/ are gitignored" (SPEC:1144) and component "docs/ (gitignored)" (SPEC:1234): since 672e34a, docs/ is tracked and only docs/v1/ is ignored (.gitignore:41).
- SPEC R-125 names docs/HANDOFF.md; it has moved to docs/v1/HANDOFF.md (ignored).
- SPEC DC-12 says both "Compose passes only GEMINI_API_KEY" and "The Compose pipeline service passes ENRICH_* (R-110)". The second describes the to_build target.
- All test titles and pytest comments cite docs/v1/REQUIREMENTS.md FR-IDs, which differ from SPEC R-IDs (for example, test "FR-019" covers R-020 and "FR-040" covers R-042). See TT-005.

## 5. Test findings

### TT-001 songLoading tests for invalidation markers and storage diagnostics

Location: app/test/unit/songLoading.test.js:24-50,237-270,271-299,300-327,328-364,365-382,383-403,404-425,426-472,473-532
Class: ORPHAN
Rule: B10/tier (they exercise only T-001 code)
Tied to: T-001
Action: delete with its code
Lines: 325

### TT-002 Unit test of the latestRequestGate helper

Location: app/test/unit/songLoading.test.js:5,51-68
Class: ORPHAN
Rule: B10 (asserts a helper's internals, not useSongs behavior)
Tied to: T-007
Action: delete with its code
Lines: 18

### TT-003 parserBridge string-transform test

Location: app/test/unit/parserBridge.test.js:1-26
Class: COUPLED
Rule: B10 (asserts the vite.config.js helper's regex output, not that the browser runs the server's parser; R-033's observable check is the app shell loading /chartParser.js)
Tied to: none
Action: drop (the build itself throws on a header mismatch, vite.config.js:17-19)
Lines: 26

### TT-004 Source-text test for removed providers

Location: pipeline/tests/test_enrichment.py:117-124 (test_no_musicbrainz_or_acousticbrainz_code_remains)
Class: COUPLED
Rule: B10 (asserts the absence of strings in source files, not behavior; test_a_song_with_every_gap_needs_one_gemini_call_and_no_other_provider covers R-108)
Tied to: none
Action: drop
Lines: 8

### TT-005 Every test names a superseded v1 FR-ID

Location: app/test/unit/*.js, app/test/integration/t11-api.test.cjs, app/test/e2e/*.spec.js (test titles); pipeline/tests/*.py (`# FR-` comments)
Class: UNCLEAR
Rule: B11 (each test must name the R-ID it verifies; the v1 IDs do not resolve in SPEC 1.0)
Tied to: none
Action: rewrite to test behavior (rename each title or comment to its SPEC R-ID; no assertion changes)
Lines: 0

### TT-006 Fixture-teardown self-tests

Location: app/test/e2e/offline-setlists.spec.js:1166-1315 ("NFR-010 fixture teardown waits for cache reconciliation…", "NFR-010 fixture teardown catches a create that commits after the test body ends")
Class: UNCLEAR
Rule: B11 (they test the test fixture, not an R-ID; R-124 is covered by t11MainCounts.test.js and t11Harness.test.js)
Tied to: none
Action: drop
Lines: 150

### TT-007 Danger-text contrast tests and their helper

Location: app/test/e2e/theme.spec.js:276-392; app/test/unit/theme.test.js:8-23; app/test/colorContrast.js:1-63
Class: UNCLEAR
Rule: B11 (no R-ID states contrast; theme.test.js:8-23 tests test code)
Tied to: none (see §3: promote, or drop)
Action: drop
Lines: 196

### TT-008 Tests for R-006 (SHOULD), song sorting

Location: app/test/unit/songSort.test.js:1-71; app/test/e2e/song-sorting.spec.js:1-185
Class: REDUNDANT (beyond tier)
Rule: tier (T1 tests the acceptance criteria of MUST items only)
Tied to: none
Action: drop
Lines: 256

### TT-009 Tests for R-020 (SHOULD), artist autocomplete

Location: app/test/unit/artistAutocomplete.test.js:1-28; app/test/e2e/artist-autocomplete.spec.js:1-169
Class: REDUNDANT (beyond tier)
Rule: tier (T1, MUST items only)
Tied to: none
Action: drop
Lines: 197

### TT-010 Tests for R-044 (SHOULD), theme

Location: app/test/unit/theme.test.js:24-82; app/test/e2e/theme.spec.js:1-275 (excluding TT-007)
Class: REDUNDANT (beyond tier)
Rule: tier (T1, MUST items only)
Tied to: none
Action: drop
Lines: 213

### TT-011 Tests for R-045 (SHOULD), chart text size

Location: app/test/unit/chartDisplay.test.js:1-31; app/test/e2e/chart-display-size.spec.js:1-173
Class: REDUNDANT (beyond tier)
Rule: tier (T1, MUST items only)
Tied to: none
Action: drop
Lines: 204

### TT-012 Test cases for R-028, R-032 and R-010 (SHOULD)

Location: app/test/e2e/chart-alignment.spec.js:203-250 (pipe groups, R-028); app/test/e2e/theme.spec.js:393-443 (malformed anchors, R-032); app/test/unit/tagMutations.test.js:50-60 (cached unassigned options, R-010)
Class: REDUNDANT (beyond tier)
Rule: tier (T1, MUST items only)
Tied to: none
Action: drop
Lines: 109

### TT-013 songLoading race and 404 failure-mode cases

Location: app/test/unit/songLoading.test.js:98-124,533-708
Class: REDUNDANT (beyond tier)
Rule: tier (T1 tests no failure modes; R-068's acceptance is covered by chart-cache-open.spec.js:109,193 and songLoading.test.js:70,125,151,177)
Tied to: none (most become ORPHAN if T-001 is applied)
Action: drop
Lines: 175

### TT-014 offlineSync in-flight and lost-response failure-mode cases

Location: app/test/unit/offlineSync.test.js:30-91,275-299,300-370,426-497,716-775
Class: REDUNDANT (beyond tier)
Rule: tier (T1 tests no failure modes; the lost-response replays of R-066 are acceptance-tested end to end at offline-setlists.spec.js:642,910)
Tied to: none
Action: drop
Lines: 290

### TT-015 setlistOverrides cases for one rule

Location: app/test/unit/setlistOverrides.test.js:15-60
Class: REDUNDANT
Rule: B11 (seven variations of R-054's fallback rule belong in one table-driven test)
Tied to: none
Action: rewrite to test behavior (one table)
Lines: 30

### TT-016 Pipeline tab-geometry cases

Location: pipeline/tests/test_pipeline.py:839-1250 (about 22 tests of the tab-normalization and blocking rule)
Class: REDUNDANT
Rule: B11 (variations of one rule; one or two parametrized tests over DOCX fixtures)
Tied to: none
Action: rewrite to test behavior (pytest.mark.parametrize)
Lines: 150

### TT-017 Pipeline preflight rejection cases

Location: pipeline/tests/test_pipeline.py:1857-2098 (about 12 tests that preflight rejects a malformed batch before the database)
Class: REDUNDANT
Rule: B11 (variations of R-090; one parametrized test)
Tied to: none
Action: rewrite to test behavior (pytest.mark.parametrize)
Lines: 100

## 6. Clarity findings

### TC-001 parse_songs is 502 lines

Location: pipeline/chart_parser.py:1143-1644
Rule: CL3
What: A single function holds song boundaries, title parsing, opening metadata, body assembly and diagnostics.
Serves: R-086, R-087, R-088, R-089
Action: split
Risk: High: R-122 requires byte-identical songs.json for existing documents; any split must be proven against a before/after parse of the current documents
Lines: 502

### TC-002 Other long chart_parser.py functions

Location: pipeline/chart_parser.py:299-416 (load_paragraphs, 118), 936-1046 (plain_text_chart_body, 111), 686-770 (ordered_chord_analysis, 85), 481-541 (parse_title, 61)
Rule: CL3
What: Functions over 40 lines that nest past 3 levels.
Serves: R-086, R-090, DC-10
Action: split
Risk: High: R-122 byte identity
Lines: 375

### TC-003 Long loader and batch functions

Location: pipeline/batch_parse.py:91-205 (run, 115), 208-262 (_print_summary, 55); pipeline/load_songs.py:771-849 (main, 79), 108-165 (validate_parser_diagnostics, 58), 489-542 (_plan, 54)
Rule: CL3
What: Functions over 40 lines.
Serves: R-085, R-090, R-092
Action: split
Risk: Medium: covered by pytest scratch-database tests
Lines: 360

### TC-004 JS parser parseChartBody and decoratedChordAnalysis

Location: app/server/chartParser.js:254-393 (140), 73-151 (78)
Rule: CL3
What: Long functions with deep branching.
Serves: R-027, R-033, R-036
Action: split
Risk: High: R-033 requires parity with the Python parser
Lines: 218

### TC-005 Long server write functions

Location: app/server/db_ext.js:226-339 (updateSongFull, 113), 471-584 (mutateTagDefinition, 113); app/server/setlistMutations.js:102-210 (applySetlistMutation, 108)
Rule: CL3
What: Each runs validation, receipts, locking and every mutation type in one body.
Serves: R-065, R-066, R-076, R-059
Action: split (per mutation type; receipt handling per TC-009)
Risk: Medium: covered by t11-api tests
Lines: 334

### TC-006 loadChartSong is 178 lines

Location: app/src/lib/songLoading.js:9-187
Rule: CL3
What: One function covers cache read, marker state, fetch, 404 cleanup and every race outcome, nested up to 5 levels. Applies only if T-001 is declined.
Serves: R-068
Action: split
Risk: Medium: R-068 cache-first path
Lines: 178

### TC-007 EditView.save is 128 lines and builds the local projection three times

Location: app/src/views/EditView.jsx:150-277 (projection at 182-191, 203-216, 245-267); 28-37 duplicates 155-162
Rule: CL3, CL5
What: One handler covers validation, online create, online update, direct POST and offline save, and repeats the era/genre/feel/chart_content projection.
Serves: R-011, R-025, R-058
Action: split, deduplicate (R-024's to_build will rewrite the new-song branch)
Risk: Medium: covered by tag-editing and chart-alignment E2E tests
Lines: 128

### TC-008 Save-locally-then-sync sequence repeated

Location: app/src/views/EditView.jsx:192-199,217-233,295-302; app/src/views/ChartView.jsx:190-196,206-213; syncWithServer({ library, setlists, songs }) at EditView.jsx:193,218,295 and ChartView.jsx:191,207
Rule: CL5
What: savePendingSong, then syncWithServer with the same argument object, then an ok check, then a conflict check, written five times.
Serves: R-025
Action: deduplicate
Risk: Low: same calls
Lines: 40

### TC-009 Receipt and UUID logic repeated

Location: app/server/db_ext.js:167-181,211-214,239-256,327-330; app/server/setlistMutations.js:94-100,105-107,199-201
Rule: CL5
What: The UUID regex, the advisory lock, the receipt read with hash comparison, and the receipt insert are written three times.
Serves: R-066
Action: deduplicate
Risk: Medium: idempotency path; t11-api replay tests cover it
Lines: 45

### TC-010 Version timestamp format repeated

Location: app/server/db.js:225; app/server/db_ext.js:262,274,353,377,591,602; app/server/setlistMutations.js:135
Rule: CL5
What: The `to_char(... 'YYYY-MM-DD"T"HH24:MI:SS.US"Z"')` expression appears 8 times.
Serves: R-065, DC-02
Action: deduplicate (one SQL fragment constant)
Risk: Low: identical string
Lines: 8

### TC-011 Queue-operation reset block repeated

Location: app/src/lib/cache.js:237-239,249-254,608-613,730-733,795-799
Rule: CL5
What: `op_id = mutationId(); sent = false; delete sent_payload; delete sent_revision; [delete rejected_*]` appears 5 times.
Serves: R-066
Action: deduplicate
Risk: Low: same assignments
Lines: 25

### TC-012 IndexedDB multi-request barrier repeated in two styles

Location: app/src/lib/cache.js:144-145,209-212,321-324,402-405,593-594,643-646,670-671,700-703,758-761,900-903
Rule: CL5, CL4
What: Ten transactions hand-roll "wait for N requests" with a counter or a readyState check, in two styles.
Serves: R-057, R-062
Action: deduplicate
Risk: Medium: IndexedDB transaction lifetimes
Lines: 40

### TC-013 queueSetlistMutation is 82 lines, nested 5 levels

Location: app/src/lib/cache.js:438-520 (line 476 is misindented)
Rule: CL3
What: Each mutation type's local projection sits inline in nested callbacks.
Serves: R-059
Action: split, flatten
Risk: Medium: covered by offline-setlists E2E
Lines: 82

### TC-014 ChartView.saveTransposition is 73 lines

Location: app/src/views/ChartView.jsx:155-228
Rule: CL3
What: Setlist save, online song save for a pending create, online update and offline save are in one handler.
Serves: R-038, R-055
Action: split
Risk: Medium: covered by original-key E2E
Lines: 73

### TC-015 chartRenderer measurement and lyric line

Location: app/src/lib/chartRenderer.jsx:66-163 (measureChartLine, 97), 164-255 (LyricLine, 91)
Rule: CL3
What: Long functions with measurement, grouping and render logic interleaved.
Serves: R-026, R-028, R-032
Action: split
Risk: Medium: covered by chart-alignment E2E
Lines: 188

### TC-016 SetlistView handler boilerplate

Location: app/src/views/SetlistView.jsx:87-207 (saveMetadata, deleteCurrentSetlist, saveEntry, removeSong, addSong, moveSong)
Rule: CL5
What: Each handler repeats setBusy, setError, try, catch with setlistWriteError, and finally.
Serves: R-047, R-049, R-051, R-052, R-053
Action: deduplicate
Risk: Low: same calls
Lines: 30

### TC-017 localStorage access helper written four times

Location: app/src/lib/theme.js:9-11; app/src/lib/chartDisplay.js:14-16; app/src/lib/songSort.js:16-18; app/src/lib/songLoading.js:198-210
Rule: CL5
What: The same try-access-localStorage helper is written four times.
Serves: R-044, R-045, R-006
Action: deduplicate
Risk: Low: same behavior
Lines: 12

### TC-018 feel and genre aliases computed in three places

Location: app/server/server.js:70-71; app/server/db_ext.js:115-116,394-396
Rule: CL5
What: `feel` (first Vibe) is set by the export route, by getSongFull and again by mapSongOut.
Serves: DC-02
Action: deduplicate (mapSongOut alone)
Risk: Low: same values; DC-02 alias fields unchanged
Lines: 4

### TC-019 Definition-name normalization repeated

Location: app/src/tagMutations.js:8; app/src/lib/tagDefinitionOptions.js:1-7; app/src/lib/cache.js:188-190; app/server/db_ext.js:433-441 (duplicates tagDefinitionNames.js:226-236)
Rule: CL5
What: Trim, collapse whitespace and lowercase is written three times in the client; the server has two copies with different error codes.
Serves: R-016, R-078
Action: deduplicate
Risk: Low: same rule (keep the server's two distinct error codes)
Lines: 15

### TC-020 resolveTagDefinitionSet normalizes each name three times

Location: app/server/tagDefinitionNames.js:251-291
Rule: CL6
What: It deduplicates input that normalizeTagSet already deduplicated, and calls normalizeDefinitionName on the same name at :254, :262 and :288.
Serves: R-017
Action: rewrite plainly
Risk: Low: covered by t11-api 422 tests
Lines: 15

### TC-021 Names that do not say what they hold

Location: app/src/hooks.js:274 and app/src/App.jsx:28 and app/src/views/SettingsView.jsx:6,27-28 (`dirty` holds the pending-mutation queue); app/src/lib/managedTagDefinitions.js:7-61 (four returns of the same shape in a three-level try ladder)
Rule: CL1, CL3
What: `dirty` reads as a flag; the loader's nested try ladder hides its three outcomes.
Serves: R-070, R-016
Action: rename, flatten
Risk: Low: local
Lines: 30

## 7. Log entries that failed TR4, SPECULATIVE decisions, and the code each produced

- docs/EngineeringLog.md predates log_standard: no entry has an L-ID, a Status or a Basis, so no entry meets TR4 and none justifies code. Code traced to an R-ID is REQUIRED through the SPEC regardless. Entries that produced code: 2026-12-01 "Update on re-import: built and tested" (eab6c93: load_songs.py update path, migration 0005, import scripts; REQUIRED by R-094 to R-101); 2026-10 entries for staged enrichment (code since deleted in 3e8df95 and 6f65c9d).
- No DESIGN.md, so there are no DESIGN decisions to classify.
- SPEC components marked speculative and kept by owner decision DEC-13 (not findings): VITE_API_URL override (api.js:18), docker-compose.prod.yml, ENRICH_* settings (R-110), infra/ (untracked). song_enrichment_runs (migration 0004) is dead but kept under DEC-13 and R-123.

## 8. UNKNOWN items

- U-1 (T-001, TT-001): DC-05 lists localStorage `ccm-invalidated-song:{id}` as device storage. Should DC-05 be amended through the requirements stage so songLoading.js can drop the invalidation marker and storage-failure diagnostics (about 150 code lines and 325 test lines), or should they be kept as part of the contract?
- U-2: Test-only signals in product code: `window.__CCM_TEST_OBSERVE_SYNC_PULL__` and `ccm:test-sync-pull-applied` with `lib.__t10_test_pull_id` (cache.js:1078-1085, 6b1c9c1), `ccm:song-load-settled` (hooks.js:166-171) and TagDefinitionManager.jsx:99-105. No R-ID calls for them, and E2E specs depend on them. Keep them, or move the waiting into the tests (for example, wait on DOM state) and delete them?
- U-3: Song version tokens get calendar validation (db_ext.js:37-53: month, day, leap year), while setlist tokens get a format check only (setlistMutations.js:7,23-28). R-065 states one rule. Which applies: format only, or format plus calendar for both?
- U-4: Saving a song with an artist that differs only in case renames the shared artist row for every song (db_ext.js:124-126 `DO UPDATE SET name = EXCLUDED.name`). Is that intended (promote to the SPEC) or should an existing row keep its spelling?
- U-5 (TT-008 to TT-014): T1 limits tests to MUST acceptance criteria. Removing the SHOULD-item and failure-mode tests (about 1,450 lines) follows the tier, but those tests guard the offline queue and display behavior the owner uses on gigs. Apply the tier, or keep them and record the ratio as a deviation?

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-15">
  <check n="1" result="pass">All 20 T, 17 TT and 21 TC findings carry every field of their format; each Rule names B1-B13, a T1 tier rule or CL1-CL6. Tier-depth TT findings use REDUNDANT as the nearest class, marked "beyond tier".</check>
  <check n="2" result="pass">Each SUSPECT cites the grep, AST-scan or git evidence that found no requirement and no reference; vulture, knip, ts-prune and depcheck are not installed.</check>
  <check n="3" result="pass">REQUIRED was assigned from SPEC components, evidence refs and commit messages, never from tests or code existence (TR3).</check>
  <check n="4" result="pass">ORPHAN tests TT-001 and TT-002 are listed under T-001 and T-007.</check>
  <check n="5" result="pass">Ratio 106% (13,477 / 12,736) against a 35% cap; depth compared with T1; no ACCEPTANCE test is a finding; the cap is unreachable without removing ACCEPTANCE tests, so it is reported only.</check>
  <check n="6" result="pass">git status for Chord_Chart_Manager/ shows only docs/trim/TRIM-REPORT.md added; unrelated SuperHeroOps changes in the repo come from another session and were left alone.</check>
  <summary>All six SPEC to_delete items are still in the code (T-003, T-004, T-005, T-006, T-012, T-020). The largest code finding is songLoading.js's invalidation-marker and storage-diagnostic machinery (T-001, about 150 lines), blocked on whether DC-05 keeps its localStorage key (U-1). The rest are small: duplicate utilities, pass-throughs, single-value parameters, redundant guards, stale comments and patterns, about 166 lines together. Tests are 106% of source against a 35% cap; findings total about 2,470 test lines, most of them SHOULD-item and failure-mode tests beyond T1 depth (U-5). Every test still names a superseded v1 FR-ID (TT-005). Clarity findings concentrate on very long functions; the parser ones are high risk under R-122 and R-033. Ten verified to_build requirements are not yet built. Left unknown: DC-05 marker, test hooks in product code, version-token rule, artist respelling, and test-tier policy.</summary>
</gate_report>

## 10. Owner decisions (2026-12-15)

Approved for 05b-trim-execute: T-002 to T-018, T-020, T-021; TT-002 to TT-006, TT-008 to TT-012 (TT-010 narrowed, see TT-007 below), TT-015 to TT-017; TC-009 to TC-011, TC-016 to TC-021.
Approved after the SPEC edit below: T-001 and TT-001 (TC-006 becomes moot); T-022 (needs R-128).
Not deleted: TT-007 (promoted to R-127).
Deferred: TC-001 to TC-005, TC-007, TC-008, TC-012 to TC-015 (TC-007, TC-008 and TC-014 to be done with R-024).
Declined: T-019, TT-013, TT-014 (kept; the test ratio is recorded as a deviation).

- U-1: amend DC-05 in docs/KICKOFF/SPEC.md (drop `ccm-invalidated-song:{id}`) during execute, in its own commit before T-001.
- U-2: keep the test-only hooks; add a one-line comment at each saying why.
- U-3: one rule for both, format check only. Added as T-021 below.
- U-4: keep an existing artist's spelling when a song is saved. Added as T-022 below (owner request, 2026-12-15).
- U-5: apply the tier to SHOULD-item tests (TT-008 to TT-012); keep failure-mode tests (TT-013, TT-014).
- TT-007: promote, option A (owner, 2026-12-15). New MUST R-127: "Text in Light and Dark themes MUST meet 4.5:1 contrast against its background, and focus outlines 3:1" (thresholds as asserted by theme.spec.js today). TT-007's tests stay (retagged R-127). TT-010 is narrowed: the contrast assertions in theme.spec.js (lines 115-117, 137, 162, 250, 260) stay under R-127; the rest of TT-010 is dropped.
- New MUST R-128: "Saving a song MUST keep an existing artist's spelling; a case-variant artist name resolves to the existing artist row" (backs T-022 and its new test).
- SPEC edit plan (one commit in execute, before T-001, T-022 and the test retagging): amend DC-05; add R-127 and R-128; update counts from 126 to 128 requirements and from 104 to 106 MUST; add a change_log entry for version 1.1 dated on the day of the edit.

### T-021 Calendar checks in the song version-token validator

Location: app/server/db_ext.js:44-48
What: Song tokens get month, day and leap-year checks that setlist tokens do not.
Rule: B4 (owner decision U-3)
Why suspect: R-065 requires a format check ("other-format token gets 400"); setlistMutations.js:7,23-28 checks format only. Tokens come from the server's to_char and are always valid dates.
Created by: 72b1c0d
Blast radius: updateSongFull, deleteSong; t11-api FR-111 test
Risk: Low: a format-valid, date-invalid token gets 409 instead of 400; both mean server-wins for a queued song update
Action: simplify (regex only, as for setlists)
If wrongly removed: R-065
Orphan tests: none
Lines: 5

### T-022 Saving a song respells the shared artist row

Location: app/server/db_ext.js:121-130
What: `ON CONFLICT (LOWER(name)) DO UPDATE SET name = EXCLUDED.name` renames an existing artist for every song when one song is saved with a differently cased artist.
Rule: owner request 2026-12-15 (U-4); behavior change, not a bloat rule
Why suspect: No R-ID states it; owner decided an existing spelling must be kept.
Created by: eaa985b
Blast radius: createSong, updateSongFull; artist names shown on every song by that artist
Risk: Low: affects only case-variant artist input
Action: simplify (look up case-insensitively and keep the existing row; insert only when none exists)
If wrongly removed: R-011
Orphan tests: none (a t11-api test naming its R-ID is to be added)
Lines: 2
