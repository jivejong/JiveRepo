# Close-out: SuperHeroOps

Date: 2026-12-14
SPEC version: 1.5
Tier: T1
Follow-up: 2026-12-15 — updated by Stage 6 (see Follow-up results)

This replaces the SPEC 1.0 close-out of 2026-12-13, which stays in git history.

## Baseline vs final

| Measure | Baseline (`6551b40`) | Final (`ccf912d`) |
| --- | --- | --- |
| Tests passed | 38 | 54 (38 Core + 16 Integration/bUnit) |
| Tests failed | 0 | 0 |
| Tests skipped | 0 | 0 |
| Test runtime (VSTest execution) | 0.65 s (Core only) | about 2 s (66 ms Core + 2 s Integration) |
| Solution build | Green: 6 projects, 0 warnings, 0 errors | Green: 7 projects, 0 warnings, 0 errors |
| Coverage | N/A (not collected) | N/A (not collected) |
| Source lines | 3589 (`.cs`/`.razor` only: 2871) | 3863 (`.cs`/`.razor` only: 3151) |
| Test lines | 232 | 1008 |
| Test-to-implementation ratio (cap 35%) | 6.5% (8.1% on `.cs`/`.razor`) | 26.1% (32.0% on .cs/.razor) |
| File count | 49 measured (46 source + 3 test); 121 git-tracked | 59 measured (51 source + 8 test); 139 git-tracked |
| Dependency count | 8 `PackageReference` entries, 7 unique, 6 `.csproj` | 12 `PackageReference` entries, 9 unique, 7 `.csproj` |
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
| R-009 | must | `Ingestion.R009_EnvFileLoader_PreservesShellEnvAndEnvExampleDocumentsAllVars` (also exercises upward resolution from `bin/Debug/net10.0/`) | PASS |
| R-010 | must | `Ingestion.R010_HeroSeedLoader_Seeds566HeroesIdempotently` (also exercises upward resolution from `bin/Debug/net10.0/`) | PASS |
| R-011 | must | `Pages.R011_Home_DisplaysAll77AreasAndTogglesSortOrder` | PASS |
| R-012 | must | `Pages.R012_NeighborhoodDetail_DisplaysBreakdownLinkAndNotFound` | PASS |
| R-013 | must | `Pages.R013_HeroRoster_SupportsAutocompleteSearchAndCrossPageChecklist` | PASS |
| R-014 | must | `Pages.R014_HeroSearchResults_HandlesBlankNoMatchAndDeploy` | PASS |
| R-015 | must | `Pages.R015_DeployDetails_Displays13BioFieldsAndNavigatesToCompare` | PASS |
| R-016 | must | `Deploy.R016_DeployCompare_RendersBannerPersistsScoresOnceAndEnforcesUniqueIndex` | PASS |
| R-017 | must | `Deploy.R017_DeployReports_CapsAt4DynamicGridAutoGeneratesAndRecallsCache`, `Gemini.R017_GeminiService_EnforcesTimeoutDisclaimerSanitizedLoggingAnd2xxJsonRetry`, `R017_GeminiService_ShortCircuitsWhenApiKeyUnset`, plus live browser walkthrough (`L-036`) | PASS |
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

## Follow-up results

| FU-ID | Outcome | Commit and note |
| --- | --- | --- |
| FU-001 | applied | `365ddd5` (`L-034`; already resolved by `5de7f7e` / `L-031`) |
| FU-002 | applied | `365ddd5` (`L-034`; already satisfied by `2132683` / `L-033`) |
| FU-003 | applied | `b63fa78` (`L-036`; live browser walkthrough on Austin with heroes 84 & 114) |
| FU-004 | applied | `365ddd5` (`L-035`; SPEC project count 6 -> 7) |
| FU-005 | applied | `365ddd5` (`L-035`; added `CrimeStats` to SPEC components) |
| FU-006 | applied | `365ddd5` (`L-035`; cleared `to_build` into `invariants_to_preserve`) |
| FU-007 | applied | `365ddd5` (`L-035`; `L-024` accepted, replaced 101 line-number refs) |
| FU-008 | applied | `365ddd5` (`L-035`; promoted `Start New Analysis` link into R-017; T1 assertion in `ccf912d`) |
| FU-009 | applied | `365ddd5` (`L-035`; promoted Step 2 empty state into R-016; T1 assertion in `ccf912d`) |
| FU-010 | applied | `365ddd5` (`L-035`; promoted upward repo-root resolution into R-009/R-010) |
| FU-011 | applied | `ccf912d` (`L-038`; `L-023` accepted, removed `(Phase 5+)` from `.env.example`) |
| FU-012 | applied | `ccf912d` (`L-038`; `L-028` accepted, removed unreachable zero check in `NeighborhoodDetail.razor`) |
| FU-013 | applied | `ccf912d` (`L-038`; completed R-011 sort-order assertions for all columns and directions) |
| FU-014 | applied | `ccf912d` (`L-038`; completed R-012 totals, arrest rate, and breakdown assertions) |
| FU-015 | applied | `ccf912d` (`L-038`; exercised Deployment Cart `Clear` button in R-013 test) |
| FU-016 | applied | `ccf912d` (`L-037`, `L-038`; `L-025` accepted, pinned `bunit` `2.15.2`, `Mvc.Testing` `10.0.16`, `Validation` `10.0.16`, clearing `NU1903`) |

## Open items

- **Open proposals:**
  - L-039: update `SPEC.md` `DC-01` evidence ref from `src/SuperHeroOps.Ingestion.Crime/Program.cs:BuildPageUrl` to `CrimeIngestion.cs:BuildPageUrl`.
- **Unanswered questions:** none.

## Gate report

<gate_report stage="close_out" date="2026-12-15">
  <check n="1" result="pass">54 passed, 0 failed, 0 skipped at HEAD ccf912d; 7-project build 0 warnings, 0 errors.</check>
  <check n="2" result="pass">All 18 must R-IDs (including Stage 6 promotions in R-009, R-010, R-016, R-017 and live R-017 walkthrough L-036) are verified at T1 depth. R-007 and R-019 are should items, outside T1 depth.</check>
  <check n="3" result="pass">Measures match HEAD ccf912d on the same source/test basis as Baseline (6551b40), keeping the original Baseline column intact.</check>
  <check n="4" result="pass">All 16 FU-001..FU-016 entries in FOLLOWUP-PLAN.md are recorded as applied in Follow-up results with commit hashes and engineering log entries L-034..L-038.</check>
  <check n="5" result="pass">Open items contains only the newly logged Stage 6 Noticed proposal L-039.</check>
  <check n="6" result="pass">git log -p on docs/ENGINEERING_LOG.md confirms only Status lines changed on past entries (L-023..L-025, L-028, L-030).</check>
  <check n="7" result="pass">README.md matches the verified codebase at HEAD ccf912d and documents no non_goals or later items.</check>

  <summary>Closed out Stage 6 follow-up for SPEC 1.5 at Tier T1 (HEAD ccf912d). Applied all 16 open items from FOLLOWUP-PLAN.md across commits 365ddd5, b63fa78, and ccf912d: closed satisfied drift/test items, reconciled SPEC.md to v1.5 with File:Symbol refs and three promoted behaviors, completed the R-017 live Gemini walkthrough, cleared NU1903 via pinned test packages, removed dead code/comments, and closed all partial T1 test gaps. Suite passes 54/54 with 0 build warnings and a 26.1% test ratio (32.0% on .cs/.razor). One new open proposal (L-039) remains.</summary>
</gate_report>
