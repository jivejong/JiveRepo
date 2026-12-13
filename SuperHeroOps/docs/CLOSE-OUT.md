# Close-out: SuperHeroOps

Date: 2026-12-13
SPEC version: 1.0
Tier: T1

## Baseline vs final

| Measure | Baseline (`6551b40`) | Final (`44f23ae`) |
| --- | --- | --- |
| Tests passed | 38 | 54 (`38` Core + `16` Integration/bUnit) |
| Tests failed | 0 | 0 |
| Tests skipped | 0 | 0 |
| Test runtime | 0.65s (`dotnet test` VSTest execution; 24.77s wall incl. compile) | ~1.05s combined VSTest execution (`45 ms` Core + `1 s` Integration) |
| Solution build | Green (6 projects, 0 warnings, 0 errors, 8.38s) | Green (7 projects, 0 errors; 0 warnings in shipped/Core projects; 1 transitive `NU1903` warning on `Microsoft.Extensions.Validation 10.0.13` in `SuperHeroOps.Integration.Tests`) |
| Coverage | N/A (not collected; no coverage workflow configured at T1) | N/A (`coverlet.collector` removed in `T-014`; not configured at T1) |
| Source lines | 3589 (`.cs`/`.razor`/`.css`/`.js` under `src/`, excl. generated `Migrations/`, vendored `wwwroot/lib/bootstrap/`, `bin/`, `obj/`; `.cs`/`.razor` only: 2871) | 3670 (`.cs`/`.razor`/`.css`/`.js`; `.cs`/`.razor` only: 3039; trim removed net `-127` lines to `3462`, then Slices 1–2 added `+208` lines for `R-008`/`R-009`/`R-016`/`R-017`) |
| Test lines | 232 (`.cs` under `src/SuperHeroOps.Core.Tests/`) | 983 (`181` Core + `802` Integration/bUnit) |
| Test-to-implementation ratio | 6.5% (8.1% on `.cs`/`.razor` only; cap 35%) | 26.8% (32.3% on `.cs`/`.razor` only; cap 35%) |
| File count | 49 measured files (46 source + 3 test); 121 git-tracked files in `SuperHeroOps/` | 55 measured files (47 source + 8 test); 133 git-tracked files in `SuperHeroOps/` |
| Dependency count | 8 NuGet `PackageReference` entries across 6 `.csproj` files (7 unique packages) | 11 NuGet `PackageReference` entries across 7 `.csproj` files (8 unique packages; removed duplicate `Npgsql` in `T-011` and `coverlet.collector` in `T-014`; added `SuperHeroOps.Integration.Tests` with `bunit`, `Microsoft.AspNetCore.Mvc.Testing`, and `xunit` per `L-008`) |
| Deepest call chain (in-project) | 5 (`DeployCompare.OnParametersSetAsync` -> `ComputeAndPersistScoresAsync` -> `InterventionScoring.NormalizeRoster` -> `InterventionScoring.RawScore` -> `CrimeCategoryWeights.ByCategory`) | 5 (`DeployReports.GenerateReportsAsync` -> `DeploymentScores.EnsurePersistedAsync` -> `DeploymentScores.ComputeAsync` -> `InterventionScoring.NormalizeRoster` -> `InterventionScoring.RawScore`; `DeployCompare` chain reduced to 4 after `T-006`) |
| Deepest inheritance chain (in-project) | 2 (`MainLayout` -> `LayoutComponentBase` -> `ComponentBase`) | 2 (`MainLayout` -> `LayoutComponentBase` -> `ComponentBase`) |

## Requirement coverage

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | must | `CrimeTypeCategorizerTests.Categorize_MapsKnownPrimaryTypesToExpectedCategory` | PASS |
| R-002 | must | `CrimeTypeCategorizerTests.Categorize_ReturnsNullForUnmappedPrimaryTypes` | PASS |
| R-003 | must | `InterventionScoringTests.RawScore_R003_SumsConfiguredPowerstatsPerCategory` | PASS |
| R-004 | must | `InterventionScoringTests.NormalizeRoster_IsRelativeToRosterNotTheoreticalMax`, `NormalizeRoster_TiedHeroesBothScore100`, `NormalizeRoster_SingleHeroScores100`, `NormalizeRoster_AllZeroStatsAvoidsDivideByZero`, `NormalizeRoster_EmptyRosterReturnsEmpty` | PASS |
| R-005 | must | `InterventionScoringTests.ProjectedEffectPercent_IsLinearUpToCeiling` | PASS |
| R-006 | must | `HeroReportDisclaimerTests.AppendTo_AppendsDisclaimerAfterNarrative`, `AppendTo_HandlesEmptyNarrative` | PASS |
| R-007 | should | Not required at T1 depth (`should` item; hero ingestion CLI hardening remains in `SPEC.md <to_build>`) | N/A (T1) |
| R-008 | must | `IngestionAndConfigTests.R008_CrimeIngestion_ReloadsAtomicallyAndClearsStaleSyntheticRows`, `R008_CrimeIngestion_RollsBackTransactionOnBatchWriteFailure`, `R008_FetchWithRetryAsync_HandlesTransientJsonAnd4xxWithoutTrailingSleep` | PASS |
| R-009 | must | `IngestionAndConfigTests.R009_EnvFileLoader_PreservesShellEnvAndEnvExampleDocumentsAllVars` | PASS |
| R-010 | must | `IngestionAndConfigTests.R010_HeroSeedLoader_Seeds566HeroesIdempotently` | PASS |
| R-011 | must | `NeighborhoodAndHeroPagesTests.R011_Home_DisplaysAll77AreasAndTogglesSortOrder` | PASS |
| R-012 | must | `NeighborhoodAndHeroPagesTests.R012_NeighborhoodDetail_DisplaysBreakdownLinkAndNotFound` | PASS |
| R-013 | must | `NeighborhoodAndHeroPagesTests.R013_HeroRoster_SupportsAutocompleteSearchAndCrossPageChecklist` | PASS |
| R-014 | must | `NeighborhoodAndHeroPagesTests.R014_HeroSearchResults_HandlesBlankNoMatchAndDeploy` | PASS |
| R-015 | must | `NeighborhoodAndHeroPagesTests.R015_DeployDetails_Displays13BioFieldsAndNavigatesToCompare` | PASS |
| R-016 | must | `DeployAndShellTests.R016_DeployCompare_RendersBannerPersistsScoresOnceAndEnforcesUniqueIndex` | PASS |
| R-017 | must | `GeminiHeroReportServiceTests.R017_GeminiService_EnforcesTimeoutDisclaimerSanitizedLoggingAnd2xxJsonRetry`, `DeployAndShellTests.R017_DeployReports_CapsAt5RecallsCacheEnsuresScoresAndGeneratesOnClick` | PASS |
| R-018 | must | `GeminiHeroReportServiceTests.R018_GeminiService_ShortCircuitsWhenApiKeyUnset`, `DeployAndShellTests.R018_DeployReports_DisplaysMissingKeyErrorWithZeroGeminiCalls` | PASS |
| R-019 | should | Not required at T1 depth (`should` item; unreachable `<img>` branches removed in `T-004` leaving `.hero-avatar-placeholder` only) | N/A (T1) |
| R-020 | must | `DeployAndShellTests.R020_WebShell_RendersBannerDisclaimerNavWithoutAboutAndRoutesNotFound` | PASS |

## Trim results

| Finding | Outcome | Commit / Reason |
| --- | --- | --- |
| TT-001 | applied | `ee3dea3` (consolidated six `RawScore` `[Fact]` tests into one `[Theory]`) |
| TT-002 | applied | `ee3dea3` (dropped duplicate `NormalizeRoster_BestHeroInRosterScores100`) |
| TT-003 | applied | `ee3dea3` (folded `ProjectedEffectPercent_ClampsOutOfRangeInputs` into `IsLinearUpToCeiling`) |
| TT-004 | applied | `ee3dea3` (folded `Categorize_IsCaseInsensitive` into `MapsKnownPrimaryTypesToExpectedCategory`) |
| T-001 | applied | `6aa1585` (removed template About link and `.top-row` / `.top-row.auth` CSS) |
| T-002 | applied | `a6e1a29` (removed unused template CSS rules in `app.css`) |
| T-003 | applied | `a6e1a29` (removed leftover Phase 1b ad-hoc summary queries in `Ingestion.Crime/Program.cs`) |
| T-004 | applied | `8d8a1cd` (removed 3 unreachable `Hero.ImagePath` `<img>` branches) |
| T-005 | applied | `8d8a1cd` (inlined single-caller `ServiceCollectionExtensions` into `Web/Program.cs`) |
| T-006 | applied | `8d8a1cd` (inlined single-caller `CrimeCategoryWeights` into `InterventionScoring`) |
| T-007 | applied | `a6e1a29` (removed default ASP.NET template Development Mode prose in `Error.razor`) |
| T-008 | applied | `647412f` (removed dead template icon CSS in `NavMenu.razor.css`) |
| T-009 | applied | `647412f` (removed 5 unused `@using` directives in `_Imports.razor`) |
| T-010 | applied | `8d8a1cd` (fixed inaccurate JSONB/`ImagePath` comments and removed template restatements) |
| T-011 | applied | `647412f` (removed redundant direct `Npgsql` reference in `SuperHeroOps.Ingestion.Crime.csproj`) |
| T-012 | applied | `8d8a1cd` (removed single-value optional parameters in `HeroSeedLoader` and `SuperHeroOpsDbContextOptionsFactory`) |
| T-013 | applied | `51dfb2f` (removed dead `.sln` fallback checks in `EnvFileLoader` and `Ingestion.Heroes`) |
| T-014 | applied | `51dfb2f` (removed unused `coverlet.collector` package reference) |
| T-015 | applied | `51dfb2f` (removed unused `Error` property on `SuperheroApiResponse`) |
| TC-001 | applied | `70683ab` (split monolithic top-level script in `SuperHeroOps.Ingestion.Crime/Program.cs`) |
| TC-002 | applied | `dbf0ab5` (deferred from trim batch; resolved in Slice 2 via `DeploymentScores.ComputeAsync`/`UpsertAsync` extraction) |
| TC-003 | applied | `dbf0ab5` (deferred from trim batch; resolved in Slice 2 via `DeployReports.GenerateReportsAsync` and helper extraction) |
| TC-004 | applied | `70683ab` (split top-level script in `SuperHeroOps.Ingestion.Heroes/Program.cs`) |
| TC-005 | applied | `70683ab` (flattened nested ternary in `Home.razor` `SortIndicator`) |
| TC-006 | applied | `70683ab` (deduplicated `heroIds=` query-string builder into `DeploymentSelection.BuildHeroQuery`) |
| TC-007 | applied | `70683ab` (deduplicated `(CommunityArea, selectedHeroes)` loading into `DeploymentSelection.LoadAsync`) |

## Not touched, and why

- **Applied findings:** All 26 findings in `docs/trim/TRIM-REPORT.md` (`T-001`–`T-015`, `TT-001`–`TT-004`, `TC-001`–`TC-007`) were applied (0 unapplied code/test/clarity findings).
- **`U-001` (`CrimeIncident.Latitude` / `CrimeIncident.Longitude`):** Kept in schema and Socrata parsing for v2.0 per `SPEC.md` `DEC-8` and `DC-06` (`<invariants_to_preserve>`).
- **`U-002` (`Hero.ImagePath` DB column and `HeroSeedRecord.ImagePath`):** Kept as nullable column/field for v2.0 per `SPEC.md` `DEC-8` and `DC-07` (`<invariants_to_preserve>`).
- **`R-007` (`SuperHeroOps.Ingestion.Heroes` atomic temp-file swap & retry hardening):** `should` priority requirement outside T1 verification depth and omitted under the user's "Build the musts" instruction.
- **`docs/EngineeringLog.md` and historical drafts (`docs/HANDOFF.md`, `docs/SCHEMA.md`):** Frozen historical records per `SPEC.md` `DEC-3`.

## Open items

- **Open `PROPOSAL` entries:** None (`0` open `PROPOSAL` entries in `docs/ENGINEERING_LOG.md`).
- **Promotion candidates (from `TRIM-REPORT.md` Section 3):**
  - `Start New Analysis` terminal link (`DeployReports.razor`, kept per `SPEC.md` `DEC-2`, not explicitly named in `R-017`).
  - Zero-scoreable-categories empty state (`DeployCompare.razor`, deliberate UX edge case for `R-002`/`R-016`).
  - Upward repo-root resolution (`EnvFileLoader.cs`, `HeroSeedLoader.cs`, `Ingestion.Heroes/Program.cs`, worth documenting in `R-009`/`R-010`).
- **Remaining doc drift / `<to_build>` item:** `R-007` (`should` — atomic swap on `seed-data/heroes.json`, `JsonException`/4xx retry hardening, and `HeroSeedRecord` tests). All `must` doc-drift items (`R-008`, `R-009`, `R-016`, `R-017`, `README.md`) are resolved.
- **Unanswered `UNKNOWN` items:** `U-001` and `U-002` remain retained under `SPEC.md` `DEC-8`/`DC-06`/`DC-07` unless explicitly dropped in a future slice.
- **Transitive test-only NuGet warning:** `NU1903` on `Microsoft.Extensions.Validation 10.0.13` via `Microsoft.AspNetCore.Mvc.Testing` inside `SuperHeroOps.Integration.Tests` (0 warnings in all shipped and Core projects).

## Gate report

<gate_report stage="close_out" date="2026-12-13">
  <check n="1" result="pass">Full suite verified green at HEAD 44f23ae (38/38 Core tests + 16/16 Integration/bUnit tests = 54 passed, 0 failed, 0 skipped).</check>
  <check n="2" result="pass">All 18 active must R-IDs (R-001..R-006, R-008..R-018, R-020) are verified by passing observable-behavior tests matching T1 depth.</check>
  <check n="3" result="pass">Baseline (6551b40) and final (44f23ae) metrics measured identically, preserving exclusion rules for Migrations, bootstrap, bin, and obj.</check>
  <check n="4" result="pass">All 26 findings (T-001..T-015, TT-001..TT-004, TC-001..TC-007) have applied status, commit hashes, and CHANGE/SLICE entries L-001..L-010.</check>
  <check n="5" result="pass">All untouched items (U-001, U-002, R-007, historical docs) are recorded under Not touched, and why.</check>
  <check n="6" result="pass">Past log entries L-001..L-011 in docs/ENGINEERING_LOG.md remain unaltered; L-012 (SLICE) and L-013 (CLOSE) appended cleanly.</check>
  <check n="7" result="pass">README.md updated from verified HEAD 44f23ae (port 5434, transactional crime reload, Step 1-3 workflow, Integration tests) with non_goals/later sections removed.</check>
  <summary>Closed out SuperHeroOps SPEC.md v1.0 at Tier T1 on branch trim/2026-12-13 (HEAD 44f23ae). All 26 trim findings were applied (24 in trim commits, TC-002 and TC-003 in Slice 2), and Slices 1-3 implemented and tested all remaining active must requirements. Final suite passes 54/54 tests across Core and Integration/bUnit with a 26.8% overall test-to-implementation ratio (under B12's 35% cap). Retained U-001/U-002 schema columns for v2.0 per DEC-8 and left should item R-007 unhardened as approved.</summary>
</gate_report>
