# DESIGN: chuck-norris-vs-the-world (SPEC version: 0.2)

## Shape

1. Single `.NET 10` (`net10.0`) Windows executable with two modes: web server (Blazor Interactive Server UI) and CLI (`ingest`, `rebuild`).
2. `Web UI`: Blazor Server views for Opponent Submission & Outcome, Profile, Tag-Free Lore, and 3 inline-SVG Analytics Charts.
3. `SubmissionPipeline`: validates input -> `Matcher` (exact normalized name, then in-memory cosine over SQLite embeddings) -> hit increments `ChallengeCount`; miss calls `JokeSourceClient` then `GeminiClient`, validates via `RecordValidator`, writes back, and refreshes UI state.
4. `JokeSourceClient`: typed `HttpClient` to `api.chucknorris.io` (3s timeout); excludes `explicit` category and `blocked-words.txt` matches; falls back silently to LLM generation on miss or error.
5. `GeminiClient`: typed `HttpClient` to Gemini REST API (`GEMINI_API_KEY` from env) for structured JSON generation (`responseSchema`) and embeddings (`embedContent`/`batchEmbedContents`).
6. `RecordValidator`: enforces DC-01 schema rules (R-008) and whole-word `forbidden-words.txt` dominance check (R-009, R-024); rejects without retry or write-back.
7. `DefeatStore`: SQLite (`Microsoft.Data.Sqlite`) persisting DC-01 rows + `NormalizedName` + `Embedding` BLOB, serving atomic increments and SQL aggregations for profile stats and charts.
8. `ContentStore`: reads repo `assets/` files (`Reference.md`, `Lore.md`, `profile.fixed.json`, `profile.dynamic.json`, word lists) and strips Reference tag blocks for display.
9. `IngestRunner` (`ingest` CLI): stops if DB is non-empty (R-002), parses seed CSV (`CsvHelper`), batch-embeds rows, inserts with `ChallengeCount=0` and `Source=CanonicalSeed`.
10. `RebuildRunner` (`rebuild` CLI): sends `Reference.md` + `ChallengeCount > 3` records to `GeminiClient`, verifies cited Reference tags and dominance check (R-031), then atomically replaces `assets/Lore.md` and `assets/profile.dynamic.json`.

## Decisions

### D-001 Single .NET 10 Blazor Interactive Server + CLI Binary with Inline SVG Charts

Decision: Build one `.NET 10` (`net10.0`) ASP.NET Core Blazor Interactive Server app with inline SVG charts and CLI subcommands (`ingest`, `rebuild`) sharing the same DI services.
Options: Minimal API + static JS/Chart.js (splits UI out of C#, adds fetch/DOM refresh glue) | WPF desktop + ScottPlot (heavier XAML/chart setup against 30-hour appetite)
Why: Keeps the entire app in C# on the installed `.NET 10` LTS (C1), requires zero Node/CDN tooling so offline constraints hold, makes same-session chart refresh direct (R-011), and avoids duplicating services for `ingest`/`rebuild`.
Basis: ACTUAL
Traces: R-001, R-004, R-011, R-012, R-013, R-014, R-015, R-016, R-017, R-018, R-019, R-020, R-021, R-026, R-027, R-029, R-030 | constraint: C1, Windows-only, offline except joke source & hosted model, 30-hour appetite
Revisit when: Inline SVG charts require interactive pan/zoom or the app needs multi-user remote hosting.
Status: active

### D-002 SQLite Local Datastore and CsvHelper Seed Reader

Decision: Persist defeat records in a single local SQLite file via `Microsoft.Data.Sqlite` (MIT) and read the seed CSV via `CsvHelper` (Apache-2.0/MS-PL).
Options: Local JSON file with in-memory LINQ (weaker durability on crash, poor fit for data-pipeline showcase) | PostgreSQL + pgvector in Docker (adds container setup friction for reviewers, overkill for ~1,000 rows)
Why: Satisfies local persistence, atomic `ChallengeCount` increments, and SQL aggregations with zero external server install for reviewers while supporting future training exports (C11) under permissive licenses.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-006, R-010, R-012, R-013, R-014, R-021, R-026, R-027, R-028, DC-01, DC-02 | constraint: C11, data volume ~1,000 rows, permissive OSS licenses
Revisit when: Dataset exceeds ~50,000 rows where in-memory vector scan degrades or concurrent multi-writer access is required.
Status: active

### D-003 Hybrid Exact-Name + In-Memory Cosine Similarity Matching

Decision: Resolve Lookup 1 by checking case-insensitive normalized `OpponentName` first, then computing cosine similarity in C# over Gemini float32 embeddings stored in SQLite (threshold calibrated in SP-001).
Options: Lexical-only matching via FTS5/Jaccard (misses semantic paraphrases and drops vector retrieval from the RAG goal) | Local ONNX embedding model (adds native runtime, tokenizer, and ~90 MB model file management)
Why: Delivers semantic RAG retrieval at ~1,000 rows in <2 ms without vector-DB infrastructure while keeping exact hits instantaneous and functional offline.
Basis: ACTUAL
Traces: R-005, R-006, R-007, R-032 | constraint: offline except joke source & hosted model, data volume ~1,000 rows
Revisit when: SP-001 shows embedding latency violates R-032 or corpus size makes full in-memory vector scan exceed 50 ms.
Status: active

### D-004 Direct REST HttpClient for Gemini Flash Lite 3.1 and api.chucknorris.io

Decision: Call the Gemini REST API (`generativelanguage.googleapis.com/v1beta`, Gemini Flash Lite 3.1 + Gemini embedding model, `GEMINI_API_KEY` from env, `responseSchema` structured JSON) and `api.chucknorris.io` (3s timeout) through typed `HttpClient` classes with `System.Text.Json`.
Options: Official `Google.GenAI` .NET SDK (extra third-party dependency for two REST endpoints) | `Microsoft.Extensions.AI` abstraction (speculative multi-provider layer; fails D3 deletion test)
Why: Minimizes dependencies under `minimalist_surgeon`, enforces strict timeouts for the 30-second demo budget (R-032), improves schema compliance via `responseSchema` (R-008), and makes HTTP mocking trivial in tests.
Basis: ACTUAL
Traces: R-007, R-008, R-022, R-023, R-024, R-025, R-029, R-030, R-031, R-032 | constraint: C5, C13, hosted model one call per miss, API keys from env, permissive OSS licenses
Revisit when: Gemini REST schema breaks or batch/streaming features require official SDK support.
Status: active

### D-005 Isolated Repo Assets and Tag-Guarded Rebuild

Decision: Store repo-maintained content under `assets/` as separate files: `assets/Reference.md` (read-only), `assets/Lore.md` (stripping Reference tag blocks matching `\\?\[\s*[FRJ]\d+[a-z]?(?:\s*,\s*[FRJ]\d+[a-z]?)*\s*\\?\]` on UI display and extracting individual IDs with `[FRJ]\d+[a-z]?` during rebuild), `assets/profile.fixed.json` (immutable fixed fields, `∞` attributes, `"None"` weakness, `"Roundhouse Kick"`), `assets/profile.dynamic.json` (the only profile file replaced on rebuild), `assets/forbidden-words.txt`, and `assets/blocked-words.txt`.
Options: Single mutable `profile.json` + word lists in `appsettings.json` (weaker isolation of fixed profile fields; mixes domain lists with app config) | Store lore and dynamic profile in SQLite (violates DC-06 repo storage and hides rebuild diffs from git)
Why: Aligns with existing `assets/Reference.md` and `assets/Lore.md` (including escaped brackets, letter suffixes like `F45a`, and comma-separated multi-tag blocks like `\[F4, F90, R4\]`), enforces R-015–R-019 and R-030 by construction, and keeps repo assets git-diffable.
Basis: ACTUAL
Traces: R-009, R-015, R-016, R-017, R-018, R-019, R-020, R-025, R-029, R-030, R-031, DC-05, DC-06, DC-07 | constraint: C3, C7/C8, C12, C13
Revisit when: Reference tag format adds prefixes beyond `F`, `R`, and `J`.
Status: active

### D-006 Data Schema Extensions, Outcome View, Bucket Boundaries, and Whole-Word Matching

Decision: Extend DC-01 storage with only `Id` (PK), `NormalizedName` (indexed), and `Embedding` (float32 BLOB); display `OutcomeSummary`, `OpponentName`, `Category`, `MethodOfDefeat`, `TimeToDefeatMs`, `DefeatDate`, and `ChallengeCount` in the outcome view (`Source` hidden); define R-027 buckets as `[−500, 0)`, `[0, 500)`, `[500, 1000)`, `[1000, 1500)`, `[1500, 2000)`, `[2000, 2500)`, `[2500, 3000]`; match R-009 and R-025 word lists using case-insensitive whole-word regex (`\bterm\b`) and pass `assets/forbidden-words.txt` in Gemini generation/rebuild prompts.
Options: Minimal outcome card + upper-closed negative bucket `[−500, 0]` (places `0 ms` inside the negative bucket, weakening R-027) | Substring word matching (causes false positives such as `"tie"` in `"cities"` or `"draw"` in `"withdraw"`)
Why: Resolves all remaining contract ambiguities in DC-01, DC-04, R-009, R-025, R-027, and R-028 so implementation slices require zero guesswork, and avoids inadvertent forbidden words in LLM output.
Basis: ACTUAL
Traces: R-008, R-009, R-025, R-027, R-028, R-031, DC-01, DC-04 | constraint: C3, C6
Revisit when: Multi-word phrases in word lists require punctuation-aware tokenization beyond `\b`.
Status: active

### D-007 Gemini call timeout of 25 seconds

Decision: Give the Gemini HttpClient a 25-second timeout (`Program.cs`); the joke-source client keeps its 3 seconds (D-004).
Options: No explicit timeout (the .NET default of 100 s would break R-032 on one stalled call).
Why: A single stalled call then fails inside R-032's 30 seconds. No document or log entry recorded this reason, so it is inferred from R-032.
Basis: ACTUAL
Traces: R-032, D-004 | constraint: C10
Revisit when: A miss makes more than one slow Gemini call in a row, or R-032 changes.
Status: active

### D-008 Embedding batch size of 100

Decision: Send ingest embeddings to `batchEmbedContents` in chunks of at most 100 texts (`GeminiClient.MaxBatchSize`).
Options: One request for all ~1,000 seed rows.
Why: Keeps each request small. The Gemini embeddings reference documents no maximum, so 100 is a conservative code constant, not a verified platform limit.
Basis: ACTUAL
Traces: R-001, D-004
Revisit when: Ingest fails with a request-size error, or the API documents a limit.
Status: active

## Spikes

### SP-001 Verify Gemini Flash Lite 3.1 & Embedding Model IDs, Demo Latency, and Match Threshold

Blocks: R-005, R-007, R-022, R-032 / D-003, D-004
Timebox: one session
Exit: Recorded exact REST model IDs for Gemini Flash Lite 3.1 and Gemini embeddings; verified structured JSON output matches DC-01; measured end-to-end miss latency (embed + joke lookup + generate + SQLite write) under 30s across 5 trials; chosen cosine similarity threshold separating 5 known paraphrase pairs from 5 non-matching pairs.
Result: Confirmed generation model `gemini-3.1-flash-lite` and embedding model `gemini-embedding-001` via `v1beta/models`. Five end-to-end miss-path trials produced 5/5 valid DC-01 JSON payloads in 1,513–1,913 ms (well under the 30,000 ms R-032 budget). Cosine similarity cleanly separated 5 paraphrase pairs (0.7268–0.9220) from 5 non-match pairs (0.5035–0.6357); chosen Lookup 1 cosine threshold is `0.68`. (Note: `gemini-embedding-001` lists `embedContent` and `asyncBatchEmbedContent`, not `batchEmbedContents`; `S-005` should use or verify synchronous batching accordingly.)

Implementation note (2026-12-05): `GeminiClient` calls `batchEmbedContents` on `gemini-embedding-001` and a live ingest succeeded (L-012), so the model-list remark in the Result above is stale.

### SP-002 Verify api.chucknorris.io Search Contract, Rate Limits, and Terms of Use

Blocks: R-022, R-023, R-025 / D-004
Timebox: one session
Exit: Confirmed `/jokes/search?query=...` JSON response shape (`result[].value`, `result[].categories` containing `"explicit"`), observed response latency and any rate-limit headers across 10 sample queries, and checked terms of use for public portfolio/demo compatibility.
Result: Confirmed `/jokes/categories` (16 categories including `"explicit"`) and `/jokes/search?query=...` JSON shape (`total`, `result[].value`, `result[].categories`) across 10/10 HTTP 200 queries (`101–292 ms`, avg `131.2 ms`, well inside the 3s timeout), with `"explicit"` verified on real search results and no rate-limit headers returned. Public portfolio/demo HTTP client usage is compatible: `chucknorris.io` is a free, unauthenticated JSON API (no GPL server code bundled, and no commercial/demo restriction stated on `api.chucknorris.io`).

## Assumptions

- Starter word-list files (`assets/forbidden-words.txt` containing R-009's criterion terms and dominance-violating forms; `assets/blocked-words.txt` containing standard profanity/sexual terms) will be checked into the repo and remain author-editable by Jong without code changes: decoupled from code by D-005/D-006.
- `assets/Reference.md` and `assets/Lore.md` already exist in the repo; `assets/profile.fixed.json`, `assets/profile.dynamic.json`, and the seed CSV are authored/supplied by Jong (with valid minimal fixtures used for automated tests until final content is dropped in): matches SPEC actors and DC-02/DC-05–DC-07.
- Exact normalized-name matching trims whitespace, collapses internal whitespace, and lowercases `OpponentName` before checking SQLite: deterministic normalization for D-003.
- Joke-source filtering (R-022, R-023, R-025) picks the first returned search result that is not in `explicit` and passes `assets/blocked-words.txt`, then makes one Gemini call to fill `Category`, `MethodOfDefeat`, `TimeToDefeatMs` (and `OpponentDescription` if empty): honors SPEC confirmed assumption and single-call constraint.

## Open questions

- None blocking design (all design-blocking SPEC questions are resolved in D-001–D-006 or converted to SP-001 and SP-002; non-blocking questions remain in SPEC.md).

## Rejected (do not revisit without new evidence)

- ASP.NET Core Minimal API + JS/Chart.js frontend: splits UI from C# and adds manual fetch/DOM refresh glue for R-011.
- WPF desktop + ScottPlot: heavier UI/chart setup against the 30-hour appetite.
- Local JSON file datastore: weaker crash durability and poor fit for data-pipeline showcase.
- PostgreSQL + pgvector in Docker: unnecessary container setup for portfolio reviewers at ~1,000 rows.
- Lexical-only Lookup 1 matching: misses semantic paraphrases and drops vector retrieval from RAG showcase.
- Local ONNX embedding model: adds native runtime, tokenizer, and ~90 MB model management.
- Official `Google.GenAI` .NET SDK: unnecessary third-party dependency for two REST endpoints.
- `Microsoft.Extensions.AI` multi-provider abstraction: speculative (fails D3 deletion test).
- Single mutable `profile.json` + word lists in `appsettings.json`: weakens isolation of fixed profile fields (R-015–R-019).
- Storing lore/profile in SQLite: violates DC-06 repo storage and hides rebuild diffs from git.
- Substring word matching: false positives on benign words (e.g., `"tie"` in `"cities"`).
- Upper-closed `[−500, 0]` bucket: puts `0 ms` inside the negative bucket, conflicting with R-027.
