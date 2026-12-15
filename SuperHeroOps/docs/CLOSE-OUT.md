# Close-out: SuperHeroOps

Date: 2026-12-14
SPEC version: 1.2
Tier: T1

This replaces the SPEC 1.0 close-out of 2026-12-13, which stays in git history.

## Baseline vs final

| Measure | Baseline (`6551b40`) | Final (`b707b59`) |
| --- | --- | --- |
| Tests passed | 38 | 54 (38 Core + 16 Integration/bUnit) |
| Tests failed | 0 | 0 |
| Tests skipped | 0 | 0 |
| Test runtime (VSTest execution) | 0.65 s (Core only) | about 1 s (47 ms Core + 1 s Integration) |
| Solution build | Green: 6 projects, 0 warnings, 0 errors | Green: 7 projects, 0 errors, 1 warning (`NU1903` in the integration test project) |
| Coverage | N/A (not collected) | N/A (not collected) |
| Source lines | 3589 (`.cs`/`.razor` only: 2871) | 3889 (`.cs`/`.razor` only: 3166) |
| Test lines | 232 | 954 |
| Test-to-implementation ratio (cap 35%) | 6.5% (8.1% on `.cs`/`.razor`) | 24.5% (30.1% on `.cs`/`.razor`) |
| File count | 49 measured (46 source + 3 test); 121 git-tracked | 59 measured (51 source + 8 test); 138 git-tracked |
| Dependency count | 8 `PackageReference` entries, 7 unique, 6 `.csproj` | 11 entries, 8 unique, 7 `.csproj` |
| Deepest call chain | 5 | 7 (`DeployReports.OnAfterRenderAsync` -> `GenerateUncachedReportsAsync` -> `GenerateSelectedReportsAsync` -> `DeploymentScores.EnsurePersistedAsync` -> `ComputeAsync` -> `InterventionScoring.NormalizeRoster` -> `RawScore`) |
| Deepest inheritance chain | 2 | 2 |

Source basis: git-tracked `.cs`, `.razor`, `.css` and `.js` under `src/`, excluding test projects, `Migrations/`, `wwwroot/lib/bootstrap/`, `bin/` and `obj/`. The growth since the baseline comes mostly from work done after it, including the integration tests and the deployment cart.

## Requirement coverage

Test class names are shortened: `Categorizer` = `CrimeTypeCategorizerTests`, `Scoring` = `InterventionScoringTests`, `Disclaimer` = `HeroReportDisclaimerTests`, `Ingestion` = `IngestionAndConfigTests`, `Pages` = `NeighborhoodAndHeroPagesTests`, `Deploy` = `DeployAndShellTests`, `Gemini` = `GeminiHeroReportServiceTests`.

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | must | `Categorizer.Categorize_R001_MapsKnownPrimaryTypesToExpectedCategory` | PASS |
| R-002 | must | `Categorizer.Categorize_R002_ReturnsNullForUnmappedPrimaryTypes` | PASS |
| R-003 | must | `Scoring.RawScore_R003_SumsConfiguredPowerstatsPerCategory` | PASS |
| R-004 | must | `Scoring.NormalizeRoster_R004_ScalesToRosterBest` | PASS |
| R-005 | must | `Scoring.ProjectedEffectPercent_R005_IsLinearUpToCeiling` | PASS |
| R-006 | must | `Disclaimer.AppendTo_R006_EndsEveryNarrativeWithDisclaimer` | PASS |
| R-007 | should | No test (outside T1 depth). The write guard is in `Ingestion.Heroes/Program.cs` and has not been run end to end. | N/A |
| R-008 | must | `Ingestion.R008_CrimeIngestion_ReloadsAtomicallyAndClearsStaleSyntheticRows`, `R008_CrimeIngestion_RollsBackTransactionOnBatchWriteFailure`, `R008_FetchWithRetryAsync_RetriesTransientAndMalformedJsonButNot4xx` | PASS |
| R-009 | must | `Ingestion.R009_EnvFileLoader_PreservesShellEnvAndEnvExampleDocumentsAllVars` | PASS |
| R-010 | must | `Ingestion.R010_HeroSeedLoader_Seeds566HeroesIdempotently` | PASS |
| R-011 | must | `Pages.R011_Home_DisplaysAll77AreasAndTogglesSortOrder` | PASS (partial: the Total Incidents header is not clicked, and ascending order is checked for Name only) |
| R-012 | must | `Pages.R012_NeighborhoodDetail_DisplaysBreakdownLinkAndNotFound` | PASS (partial: totals and arrest rate are not asserted) |
| R-013 | must | `Pages.R013_HeroRoster_SupportsAutocompleteSearchAndCrossPageChecklist` | PASS (partial: the cart's Clear action is not exercised) |
| R-014 | must | `Pages.R014_HeroSearchResults_HandlesBlankNoMatchAndDeploy` | PASS |
| R-015 | must | `Pages.R015_DeployDetails_Displays13BioFieldsAndNavigatesToCompare` | PASS (partial: one hero only; the 4-hero cap is not asserted on Step 1) |
| R-016 | must | `Deploy.R016_DeployCompare_RendersBannerPersistsScoresOnceAndEnforcesUniqueIndex` | PASS |
| R-017 | must | `Deploy.R017_DeployReports_CapsAt4DynamicGridAutoGeneratesAndRecallsCache`, `Gemini.R017_GeminiService_EnforcesTimeoutDisclaimerSanitizedLoggingAnd2xxJsonRetry`, `R017_GeminiService_ShortCircuitsWhenApiKeyUnset` | PASS (criteria 1 and 2; criterion 3, the live browser walkthrough, was not performed) |
| R-018 | must | `Deploy.R018_DeployReports_DisplaysMissingKeyErrorWithZeroGeminiCalls` | PASS |
| R-019 | should | No test (outside T1 depth; gap accepted by the user, L-027) | N/A |
| R-020 | must | `Deploy.R020_WebShell_RendersBannerDisclaimerNavWithoutAboutAndRoutesNotFound` | PASS |

## Trim results

| Finding | Outcome | Commit and note |
| --- | --- | --- |
| TT-001 | applied | `ee3dea3` |
| TT-002 | applied | `ee3dea3` |
| TT-003 | applied | `ee3dea3` |
| TT-004 | applied | `ee3dea3` |
| T-001 | applied | `6aa1585` |
| T-002 | applied | `a6e1a29` |
| T-003 | applied | `a6e1a29` |
| T-004 | applied | `8d8a1cd` |
| T-005 | applied | `8d8a1cd` |
| T-006 | applied | `8d8a1cd` |
| T-007 | applied | `a6e1a29` |
| T-008 | applied | `647412f` |
| T-009 | applied | `647412f` |
| T-010 | applied | `8d8a1cd` |
| T-011 | applied | `647412f` |
| T-012 | applied | `8d8a1cd` |
| T-013 | applied | `51dfb2f` |
| T-014 | applied | `51dfb2f` |
| T-015 | applied | `51dfb2f` |
| TC-001 | applied | `70683ab` |
| TC-002 | applied | `dbf0ab5` (in build Slice 2) |
| TC-003 | applied | `dbf0ab5` (in build Slice 2) |
| TC-004 | applied | `70683ab` |
| TC-005 | applied | `70683ab` |
| TC-006 | applied | `70683ab` |
| TC-007 | applied | `70683ab` |
| T-016 | applied | `cd95dfc` |
| T-017 | applied | `cd95dfc` |
| T-018 | applied | `cd95dfc` |
| T-019 | applied | `cd95dfc` |
| T-020 | applied | `cd95dfc` |
| TT-005 | applied | `cd95dfc` |
| TT-006 | applied | `cd95dfc` |
| TT-007 | applied | `1b90361` (test kept and R-008 given a retry criterion) |
| TC-008 | applied | `cd95dfc` |
| TC-009 | applied | `eed4ba1` |
| TC-010 | declined | Repeated markup rather than logic; extracting it changes the render tree of three tested pages |
| TC-011 | applied | `1b90361` |

### Deviations from the execute prompt (second round)

- Findings were bundled into `cd95dfc` and `1b90361` instead of one commit each, on user request.
- Behavior and requirements changed in the same commits on user instruction: the R-007 write guard, SPEC 1.1 and SPEC 1.2.
- TT-007 was applied before it was approved; approved afterwards (L-027).
- Core tests outside any finding were renamed; kept by the user (L-027).
- No characterization test preceded TC-011 for R-019; gap accepted (L-027).
- L-018 to L-021 cite no commit hash; `docs/trim/TRIM-REPORT.md` section 10 maps them.
- The work was done on `main`, and the first set of findings got no batch report until TC-009 was reported.
- TC-009's commit message says the R-011, R-012, R-016 and R-017 tests cover its behavior. They do not assert the neighborhood page's totals and arrest rate or the crime summary sent to Gemini; a temporary test run at close-out confirmed both and was then removed.

## Not touched, and why

- **Code findings:** all applied.
- **TC-010:** declined by the user (L-027).
- **U-001 (`CrimeIncident.Latitude`/`Longitude`) and U-002 (`Hero.ImagePath`):** kept for v2.0 per DEC-8, DC-06 and DC-07.
- **U-003 (cart Clear button):** kept; now named in R-013 (SPEC 1.2).
- **U-004 (shared selection logic):** extracted as TC-011.
- **U-005 (R-007):** narrowed to the write guard in SPEC 1.1; the atomic swap, retry hardening and `HeroSeedRecord` tests are in `later`.
- **Untraced code:** none found. `CrimeStats.cs` traces to R-011, R-012, R-016 and R-017 (L-026) but is not yet listed in SPEC components.
- **`docs/EngineeringLog.md`, `docs/HANDOFF.md`, `docs/SCHEMA.md`:** frozen historical records per DEC-3.

## Open items

- **Open proposals:**
  - L-023: remove "(Phase 5+)" from `.env.example`.
  - L-024: replace line-number evidence refs in SPEC.md with `File:Symbol` refs.
  - L-025: pin the integration test packages to clear `NU1903`.
  - L-028: remove the unreachable zero check on "% of area total".
- **Verification gaps:** the R-017 live browser walkthrough; the partial results marked in the coverage table.
- **Promotion candidates** (from the first report, still unnamed in requirements): the Start New Analysis link, the empty state for areas with no scoreable category, and upward repo-root resolution.
- **SPEC doc drift:**
  - DC-04 says `heroes.json` is replaced atomically; the code writes it in place, and the atomic swap is in `later` since 1.1.
  - DEC-4 still describes the atomic swap and retry hardening without noting the 1.1 change.
  - `to_build` still lists R-007, R-008, R-009, R-016 and R-017, which are built.
  - A constraint says 6 projects; there are 7.
  - `CrimeStats` is missing from components.
- **Unanswered questions:** none.

## Gate report

<gate_report stage="close_out" date="2026-12-14">
  <check n="1" result="pass">54 passed, 0 failed, 0 skipped at HEAD b707b59.</check>
  <check n="2" result="pass">All 18 must R-IDs have passing tests; partial criteria and the unperformed R-017 walkthrough are listed above. R-007 and R-019 are should items, outside T1 depth.</check>
  <check n="3" result="pass">Same source basis as BASELINE.md; all test projects are counted as test lines.</check>
  <check n="4" result="fixed">All 38 findings have a result. TT-007 had only a PLAN_CHANGE entry, so CHANGE entry L-029 was added; TC-002 and TC-003 are logged by SLICE entry L-010.</check>
  <check n="5" result="pass">No code finding is unapplied; TC-010 is listed under Not touched.</check>
  <check n="6" result="pass">git log -p on docs/ENGINEERING_LOG.md shows no removed line.</check>
  <check n="7" result="pass">README.md gained one sentence on the hero ingestion guard. It documents no later items; one existing sentence cites the excluded mental health data as design rationale and was kept.</check>

  <summary>Closed out SPEC 1.2 at Tier T1. 37 of 38 findings from two trim reports are applied and TC-010 was declined. The suite passes 54 of 54, and the test ratio is 24.5% against a 35% cap. Open: four proposals, a live Step 3 walkthrough, a few partly tested acceptance criteria, three promotion candidates and some SPEC drift.</summary>
</gate_report>
