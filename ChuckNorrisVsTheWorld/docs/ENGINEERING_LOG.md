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
Status: open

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
