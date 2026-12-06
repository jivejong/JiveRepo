# Trim report: chuck-norris-vs-the-world

Repo HEAD: a08e485 (last commit touching ChuckNorrisVsTheWorld/: 8e1c4c2)
Scope: full
Tier: T1 (SPEC.md `<tier>`, matches AGENTS.md lock)
SPEC version: 0.2
Log: present (docs/ENGINEERING_LOG.md, L-001 to L-019)
Lines: source 1854 (.cs + .razor; app.css 271 counted separately), tests 897, ratio 48.4%

Inputs used: SPEC.md, AGENTS.md, docs/KICKOFF/DESIGN.md, docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, docs/HANDOFF.md, README.md, git log, all files under src/ and tests/ (working tree, including the untracked src/ChuckNorrisVsTheWorld/Data/). Not present: ADRs, CHANGELOG, issue/TODO files, coverage reports. Not read: .env, chucknorris.db, bin/, obj/, docs/KICKOFF/BRAINSTORM.md (excluded by AGENTS.md).
Tools: vulture, knip, ts-prune, depcheck not installed (and not applicable to C#); not installed per TR2. Evidence is grep over src/ and tests/ plus `git log -S`.

## 1. Summary

| Class | Count |
|---|---|
| Units inventoried (types, components, CLI commands, dependencies) | 45 |
| REQUIRED | 40 |
| EVIDENCED | 0 |
| SUSPECT (whole units) | 5 (IGeminiClient, IJokeSourceClient, IDefeatStore, IRecordValidator, IContentStore) |
| SUSPECT (member-level findings inside REQUIRED units) | 9 |
| UNKNOWN | 4 |
| Code findings (T) | 11 |
| Test findings (TT) | 6 |
| Clarity findings (TC) | 5 |

Estimated lines removable: code ~124, tests ~31 (another ~302 test lines hang on U-002).
Test ratio after all TT findings: ~46.7%, still over the 35% cap. The cap is reachable only through U-002 (Should-item tests, ~302 lines -> ~31.4%).
Tier used: T1.

Blocking observation (outside trim categories, reported under Doc drift D-1 and U-001): `src/ChuckNorrisVsTheWorld/Data/` (ContentStore.cs, DefeatStore.cs, IDefeatStore.cs, 477 lines) has never been committed. The parent repo `.gitignore` `data/` rule ignores it. HEAD does not compile from a clean clone.

## 2. Code findings

### T-001 Single-implementation interfaces for clients, store and validator

Location: src/ChuckNorrisVsTheWorld/Clients/IGeminiClient.cs:1-26; Clients/IJokeSourceClient.cs:1-6; Data/IDefeatStore.cs:1-21; Services/IRecordValidator.cs:11-15; Program.cs:22,24,25,30
What: Four interfaces each have exactly one implementation and no test double; every test builds the concrete class and stubs HTTP below it.
Rule: B2
Why suspect: `grep -rnE ':\s*I[A-Z]\w+(Client|Store|Validator)\b' src tests` returns only the four production classes; no test type implements any interface (tests use `StubHttpHandler` at the HttpMessageHandler level). DESIGN.md Shape names only the concrete classes (GeminiClient, JokeSourceClient, DefeatStore, RecordValidator); the interfaces appear only in PLAN.md Interfaces lines, which B2 does not accept as an exemption. No SPEC R-ID requires an abstraction.
Created by: d09ad7f (IGeminiClient), 2215e04 (IJokeSourceClient), 24c8720 (IRecordValidator), IDefeatStore never committed (L-009, L-010)
Blast radius: Matcher, SubmissionPipeline, IngestRunner, RebuildRunner, 4 Razor components (`@inject IDefeatStore`), Program.cs DI registrations; no test changes (tests already use concrete types). ValidationResult record must move out of IRecordValidator.cs.
Risk: Low: mechanical type substitution, compiler-checked; `AddHttpClient<JokeSourceClient>` and `AddHttpClient<GeminiClient>` replace the two-type forms.
Action: inline (delete the interfaces, depend on the concrete classes)
If wrongly removed: none; no R-ID depends on substitutability
Orphan tests: none
Lines: 58

### T-002 Redundant file-existence checks in ContentStore

Location: src/ChuckNorrisVsTheWorld/Data/ContentStore.cs:29-30, 42-43, 65-66, 109-110, 112-113
What: Four loaders check `File.Exists` and throw FileNotFoundException, then call File.ReadAllText/ReadLines, which already throw FileNotFoundException naming the path; ReadJson also throws if JSON deserializes to null.
Rule: B4
Why suspect: The BCL call on the next line raises the same exception type with the path ("Could not find file '…'"), which meets T1 "errors name the input and the cause". No R-ID or log entry calls for custom messages; `grep -rn "not found" tests` finds no test asserting them.
Created by: L-013, L-015, L-016, L-019 (ContentStore never committed)
Blast radius: ContentStore only; error text on missing asset changes wording.
Risk: Low: same exception type, same path in the message.
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 13

### T-003 CancellationToken parameters no caller supplies

Location: src/ChuckNorrisVsTheWorld/Clients/IGeminiClient.cs:7,8,13,19,25; Clients/GeminiClient.cs:17,26,56,67,78,84,220 (and pass-throughs 20,42,59,70,81,86,228,231,236); Clients/IJokeSourceClient.cs:5; Clients/JokeSourceClient.cs:29,36,39,54; Cli/RebuildRunner.cs:14,23
What: Every client method and RebuildRunner.RunAsync take an optional CancellationToken that is always `default`.
Rule: B5
Why suspect: grep for `cancellationToken`/`CancellationToken` finds no call site passing a token: Program.cs:71 calls `runner.RunAsync()`, SubmissionPipeline and Matcher call the client methods without one, and tests do the same. The `when (!cancellationToken.IsCancellationRequested)` filter at JokeSourceClient.cs:54 is therefore always true. Timeouts come from HttpClient.Timeout (Program.cs:28,33), not tokens.
Created by: d09ad7f, 2215e04, 8e1c4c2
Blast radius: GeminiClient, JokeSourceClient, RebuildRunner, interfaces (gone if T-001 applied); no tests pass tokens.
Risk: Low: parameter is never non-default.
Action: simplify (drop the parameter; catch TaskCanceledException without the filter)
If wrongly removed: none (R-022 timeout fallback still covered by the HttpClient timeout and the catch)
Orphan tests: none
Lines: 12

### T-004 Test-only surface in DefeatStore

Location: src/ChuckNorrisVsTheWorld/Data/DefeatStore.cs:65, 106, 231-247; Data/IDefeatStore.cs:10,16
What: `GetAllAsync` has no production caller, and `InsertBatchAsync`'s optional `embeddings = null` path (and its `i < embeddings.Count` guard) is used only by tests.
Rule: B7 (GetAllAsync), B5 (optional embeddings)
Why suspect: `grep -rn GetAllAsync src` returns only its definition and interface line; it is called from 5 test files. The only production caller of InsertBatchAsync (IngestRunner.cs:44) always passes embeddings from BatchEmbedAsync, which throws unless the count matches (GeminiClient.cs:43-44).
Created by: 188f0a0 era / L-009 (DefeatStore never committed)
Blast radius: tests that read rows back (IngestAndChartTests, SubmissionTests, EmbeddingAndMatcherTests, MissGenerationTests, JokeSourceTests) need a test-local SQLite read; tests calling InsertBatchAsync without embeddings (AnalyticsChartTests, ProfileTests, RebuildTests, SubmissionTests, IngestAndChartTests R021) must pass a vector.
Risk: Medium: touches 8 test files.
Action: delete (GetAllAsync) and simplify (make embeddings required)
If wrongly removed: none in production
Orphan tests: none (tests are rewritten, not removed)
Lines: 19

### T-005 IContentStore interface and fake-async GetDisplayLoreAsync

Location: src/ChuckNorrisVsTheWorld/Data/ContentStore.cs:7-10, 12, 71; Program.cs:21; Components/Pages/Lore.razor:2
What: One-method interface with one implementation, registered as a second DI alias, whose only method wraps a synchronous read in `await Task.FromResult(...)`.
Rule: B2, B1 (async with no stated need)
Why suspect: grep `IContentStore` shows one implementer and one consumer (Lore.razor); ChuckProfile.razor:1, SubmissionPipeline and RebuildRunner inject the concrete ContentStore, so the alias is inconsistent. DESIGN.md names ContentStore only. No I/O is asynchronous in the method.
Created by: L-016 (63bc62a for Lore.razor; ContentStore never committed)
Blast radius: Lore.razor, Program.cs, LoreTests.R020_GetDisplayLoreAsyncReturnsRepoLoreWithoutReferenceTags (rename call).
Risk: Low
Action: inline (inject ContentStore; make the method synchronous `GetDisplayLore()`)
If wrongly removed: none (R-020 behavior unchanged)
Orphan tests: none
Lines: 6

### T-006 Total badges on the R-026 and R-027 charts

Location: src/ChuckNorrisVsTheWorld/Components/Charts/DefeatsOverTimeChart.razor:8,55; Components/Charts/TimeToDefeatChart.razor:8,51
What: Both Should charts render a "Total: N" badge that no requirement asks for.
Rule: B1
Why suspect: R-026 and R-027 criteria ask only for per-year and per-bucket counts; the total requirement (R-001 "category chart totals N") applies to the category chart only. No log entry or DESIGN decision mentions these badges.
Created by: 52e113e (S-011)
Blast radius: two components; no tests.
Risk: Low
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 4

### T-007 ValidationResult.FailedField and IsDominanceFailure unused in production

Location: src/ChuckNorrisVsTheWorld/Services/IRecordValidator.cs:7,9; Services/RecordValidator.cs:52,57
What: Two ValidationResult fields are set by RecordValidator but read only by tests; production reads only IsValid and ErrorMessage.
Rule: B7
Why suspect: `grep -rn "FailedField\|IsDominanceFailure" src` finds only the record declaration and the constructor calls; consumers SubmissionPipeline.cs:34-35 and RebuildRunner.cs:35,50,60 use IsValid/ErrorMessage. R-008 "error naming the failed field" and R-009 "error saying the dominance check failed" are met by ErrorMessage text. PLAN.md S-006 names the field list, which does not make unused fields required.
Created by: 24c8720 (S-006)
Blast radius: RecordValidator, RecordValidatorTests (TT-002).
Risk: Low
Action: delete
If wrongly removed: none
Orphan tests: none (assertions rewritten under TT-002)
Lines: 3

### T-008 Unused usings in _Imports.razor

Location: src/ChuckNorrisVsTheWorld/Components/_Imports.razor:1,2,6
What: `System.Net.Http`, `Microsoft.AspNetCore.Components.Forms` and `Microsoft.JSInterop` are imported into every component but nothing uses them.
Rule: B7
Why suspect: grep over Components/ for HttpClient, EditForm/InputText/InputTextArea and IJSRuntime/JSInterop finds only the using lines themselves.
Created by: 188f0a0 (S-003 template)
Blast radius: none
Risk: Low
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 3

### T-009 Guards for states callers cannot produce

Location: src/ChuckNorrisVsTheWorld/Clients/JokeSourceClient.cs:31; Clients/GeminiClient.cs:28
What: FindUsableJokeAsync returns null for a blank name, and BatchEmbedAsync short-circuits an empty list.
Rule: B4
Why suspect: SubmissionPipeline.cs:19-20 rejects blank names before any client call, and is the only caller of FindUsableJokeAsync. `texts.Chunk(100)` over an empty list yields no chunks, so line 28 returns the same empty result the loop would.
Created by: 2215e04, d09ad7f
Blast radius: none
Risk: Low
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 2

### T-010 Unused Count element in IngestRunner result

Location: src/ChuckNorrisVsTheWorld/Cli/IngestRunner.cs:11,19,45
What: RunAsync returns `(Inserted, Count, Message)`; nothing reads Count.
Rule: B7
Why suspect: Program.cs:55-56 reads only `result.Message`; tests read `Inserted` and `Message` (IngestAndChartTests.cs:50,63-64). grep `\.Count\b` finds no read of the tuple element.
Created by: 188f0a0 (S-003)
Blast radius: IngestRunner only.
Risk: Low
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 1

### T-011 EphemeralDataProtectionProvider registration

Location: src/ChuckNorrisVsTheWorld/Program.cs:6,19
What: Replaces ASP.NET Core's default key ring with an in-memory, per-process one.
Rule: B1
Why suspect: `grep -rni "dataprotection|ephemeral" docs SPEC.md AGENTS.md` returns nothing; no R-ID, DESIGN decision or log entry gives a reason. Introduced without comment in 188f0a0.
Created by: 188f0a0 (S-003)
Blast radius: antiforgery and circuit protection keys; no tests.
Risk: Medium: may have been added to silence a key-ring warning or failure on Jong's machine that nothing records.
Action: delete
If wrongly removed: R-004 (form submission) if the default key ring fails on the target machine
Orphan tests: none
Lines: 2

## 3. Promotion candidates

- P-1 Exact normalized-name match runs without calling the embedding API (DESIGN D-003, Matcher.cs:13-14; protected by EmbeddingAndMatcherTests.R005_ExactMatchBypassesGeminiApi). SPEC has no requirement for offline exact hits. Add one through the requirements stage, or accept TT-001.
- P-2 Empty-dataset profile stats show "—" (PLAN S-008, DefeatStore.cs:182-183, ChuckProfile.razor:22-23; asserted in ProfileTests lines 28-31). Not in SPEC R-012 to R-014.
- P-3 Gemini HttpClient timeout of 25 s (Program.cs:33) and 3 s joke-source timeout (in SPEC D-004 constraint). The 25 s value appears in no document; it serves R-032 implicitly. Record it in SPEC or DESIGN.
- P-4 Rebuild aborts on an empty narrative (RebuildRunner.cs:25-26) and strips "Roundhouse Kick" from otherSignatureMoves (RebuildRunner.cs:41). Both serve R-031/R-016 but are not in their criteria.
- P-5 Gemini batch-embedding chunk size of 100 (GeminiClient.cs:14). A platform limit, recorded nowhere.

## 4. Doc drift

- D-1 Log entries L-009, L-010, L-012 to L-019 and commits 188f0a0 to 8e1c4c2 describe DefeatStore, IDefeatStore and ContentStore as built, but `git ls-tree -r HEAD -- src | grep -i data` returns nothing. The parent `.gitignore` `data/` rule ignores the folder (`git check-ignore -v` -> `.gitignore:10:data/`). SPEC goal: "reviewers clone the public repo and run the app". A clone at HEAD does not build. L-011 recorded this as an open PROPOSAL.
- D-2 README.md says "Coming soon" and "It is planned as…". It has no setup, `ingest`/`rebuild` usage, GEMINI_API_KEY requirement or run instructions, but SPEC success requires "a public repo with a README". Close-out (T1) must generate these sections.
- D-3 PLAN.md S-005 says the "cosine threshold from config". The code uses a constant (Matcher.cs:9), which T1 requires. The doc is stale, not the code.
- D-4 DESIGN.md SP-001 Result notes `gemini-embedding-001` lists `asyncBatchEmbedContent`, not `batchEmbedContents`. The code calls `batchEmbedContents` (GeminiClient.cs:42). L-012 records a live ingest that succeeded, so the SP-001 note is stale.

## 5. Test findings

Budget: tests 897 / source 1854 = 48.4% (cap 35% = 649 lines; excess 248). The findings below, worst class first, remove ~31 lines. The rest of the excess is ACCEPTANCE tests, which are never removed on the ratio alone, plus the Should-item tests under U-002.

### TT-001 R005_ExactMatchBypassesGeminiApi asserts an HTTP call count

Location: tests/ChuckNorrisVsTheWorld.Tests/EmbeddingAndMatcherTests.cs:53-64
Class: COUPLED
Rule: B10
Tied to: none (see P-1)
Action: drop (its observable assertion, an outcome for an exact name, duplicates SubmissionTests.R005_ExactNormalizedMatchReturnsExistingOutcomeWithoutInsert)
Lines: 12

### TT-002 ValidationResult internals asserted in RecordValidatorTests

Location: tests/ChuckNorrisVsTheWorld.Tests/RecordValidatorTests.cs:37-38, 54
Class: COUPLED
Rule: B10
Tied to: T-007
Action: rewrite to test behavior (assert ErrorMessage names the field or contains "Dominance check failed")
Lines: 2

### TT-003 Reflection check on OutcomeViewModel

Location: tests/ChuckNorrisVsTheWorld.Tests/SubmissionTests.cs:86
Class: COUPLED
Rule: B10
Tied to: none
Action: drop (asserts a type's shape via reflection; R-028 "not shown in the app" is a UI property, and the test is named for R-005)
Lines: 1

### TT-004 Call-count assertion in semantic match theory

Location: tests/ChuckNorrisVsTheWorld.Tests/EmbeddingAndMatcherTests.cs:87
Class: COUPLED
Rule: B10
Tied to: none
Action: rewrite to test behavior (drop the CallCount line; the outcome, record count and ChallengeCount assertions already distinguish hit from miss)
Lines: 1

### TT-005 R004_ValidOpponentSubmissionReturnsOutcome duplicates R005 exact-match test

Location: tests/ChuckNorrisVsTheWorld.Tests/SubmissionTests.cs:46-56
Class: REDUNDANT
Rule: B11
Tied to: none
Action: drop (SubmissionTests.R005_ExactNormalizedMatchReturnsExistingOutcomeWithoutInsert seeds the same row, submits "A Category 5 Hurricane" and asserts the same OutcomeSummary; rename it R004_R005_…)
Lines: 11

### TT-006 Empty-dataset assertions in profile stats test

Location: tests/ChuckNorrisVsTheWorld.Tests/ProfileTests.cs:28-31
Class: UNCLEAR
Rule: B11
Tied to: none (protects P-2, which no R-ID states)
Action: drop, unless P-2 is promoted
Lines: 4

## 6. Clarity findings

### TC-001 SvgText and Fmt helpers copied into three charts

Location: src/ChuckNorrisVsTheWorld/Components/Charts/CategoryChart.razor:57-58; DefeatsOverTimeChart.razor:73-76; TimeToDefeatChart.razor:69-72
Rule: CL5
What: The same SVG text-markup builder (and `Fmt`, an abbreviated name per CL1) is written three times with slightly different signatures.
Serves: R-021, R-026, R-027
Action: deduplicate (one static helper, named e.g. `SvgMarkup.Text` / `FormatCoordinate`)
Risk: Low: pure formatting.
Lines: 10

### TC-002 Dashboard refresh subscription repeated in four components

Location: src/ChuckNorrisVsTheWorld/Components/Charts/CategoryChart.razor:41-55; DefeatsOverTimeChart.razor:57-71; TimeToDefeatChart.razor:53-67; Components/Profile/ChuckProfile.razor:90-106
Rule: CL5
What: Subscribe, `HandleDashboardChanged`, `RefreshAsync`, `Dispose` is the same 12-line block four times, varying only in the load call.
Serves: R-011
Action: deduplicate (a small base component taking the load delegate)
Risk: Low: behavior identical; covered by live refresh checks only, no unit test.
Lines: 30

### TC-003 Candidate builder assigns six locals through tuple deconstruction

Location: src/ChuckNorrisVsTheWorld/Services/SubmissionPipeline.cs:43-84
Rule: CL6, CL3
What: Six uninitialized locals are filled by two long tuple assignments, one per branch, in a 42-line function that also fetches assets, calls the joke source and builds the record.
Serves: R-007, R-022, R-028
Action: split (one function per source returning the generated fields; the record built once)
Risk: Low: covered by MissGenerationTests and JokeSourceTests.
Lines: 25

### TC-004 Record SELECT column list repeated four times

Location: src/ChuckNorrisVsTheWorld/Data/DefeatStore.cs:218-219, 237-238, 254-255, 270-271
Rule: CL5
What: The 11-column SELECT list that ReadRecord depends on positionally is copied into four queries.
Serves: R-005, R-006, R-029
Action: deduplicate (one const column list next to ReadRecord)
Risk: Low
Lines: 8

### TC-005 Program.cs top level mixes DI, path probing and two CLI commands

Location: src/ChuckNorrisVsTheWorld/Program.cs:8-94
Rule: CL2, CL3
What: One 94-line top-level body configures services, probes two working directories, runs `ingest`, runs `rebuild` and starts the web host.
Serves: R-001, R-002, R-029
Action: split (local functions `RunIngestAsync`, `RunRebuildAsync`)
Risk: Low
Lines: 40

## 7. Log entries that failed TR4, SPECULATIVE decisions, and their code

- L-011 (PROPOSAL, Basis SPECULATIVE, Status open): justifies nothing. It describes a real defect (D-1) and produced no code. Its Basis should be ACTUAL: its Evidence is a command and its output.
- L-007, L-008 (SPIKE): Evidence cites `sp001.exe`/`sp002.exe` harnesses that are not in the repo. The results are recorded in DESIGN.md SP-001/SP-002 Result, which a reader can check, so both pass TR4 on that record.
- L-009, L-010, L-012 to L-019 (SLICE): cited test names exist, and the current suite holds 57 test cases, matching L-019 "57/57". Pass TR4 against the working tree. Their cited files under Data/ fail against HEAD (D-1).
- DESIGN D-001 to D-006: all Basis ACTUAL with R-ID traces. No SPECULATIVE decisions.
- No code was produced from a failed or SPECULATIVE entry. T-001 to T-011 have no log entry at all.

## 8. UNKNOWN items

- U-001 Data/ folder untracked. Question: Do you accept L-011 (add `!Data/` to ChuckNorrisVsTheWorld/.gitignore or narrow the parent `data/` rule) so ContentStore.cs, DefeatStore.cs and IDefeatStore.cs are committed before close-out? Close-out cannot claim the suite is green at HEAD while HEAD does not compile.
- U-002 Should-item tests beyond T1 depth. The T1 tier rule tests only Must acceptance criteria. These test Should items R-022 to R-031: JokeSourceTests.cs (125 lines), RebuildTests.cs (103), AnalyticsChartTests.cs (66), IngestAndChartTests.R028_SeededRecordsCarryCanonicalSeedSourceTag (8), about 302 lines. PLAN.md done checks for S-010, S-011 and S-012 mandated them. Question: Keep them and record a DEVIATION (ratio stays ~46.7%), or drop them (ratio ~31.4%, under the cap)?
- U-003 Schema checks on code-set fields. RecordValidator.cs:26-27, 30-31, 38-39 check OpponentName, DefeatDate and ChallengeCount, which SubmissionPipeline always sets itself (non-blank name, today's date in yyyy-MM-dd, 1). B4 flags them. PLAN S-006 lists "all DC-01 constraints", and R-008 says "breaks the record schema". Question: Should R-008 cover only the model-generated fields (Category, MethodOfDefeat, TimeToDefeatMs, OutcomeSummary)? If yes, delete the three checks (6 lines) and the three RecordValidatorTests rows for OpponentName, DefeatDate and ChallengeCount (ORPHAN, 3 lines).
- U-004 Two supported launch directories. Program.cs:10-16 probes `wwwroot`/`assets` in both the project folder and the ChuckNorrisVsTheWorld root. The DB path `chucknorris.db` is relative to the current directory, so each launch location gets a different database. Question: Which directory is the supported launch location for `dotnet run`, `ingest` and `rebuild`? Keep one probe (B5) and document it in the README.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-05">
  <check n="1" result="pass">All 11 T, 6 TT and 5 TC findings carry every field of their format; each Rule names B1-B11, a tier rule or CL2-CL6.</check>
  <check n="2" result="pass">Every SUSPECT cites the grep, git log -S or git check-ignore output that found no requirement and no production reference.</check>
  <check n="3" result="pass">REQUIRED units trace to R-IDs through PLAN slices, SLICE entries L-009 to L-019 and commit messages; none is REQUIRED only because a test or the code exists.</check>
  <check n="4" result="pass">No ORPHAN tests among code findings; the three conditional ORPHAN rows are listed under U-003.</check>
  <check n="5" result="pass">Ratio 48.4% computed; Should-item test depth beyond T1 routed to U-002 because PLAN mandated it; no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">git status shows only docs/trim/ added.</check>
  <summary>T1 review of SPEC 0.2. The code tracks the SPEC closely: no non_goals or later items are built, there are no retries, and both dependencies trace to D-002. Bloat is small and structural. Four single-implementation interfaces plus IContentStore with a fake-async method (T-001, T-005), unused CancellationToken parameters, test-only DefeatStore surface, redundant existence checks, unused fields and usings, and an unexplained EphemeralDataProtectionProvider: ~124 code lines. Tests run at 48.4% against a 35% cap. Four tests assert call counts, internals or duplicates (~31 lines). Most of the excess is Should-item tests that PLAN mandated (U-002). Unknown: whether to commit the untracked Data/ folder (U-001, blocks close-out, because HEAD does not build), test depth for Should items, schema checks on code-set fields, and the supported launch directory.</summary>
</gate_report>

## 10. User decisions (2026-12-05)

Answers to section 8, given in chat on 2026-12-05.

- U-001: commit the Data/ folder. L-011 is accepted. The execute stage adds a `.gitignore` negation so src/ChuckNorrisVsTheWorld/Data/ is tracked, sets L-011 Status to accepted (citing this instruction) and stages ContentStore.cs, DefeatStore.cs and IDefeatStore.cs.
- U-002: keep the Should-item tests. Log a DEVIATION: test ratio stays above the 35% cap because PLAN done checks for S-010 to S-012 mandated those tests.
- U-003: R-008 covers only model-generated fields. The pipeline sets OpponentName, DefeatDate and ChallengeCount, so the checks on them are removed (T-012, TT-007).
- U-004: user delegated the decision. Supported launch location: the ChuckNorrisVsTheWorld/ project root. Evidence: L-009 ran `ingest assets/seed-fixture.csv` from the root, and the ignored chucknorris.db sits at the root. See T-013.

### T-012 Schema checks on fields the pipeline sets

Location: src/ChuckNorrisVsTheWorld/Services/RecordValidator.cs:26-27, 30-31, 38-39
What: Validate checks OpponentName, DefeatDate format and ChallengeCount, which SubmissionPipeline always sets itself.
Rule: B4
Why suspect: SubmissionPipeline.cs:19-20 rejects blank names before generation; :78 sets DefeatDate from DateTime.Today as yyyy-MM-dd; :82 sets ChallengeCount 1. User ruling 2026-12-05 (U-003): R-008 covers model-generated fields only.
Created by: 24c8720 (S-006)
Blast radius: RecordValidator; RecordValidatorTests R008 theory rows and the Sample helper parameters `name`, `date`, `count`.
Risk: Low: no production path can produce these failures.
Action: delete
If wrongly removed: none
Orphan tests: RecordValidatorTests.R008_InvalidSchemaFieldFailsWithFieldName rows OpponentName, DefeatDate, ChallengeCount (TT-007)
Lines: 6

### T-013 Two probed launch directories in Program.cs

Location: src/ChuckNorrisVsTheWorld/Program.cs:10-16
What: Program probes `wwwroot` and `assets` in both the project folder and the ChuckNorrisVsTheWorld root, while the DB path stays relative to the current directory.
Rule: B5
Why suspect: Only one launch location is needed (U-004 decision: project root); the second probe exists for a location no document names.
Created by: 188f0a0 (S-003)
Blast radius: Program.cs; README run instructions at close-out.
Risk: Medium: launching from src/ChuckNorrisVsTheWorld (e.g. IDE F5) would stop finding assets and wwwroot.
Action: simplify (fixed `assets` and `src/ChuckNorrisVsTheWorld/wwwroot` relative to the project root)
If wrongly removed: R-020, R-015 to R-019 (asset loading) when launched from the root
Orphan tests: none
Lines: 5

### TT-007 Orphan validator rows for pipeline-set fields

Location: tests/ChuckNorrisVsTheWorld.Tests/RecordValidatorTests.cs:28-29, 32
Class: ORPHAN
Rule: B11
Tied to: T-012
Action: delete with its code
Lines: 3

### Approved for 05b-trim-execute

User instruction 2026-12-05: "I approve all low risk."
- Approved (Risk Low): T-001, T-002, T-003, T-005, T-006, T-007, T-008, T-009, T-010, T-012; TC-001 to TC-005.
- Approved (test findings, no Risk field, all test-only; read as low risk): TT-001 to TT-007.
- Approved (Risk Medium), user instruction 2026-12-05 "I approve T-004 and T-013": T-004, T-013.
- Not approved (Risk Medium): T-011.
- Also in scope for execute: U-001 Data/ commit and L-011 status change; U-002 DEVIATION entry.

## 11. Corrections found at execute Prepare (2026-12-05)

- T-001 Blast radius is wrong: it says no test changes, but EmbeddingAndMatcherTests.cs:40 declares a parameter of type IGeminiClient.
- T-001, T-004 and T-005 cannot compile without call-site edits in tests that are neither orphan tests nor TT findings (TE4). Needs the user's permission.
- T-004: the test-local SQLite read in Blast radius is unnecessary; the existing FindByNormalizedNameAsync and GetCountAsync cover every GetAllAsync use in tests.
- T-002: the evidence covers the four File.Exists checks only. The null-JSON throw (lines 112-113) guards author-edited files at the boundary. Needs the user's decision.
- Order: TT-002 must be applied before T-007, or T-007 breaks the build. TT-007 is applied inside T-012.

## 12. User decisions at execute (2026-12-05)

User instruction 2026-12-05: "Yes, make the edits" and "Keep it", answering the two questions raised after section 11.

- Call-site test edits needed by T-001, T-004 and T-005 are approved. No assertion is removed or weakened by them.
- T-002 keeps the null-JSON check; only the four File.Exists checks are removed.

## 13. Noticed during U-001: intermittent test failure (2026-12-05)

- On unchanged code, a test sometimes fails with ObjectDisposedException on SQLitePCL.sqlite3 (seen in JokeSourceTests R022_R023_R025 mode "error", inside DefeatStore.InitializeAsync).
- Likely cause: all 8 test classes with a database call SqliteConnection.ClearAllPools() in Dispose, which is process-wide while xUnit runs classes in parallel.
- Candidate fix (test-only, not a trim finding, needs approval): replace it with SqliteConnection.ClearPool for the own test database.
- Measured in scratch copies: unfixed, 3 failures in about 72 runs; with the fix, 0 in 20. Too few runs to prove the fix.
- Fix approved by the user 2026-12-05 ("please make the fix") and applied to 8 test files. Suite 57 passed; 0 failures in 40 runs from fresh scratch copies (two batches of 20).

## 14. T-013 correction found at execute (2026-12-05)

- Measured in a scratch copy: `dotnet run` (from the project folder, or `dotnet run --project src/ChuckNorrisVsTheWorld` from the repo root) runs the app in src/ChuckNorrisVsTheWorld, not the repo root. The built exe launched from the repo root runs in the repo root. The database file chucknorris.db lands in whichever folder is current.
- PLAN.md S-003 and S-012 name `dotnet run -- ingest <csvPath>` and `dotnet run -- rebuild` as done checks, so the documented launch folder is the project folder. The U-004 choice of the repo root (made on incomplete information by the reviewer) would break those commands.
- T-013 is therefore not applied until the user chooses: project folder, repo root as approved, or skip.
- User decision 2026-12-05 (answer to the T-013 question): the project folder is the supported launch folder. T-013 is applied as: assets at ../../assets, default content root and wwwroot, no WebRootPath override.
