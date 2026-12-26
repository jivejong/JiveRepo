# Engineering log: chuck-norris-vs-the-world

Opened: 2026-12-05
SPEC version: 0.2
Lock: tier T1; situation greenfield; style minimalist_surgeon
Standard: engineering-log-standard 2

## L-001 Single .NET 10 Blazor Interactive Server + CLI binary with inline SVG charts

Date: 2026-12-05
Stage: design
Type: DECISION
What: Use one `.NET 10` (`net10.0`) ASP.NET Core Blazor Interactive Server app with inline SVG charts and CLI subcommands (`ingest`, `rebuild`).
Why: Keeps the app in pure C# on the installed `.NET 10` LTS with zero Node/CDN tooling, direct same-session refresh, and shared DI services for CLI commands.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-05; `dotnet --list-sdks` confirmed `10.0.115`; traces to C1, R-001, R-004, R-011–R-021, R-026, R-027, R-029, R-030.
Traces: D-001, R-001, R-004, R-011, R-012, R-013, R-014, R-015, R-016, R-017, R-018, R-019, R-020, R-021, R-026, R-027, R-029, R-030
Status: active

## L-002 SQLite local datastore and CsvHelper seed reader

Date: 2026-12-05
Stage: design
Type: DECISION
What: Persist defeat records in a single local SQLite file via `Microsoft.Data.Sqlite` (MIT) and parse seed CSVs via `CsvHelper` (Apache-2.0/MS-PL).
Why: Provides zero-install local persistence, atomic `ChallengeCount` increments, SQL chart/stat aggregations, and future C11 exportability under permissive OSS licenses.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-05; traces to DC-01, DC-02, C11, R-001–R-003, R-006, R-010, R-012–R-014, R-021, R-026–R-028.
Traces: D-002, R-001, R-002, R-003, R-006, R-010, R-012, R-013, R-014, R-021, R-026, R-027, R-028
Status: active

## L-003 Hybrid exact-name + in-memory cosine similarity Lookup 1 matching

Date: 2026-12-05
Stage: design
Type: DECISION
What: Match submissions by exact normalized `OpponentName` first, then in-memory cosine similarity over Gemini float32 embeddings stored in SQLite (threshold calibrated in SP-001).
Why: Delivers semantic RAG matching in <2 ms at ~1,000 rows without vector-DB infrastructure while keeping exact hits instantaneous and offline.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-05; traces to R-005, R-006, R-007, R-032, and RAG portfolio goal.
Traces: D-003, R-005, R-006, R-007, R-032, SP-001
Status: active

## L-004 Direct REST HttpClient for Gemini Flash Lite 3.1 and api.chucknorris.io

Date: 2026-12-05
Stage: design
Type: DECISION
What: Integrate Gemini Flash Lite 3.1 + Gemini embeddings (`GEMINI_API_KEY`, `responseSchema`) and `api.chucknorris.io` (3s timeout) via typed `HttpClient` classes and `System.Text.Json`.
Why: Minimizes third-party dependencies under `minimalist_surgeon`, enforces strict timeouts for R-032, improves DC-01 compliance, and simplifies HTTP test mocking.
Basis: ACTUAL
Evidence: User specified Gemini Flash Lite 3.1 and selected Option A on 2026-12-05; traces to C5, C13, R-007, R-008, R-022–R-025, R-029–R-032.
Traces: D-004, R-007, R-008, R-022, R-023, R-024, R-025, R-029, R-030, R-031, R-032, SP-001, SP-002
Status: active

## L-005 Isolated repo assets and tag-guarded rebuild

Date: 2026-12-05
Stage: design
Type: DECISION
What: Keep repo content in separate `assets/` files (`Reference.md`, `Lore.md`, `profile.fixed.json`, `profile.dynamic.json`, `forbidden-words.txt`, `blocked-words.txt`) and strip/preserve Reference tag blocks matching `assets/Lore.md` syntax.
Why: Prevents rebuilds from mutating fixed profile fields by construction and handles escaped brackets, letter suffixes (`F45a`), and multi-tag blocks (`\[F4, F90, R4\]`).
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-05; inspected `assets/Lore.md` lines 9–77; traces to DC-05–DC-07, C3, C7/C8, C12, C13, R-009, R-015–R-020, R-025, R-029–R-031.
Traces: D-005, R-009, R-015, R-016, R-017, R-018, R-019, R-020, R-025, R-029, R-030, R-031
Status: active

## L-006 Data schema extensions, outcome view, bucket boundaries, and whole-word matching

Date: 2026-12-05
Stage: design
Type: DECISION
What: Add only `Id`, `NormalizedName`, and `Embedding` to DC-01 storage; show all user-facing DC-01 fields except `Source` in the outcome view; use half-open `[a, b)` buckets closed at `[2500, 3000]` for R-027; use `\bterm\b` regex for R-009/R-025 and pass forbidden words to Gemini prompts.
Why: Eliminates ambiguity across DC-01, DC-04, R-009, R-025, R-027, and R-028 while preventing substring false positives and negative-bucket overlap at `0 ms`.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-05; traces to DC-01, DC-04, C3, C6, R-008, R-009, R-025, R-027, R-028, R-031.
Traces: D-006, R-008, R-009, R-025, R-027, R-028, R-031
Status: active

## L-007 Verify Gemini Flash Lite 3.1, embedding model, latency, and cosine threshold

Date: 2026-12-05
Stage: build
Type: SPIKE
What: Verified generation model `gemini-3.1-flash-lite` and embedding model `gemini-embedding-001`, 5/5 valid DC-01 responses in 1,513–1,913 ms, and a Lookup 1 cosine threshold of `0.68`.
Why: Resolves SP-001 blocking D-003, D-004, R-005, R-007, R-022, and R-032 with measured model IDs, latency headroom, and similarity separation.
Basis: ACTUAL
Evidence: Live SP-001 spike harness run (`sp001.exe`) on 2026-12-05: 5/5 trials valid (`1633, 1549, 1913, 1513, 1790` ms); paraphrase cosine `0.7268..0.9220` vs. non-match `0.5035..0.6357` (see `docs/KICKOFF/DESIGN.md` SP-001 Result).
Traces: SP-001, S-001, R-005, R-007, R-022, R-032
Status: active

## L-008 Verify api.chucknorris.io search contract, rate limits, and terms of use

Date: 2026-12-05
Stage: build
Type: SPIKE
What: Confirmed `/jokes/search?query=...` returns `{ total, result: [{ value, categories }] }` with `"explicit"` in `categories`, 101–292 ms latency, no rate-limit headers, and free unauthenticated REST access compatible with a public portfolio demo.
Why: Resolves SP-002 blocking D-004, R-022, R-023, and R-025 before implementing `JokeSourceClient`.
Basis: ACTUAL
Evidence: Live `sp002.exe` run on 2026-12-05 (`10/10` HTTP 200, avg `131.2 ms`, `0` rate-limit headers, `"explicit"` present in `/jokes/categories` and 5 search queries) plus `api.chucknorris.io` homepage and web search check.
Traces: SP-002, S-002, R-022, R-023, R-025
Status: active

## L-009 Walking skeleton: Blazor + CLI shell, SQLite store, one-time ingest, and category chart

Date: 2026-12-05
Stage: build
Type: SLICE
What: Created the `.NET 10` Blazor Interactive Server + CLI solution, SQLite `DefeatStore`, one-time `IngestRunner` (`CsvHelper`), `assets/seed-fixture.csv`, and inline SVG `CategoryChart` covering all 7 categories.
Why: Completes S-003 walking skeleton with local persistence, one-time ingest, zero starting `ChallengeCount`, `CanonicalSeed` tagging, and category chart display.
Basis: ACTUAL
Evidence: `dotnet test` passed 5/5 (`R001`, `R002`, `R003`, `R021`, `R028`); CLI `ingest assets/seed-fixture.csv` loaded 6 rows then blocked duplicate 2nd run; HTTP probe of `/` returned `<svg>` with `Total: 6` and all 7 categories (`3, 2, 1, 0`).
Traces: S-003, R-001, R-002, R-003, R-021, R-028
Status: active

## L-010 Opponent submission, exact-name match, challenge count increment, and outcome view

Date: 2026-12-05
Stage: build
Type: SLICE
What: Added SQLite exact normalized-name lookup and atomic `ChallengeCount` increment, `Matcher`, `SubmissionPipeline`, `OutcomeViewModel` (hiding `Source`), and the Blazor `OpponentSubmission` form/outcome view.
Why: Completes S-004 so valid submissions resolve exact matches, persist incremented challenge counts, display outcomes, and reject empty/whitespace names without DB writes.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld/ChuckNorrisVsTheWorld.sln` passed 12/12 (`R004`, `R005`, `R006` + S-003 suite); `ChuckNorrisVsTheWorld.exe ingest assets/seed-fixture.csv` + `GET http://127.0.0.1:5094/` returned HTTP 200 with form and `Total: 6` SVG.
Traces: S-004, R-004, R-005, R-006
Status: active

## L-011 Unignore src/ChuckNorrisVsTheWorld/Data/ in git

Date: 2026-12-05
Stage: build
Type: PROPOSAL
What: Add `!Data/` in `ChuckNorrisVsTheWorld/.gitignore` (or scope the parent repo `.gitignore` `data/` rule) so `src/ChuckNorrisVsTheWorld/Data/` is tracked by git.
Why: The parent repo `.gitignore` line `data/` currently ignores `src/ChuckNorrisVsTheWorld/Data/` case-insensitively on Windows, leaving `DefeatStore.cs` and `IDefeatStore.cs` untracked.
Basis: SPECULATIVE
Evidence: `git -C ChuckNorrisVsTheWorld status --ignored --short src/ChuckNorrisVsTheWorld/Data` returned `!! src/ChuckNorrisVsTheWorld/Data/` on 2026-12-05.
Traces: S-003, S-004
Status: accepted

## L-012 Gemini embedding client, batch-embedded ingest, and semantic cosine matching

Date: 2026-12-05
Stage: build
Type: SLICE
What: Implemented `IGeminiClient`/`GeminiClient` (`embedContent`, `batchEmbedContents` on `gemini-embedding-001`), float32 `Embedding` BLOB storage and lookup in `DefeatStore`, batch-embedded `IngestRunner`, and cosine similarity Lookup 1 (`>= 0.68`) in `Matcher`.
Why: Completes S-005 so exact normalized matches stay offline while semantic paraphrases resolve via Gemini embeddings and increment `ChallengeCount`.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld/ChuckNorrisVsTheWorld.sln` passed 15/15 (`R005`, `R006` + earlier suite); live `ingest assets/seed-fixture.csv` stored 6 `3072`-dim embeddings (HTTP 200 in 390 ms) and live `Matcher` resolved `"Category Five Tropical Cyclone"` to `"A Category 5 Hurricane"` (`ChallengeCount=1`) while missing `"A Singing Toaster"`.
Traces: S-005, R-005, R-006
Status: active

## L-013 Record validator: DC-01 schema check and whole-word dominance check

Date: 2026-12-05
Stage: build
Type: SLICE
What: Added starter `assets/forbidden-words.txt`, `ContentStore.LoadForbiddenWords`, and `IRecordValidator`/`RecordValidator` enforcing DC-01 schema constraints and case-insensitive whole-word `\bterm\b` dominance checks, wired into DI.
Why: Completes S-006 so generated and enriched records fail fast with field-named schema errors or dominance failure messages before any DB write.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld/ChuckNorrisVsTheWorld.sln` passed 32/32 (`R008` schema rejections, `R009` forbidden words, `-500`/`3000` bounds, and benign substrings `"cities"`/`"withdraw"`).
Traces: S-006, R-008, R-009
Status: active

## L-014 Miss generation via Gemini Flash Lite 3.1, validation gate, write-back, and same-session chart refresh

Date: 2026-12-05
Stage: build
Type: SLICE
What: Implemented `GeminiClient.GenerateDefeatAsync` (`gemini-3.1-flash-lite` structured JSON grounded in `Reference.md` and `forbidden-words.txt`), `DefeatStore.InsertAsync`, `DashboardState` UI refresh notifications, and the `SubmissionPipeline` miss-to-write-back flow wired to `CategoryChart.razor`.
Why: Completes S-007 so unmatched opponents generate validated `LlmGenerated` records, persist with `ChallengeCount=1`, and refresh the Category chart in the same session under 30 seconds.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld\ChuckNorrisVsTheWorld.sln` passed 36/36 (`MissGenerationTests` + full suite); live verification on `"A Haunted Spreadsheet"` completed in 1,495 ms, wrote `Source=LlmGenerated`/`ChallengeCount=1`, fired `DashboardState.Changed`, and updated category total 6 -> 7 across DB reopen.
Traces: S-007, R-007, R-008, R-009, R-010, R-011, R-028, R-032
Status: active

## L-015 Chuck Norris profile view: fixed details, starting changeable set, and live SQL stats

Date: 2026-12-05
Stage: build
Type: SLICE
What: Added `assets/profile.fixed.json`, `assets/profile.dynamic.json`, `ProfileModels`, `ContentStore` profile readers, `DefeatStore.GetProfileStatsAsync`, and the read-only `ChuckProfile.razor` view subscribed to `DashboardState.Changed`.
Why: Completes S-008 so the profile displays fixed details, `∞` attributes, `"None"` weakness, `"Roundhouse Kick"` first, starting changeable entries, and live tie-broken stats with same-session refresh.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld\ChuckNorrisVsTheWorld.sln` passed 38/38 (`ProfileTests` + full suite); HTTP probe of `/` returned `Chuck Norris Profile`, `Legendary`, `&#x221E;`, `Roundhouse Kick`, `None`, and `Total Defeats`.
Traces: S-008, R-011, R-012, R-013, R-014, R-015, R-016, R-017, R-018, R-019
Status: active

## L-016 Tag-free lore display

Date: 2026-12-05
Stage: build
Type: SLICE
What: Added `IContentStore.GetDisplayLoreAsync` and `ContentStore.StripReferenceTags`, the read-only `/lore` Blazor page (`Lore.razor`), and top-bar navigation in `MainLayout.razor`.
Why: Completes S-009 so the full lore narrative renders without Reference tags (`[F17]`, `[R2]`, `[J1]`, `[F45a]`, `[F4, F90, R4]`) while keeping `Reference.md` unexposed.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld\ChuckNorrisVsTheWorld.sln` passed 43/43 (`LoreTests` + full suite); HTTP probe returned 200 for `/lore` with narrative and 0 Reference tags, and 404 for `/Reference.md` and `/reference`.
Traces: S-009, R-020
Status: active

## L-017 Joke source lookup with explicit/blocked filtering and Gemini enrichment

Date: 2026-12-05
Stage: build
Type: SLICE
What: Added `assets/blocked-words.txt`, `ContentStore.LoadBlockedWords`, `IJokeSourceClient`/`JokeSourceClient` (3s timeout, explicit and whole-word blocked filtering), `GeminiClient.EnrichJokeAsync`, and `SubmissionPipeline` joke-before-generation routing with `ApiCanon` tagging.
Why: Completes S-010 so unmatched submissions query `api.chucknorris.io` first, validate enriched joke records before write-back, and fall back silently to LLM generation on misses, exclusions, or HTTP failures within 30s.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld\ChuckNorrisVsTheWorld.sln` passed 50/50 (`JokeSourceTests` + full suite); live end-to-end probe for `"Karate"` resolved `ApiCanon` from `api.chucknorris.io` + Gemini enrichment in 1,690 ms (`Error=none`).
Traces: S-010, R-022, R-023, R-024, R-025, R-028, R-032
Status: active

## L-018 Defeats-over-time and time-to-defeat histogram inline SVG charts

Date: 2026-12-05
Stage: build
Type: SLICE
What: Added `YearCount`/`BucketCount` records, `IDefeatStore.GetDefeatsByYearAsync` and `GetTimeToDefeatBucketsAsync` SQL aggregations, and `DefeatsOverTimeChart.razor` and `TimeToDefeatChart.razor` inline SVG charts subscribed to `DashboardState.Changed` on `Home.razor`.
Why: Completes S-011 so the dashboard displays yearly defeat counts and all 7 half-open/upper-closed 500 ms latency buckets (`[-500, 0)` left of 0 through `[2500, 3000]`) with same-session refresh.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld\ChuckNorrisVsTheWorld.sln` passed 52/52 (`AnalyticsChartTests` + full suite); live HTTP probe of `GET /` after seeding 6 fixture rows returned HTTP 200 with `Defeats by Category`, `Defeats Over Time`, `Time to Defeat (ms)`, and 3 `<svg` charts.
Traces: S-011, R-026, R-027
Status: active

## L-019 Manual rebuild CLI command with Reference-tag preservation and dominance guard

Date: 2026-12-05
Stage: build
Type: SLICE
What: Added `IDefeatStore.GetQualifyingForRebuildAsync` (`ChallengeCount > 3`), `IRecordValidator.CheckDominance`, `ContentStore.ExtractReferenceIds`/`ReplaceLoreAndDynamicProfile`, `GeminiClient.RebuildLoreAndProfileAsync` (`maxOutputTokens=8192`), and `RebuildRunner` wired to the `rebuild` CLI subcommand.
Why: Completes S-012 so `rebuild` updates `assets/Lore.md` and `assets/profile.dynamic.json` from `assets/Reference.md` plus qualifying records while preserving all cited Reference IDs, enforcing dominance checks before writing, and keeping `profile.fixed.json` invariants intact.
Basis: ACTUAL
Evidence: `dotnet test ChuckNorrisVsTheWorld\ChuckNorrisVsTheWorld.sln` passed 57/57 (`RebuildTests` + full suite); live `ChuckNorrisVsTheWorld.exe rebuild` in an isolated temp copy of `assets/` exited 0 and replaced `Lore.md` (6,823 bytes) and `profile.dynamic.json` with all 114 Reference IDs preserved.
Traces: S-012, R-016, R-017, R-029, R-030, R-031
Status: active

## L-020 Track the Data source folder

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Added a negation rule to `ChuckNorrisVsTheWorld/.gitignore` and committed `Data/ContentStore.cs`, `Data/DefeatStore.cs` and `Data/IDefeatStore.cs` unchanged.
Why: The parent repo `data/` ignore rule had kept the folder out of git, so a clean clone did not build.
Basis: ACTUAL
Evidence: Commit `0a99e4d`; L-011 accepted on the user instruction of 2026-12-05, "U-001 Commit data folder".
Traces: L-009, L-010, L-011
Status: active

## L-021 Tests clear only their own SQLite pool

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Replaced `SqliteConnection.ClearAllPools()` with `SqliteConnection.ClearPool` for the class's own database in 8 test files.
Why: Process-wide pool clearing while test classes ran in parallel matched an intermittent `ObjectDisposedException` seen on unchanged code.
Basis: ACTUAL
Evidence: Commit `b828cf9`, approved by the user on 2026-12-05 ("please make the fix"); 57 tests passed with 0 failures in 40 runs from fresh scratch copies (`docs/trim/TRIM-REPORT.md` section 13).
Traces: L-009
Status: active

## L-022 Remove unrequested totals from two charts

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted the "Total: N" badge and its `TotalCount` property from `DefeatsOverTimeChart.razor` and `TimeToDefeatChart.razor` (T-006).
Why: R-026 and R-027 ask only for per-year and per-bucket counts; the total belongs to the category chart (R-001).
Basis: ACTUAL
Evidence: Commit `a52773c`, 4 lines removed; 57 tests passed; rendered dashboard differs from before only by the two badges.
Traces: R-026, R-027, L-018
Status: active

## L-023 Validator tests assert messages, not result fields

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: `RecordValidatorTests` now assert the error text instead of `ValidationResult.IsDominanceFailure` and `FailedField` (TT-002).
Why: The tests asserted fields that production code never reads, which blocked deleting them (B10).
Basis: ACTUAL
Evidence: Commit `7f7e250`, 2 lines removed; 57 tests passed, every R-008 and R-009 input kept.
Traces: R-008, R-009, L-013
Status: active

## L-024 Drop unused ValidationResult fields

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted `FailedField` and `IsDominanceFailure` from `ValidationResult` and the arguments that set them in `RecordValidator` (T-007).
Why: Only tests read them, and R-008 and R-009 are met by the error text (B7).
Basis: ACTUAL
Evidence: Commit `c2cdebe`, 4 source lines removed; 57 tests passed.
Traces: R-008, R-009, L-013
Status: active

## L-025 Remove unused imports from _Imports.razor

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted the `System.Net.Http`, `Microsoft.AspNetCore.Components.Forms` and `Microsoft.JSInterop` usings (T-008).
Why: No component uses anything from them (B7).
Basis: ACTUAL
Evidence: Commit `74ab94b`, 3 lines removed; build and 57 tests pass.
Traces: R-021, L-009
Status: active

## L-026 Remove guards for inputs callers cannot pass

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted the blank-name check in `JokeSourceClient.FindUsableJokeAsync` and the empty-list return in `GeminiClient.BatchEmbedAsync` (T-009).
Why: The pipeline rejects blank names first, and an empty list already returns an empty result (B4).
Basis: ACTUAL
Evidence: Commit `260b29a`, 4 lines removed; 57 tests passed.
Traces: R-004, R-022, L-012, L-017
Status: active

## L-027 Drop schema checks on pipeline-set fields

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted the `OpponentName`, `DefeatDate` and `ChallengeCount` checks from `RecordValidator.Validate`, with their three test rows (T-012, TT-007).
Why: `SubmissionPipeline` sets or rejects those values before validating, so no path can fail them (B4); the user ruled on 2026-12-05 that R-008 covers the model-generated fields only.
Basis: ACTUAL
Evidence: Commit `7b79eb9`, 7 source lines removed and 3 orphan test rows; 54 tests passed (57 before).
Traces: R-008, L-013
Status: active

## L-028 Inline single-implementation interfaces

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted `IGeminiClient`, `IJokeSourceClient`, `IDefeatStore` and `IRecordValidator`; callers, components and `Program.cs` use the concrete classes (T-001).
Why: Each had one implementation and no test double, and DESIGN.md names only the classes (B2).
Basis: ACTUAL
Evidence: Commit `a5a5012`, about 62 source lines removed; 54 tests pass, rendered pages identical, `ingest` and `rebuild` still resolve from DI.
Traces: R-005, R-007, R-008, R-022, L-009, L-012, L-013, L-017
Status: active

## L-029 Drop redundant file-exists checks in ContentStore

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed the four `File.Exists` checks and their custom `FileNotFoundException` from `ContentStore`; the null-JSON check stays (T-002).
Why: The read call on the next line already throws `FileNotFoundException` naming the path (B4).
Basis: ACTUAL
Evidence: Commit `3275b87`, 12 lines removed; 54 tests pass; in a scratch copy `rebuild` with a missing asset prints `Could not find file '<path>'` and exits 1.
Traces: R-015, R-018, R-020, L-013, L-015, L-016, L-019
Status: active

## L-030 Remove CancellationToken parameters nobody passes

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Dropped the optional `CancellationToken` from the `GeminiClient` methods, `JokeSourceClient.FindUsableJokeAsync` and `RebuildRunner.RunAsync`, and the arguments that forwarded it (T-003).
Why: No caller supplies one, so it was always `default`; timeouts come from the `HttpClient` settings (B5).
Basis: ACTUAL
Evidence: Commit `bbdeaf2`, 6 source lines removed; 54 tests pass, including the R-022 timeout fallback.
Traces: R-022, L-012, L-017, L-019
Status: active

## L-031 Inline IContentStore and make lore display synchronous

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted `IContentStore` and its DI alias, injected `ContentStore` into `Lore.razor`, and replaced the fake-async `GetDisplayLoreAsync` with `GetDisplayLore()` (T-005).
Why: One implementation, one consumer and no asynchronous work (B2, B1); the call site in `LoreTests` was updated with the user's approval.
Basis: ACTUAL
Evidence: Commit `a84985c`, about 9 source lines removed; 54 tests pass and the rendered dashboard and lore pages are identical.
Traces: R-020, L-016
Status: active

## L-032 Drop unused Count from the ingest result

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: `IngestRunner.RunAsync` now returns `(Inserted, Message)`; the unused `Count` element is gone (T-010).
Why: Nothing reads it, and the count is already in the message text (B7).
Basis: ACTUAL
Evidence: Commit `4ac4544`, 3 lines changed; 54 tests pass.
Traces: R-001, R-002, L-009
Status: active

## L-033 Drop the test that asserted an HTTP call count

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed `EmbeddingAndMatcherTests.R005_ExactMatchBypassesGeminiApi` (TT-001).
Why: It asserted how many requests the stub received (B10); its observable outcome is already asserted by `SubmissionTests`.
Basis: ACTUAL
Evidence: Commit `dea52ac`, 13 test lines removed; 53 tests pass (54 before). The offline exact-match behavior has no R-ID and stays on the report as promotion candidate P-1.
Traces: R-005, L-012
Status: active

## L-034 Drop the reflection check on OutcomeViewModel

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed the assertion that `OutcomeViewModel` has no `Source` property from `SubmissionTests` (TT-003).
Why: It checks a type's shape through reflection, not behavior (B10), inside a test named for R-005.
Basis: ACTUAL
Evidence: Commit `e397880`, 1 test line removed; 53 tests pass.
Traces: R-005, R-028, L-010
Status: active

## L-035 Drop the call-count assertion from the semantic match test

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed the stub call-count assertion from `R005_R006_SemanticCosineMatchesAtOrAboveThresholdAndMissesBelow` (TT-004).
Why: The number of requests the stub saw is an internal detail (B10); outcome, record count and challenge count already separate a hit from a miss.
Basis: ACTUAL
Evidence: Commit `62fcac8`, 1 test line removed; 53 tests pass.
Traces: R-005, R-006, L-012
Status: active

## L-036 Drop the duplicate submission test

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed `SubmissionTests.R004_ValidOpponentSubmissionReturnsOutcome` and renamed the exact-match theory `R004_R005_ExactNormalizedMatchReturnsExistingOutcomeWithoutInsert` (TT-005).
Why: It seeded the same record and asserted the same outcome as the exact-match theory (B11).
Basis: ACTUAL
Evidence: Commit `a56b14a`, 11 test lines removed; 52 tests pass (53 before).
Traces: R-004, R-005, L-010
Status: active

## L-037 Drop empty-dataset assertions from the profile stats test

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Removed the four empty-dataset assertions from `R012_R013_R014_GetProfileStatsReturnsTotalsFastestAndMostFrequentWithTieBreakers` (TT-006).
Why: They protect empty-state values that no R-ID states (B11); the report lists them as promotion candidate P-2.
Basis: ACTUAL
Evidence: Commit `6c584d1`, 4 test lines removed; 52 tests pass.
Traces: R-012, R-013, R-014, L-015
Status: active

## L-038 Share the SVG text and number helpers across the charts

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Replaced the `SvgText` and `Fmt` copies in the three chart components with `SvgMarkup.SvgText` and `SvgMarkup.FormatNumber` (TC-001).
Why: The same markup builder was written three times and `Fmt` was an abbreviation (CL5, CL1).
Basis: ACTUAL
Evidence: Commit `bd8d169`, net +1 line (21 added, 20 removed); 52 tests pass; rendered pages identical except the explicit default text anchor and `.0` on 14 category chart labels and values.
Traces: R-021, R-026, R-027, L-009, L-018
Status: active

## L-039 Share the dashboard refresh code in a base component

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Added `DashboardComponent`, which subscribes to `DashboardState.Changed`, reloads through `LoadAsync` and unsubscribes on dispose; the three charts and `ChuckProfile` inherit it (TC-002).
Why: The same 12-line subscribe, refresh and dispose block was written four times (CL5).
Basis: ACTUAL
Evidence: Commit `46eb82b`, net 16 lines fewer (37 added, 53 removed); 52 tests pass; a throwaway renderer test (scratch folder, not committed) passed before and after: all four components update after a change and unsubscribe on dispose; rendered pages unchanged.
Traces: R-011, R-021, R-026, R-027, L-014, L-015, L-018
Status: active

## L-040 Split the candidate record builder by source

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Split `SubmissionPipeline.BuildCandidateRecordAsync` into `EnrichJokeRecordAsync`, `GenerateRecordAsync` and a single `NewRecord` (TC-003).
Why: Six uninitialized locals were filled by two tuple assignments inside a 42-line function (CL6, CL3).
Basis: ACTUAL
Evidence: Commit `b3b74d2`, 25 lines added and 20 removed; 52 tests pass, including the R-007, R-022 and R-028 tests.
Traces: R-007, R-022, R-028, L-014, L-017
Status: active

## L-041 Keep the record column list in one place

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Replaced four copies of the 11-column SELECT list in `DefeatStore` with one `RecordColumns` constant next to `ReadRecord` (TC-004).
Why: `ReadRecord` reads the columns by position, and the same list was written four times (CL5).
Basis: ACTUAL
Evidence: Commit `b82c462`, 12 lines removed and 12 added; 52 tests pass and all four queries are exercised.
Traces: R-005, R-006, R-029, L-009
Status: active

## L-042 Split the ingest and rebuild commands out of Program.cs

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Moved the `ingest` and `rebuild` command bodies, unchanged, into `RunIngestAsync` and `RunRebuildAsync` local functions in `Program.cs` (TC-005).
Why: One top-level body configured services, ran two commands and started the web host (CL2, CL3).
Basis: ACTUAL
Evidence: Commit `2716e45`, 18 lines added and 12 removed; 52 tests pass; output and exit codes of five CLI invocations and the rendered web pages are identical before and after (scratch copy).
Traces: R-001, R-002, R-029, L-009, L-019
Status: active

## L-043 Remove test-only surface from DefeatStore

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Deleted `DefeatStore.GetAllAsync` and made `InsertBatchAsync` take one embedding per record; tests read rows back with `FindByNormalizedNameAsync` and `GetCountAsync`, and a test-only extension supplies a dummy vector (T-004).
Why: Only tests used the deleted method and the null-embeddings path (B7, B5); approved by the user as a Medium-risk finding on 2026-12-05.
Basis: ACTUAL
Evidence: Commit `838922f`, 17 production lines removed and about 25 test lines added; 52 tests pass with the same assertions.
Traces: R-001, R-003, R-028, L-009
Status: active

## L-044 Support one launch folder in Program.cs

Date: 2026-12-05
Stage: trim
Type: CHANGE
What: Replaced the probing of two working directories with assets at `../../assets` and the default content root, which is the folder `dotnet run` uses (T-013).
Why: The second location was undocumented (B5), and PLAN S-003 and S-012 use `dotnet run`.
Basis: ACTUAL
Evidence: Commit `633d31b`, 2 lines added and 8 removed; 52 tests pass; dashboard, lore page and five CLI invocations are identical when launched from the project folder (scratch copy). The user chose the project folder on 2026-12-05 after a measurement showed `dotnet run` runs there.
Traces: R-015, R-020, L-009
Status: active

## L-045 PLAN interfaces removed: IGeminiClient, IJokeSourceClient, IDefeatStore, IRecordValidator

Date: 2026-12-05
Stage: trim
Type: DEVIATION
What: PLAN S-004 to S-010 name these four interfaces; the code now depends on the concrete classes (T-001).
Why: Each had one implementation and no test double, and DESIGN.md names only the classes (B2).
Basis: ACTUAL
Evidence: Commit `dea52ac`; user instruction of 2026-12-05, "I approve all low risk".
Traces: S-005, S-006, S-007, S-008, S-010, L-028
Status: active

## L-046 PLAN interface removed: IContentStore.GetDisplayLoreAsync

Date: 2026-12-05
Stage: trim
Type: DEVIATION
What: PLAN S-009 names `IContentStore.GetDisplayLoreAsync()`; the code has `ContentStore.GetDisplayLore()`, synchronous, with no interface (T-005).
Why: One implementation, one consumer and no asynchronous work (B2, B1).
Basis: ACTUAL
Evidence: Commit `a56b14a`; user instruction of 2026-12-05, "I approve all low risk".
Traces: S-009, R-020, L-031
Status: active

## L-047 PLAN ValidationResult fields removed

Date: 2026-12-05
Stage: trim
Type: DEVIATION
What: PLAN S-006 lists `ValidationResult(bool IsValid, string? FailedField, string? ErrorMessage, bool IsDominanceFailure)`; the record now has `IsValid` and `ErrorMessage` only (T-007).
Why: Production code never read the two removed fields, and the error text already names the field and the dominance failure (B7).
Basis: ACTUAL
Evidence: Commit `7b79eb9`; `RecordValidatorTests` assert the error text (TT-002, commit `7f7e250`).
Traces: S-006, R-008, R-009, L-024
Status: active

## L-048 Record validator checks only model-generated fields

Date: 2026-12-05
Stage: trim
Type: DEVIATION
What: PLAN S-006 and DESIGN Shape 6 have the validator check every DC-01 field; it no longer checks `OpponentName`, `DefeatDate` or `ChallengeCount` (T-012).
Why: `SubmissionPipeline` rejects blank names and sets the date and the count itself, so no path can fail them (B4).
Basis: ACTUAL
Evidence: Commit `7b79eb9`; user ruling of 2026-12-05, "U-003 No , if the pipeline sets them".
Traces: S-006, R-008, L-027
Status: active

## L-049 Test lines are 51.5% of source lines, above the 35% cap

Date: 2026-12-05
Stage: trim
Type: DEVIATION
What: Tests are 886 lines against 1,719 source lines (51.5%); the cap in B12 is 35%. The tests for Should requirements R-022 to R-031 (about 300 lines) are kept.
Why: The user chose on 2026-12-05 to keep them and log a deviation ("U-002 Keep them and log deviation"), and PLAN done checks S-010 to S-012 mandate them.
Basis: ACTUAL
Evidence: `wc -l` over `src/**/*.cs, *.razor` and `tests/**/*.cs` at `633d31b`; baseline was 897 / 1,854 (48.4%). The ratio rose because source shrank by 135 lines and tests by 11.
Traces: S-010, S-011, S-012, L-017, L-018, L-019
Status: active

## L-050 Update the vulnerable SQLite native package

Date: 2026-12-05
Stage: trim
Type: PROPOSAL
What: `dotnet test` warns NU1903 that `SQLitePCLRaw.lib.e_sqlite3` 2.1.11, pulled in by `Microsoft.Data.Sqlite` 10.0.0, has a known high severity vulnerability (GHSA-2m69-gcr7-jv3q); upgrade or pin it.
Why: The repo is public and the package is a direct runtime dependency of the datastore.
Basis: ACTUAL
Evidence: Build warning NU1903 in `docs/trim/BASELINE.md` and on every `dotnet test` run.
Traces: D-002, L-002
Status: accepted

## L-051 Make the Embedding column required

Date: 2026-12-05
Stage: trim
Type: PROPOSAL
What: Since T-004 every insert writes an embedding, so `Defeats.Embedding` could be `NOT NULL` and `GetAllEmbeddingsAsync` could drop `WHERE Embedding IS NOT NULL`. An existing database file would need a migration or a fresh ingest.
Why: The nullable column and the filter now guard a state no code path produces (B4).
Basis: ACTUAL
Evidence: `DefeatStore.cs` line 25 (`Embedding BLOB NULL`) and line 265 (the filter); `InsertAsync` and `InsertBatchAsync` always set the value.
Traces: L-043, D-002
Status: rejected

## L-052 Test a typed description on a new opponent

Date: 2026-12-05
Stage: trim
Type: PROPOSAL
What: Add a test that a description typed by the user is kept, not replaced by the generated one, when an opponent is not found (R-004, R-007).
Why: No test submits a description on the miss path, so `NewRecord` choosing the typed description is unverified.
Basis: ACTUAL
Evidence: `grep -rn "new SubmissionInput(" tests` shows only name-only submissions; `SubmissionPipeline.NewRecord` prefers `input.Description`.
Traces: R-004, R-007, L-040
Status: accepted

## L-053 Close-out at SPEC 0.2

Date: 2026-12-05
Stage: close
Type: CLOSE
What: Closed out SPEC 0.2 at T1 with 24 of 25 trim findings applied and none blocked; T-011 was not approved.
Why: The user asked to close out on 2026-12-05; the missing tests for R-032 and the R-011 re-render were accepted as gaps.
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`, and the final suite result of 52 passed, 0 failed, 0 skipped.
Traces: L-052
Status: active

## L-054 Test a typed description on a new opponent

Date: 2026-12-05
Stage: followup
Type: CHANGE
What: Added `MissGenerationTests.R004_R007_MissKeepsTypedDescriptionInsteadOfGeneratedOne`, which submits a name with a typed description on the miss path and asserts the stored record keeps it, trimmed.
Why: No test covered `SubmissionPipeline.NewRecord` choosing the typed description over the generated one (L-052).
Basis: ACTUAL
Evidence: Commit `61c1fb2`, 18 test lines added; 53 tests pass (52 before), and in a scratch copy where `NewRecord` always used the generated description the new test failed and the other 52 passed. User instruction of 2026-12-05, "All as recommended" for A3.
Traces: R-004, R-007, L-040, L-052
Status: active

## L-055 PLAN S-005 cosine threshold is a constant, not config

Date: 2026-12-05
Stage: followup
Type: DEVIATION
What: PLAN S-005 says the cosine threshold comes from config initialized from SP-001; the code uses the constant `Matcher.CosineThreshold` (0.68).
Why: T1 needs no configuration for a value fixed by the spike (TRIM-REPORT D-3), and the value is unchanged.
Basis: ACTUAL
Evidence: `Matcher.cs` line 9 (`public const float CosineThreshold = 0.68f;`); PLAN S-005 carries a dated note, commit `6e43037`; user instruction of 2026-12-05, "All as recommended" for C1.
Traces: S-005, R-005, L-007, L-012
Status: active

## L-056 SPEC 0.3 adds R-033 to R-035

Date: 2026-12-05
Stage: followup
Type: PLAN_CHANGE
What: SPEC goes from 0.2 to 0.3 with three Should requirements promoted from trim candidates: R-033 (exact match works without the hosted model), R-034 (empty-dataset profile stats) and R-035 (rebuild empty-narrative guard and signature-move order). No existing R-ID changed, and PLAN gets no new slice.
Why: The behavior was built under S-004, S-008 and S-012 with no R-ID, and the trim had dropped its tests (TT-001, TT-006).
Basis: ACTUAL
Evidence: Commit `7a308b6` (SPEC change_log entry 0.3); user instruction of 2026-12-05, "All as recommended" for P-1, P-2 and P-4. The "SPEC version: 0.2" headers in DESIGN, PLAN, this log and CLOSE-OUT are left as written, by the user's choice of 2026-12-05.
Traces: R-033, R-034, R-035, S-004, S-008, S-012
Status: active

## L-057 Record the 25 s Gemini timeout as DESIGN D-007

Date: 2026-12-05
Stage: followup
Type: DECISION
What: DESIGN D-007 documents the 25-second timeout on the Gemini HttpClient in `Program.cs`, next to the 3 seconds of the joke source (D-004).
Why: The value served R-032 but was in no design document (P-3). No earlier document gives the reason, so D-007 says it is inferred from R-032.
Basis: ACTUAL
Evidence: Commit `7a308b6`; `Program.cs` sets `client.Timeout = TimeSpan.FromSeconds(25)` for `GeminiClient`; user instruction of 2026-12-05, "All as recommended" for P-3.
Traces: D-007, D-004, R-032
Status: active

## L-058 Record the embedding batch size of 100 as DESIGN D-008

Date: 2026-12-05
Stage: followup
Type: DECISION
What: DESIGN D-008 documents that ingest sends embeddings in chunks of at most 100 texts (`GeminiClient.MaxBatchSize`).
Why: The value was recorded nowhere (P-5). The Gemini embeddings reference documents no maximum per call, so D-008 calls 100 a conservative choice, not a platform limit.
Basis: ACTUAL
Evidence: Commit `7a308b6`; `GeminiClient.cs` sets `MaxBatchSize = 100`; a read of the Gemini embeddings reference on 2026-12-05 found no stated limit (the guide's batch-embedding section was not read); user instruction of 2026-12-05, "All as recommended" for P-5.
Traces: D-008, D-004, R-001
Status: active

## L-059 Test that an exact match works while the hosted model is unreachable

Date: 2026-12-06
Stage: followup
Type: CHANGE
What: Added `SubmissionTests.R033_ExactMatchWorksWhileHostedModelIsUnreachable`; its Gemini stub throws on every request, and an exact normalized name still returns its outcome with ChallengeCount raised by 1.
Why: R-033 had no test since TT-001 dropped the call-count test, and this one asserts the outcome, not the call count (B10).
Basis: ACTUAL
Evidence: Commit `7779ac9`, about 26 test lines added; 54 tests pass, and in a scratch copy where `Matcher` embedded before the exact lookup the test failed.
Traces: R-033, R-005, L-033, L-056
Status: active

## L-060 Test the empty-dataset profile stats

Date: 2026-12-06
Stage: followup
Type: CHANGE
What: Added `ProfileTests.R034_EmptyDatasetProfileStatsHaveZeroTotalAndNoFastestOrMethod`, which asserts total 0 and no fastest defeat or method on an empty database.
Why: R-034 had no test since TT-006 dropped these assertions. The "—" shown for the null values comes from `ChuckProfile.razor` and is not rendered in a test, by the user's choice of 2026-12-05.
Basis: ACTUAL
Evidence: Commit `58489a9`, 11 test lines added; 55 tests pass, and in a scratch copy where the empty method was `""` the test failed.
Traces: R-034, R-012, R-013, R-014, L-037, L-056
Status: active

## L-061 Test that rebuild aborts on an empty narrative

Date: 2026-12-06
Stage: followup
Type: CHANGE
What: Added `RebuildTests.R035_RebuildAbortsWithoutWritingOnEmptyNarrative` (empty and whitespace-only), which asserts the message names the empty narrative and both asset files are unchanged. The other half of R-035, no Roundhouse Kick among the other signature moves, is already asserted by `RebuildTests.R029_R030_R016_R017_ValidRebuildReplacesLoreAndDynamicProfilePreservingFixedInvariants`.
Why: R-035 had no test for the empty-narrative guard in `RebuildRunner`.
Basis: ACTUAL
Evidence: Commit `ac26d20`, 18 test lines added; 57 tests pass, and in a scratch copy with the guard deleted both rows failed.
Traces: R-035, R-031, R-016, L-056
Status: active

## L-062 Pin SQLitePCLRaw.lib.e_sqlite3 at 3.53.3

Date: 2026-12-06
Stage: followup
Type: CHANGE
What: Added a direct reference to `SQLitePCLRaw.lib.e_sqlite3` 3.53.3 in `ChuckNorrisVsTheWorld.csproj`, so the native SQLite is 3.53.3 instead of the transitive 2.1.11. `Microsoft.Data.Sqlite` stays at 10.0.0.
Why: NU1903 flagged 2.1.11 on every build for GHSA-2m69-gcr7-jv3q (CVE-2025-6965, fixed in SQLite 3.50.2), and a direct reference was the smallest fix (L-050).
Basis: ACTUAL
Evidence: Commit `34b3639`, one line added; 57 tests pass, no NU1903 warning, `dotnet list package --vulnerable --include-transitive` reports none, and a scratch probe loaded SQLite 3.53.3. User approval of 2026-12-06 for the new package (B8); the app was not launched and no live Gemini ingest was run.
Traces: D-002, L-002, L-050
Status: active

## L-063 Reject making the Embedding column required

Date: 2026-12-06
Stage: followup
Type: DECISION
What: L-051 is rejected; `Defeats.Embedding` stays `BLOB NULL` and `GetAllEmbeddingsAsync` keeps its `WHERE Embedding IS NOT NULL` filter.
Why: `CREATE TABLE IF NOT EXISTS` would not change an existing database, and dropping the filter would throw on any old row with a NULL embedding. T1 has no migration system, and the change gains nothing observable.
Basis: ACTUAL
Evidence: `DefeatStore.cs` `InitializeAsync` and `GetAllEmbeddingsAsync`; user instruction of 2026-12-05, "Reject" for A2. No database exists in the launch folder, and the git-ignored root `chucknorris.db` was not opened.
Traces: L-043, L-051, D-002
Status: active

## L-064 Name R-035 in the test that covers its second criterion

Date: 2026-12-06
Stage: followup
Type: PROPOSAL
What: Rename `RebuildTests.R029_R030_R016_R017_ValidRebuildReplacesLoreAndDynamicProfilePreservingFixedInvariants` to include R-035, since it is the only test that asserts Roundhouse Kick is kept out of the other signature moves.
Why: The test's name does not trace to R-035, so a reader looking for R-035 tests finds only the empty-narrative one (L-061).
Basis: ACTUAL
Evidence: `RebuildTests.cs` asserts `Assert.Equal(["Quantum Stare"], dynamicProfile.OtherSignatureMoves)` after the stub returns "Roundhouse Kick" among the moves; not renamed because the follow-up rules forbid editing a test the item does not name.
Traces: R-035, R-016, L-061
Status: accepted

## L-065 Bring CLOSE-OUT up to date with SPEC 0.3

Date: 2026-12-06
Stage: followup
Type: PROPOSAL
What: Update `docs/CLOSE-OUT.md` (open items, coverage table, test count) or add an addendum, since it still lists L-050 to L-052 and P-1 to P-5 as open, shows 52 tests and has no rows for R-033 to R-035.
Why: A reader of CLOSE-OUT alone would believe five promotion candidates and three proposals are still open.
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md` "Open items" and "Requirement coverage" at `74cbd6f`; the user chose on 2026-12-05 to leave CLOSE-OUT as a dated record, so this is not applied.
Traces: L-053, L-056
Status: accepted

## L-066 Name R-035 in the rebuild test that asserts the move order

Date: 2026-12-06
Stage: followup
Type: CHANGE
What: Renamed `RebuildTests.R029_R030_R016_R017_ValidRebuildReplacesLoreAndDynamicProfilePreservingFixedInvariants` to `R029_R030_R035_R016_R017_ValidRebuildReplacesLoreAndDynamicProfilePreservingFixedInvariants`. No assertion changed.
Why: It is the only test that asserts Roundhouse Kick stays out of the other signature moves, which is R-035's second criterion (L-064).
Basis: ACTUAL
Evidence: Commit `c11dd53`, one line changed; 57 tests pass. User instruction of 2026-12-06, "Let's take care of the 3 open things", and "Set to accepted" for L-064.
Traces: R-035, R-016, L-061, L-064
Status: active

## L-067 Add a follow-up addendum to CLOSE-OUT

Date: 2026-12-06
Stage: followup
Type: CHANGE
What: Appended a dated "Follow-up addendum" to `docs/CLOSE-OUT.md` that lists the closed proposals, R-033 to R-035, D-007 and D-008, the renamed test, the test ratio of 55.8% and a scratch smoke check. The text above it is unchanged.
Why: CLOSE-OUT alone still showed three proposals and five promotion candidates as open (L-065).
Basis: ACTUAL
Evidence: Commit `004fa27`, 13 lines added, shown to the user as a diff before it was applied; ratio from 960 test lines over 1,719 source lines. Smoke check in a scratch copy of the tracked files with a dummy API key: build succeeded, `ingest` without an argument exited 1 with usage, `/` and `/lore` returned 200, `/reference` and `/Reference.md` returned 404, and `chucknorris.db` was created; no live Gemini call.
Traces: L-053, L-056, L-062, L-063, L-065
Status: active

## L-068 Enable static web assets in Program.cs for Production dotnet run

Date: 2026-12-21
Stage: followup
Type: CHANGE
What: Added `builder.WebHost.UseStaticWebAssets();` to `src/ChuckNorrisVsTheWorld/Program.cs` so framework static web assets such as `_framework/blazor.web.js` are served when running via `dotnet run` in the default `Production` environment.
Why: Without `Properties/launchSettings.json`, `dotnet run` starts in `Production`, where `WebApplication.CreateBuilder` does not load static web assets; `/_framework/blazor.web.js` returned 404, preventing Blazor Interactive Server from connecting and causing opponent form submissions to fall back to native HTML `GET /?`.
Basis: ACTUAL
Evidence: 1 line added in `src/ChuckNorrisVsTheWorld/Program.cs` (uncommitted); `dotnet test ChuckNorrisVsTheWorld.sln --no-restore` passed 57/57; live `Production`-mode HTTP probe returned 200 for `/`, `/_framework/blazor.web.js` (200,648 bytes, `text/javascript`), `/app.css`, `/lore`, and `POST /_blazor/negotiate?negotiateVersion=1` with `connectionId` and `availableTransports`.
Traces: R-004, R-011, D-001, L-001, L-009, L-010
Status: active

## L-069 Clean the full seed and restore the six-row sample

Date: 2026-12-25
Stage: followup
Type: CHANGE
What: Saved the full seed, cleaned, as `assets/ChuckNorrisData.csv` (733 rows) and restored the six-row sample as `assets/seed-fixture.csv`; removed `seed-fixture.csv.bak`. Mapped 684 categories to the seven allowed values, clamped 44 times to -500..3000 ms, moved 48 dates into 1970-01-01..2026-12-01, reworded 12 outcome summaries that hit the forbidden-word list and dropped 267 rows repeating an earlier opponent name. README updated to match.
Why: Commit `bee0ed0c` had put 1,000 rows that broke the record schema into `seed-fixture.csv`, and `ingest` validates nothing.
Basis: ACTUAL
Evidence: A one-off script asserted category, time, date, forbidden words and required fields on all 733 rows. Ingest was not run. The count is below the "about 1,000" of C2 and DC-02. User instructions of 2026-12-25, "the mapping works, go ahead and clean the data".
Traces: R-001, R-008, R-009, DC-01, DC-02, C2
Status: active
