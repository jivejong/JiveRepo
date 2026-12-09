# PLAN: chuck-norris-vs-the-world (SPEC version: 0.2)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| S-001 | Spike SP-001: verify Gemini Flash Lite 3.1 + embedding model IDs, <30s latency, and cosine threshold | SP-001, R-005, R-007, R-022, R-032 | Recorded model IDs, 5-trial latency table (<30s), and chosen cosine threshold in DESIGN.md and log | Run spike harness with `GEMINI_API_KEY`: prints exact generation & embedding model IDs, 5/5 valid DC-01 JSON outputs under 30s, and threshold separating 5 paraphrase pairs from 5 non-match pairs; SPIKE logged | S | none |
| S-002 | Spike SP-002: verify `api.chucknorris.io` search contract, rate limits, and terms of use | SP-002, R-022, R-023, R-025 | Recorded JSON schema, latency/rate-limit observations, and terms check in DESIGN.md and log | Run 10 GET queries to `https://api.chucknorris.io/jokes/search?query=...`: logs `result[].value`, `result[].categories` (`explicit`), status/rate-limit headers, and terms-of-use result; SPIKE logged | S | none |
| S-003 | Walking skeleton: `.NET 10` Blazor + CLI shell, SQLite store, one-time CSV ingest, and category chart | R-001, R-002, R-003, R-021, R-028 | App ingests fixture CSV into SQLite once and renders 7-category inline SVG chart | `dotnet test` passes R-001/R-002/R-003/R-021/R-028 tests; `dotnet run -- ingest <fixture.csv>` inserts N rows (`ChallengeCount=0`, `Source=CanonicalSeed`), 2nd run prints already-seeded message with count N unchanged, web UI chart totals N across all 7 categories | M | none |
| S-004 | Opponent submission, exact-name match, challenge count increment, and outcome view | R-004, R-005, R-006 | Submitting a seeded opponent returns its outcome and persists `ChallengeCount + 1`; empty name errors | `dotnet test` passes R-004/R-005/R-006 tests; in running UI, submitting `"A Category 5 Hurricane"` shows existing `OutcomeSummary` with N unchanged and increments `ChallengeCount` across restart; submitting `"   "` shows validation error with no DB write | M | S-003 |
| S-005 | Gemini embedding client, batch-embedded ingest, and semantic cosine Lookup 1 matching | R-005, R-006 | Non-exact paraphrases match existing records via in-memory cosine scan over SQLite embeddings | `dotnet test` passes mocked HTTP tests (exact bypasses API, cosine >= SP-001 threshold hits & increments `ChallengeCount`, below threshold misses); live `ingest` on 5-row CSV populates `Embedding` BLOBs and matches a paraphrase | M | S-001, S-004 |
| S-006 | Record validator: DC-01 schema check and whole-word dominance check | R-008, R-009 | Invalid schema fields and forbidden words are rejected with specific error messages | `dotnet test` passes R-008/R-009 tests: bad `Category` and `TimeToDefeatMs` outside `−500..3000` return field-named errors; forbidden words (`loses`, `draw`, `tie`, `struggles`, `escapes`) fail dominance check; benign substrings (`"cities"`, `"withdraw"`) pass | S | S-003 |
| S-007 | Miss generation via Gemini Flash Lite 3.1, validation gate, write-back, and same-session chart refresh | R-007, R-008, R-009, R-010, R-011, R-028, R-032 | Submitting an unknown opponent generates, validates, persists, and refreshes category chart in <30s | `dotnet test` passes mocked miss-path tests (valid write-back + `Source=LlmGenerated`, blank description filled, schema/dominance rejection with no write/retry); live submission of `"A Haunted Spreadsheet"` displays outcome and increments chart in-session within 30s and survives restart | M | S-005, S-006 |
| S-008 | Chuck Norris profile view: fixed details, starting changeable set, and live SQL stats | R-011, R-012, R-013, R-014, R-015, R-016, R-017, R-018, R-019 | Profile shows fixed values, `∞` attributes, `"None"` weakness, `"Roundhouse Kick"` first, starting entries, and live stats | `dotnet test` passes tie-break stat tests (R-012, R-013 earlier `DefeatDate`, R-014 alphabetical) and fixed-profile invariants (R-015–R-019); running UI renders profile read-only and updates Total Defeats in-session on write-back | M | S-007 |
| S-009 | Tag-free lore display | R-020 | Lore view shows `assets/Lore.md` with all Reference tag blocks stripped | `dotnet test` passes tag-stripping tests (`\[F17\]`, `\[R2\]`, `\[J1\]`, `\[F45a\]`, `\[F4, F90, R4\]` removed cleanly); running UI Lore view shows full narrative with zero Reference tags visible and no `Reference.md` route | S | S-003 |
| S-010 | Joke source lookup (`api.chucknorris.io`) with explicit/blocked filtering and Gemini enrichment | R-022, R-023, R-024, R-025, R-028, R-032 | Miss checks joke API first, excludes explicit/blocked jokes, enriches via 1 Gemini call, validates, writes `ApiCanon`, or falls back silently | `dotnet test` passes mocked tests for usable joke -> `ApiCanon`, explicit-only fallback, blocked-word fallback, HTTP error/timeout silent fallback, and dominance-rejected joke (R-024); live lookup completes within 30s | M | S-002, S-007 |
| S-011 | Defeats-over-time and time-to-defeat histogram inline SVG charts | R-026, R-027 | Dashboard renders yearly defeat counts and 7 half-open 500 ms buckets with same-session refresh | `dotnet test` passes year aggregation (R-026) and boundary bucket tests (`−500`, `−200`, `0`, `1200`, `3000` into `[−500,0)=2`, `[0,500)=1`, `[1000,1500)=1`, `[2500,3000]=1`); running UI displays both SVG charts and refreshes after write-back | S | S-007 |
| S-012 | Manual `rebuild` CLI command with Reference-tag preservation and dominance guard | R-016, R-017, R-029, R-030, R-031 | `rebuild` replaces `assets/Lore.md` and `assets/profile.dynamic.json` from `assets/Reference.md` + `ChallengeCount > 3` records unless a cited tag is dropped or dominance fails | `dotnet test` passes mocked rebuild tests (missing cited `F17` or `F45a` aborts with unchanged files; forbidden word aborts; valid rebuild updates `assets/Lore.md` & `assets/profile.dynamic.json` while keeping `Roundhouse Kick` first and `Weaknesses=None`); `dotnet run -- rebuild` succeeds end-to-end | M | S-008, S-009 |

Notes:
- Appetite check: 5 `S` (2.5) + 7 `M` (7.0) = 9.5 sessions (~19–28.5 hours at 2–3 hours/session), within the 30-hour Phase 1 MVP appetite; Must-only slices (`S-001`, `S-003`–`S-009`) total 6.5 sessions (~13–19.5 hours).
- Review checkpoints (per working constraint): Build Phase 1 Spikes (`S-001`–`S-002`), Build Phase 2 MVP Musts (`S-003`–`S-009`), Build Phase 3 Shoulds (`S-010`–`S-012`).
- Existing repo assets (`assets/Reference.md`, `assets/Lore.md`) are used directly; starter files for `assets/profile.fixed.json`, `assets/profile.dynamic.json`, `assets/forbidden-words.txt`, `assets/blocked-words.txt`, and a fixture CSV enable automated tests and local runs until Jong drops in final authored content.
- Implementation note (2026-12-05): the trim removed the interfaces that S-004 to S-010 name (`IGeminiClient`, `IJokeSourceClient`, `IDefeatStore`, `IRecordValidator`, `IContentStore`), made `GetDisplayLore` synchronous, and dropped `FailedField` and `IsDominanceFailure` from `ValidationResult`. The validator now checks only the model-generated fields, not every DC-01 field. The slice text below is unchanged; see L-045 to L-048.

## S-001 Spike SP-001: verify Gemini Flash Lite 3.1 + embedding model IDs, <30s latency, and cosine threshold

Builds: Answers SP-001 by calling live Gemini REST endpoints with `GEMINI_API_KEY` to confirm exact generation and embedding model IDs, DC-01 `responseSchema` compliance, 5-trial end-to-end latency under 30s (R-032), and cosine similarity separation across 5 paraphrase hit pairs and 5 non-match pairs (R-005).
Touches: `GeminiClient` (throwaway spike harness or test fixture; no production app code committed beyond recorded findings).
Interfaces: Gemini REST `v1beta/models/{model}:generateContent` and `v1beta/models/{embeddingModel}:embedContent` via `GEMINI_API_KEY` env var (D-004, R-007, R-022, R-032); outputs recorded in `DESIGN.md` SP-001 Result and `docs/ENGINEERING_LOG.md`.
Not in this slice: Production `GeminiClient` DI wiring (`S-005`, `S-007`), `api.chucknorris.io` verification (`S-002`).

## S-002 Spike SP-002: verify `api.chucknorris.io` search contract, rate limits, and terms of use

Builds: Answers SP-002 by querying `https://api.chucknorris.io/jokes/search?query=...` across 10 sample opponents, confirming JSON fields (`result[].value`, `result[].categories` including `"explicit"`), measuring latency/rate-limit headers, and verifying terms of use for a public portfolio demo (R-022, R-023, R-025).
Touches: `JokeSourceClient` (verification queries only; findings recorded in `DESIGN.md` and `docs/ENGINEERING_LOG.md`).
Interfaces: HTTP GET `https://api.chucknorris.io/jokes/search?query={urlEncodedName}` (D-004, C5, R-022, R-023).
Not in this slice: Production `JokeSourceClient` implementation (`S-010`), blocked-word filtering (`S-010`).

## S-003 Walking skeleton: `.NET 10` Blazor + CLI shell, SQLite store, one-time CSV ingest, and category chart

Builds: Creates `.NET 10` (`net10.0`) web+CLI project and xUnit test project; SQLite `DefeatStore` creating `Defeats` table (`Id`, `OpponentName`, `NormalizedName`, `OpponentDescription`, `Category`, `DefeatDate`, `MethodOfDefeat`, `TimeToDefeatMs`, `OutcomeSummary`, `ChallengeCount`, `Source`, `Embedding`); `IngestRunner` (`ingest <csvPath>`) that stops with an already-seeded message if `COUNT(*) > 0` (R-002) and otherwise loads all CSV rows via `CsvHelper` with `ChallengeCount = 0` (R-003) and `Source = CanonicalSeed` (R-028) without seed validation (T1 deviation); Blazor Interactive Server `Web UI` rendering the 7-category inline SVG bar chart with zero-count categories shown (R-021).
Touches: `Web UI`, `DefeatStore`, `IngestRunner`.
Interfaces: CLI `dotnet run -- ingest <csvPath>` (D-001, R-001, R-002, DC-02); SQLite table `Defeats` matching DC-01 + D-006; `IDefeatStore.GetCategoryCountsAsync()` returning counts for all 7 DC-01 categories (R-021, D-002).
Not in this slice: Batch embedding during ingest (`S-005`), submission form (`S-004`), profile view (`S-008`), lore view (`S-009`), extra charts (`S-011`).

## S-004 Opponent submission, exact-name match, challenge count increment, and outcome view

Builds: Blazor submission form accepting required `OpponentName` and optional `OpponentDescription`, showing a validation error and writing nothing when name is empty/whitespace (R-004); `SubmissionPipeline` + `Matcher` exact normalized-name lookup (`Trim`, collapse internal whitespace, `ToLowerInvariant`) returning existing record without insert (R-005) and atomically executing `ChallengeCount = ChallengeCount + 1` in SQLite (R-006); Outcome View displaying `OutcomeSummary`, `OpponentName`, `Category`, `MethodOfDefeat`, `TimeToDefeatMs`, `DefeatDate`, `ChallengeCount` (`Source` never shown per R-028); miss returns a temporary "no match yet" message until `S-007`.
Touches: `Web UI`, `SubmissionPipeline`, `Matcher`, `DefeatStore`.
Interfaces: `SubmissionInput(string Name, string? Description)` (DC-03, R-004); `OutcomeViewModel` carrying 7 DC-04/D-006 display fields (excluding `Source`, R-028); `IDefeatStore.FindByNormalizedNameAsync(string)` and `IncrementChallengeCountAsync(int id)` (D-002, R-005, R-006).
Not in this slice: Embedding/cosine matching (`S-005`), miss generation (`S-007`), joke lookup (`S-010`).

## S-005 Gemini embedding client, batch-embedded ingest, and semantic cosine Lookup 1 matching

Builds: Typed `GeminiClient` embedding calls (`embedContent` for single query, `batchEmbedContents` for seed ingest) reading `GEMINI_API_KEY` from environment (D-004); updates `IngestRunner` to batch-embed `OpponentName + OpponentDescription` and persist float32 `Embedding` BLOBs in `DefeatStore`; extends `Matcher` so when exact normalized-name lookup misses, it embeds the submission, scans SQLite embeddings in memory via cosine similarity, and returns the highest-scoring record >= the SP-001 threshold (incrementing `ChallengeCount` per R-005/R-006).
Touches: `GeminiClient`, `IngestRunner`, `Matcher`, `DefeatStore`.
Interfaces: `IGeminiClient.EmbedAsync(string text)` and `BatchEmbedAsync(IReadOnlyList<string> texts)` (D-004, D-003); `IDefeatStore.GetAllEmbeddingsAsync()` returning `(int Id, float[] Vector)` (D-002, D-003, D-006); cosine threshold from config initialized from SP-001 (R-005).
Not in this slice: `generateContent` miss generation (`S-007`), local ONNX embeddings (Rejected in DESIGN.md).

Implementation note (2026-12-05): the cosine threshold is the constant `Matcher.CosineThreshold` (0.68, from SP-001), not a config value; see L-055.

## S-006 Record validator: DC-01 schema check and whole-word dominance check

Builds: `ContentStore` loader for `assets/forbidden-words.txt` (starter list with `loses`, `draw`, `tie`, `struggles`, `escapes` and dominance-violating inflections) and `RecordValidator` checking all DC-01 constraints (`Category` in the 7 allowed values, `TimeToDefeatMs` in `−500..3000`, valid `DefeatDate` `yyyy-MM-dd`, non-empty `OpponentName`/`MethodOfDefeat`/`OutcomeSummary`, `ChallengeCount >= 0`) returning errors naming the failed field (R-008), plus case-insensitive whole-word regex (`\bterm\b`, D-006) against `OutcomeSummary` and `MethodOfDefeat` returning a dominance-check failure message (R-009).
Touches: `RecordValidator`, `ContentStore`.
Interfaces: `IRecordValidator.Validate(DefeatRecord candidate)` returning `ValidationResult(bool IsValid, string? FailedField, string? ErrorMessage, bool IsDominanceFailure)` (D-006, R-008, R-009, DC-01).
Not in this slice: `assets/blocked-words.txt` joke filtering (`S-010`), automatic regeneration on failure (`non_goals`), seed CSV validation (`T1` deviation).

## S-007 Miss generation via Gemini Flash Lite 3.1, validation gate, write-back, and same-session chart refresh

Builds: `GeminiClient.GenerateDefeatAsync` using Gemini Flash Lite 3.1 with `responseSchema` structured JSON grounded in `assets/Reference.md` and passing `assets/forbidden-words.txt` in the prompt (single call per miss, no retry; also populates `OpponentDescription` when omitted); wires `SubmissionPipeline` miss path to generate -> `RecordValidator` (R-008, R-009) -> on fail show error and write nothing -> on pass embed and insert via `DefeatStore` with `DefeatDate = DateOnly.FromDateTime(DateTime.Today)`, `ChallengeCount = 1`, `Source = LlmGenerated` (R-010, R-028) -> invoke shared UI refresh notification so the Category chart updates in the same session without restart (R-011), within 30s end-to-end (R-032).
Touches: `GeminiClient`, `SubmissionPipeline`, `RecordValidator`, `DefeatStore`, `ContentStore`, `Web UI`.
Interfaces: `IGeminiClient.GenerateDefeatAsync(SubmissionInput input, string referenceMarkdown, IReadOnlyList<string> forbiddenWords)` returning `GeneratedDefeatDto` (D-004, D-006, R-007, DC-01); `IDefeatStore.InsertAsync(DefeatRecord record, float[] embedding)` (D-002, R-010, R-028); `DashboardState.NotifyChanged()` event (D-001, R-011).
Not in this slice: `api.chucknorris.io` joke lookup before generation (`S-010`), retries (`non_goals`), `ReviewedForTraining` flag (`later`).

## S-008 Chuck Norris profile view: fixed details, starting changeable set, and live SQL stats

Builds: `ContentStore` readers for `assets/profile.fixed.json` (type, height, weight, origin, era, description, attributes all `∞`, Weaknesses `["None"]`, first signature move `"Roundhouse Kick"`, enforcing R-015–R-017, R-019) and `assets/profile.dynamic.json` (Jong's starting abilities, notable feats, notable traits, other signature moves, read-only in UI per R-018); SQL queries in `DefeatStore` for Total Defeats (R-012), Fastest Defeat (`ORDER BY TimeToDefeatMs ASC, DefeatDate ASC, Id ASC LIMIT 1`, empty state `"—"`, R-013), and Most Frequent Method (`GROUP BY MethodOfDefeat ORDER BY COUNT(*) DESC, MethodOfDefeat ASC LIMIT 1`, empty state `"—"`, R-014); Blazor Profile view subscribed to `DashboardState.NotifyChanged()` (R-011).
Touches: `ContentStore`, `DefeatStore`, `Web UI`.
Interfaces: `assets/profile.fixed.json` & `assets/profile.dynamic.json` JSON contracts (D-005, DC-07, R-015–R-019); `IDefeatStore.GetProfileStatsAsync()` returning `ProfileStats(int TotalDefeats, FastestDefeat? Fastest, string? MostFrequentMethod)` (D-002, R-012–R-014).
Not in this slice: Rebuilding `assets/profile.dynamic.json` (`S-012`), catchphrase/footer tagline/portrait (`non_goals`), in-app profile editing (`non_goals`).

## S-009 Tag-free lore display

Builds: `ContentStore.GetDisplayLoreAsync()` reading `assets/Lore.md` and stripping all Reference tag blocks matching `\\?\[\s*[FRJ]\d+[a-z]?(?:\s*,\s*[FRJ]\d+[a-z]?)*\s*\\?\]` (collapsing stray spaces before punctuation without altering line breaks) per D-005 and R-020; read-only Blazor Lore view displaying the clean narrative while never exposing `assets/Reference.md`.
Touches: `ContentStore`, `Web UI`.
Interfaces: `IContentStore.GetDisplayLoreAsync()` returning tag-stripped lore text from `assets/Lore.md` (D-005, DC-06, R-020).
Not in this slice: Rebuilding `assets/Lore.md` (`S-012`), showing `assets/Reference.md` or editing lore in-app (`non_goals`).

## S-010 Joke source lookup (`api.chucknorris.io`) with explicit/blocked filtering and Gemini enrichment

Builds: `ContentStore` loader for `assets/blocked-words.txt` (starter profanity/sexual word list); typed `JokeSourceClient` querying `https://api.chucknorris.io/jokes/search?query=...` with 3-second timeout (D-004), excluding jokes where `categories` contains `"explicit"` (R-023) or `value` matches `assets/blocked-words.txt` via whole-word case-insensitive regex (R-025, D-006), selecting the first usable joke; `GeminiClient.EnrichJokeAsync` making one structured JSON call (passing `assets/forbidden-words.txt`) for `Category`, `MethodOfDefeat`, `TimeToDefeatMs` (and `OpponentDescription` if empty); `SubmissionPipeline` inserts this step before R-007 generation, runs `RecordValidator` (R-024), writes back with `Source = ApiCanon` (R-028), and falls back silently to R-007 generation with zero joke-source error shown on miss, filter exclusion, timeout, or HTTP error (R-022, R-032).
Touches: `JokeSourceClient`, `GeminiClient`, `SubmissionPipeline`, `ContentStore`, `RecordValidator`, `DefeatStore`.
Interfaces: `IJokeSourceClient.FindUsableJokeAsync(string opponentName)` returning `string?` (D-004, C5, C6, R-022, R-023, R-025); `IGeminiClient.EnrichJokeAsync(SubmissionInput input, string jokeText, string referenceMarkdown, IReadOnlyList<string> forbiddenWords)` returning `JokeEnrichmentDto` (D-004, D-006, R-022, DC-01).
Not in this slice: Blocked-word filtering on LLM-generated records (SPEC confirmed assumption: jokes only), automatic retry after R-024 dominance failure (`non_goals`).

## S-011 Defeats-over-time and time-to-defeat histogram inline SVG charts

Builds: SQL aggregation queries in `DefeatStore` for defeats per `DefeatDate` year ordered ascending (R-026) and the 7 `TimeToDefeatMs` buckets `[−500, 0)`, `[0, 500)`, `[500, 1000)`, `[1000, 1500)`, `[1500, 2000)`, `[2000, 2500)`, `[2500, 3000]` (R-027, D-006, all 7 buckets always returned including zeros); two inline SVG chart components in `Web UI` subscribed to `DashboardState.NotifyChanged()`.
Touches: `DefeatStore`, `Web UI`.
Interfaces: `IDefeatStore.GetDefeatsByYearAsync()` returning `IReadOnlyList<YearCount>` (D-002, R-026) and `GetTimeToDefeatBucketsAsync()` returning 7 ordered `BucketCount` entries matching D-006 boundaries (R-027).
Not in this slice: Category breakdown chart (`S-003`), JS charting libraries (Rejected in DESIGN.md).

## S-012 Manual `rebuild` CLI command with Reference-tag preservation and dominance guard

Builds: `RebuildRunner` invoked by CLI `dotnet run -- rebuild`: loads `assets/Reference.md`, current `assets/Lore.md`, `assets/forbidden-words.txt`, and all SQLite records with `ChallengeCount > 3` (C12, R-029); extracts the unique set of cited Reference IDs (`[FRJ]\d+[a-z]?` inside tag blocks `\\?\[\s*[FRJ]\d+[a-z]?(?:\s*,\s*[FRJ]\d+[a-z]?)*\s*\\?\]`) from current `assets/Lore.md`; calls `GeminiClient.RebuildLoreAndProfileAsync` (passing `assets/forbidden-words.txt`) returning structured JSON (`loreMarkdown`, `abilities`, `notableFeats`, `notableTraits`, `otherSignatureMoves`); verifies (1) every previously cited Reference ID is present in `loreMarkdown` and (2) `RecordValidator` dominance check passes on `loreMarkdown` and all dynamic profile strings (R-031); on failure prints missing IDs or dominance failure and writes nothing; on pass atomically replaces `assets/Lore.md` and `assets/profile.dynamic.json` via temp-file swap while leaving `assets/profile.fixed.json` untouched (preserving R-016 and R-017).
Touches: `RebuildRunner`, `GeminiClient`, `ContentStore`, `DefeatStore`, `RecordValidator`.
Interfaces: CLI `dotnet run -- rebuild` (D-001, R-029, R-030, R-031); `IGeminiClient.RebuildLoreAndProfileAsync(string referenceMarkdown, string currentLore, IReadOnlyList<DefeatRecord> qualifyingRecords, IReadOnlyList<string> forbiddenWords)` returning `RebuildResultDto` (D-004, D-006, C13); atomic writes to `assets/Lore.md` and `assets/profile.dynamic.json` (D-005, DC-06, DC-07).
Not in this slice: Versioning/archiving prior lore (SPEC confirmed assumption: replace only), in-app rebuild button or editing `assets/Reference.md` (`non_goals`), Little Chuck QA export (`later`).

## Gate report (2026-12-05)

1. pass: All 32 active R-IDs (R-001 to R-032) appear in S-001 to S-012.
2. pass: Every slice (S-001 to S-012) traces to active R-IDs (spike slices also trace to SP-001/SP-002).
3. pass: All 6 design decisions (D-001 to D-006) have Basis ACTUAL and explicit traces.
4. fixed: All 7 design-blocking SPEC questions are resolved in D-001–D-006 or converted to SP-001/SP-002; aligned D-005 paths to existing `assets/` and updated Reference tag regex to match `assets/Lore.md`.
5. pass: All 26 SPEC v0.2 constraints (22 original + 4 D5 chosen-technology constraints) appear verbatim with basis in AGENTS.md.
6. pass: No slice is size L (5 S, 7 M; total 9.5 sessions within the 30-hour appetite).
7. na: Greenfield situation.
8. pass: docs/ENGINEERING_LOG.md opens with the log_standard@2 header and L-001 to L-006 DECISION entries for D-001 to D-006.
9. pass: All 12 slices have complete detail blocks, and every Interfaces line names a D-ID, R-ID, or DC-ID.
Summary: Decided: `.NET 10` Blazor Interactive Server + CLI binary (`ingest`, `rebuild`) with inline SVG charts, SQLite (`Microsoft.Data.Sqlite`) + `CsvHelper`, hybrid exact-name + Gemini embedding cosine matching, direct REST `HttpClient` for Gemini Flash Lite 3.1 (`GEMINI_API_KEY`) and `api.chucknorris.io` (3s timeout), isolated `assets/` repo files (`profile.fixed.json`, `profile.dynamic.json`, `Lore.md`, `Reference.md`, word lists), and explicit DC-01/DC-04/R-027/whole-word contracts. Two spikes (`SP-001`, `SP-002`) precede 10 implementation slices (9.5 sessions total, inside the 30-hour appetite) across three review checkpoints. Deferred: `F-15` review flag, `F-16` QA export, and `F-17` Little Chuck remain in SPEC `later`.
