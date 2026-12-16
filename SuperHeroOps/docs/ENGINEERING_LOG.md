# Engineering log: SuperHeroOps

Opened: 2026-12-13
SPEC version: 1.0
Lock: tier T1; situation existing; style unset
Standard: engineering-log-standard 2


## L-001 Consolidate redundant Core tests (TT-001..TT-004)

Date: 2026-12-13
Stage: trim
Type: CHANGE
What: Consolidated six RawScore facts into one Theory, dropped duplicate NormalizeRoster_BestHeroInRosterScores100, and folded ProjectedEffectPercent clamping and Categorize case-insensitivity cases into existing Theories.
Why: Eliminated B11 redundant tests while preserving all R-001, R-003, R-004, and R-005 acceptance assertions.
Basis: ACTUAL
Evidence: commit ee3dea3; net -51 test lines (+22/-73); dotnet test passed 38/38 (0 failed, 0 skipped, 0.61s).
Traces: R-001, R-003, R-004, R-005
Status: active

## L-002 Remove template About link and dead top-row CSS (T-001)

Date: 2026-12-13
Stage: trim
Type: CHANGE
What: Removed the leftover ASP.NET template top-row About link from MainLayout.razor and its scoped .top-row / .top-row.auth CSS rules from MainLayout.razor.css.
Why: Eliminated B1/B7 dead template artifacts listed in SPEC.md to_delete (#5, #6) while satisfying R-020.
Basis: ACTUAL
Evidence: commit 6aa1585; net -48 lines (+1/-49); 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 42ms).
Traces: R-020
Status: active

## L-003 Remove dead template styles, Error prose, and ad-hoc ingest queries (T-002, T-003, T-007)

Date: 2026-12-13
Stage: trim
Type: CHANGE
What: Removed unused template CSS rules in app.css (T-002), leftover Phase 1b post-ingest summary queries in Ingestion.Crime/Program.cs (T-003), and default ASP.NET Development Mode tutorial prose in Error.razor (T-007).
Why: Eliminated B1/B7 unreferenced template artifacts and unrequested diagnostic queries while preserving R-008 and R-020 behavior.
Basis: ACTUAL
Evidence: commit a6e1a29; -80 lines (app.css -35, Ingestion.Crime/Program.cs -34, Error.razor -11); 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 49ms).
Traces: R-008, R-020
Status: active

## L-004 Remove dead nav icons, unused Razor imports, and redundant Npgsql ref (T-008, T-009, T-011)

Date: 2026-12-13
Stage: trim
Type: CHANGE
What: Removed dead template icon CSS classes in NavMenu.razor.css (T-008), five unused global @using directives in _Imports.razor (T-009), and the redundant direct Npgsql PackageReference in SuperHeroOps.Ingestion.Crime.csproj (T-011).
Why: Eliminated B1/B7/B8 unused template artifacts and redundant transitive dependency listed in SPEC.md to_delete (#4, #7).
Basis: ACTUAL
Evidence: commit 647412f; net -17 lines (+1/-18); 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 43ms).
Traces: R-008, R-020
Status: active

## L-005 Remove dead .sln checks, coverlet ref, and unused Error DTO field (T-013, T-014, T-015)

Date: 2026-12-13
Stage: trim
Type: CHANGE
What: Removed dead SuperHeroOps.sln fallback checks in EnvFileLoader and Ingestion.Heroes FindRepoRoot (T-013), removed unused coverlet.collector from SuperHeroOps.Core.Tests.csproj (T-014), and removed unused SuperheroApiResponse.Error (T-015).
Why: Eliminated B1/B4/B7/B8 dead fallback, unused template test dependency, and unread DTO field.
Basis: ACTUAL
Evidence: commit 51dfb2f; net -4 lines (+1/-5); 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 45ms).
Traces: R-007, R-009
Status: active

## L-006 Inline single-caller wrappers and simplify dead branches/params (T-004, T-005, T-006, T-010, T-012)

Date: 2026-12-13
Stage: trim
Type: CHANGE
What: Removed three unreachable Hero.ImagePath <img> branches (T-004), inlined ServiceCollectionExtensions into Web/Program.cs (T-005) and CrimeCategoryWeights into InterventionScoring (T-006), corrected stale JSONB/ImagePath and template comments (T-010), and removed single-value optional parameters in HeroSeedLoader and SuperHeroOpsDbContextOptionsFactory (T-012).
Why: Eliminated B1/B2/B5/B6/B7 dead branches, single-caller wrappers, single-value parameters, and inaccurate comments listed in SPEC.md to_delete (#1-#3) and DEC-3.
Basis: ACTUAL
Evidence: commit 8d8a1cd; net -51 lines (+31/-82 across 11 files, 2 files deleted); 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 44ms).
Traces: R-003, R-010, R-019
Status: active

## L-007 Split ingestion scripts, flatten ternary, and deduplicate deploy selection (TC-001, TC-004..TC-007)

Date: 2026-12-13
Stage: trim
Type: CHANGE
What: Split monolithic top-level scripts in Ingestion.Crime/Program.cs (TC-001) and Ingestion.Heroes/Program.cs (TC-004), flattened Home.razor SortIndicator ternary (TC-005), and extracted DeploymentSelection for heroIds query building (TC-006) and deploy page loading (TC-007).
Why: Resolved CL2/CL3/CL5/CL6 readability findings on REQUIRED code without changing runtime behavior.
Basis: ACTUAL
Evidence: commit 70683ab; 8 modified files (+206/-163) + DeploymentSelection.cs (+24); 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 0.58s).
Traces: R-007, R-008, R-011, R-013, R-014, R-015, R-016, R-017
Status: active

## L-008 Approve bunit and Microsoft.AspNetCore.Mvc.Testing for T1 must tests

Date: 2026-12-13
Stage: build
Type: DECISION
What: Approved adding bunit and Microsoft.AspNetCore.Mvc.Testing to a test project to verify the 12 untested Must requirements (R-008..R-018, R-020) against a dedicated superheroops_test database on local Docker Postgres (localhost:5433).
Why: T1 close-out requires automated observable-behavior verification of Must criteria, including interactive Blazor Server events and HTTP fallback routing, without mutating the live superheroops database.
Basis: ACTUAL
Evidence: User approval on 2026-12-13 ("Continue here / Build the musts / Use local docker postgres / approve all packages"); SPEC.md R-008..R-020.
Traces: R-008, R-009, R-010, R-011, R-012, R-013, R-014, R-015, R-016, R-017, R-018, R-020
Status: active

## L-009 Slice 1: transactional crime reload and GEMINI_MODEL env doc (R-008, R-009)

Date: 2026-12-13
Stage: build
Type: SLICE
What: Documented GEMINI_MODEL in .env.example, split EnvFileLoader.LoadFromFile, extracted CrimeIngestion with single-transaction delete+insert clearing stale scores/reports, and hardened Socrata retry logic (JsonException, no 4xx retry, no trailing sleep).
Why: Implemented SPEC.md to_build requirements R-008 and R-009 and exposed pure/DB entry points for T1 tests.
Basis: ACTUAL
Evidence: commit 96687b0; 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 44ms).
Traces: R-008, R-009, L-008
Status: active

## L-010 Slice 2: unique indexes, prerender guard, cached reports, and hardened Gemini service (R-016, R-017)

Date: 2026-12-13
Stage: build
Type: SLICE
What: Added composite UNIQUE indexes via EF Core migration AddUniqueScoreAndReportIndexes, extracted DeploymentScores with batched upsert and SSR prerender write guard on DeployCompare (R-016, TC-002), restored explicit Generate/Regenerate button with max-5 cap, cached recall, missing-score guard, and StateHasChanged fix on DeployReports (R-017, TC-003), and hardened GeminiHeroReportService with 30s timeout, key short-circuit, sanitized logging, and 2xx-only JSON retry.
Why: Implemented SPEC.md to_build requirements R-016 and R-017 and resolved deferred clarity items TC-002 and TC-003.
Basis: ACTUAL
Evidence: commit dbf0ab5; 6-project solution build succeeded (0 warnings, 0 errors); dotnet test passed 38/38 (0 failed, 0 skipped, 62ms).
Traces: R-016, R-017, R-018, R-020, L-009
Status: active

## L-011 Remap local Docker Postgres host port from 5433 to 5434

Date: 2026-12-13
Stage: build
Type: DECISION
What: Changed default local Docker PostgreSQL host port from 5433 to 5434 in docker-compose.yml, SuperHeroOpsDbContextOptionsFactory.cs, .env.example, SPEC.md, and PostgresTestFixture.cs.
Why: Avoid host port collision with sibling container force-postgres already bound to 127.0.0.1:5433 while keeping superheroops-postgres-data volume intact.
Basis: ACTUAL
Evidence: User instruction on 2026-12-13 ("Go with 2. Can we change the default port for this app so it doesn't interfere with the other?"); docker ps showed force-postgres on 5433.
Traces: R-008, R-010, L-008
Status: active

## L-012 Slice 3: add T1 integration and bUnit tests for R-008..R-018 and R-020

Date: 2026-12-13
Stage: build
Type: SLICE
What: Added SuperHeroOps.Integration.Tests to SuperHeroOps.slnx with 16 xUnit, EF Core PostgreSQL, bUnit, and WebApplicationFactory tests verifying all remaining active must requirements against an isolated superheroops_test database on localhost:5434.
Why: Satisfied T1 observable-behavior coverage for R-008..R-018 and R-020 without mutating the live superheroops database.
Basis: ACTUAL
Evidence: commit 44f23ae; dotnet test src/SuperHeroOps.Core.Tests (38 passed) and dotnet test src/SuperHeroOps.Integration.Tests (16 passed) = 54 passed, 0 failed, 0 skipped.
Traces: R-008, R-009, R-010, R-011, R-012, R-013, R-014, R-015, R-016, R-017, R-018, R-020, L-008, L-011
Status: active

## L-013 Close out SPEC v1.0 trim and T1 verification

Date: 2026-12-13
Stage: close
Type: CLOSE
What: Closed out SPEC.md v1.0 (Tier T1) with 26 of 26 findings from TRIM-REPORT.md applied (24 in trim commits, TC-002 and TC-003 in Slice 2) and all 18 must requirements verified.
Why: Full test suite is green at HEAD 44f23ae and close-out checks 1-7 pass.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md, README.md, and final suite result 54 passed, 0 failed, 0 skipped (38 Core + 16 Integration/bUnit).
Traces: L-012
Status: active

## L-014 Navigate on autocomplete pick and auto-generate Step 3 reports

Date: 2026-12-13
Stage: build
Type: CHANGE
What: Updated HeroRoster.ChooseSuggestion to navigate directly to /heroes/{AreaId}/results?q=... on dropdown click and updated DeployReports to auto-generate uncached reports after interactive render starts while keeping cache recall and an explicit Regenerate button.
Why: User requested direct navigation from autocomplete selection and automatic Step 3 report loading without requiring an initial Generate click.
Basis: ACTUAL
Evidence: User instruction on 2026-12-13; updated R-013/R-017 integration tests and full suite passed 54/54 (38 Core + 16 Integration/bUnit, 0 failed, 0 skipped).
Traces: R-013, R-017
Status: active

## L-015 Deployment cart (max 4), remove Regenerate button, and dynamic report columns

Date: 2026-12-13
Stage: build
Type: CHANGE
What: Added DeploymentCartPanel and URL-persisted heroIds cart flow (Add to Deployment / Remove, 4-hero maximum) across HeroRoster, HeroSearchResults, and Steps 1-3; removed the Step 3 Regenerate Hero Reports button; replaced the fixed-flex Step 3 card container with a responsive 1/2/3/4-column CSS grid matching hero count.
Why: User requested building a multi-hero deployment cart before deploying, removing the manual Regenerate button, and scaling Step 3 report widths dynamically up to 4 heroes max.
Basis: ACTUAL
Evidence: User instruction on 2026-12-13; updated R-013/R-014/R-017 integration tests and full suite passed 54/54 (38 Core + 16 Integration/bUnit, 0 failed, 0 skipped).
Traces: R-013, R-014, R-015, R-016, R-017
Status: active

## L-016 SPEC 1.1: narrow R-007 to the write guard

Date: 2026-12-14
Stage: trim
Type: PLAN_CHANGE
What: Bumped SPEC.md to 1.1, narrowed R-007 to the no-write, non-zero-exit guard, and moved its atomic swap, retry hardening, and HeroSeedRecord tests to later. The change_log entry also records the in-place R-013, R-014, and R-017 revisions from L-014 and L-015.
Why: The hero snapshot tool runs rarely and heroes.json is in git, so only the silent partial overwrite justified new code. The R-013, R-014, and R-017 edits had no version record.
Basis: ACTUAL
Evidence: User instruction on 2026-12-14 ("yes, do that for R-007"); SPEC.md version 1.1 change_log entry and later item.
Traces: R-007, R-013, R-014, R-017, L-014, L-015
Status: active

## L-017 R-007 write guard in hero ingestion

Date: 2026-12-14
Stage: build
Type: SLICE
What: Ingestion.Heroes now names the cause and exits 1 without writing seed-data/heroes.json when any id fails to fetch or no hero passes validation.
Why: Implements R-007 as narrowed in SPEC 1.1.
Basis: ACTUAL
Evidence: src/SuperHeroOps.Ingestion.Heroes/Program.cs guard after FetchHeroRosterAsync; solution build 0 errors; dotnet test 54 passed (38 Core + 16 Integration), 0 failed. Not run end to end, which would make 731 live SuperheroAPI calls.
Traces: R-007, L-016
Status: active

## L-018 Remove unused parameters, dead check, and no-op config (T-016..T-020)

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Removed the never-supplied CancellationToken (T-016) and the unreachable IsValid re-check (T-017) from GeminiHeroReportService, the unused [Parameter] on HeroIds in the three deploy pages (T-018), appsettings.Development.json (T-019), and the duplicate json_object initializer (T-020).
Why: Eliminated B4, B5, and B7 findings from docs/trim/TRIM-REPORT.md.
Basis: ACTUAL
Evidence: User approval on 2026-12-14 ("I approve all low risk findings"); solution build 0 errors; dotnet test 54 passed, 0 failed.
Traces: R-015, R-016, R-017, R-020
Status: active

## L-019 Consolidate Core tests and name tests for their R-IDs (TT-005, TT-006)

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Merged five NormalizeRoster facts into one R-004 table test and two disclaimer tests into one R-006 theory, dropped unused ImagePath test data, and renamed remaining tests for R-001, R-002, R-005, and R-017.
Why: B11 asks for one table-driven test per rule, named for its R-ID.
Basis: ACTUAL
Evidence: User approval on 2026-12-14; Core tests 38 passed (same case count); test lines 996 to 954.
Traces: R-001, R-002, R-004, R-005, R-006, R-017
Status: active

## L-020 Build deploy-step URLs in DeploymentSelection (TC-008)

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Added DeploymentSelection.BuildDeployStepUrl and replaced six inline deploy-step URL builds in HeroRoster, HeroSearchResults, DeployDetails, DeployCompare, and DeployReports.
Why: Resolved CL5 duplication without changing any URL.
Basis: ACTUAL
Evidence: User approval on 2026-12-14; R013, R014, and R015 bUnit URL assertions pass; dotnet test 54 passed, 0 failed.
Traces: R-013, R-014, R-015, R-016, R-017
Status: active

## L-021 Extract shared hero selection code (TC-011)

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Moved the cart state into DeploymentCart, the search matching into DeploymentSelection.MatchesQuery, and the hero table into the HeroSelectionTable component, used by both HeroRoster and HeroSearchResults.
Why: Removed about 80 duplicated lines between the two selection pages and resolved the SPEC open question on shared selection logic.
Basis: ACTUAL
Evidence: User confirmation on 2026-12-14 ("I confirm TC-011"); R013 and R014 bUnit tests pass unchanged; dotnet test 54 passed, 0 failed; source lines 3935 to 3880.
Traces: R-013, R-014, R-019
Status: active

## L-022 SPEC 1.2: R-008 retry criterion, cart controls, and drift fixes

Date: 2026-12-14
Stage: trim
Type: PLAN_CHANGE
What: Bumped SPEC.md to 1.2 with a retry criterion on R-008 (resolving TT-007 by keeping the test), the cart Clear and per-hero remove controls in R-013, and DC-09, DC-10, DEC-2, and component text matching automatic Step 3 reports and the 4-hero cap. Stale evidence refs, missing component entries, and the selection open question were updated.
Why: The retry test guards the DEC-5 tier deviation, and the SPEC lagged the code after L-014, L-015, and the trim refactors.
Basis: ACTUAL
Evidence: User instruction on 2026-12-14 ("Change the SPEC as needed"; U-003 "The clear button is good"); SPEC.md version 1.2 change_log entry; test renamed R008_FetchWithRetryAsync_RetriesTransientAndMalformedJsonButNot4xx.
Traces: R-002, R-003, R-008, R-013, L-014, L-015, L-021
Status: active

## L-023 Remove the stale phase reference in .env.example

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Delete "(Phase 5+)" from the GEMINI_API_KEY comment in .env.example.
Why: The phase numbering has no meaning in SPEC.md or README.md, so the phrase misleads a new reader.
Basis: ACTUAL
Evidence: .env.example:12 at 1b90361; docs/trim/TRIM-REPORT.md section 10 (Noticed).
Traces: R-009
Status: accepted

## L-024 Replace line-number evidence refs in SPEC.md with File:Symbol refs

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Rewrite SPEC.md evidence refs that cite line numbers (for example HeroRoster.razor:72,146) as File:Symbol refs.
Why: Line numbers drift with every code change, while symbol refs stay valid.
Basis: ACTUAL
Evidence: SPEC.md R-019 evidence cites HeroRoster.razor:72,146, which no longer hold the placeholder after TC-011 (1b90361).
Traces: R-019, L-022
Status: accepted

## L-025 Pin integration test packages to versions without NU1903

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Pin Microsoft.AspNetCore.Mvc.Testing (now 10.0.*) and bunit (now 2.*) to exact versions whose dependencies clear the NU1903 warning.
Why: Floating versions pull Microsoft.Extensions.Validation 10.0.13, which has a known high severity advisory, and make test builds unreproducible.
Basis: ACTUAL
Evidence: dotnet build SuperHeroOps.slnx at 1b90361 reports NU1903 GHSA-rqwp-67g9-2w53 from SuperHeroOps.Integration.Tests.csproj.
Traces: L-008
Status: accepted

## L-026 Share crime-type totals and arrest-rate formula (TC-009)

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Moved the per-area crime-type query and the arrest-rate formula, each written three times, into CrimeStats. The shared query sorts by count for all callers, including DeploymentScores, which did not sort before.
Why: Resolved CL5 duplication without changing any displayed figure.
Basis: ACTUAL
Evidence: commit eed4ba1, +30/-21 lines (net +9); dotnet test 54 passed, 0 failed, 0 skipped.
Traces: R-011, R-012, R-016, R-017
Status: active

## L-027 Settle the open trim approvals

Date: 2026-12-14
Stage: trim
Type: DECISION
What: Approved TT-007 as applied, kept the R-ID test renames made outside a finding, and accepted that R-019 has no characterization test. TC-010 was not approved.
Why: These were the pending items in docs/trim/TRIM-REPORT.md section 10; R-019 is a should item and T1 asks for tests on must items.
Basis: ACTUAL
Evidence: User instruction on 2026-12-14 ("Approve: TC-009. TT-007: approve. Test renames: keep. R-019: accept gap. Branch: main").
Traces: R-008, R-019, L-021, L-022
Status: active

## L-028 Drop the unreachable zero check on percent of area total

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Remove the totalIncidents == 0 check inside the breakdown projection in NeighborhoodDetail.razor.
Why: The projection only runs when a crime-type group exists, so the total is never zero there (B4).
Basis: ACTUAL
Evidence: src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor at eed4ba1, in OnParametersSetAsync.
Traces: R-012
Status: accepted

## L-029 Keep the R-008 retry test and name it for its criterion (TT-007)

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Kept the crime-ingestion retry test and renamed it R008_FetchWithRetryAsync_RetriesTransientAndMalformedJsonButNot4xx.
Why: SPEC 1.2 gave R-008 a retry criterion (L-022), so the test now verifies a must criterion.
Basis: ACTUAL
Evidence: commit 1b90361; src/SuperHeroOps.Integration.Tests/IngestionAndConfigTests.cs; dotnet test 54 passed, 0 failed.
Traces: R-008, L-022, L-027
Status: active

## L-030 Close out SPEC v1.2

Date: 2026-12-14
Stage: close
Type: CLOSE
What: Closed out SPEC.md v1.2 (Tier T1) with 37 of 38 findings from the two trim reports applied; TC-010 was declined.
Why: The suite is green and every must requirement has a passing test.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; dotnet test 54 passed, 0 failed, 0 skipped at b707b59.
Traces: L-029
Status: superseded by L-040

## L-031 SPEC 1.3: DC-04 and DEC-4 match the in-place heroes.json write

Date: 2026-12-14
Stage: close
Type: PLAN_CHANGE
What: Bumped SPEC.md to 1.3, removing the atomic-swap claim from DC-04 and marking DEC-4 as superseded in part. No code or requirement changed.
Why: The atomic swap moved to later in SPEC 1.1, leaving a data contract that the code did not meet.
Basis: ACTUAL
Evidence: User instruction on 2026-12-14 ("Fix the SPEC mismatch"); src/SuperHeroOps.Ingestion.Heroes/Program.cs writes with File.WriteAllTextAsync.
Traces: R-007, L-016, L-030
Status: active

## L-032 SPEC 1.4: checklist toggle beside Search and equal-width hero cards

Date: 2026-12-14
Stage: build
Type: PLAN_CHANGE
What: Bumped SPEC.md to 1.4, revising R-013 for the single Browse Full Checklist toggle and R-015 for cards that share the page width.
Why: The user asked for both UI changes after close-out.
Basis: ACTUAL
Evidence: User instruction on 2026-12-14 ("remove the \"Search Heroes\" button"; "have the superhero profile(s) autoscale to the width of the browser"); SPEC.md version 1.4 change_log entry.
Traces: R-013, R-015
Status: active

## L-033 Simplify hero selection modes and autoscale Step 1 cards

Date: 2026-12-14
Stage: build
Type: CHANGE
What: Removed the Search Heroes button, moved Browse Full Checklist beside Search as a show/hide toggle that now reports aria-pressed="false" when closed, and widened the search area to 880px. Step 1 now uses the Step 3 column grid, renamed to hero-card-grid.
Why: The search button only mattered as the way back from the checklist, and the fixed-width cards left the page mostly empty.
Basis: ACTUAL
Evidence: R013, R015 and R017 bUnit tests; dotnet test -c Release 54 passed, 0 failed; screenshots of Step 1 with 1, 2 and 4 heroes at 1600px.
Traces: R-013, R-015, R-017, L-032
Status: active

## L-034 Close already-satisfied follow-up hygiene items (FU-001, FU-002)

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Closed FU-001 (DC-04 and DEC-4 atomic-swap drift note) and FU-002 (R-015 Step 1 4-hero cap test gap) as already satisfied at HEAD.
Why: Both open items from docs/CLOSE-OUT.md were resolved after close-out by L-031 (5de7f7e) and L-033 (2132683).
Basis: ACTUAL
Evidence: SPEC.md v1.3 DC-04/DEC-4 (L-031); NeighborhoodAndHeroPagesTests.cs R015_DeployDetails_Displays13BioFieldsAndNavigatesToCompare (L-033); user approval on 2026-12-15.
Traces: R-007, R-015, L-031, L-033
Status: active

## L-035 SPEC 1.5: resolve drift, replace line-number refs, and promote behaviors (FU-004..FU-010)

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md from 1.4 to 1.5: updated the project-count constraint to 7, added CrimeStats to components, moved built R-007/R-008/R-009/R-016/R-017 from to_build to invariants_to_preserve, replaced all 101 line-number refs with File:Symbol or file/section refs (accepting L-024), and promoted upward repo-root resolution (R-009/R-010), the zero-scoreable-categories empty state (R-016), and the Start New Analysis link (R-017).
Why: Reconciled SPEC.md with shipped code and resolved all approved spec follow-up items in one doc reconciliation batch.
Basis: ACTUAL
Evidence: SPEC.md v1.4 -> v1.5 change_log; docs/followup/FOLLOWUP-PLAN.md; user approval on 2026-12-15 ("We will stay in the main branch. Let's do all the document reconciliation in the first batch in one commit").
Traces: R-007, R-008, R-009, R-010, R-016, R-017, R-019, L-024, L-026, L-032
Status: active

## L-036 Verify R-017 live browser walkthrough on Gemini (FU-003)

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Completed the R-017 criterion 3 live browser walkthrough from Step 2 to Step 3 against local PostgreSQL and live Gemini for Austin (area 25, 2491 incidents) with uncached heroes Bill Harken (84) and Bling! (114). Both cards succeeded with disclaimers in equal 2-column grid layout (.hero-card-grid-2, 634px each), the status banner transitioned from "Generating hero reports..." to "Hero reports generated.", "Start New Analysis" linked to /, and reload showed "Showing cached hero reports.".
Why: Satisfies the unperformed R-017 criterion 3 verification gap recorded in docs/CLOSE-OUT.md per user answer on 2026-12-15.
Basis: ACTUAL
Evidence: Live browser walkthrough on http://localhost:5246/deploy/25/reports?heroIds=84&heroIds=114 (Development environment); user direction on 2026-12-15.
Traces: R-017, L-015
Status: active

## L-037 Approve Microsoft.Extensions.Validation pin and lock integration test packages (FU-016)

Date: 2026-12-15
Stage: build
Type: DECISION
What: Pinned bunit to 2.15.2 and Microsoft.AspNetCore.Mvc.Testing to 10.0.16, and added an explicit PackageReference for Microsoft.Extensions.Validation 10.0.16 in SuperHeroOps.Integration.Tests.csproj.
Why: Clears the transitive NU1903 advisory (GHSA-rqwp-67g9-2w53 on 10.0.13) and eliminates floating test package versions.
Basis: ACTUAL
Evidence: User approval on 2026-12-15 ("2. add explicit patched packagereference"); dotnet build SuperHeroOps.slnx --no-incremental 0 warnings, 0 errors; dotnet list package --vulnerable reports no vulnerable packages.
Traces: L-008, L-025
Status: active

## L-038 Apply bundled cleanup items and promoted T1 assertions (FU-011..FU-016)

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Removed stale "(Phase 5+)" from .env.example (FU-011) and unreachable totalIncidents == 0 guard in NeighborhoodDetail.razor (FU-012), pinned integration packages (FU-016), completed R-011/R-012/R-013 assertions (FU-013..FU-015), and added T1 assertions for promoted R-016 zero-scoreable-categories state and R-017 Start New Analysis link.
Why: Resolves the remaining cleanup items from docs/followup/FOLLOWUP-PLAN.md and closes T1 coverage for SPEC 1.5 promotions.
Basis: ACTUAL
Evidence: User instruction on 2026-12-15 ("do them bundled. add the missing T1 assertions"); +1/-1 source (.razor), +4/-3 config/csproj, +39/-0 tests; dotnet build 0 warnings; dotnet test passed 54/54 (38 Core + 16 Integration, 0 failed, 0 skipped); test ratio 26.1% (32.0% .cs/.razor).
Traces: R-009, R-011, R-012, R-013, R-016, R-017, L-023, L-025, L-028, L-035, L-037
Status: active

## L-039 Update DC-01 BuildPageUrl file ref from Program.cs to CrimeIngestion.cs

Date: 2026-12-15
Stage: build
Type: PROPOSAL
What: Update SPEC.md DC-01 evidence ref from src/SuperHeroOps.Ingestion.Crime/Program.cs:BuildPageUrl to src/SuperHeroOps.Ingestion.Crime/CrimeIngestion.cs:BuildPageUrl.
Why: BuildPageUrl moved to CrimeIngestion.cs in L-009, so the DC-01 symbol ref still points to the old file.
Basis: ACTUAL
Evidence: SPEC.md DC-01 vs src/SuperHeroOps.Ingestion.Crime/CrimeIngestion.cs:BuildPageUrl (Noticed during Stage 6).
Traces: R-008, L-009
Status: accepted

## L-040 Close out Stage 6 follow-up (SPEC v1.5)

Date: 2026-12-15
Stage: close
Type: CLOSE
What: Closed out Stage 6 follow-up with 16 applied, 0 rejected, 0 routed to 2a, and 0 deferred of 16 in docs/followup/FOLLOWUP-PLAN.md at SPEC version 1.5.
Why: All approved follow-up items are verified, the full suite is green with zero build warnings, and all 18 must requirements are verified at T1 depth.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md, docs/followup/FOLLOWUP-PLAN.md, and dotnet test 54 passed, 0 failed, 0 skipped (0 build warnings) at ccf912d.
Traces: L-030, L-039
Status: active

## L-041 Fix DC-01 BuildPageUrl evidence ref in SPEC.md (L-039)

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Updated SPEC.md DC-01 evidence ref from src/SuperHeroOps.Ingestion.Crime/Program.cs:BuildPageUrl to src/SuperHeroOps.Ingestion.Crime/CrimeIngestion.cs:BuildPageUrl.
Why: Resolves proposal L-039 on user instruction so zero open items remain.
Basis: ACTUAL
Evidence: User instruction on 2026-12-15 ("fix it"); SPEC.md DC-01 XML parse OK.
Traces: R-008, L-009, L-039
Status: active
