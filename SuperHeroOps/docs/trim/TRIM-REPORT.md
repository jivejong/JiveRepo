Repo HEAD: 320cc829dbc0bf32bab30a8b3bada1f15c5482dc
Scope: full
Tier: T1 (SPEC.md:14, visibility=public; documented deviations DEC-2/4/5 bounded retries, DEC-10 repo-root .env loading)
SPEC version: 1.0
Log: present (docs/ENGINEERING_LOG.md, L-001..L-015; legacy narrative docs/EngineeringLog.md also present)
Lines: source 3930, tests 996, ratio 25.3%

> Line count basis: git-tracked `.cs`, `.razor`, `.css`, `.js` under `src/`, excluding generated EF `Migrations/`, vendored `wwwroot/lib/bootstrap/`, `bin/`, `obj/`. Same basis as `TRIM-REPORT-6551b40.md` and `BASELINE.md`. `.cs`/`.razor` only: source 3207.
> Tools (TR2): `git`, `grep`, `wc`, `.csproj` inspection. `vulture`, `knip`, `ts-prune`, `depcheck`, `rg` not installed; not installed per TR1. No build or test run (TR1); no coverage report exists.
> Documents used: `SPEC.md` v1.0, `README.md`, `docs/ENGINEERING_LOG.md`, `docs/CLOSE-OUT.md`, `docs/trim/BASELINE.md`, `docs/trim/TRIM-REPORT-6551b40.md` (renamed from the prior `TRIM-REPORT.md`), `docs/KICKOFF/SPEC.audit.md`, `.env.example`, `docker-compose.yml`, `.gitignore`, `SuperHeroOps.slnx`, 7 `.csproj`, git log for `SuperHeroOps/`. Absent: `DESIGN.md`, `PLAN.md`, `AGENTS.md`, `CHANGELOG`, ADRs. Skipped: `.env`, gitignored `docs/HANDOFF.md` / `docs/SCHEMA.md` (frozen per DEC-3).
> Finding IDs continue after the prior report (T-015, TT-004, TC-007, U-002).

## 1. Summary

- Tier used: T1.
- Pass 1 index: 20 active R-IDs (18 must, 2 should: R-007, R-019); 6 non_goals; 6 later; 10 data_contracts; 12 DEC decisions (all trace to R-IDs); 15 log entries, all Status active, Basis ACTUAL; 7 to_delete items (all 7 verified absent at HEAD); 25 invariants_to_preserve.
- Code units (pass 2): REQUIRED 41 (Core 9, Data 6 + migrations, Ingestion.Crime 3, Ingestion.Heroes 3, Web services 5, Web pages/components/layout 15); EVIDENCED 3 (`DeploymentCartPanel` and URL cart flow via L-015; autocomplete navigate via L-014; `public partial class Program` seam for the R-020 `WebApplicationFactory` test via L-008/L-012); SUSPECT 5 (T-016..T-020); UNKNOWN 3 (U-003..U-005).
- Test units: 32 test methods across 7 files. ACCEPTANCE 27; REDUNDANT 2 groups (TT-005, TT-006); tier-depth 1 (TT-007); ORPHAN 0; COUPLED 0.
- Clarity findings: 3 (TC-008..TC-010), all CL5 duplication that crossed the third occurrence after the L-014/L-015 UX changes.
- Estimated lines removable: code about 15, tests about 60. Clarity changes touch about 75 lines with a net reduction of about 30.
- Naming note (B11, no class fits): Core tests other than `RawScore_R003_*` and `GeminiService_ShortCircuitsWhenApiKeyUnset` (named R018, but it verifies the R-017 service clause) do not carry the R-ID they verify. Fold the renames into TT-005/TT-006 when executing.

## 2. Code findings

### T-019 Remove no-op appsettings.Development.json

Location: src/SuperHeroOps.Web/appsettings.Development.json:1-8
What: The Development override repeats the exact `Logging` block from `appsettings.json`, so it changes nothing in any environment.
Rule: B1, B7
Why suspect: `diff` of the two files shows the Development file is a subset of the base file with identical values; no R-ID, DEC, or log entry mentions environment-specific config; `grep -rn "Development.json"` across `src/` and docs finds no reference.
Created by: 50f3294 (Blazor template scaffold)
Blast radius: none; the base `appsettings.json` supplies the same values.
Risk: Low: identical values, so removal changes no logging behavior.
Action: delete
If wrongly removed: none (R-020 shell routing is unaffected)
Orphan tests: none
Lines: 8

### T-018 Drop redundant [Parameter] on query-bound HeroIds in deploy steps

Location: src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:78, DeployCompare.razor:97, DeployReports.razor:88
What: `HeroIds` carries both `[Parameter]` and `[SupplyParameterFromQuery]`, but nothing passes it as a component parameter.
Rule: B7, CL4
Why suspect: `grep -rn "<DeployDetails\|<DeployCompare\|<DeployReports" src/` finds no parent that renders these pages; `grep -rn "x.HeroIds" src/SuperHeroOps.Integration.Tests` finds no test that sets it (every test supplies heroIds through `NavigationManager.NavigateTo`); `HeroRoster.razor:193` and `HeroSearchResults.razor:132` bind the same query value with `[SupplyParameterFromQuery]` alone.
Created by: be89eaa (deploy pages), kept through dbf0ab5
Blast radius: the 3 deploy pages only; R015/R016/R017/R018 bUnit tests navigate by URL.
Risk: Low: the two hero pages already prove the query-only binding works on .NET 10.
Action: simplify
If wrongly removed: R-015, R-016, R-017 (heroIds would not bind, so the "no heroes selected" branch would show)
Orphan tests: none
Lines: 3

### T-016 Remove never-supplied CancellationToken from GenerateAsync

Location: src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:47,58,67,82,97,108
What: `GenerateAsync` takes `CancellationToken cancellationToken = default` and threads it through `CallModelAsync`, but no caller ever passes one.
Rule: B5
Why suspect: `grep -rn "GenerateAsync(" src/` finds 5 call sites (DeployReports.razor:209 and 4 in GeminiHeroReportServiceTests.cs); none pass a token. The 30 s `HttpClient.Timeout` (R-017) is the only cancellation in force.
Created by: dbf0ab5 (L-010)
Blast radius: GeminiHeroReportService only; callers keep compiling because the parameter is optional.
Risk: Low: `default` is the only value ever used today.
Action: simplify
If wrongly removed: none (R-017 timeout is set on the HttpClient, not the token)
Orphan tests: none
Lines: 2

### T-020 Remove duplicate json_object default in GeminiResponseFormat

Location: src/SuperHeroOps.Web/Services/GeminiChatModels.cs:26 and GeminiHeroReportService.cs:92
What: `GeminiResponseFormat.Type` defaults to `"json_object"` and its only construction site sets `Type = "json_object"` again.
Rule: B5
Why suspect: `grep -rn "GeminiResponseFormat" src/` finds one construction site (GeminiHeroReportService.cs:92); `"json_object"` is the only value DC-03 allows.
Created by: 8b3dfb1
Blast radius: one object initializer.
Risk: Low: the serialized request body stays the same.
Action: simplify (keep one of the two; drop the initializer at the call site)
If wrongly removed: R-017 / DC-03 (if both were removed, the model would not be asked for JSON)
Orphan tests: none
Lines: 1

### T-017 Drop unreachable IsValid re-check after CallModelAsync

Location: src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:70
What: `if (result.Report is null || !result.Report.IsValid())` re-validates a report that `CallModelAsync` only returns when `IsValid()` already passed (line 117 returns `new(null, true)` otherwise).
Rule: B4
Why suspect: every non-null `Report` path in `CallModelAsync` (lines 95-137) passes through the `parsed is null || !parsed.IsValid()` guard at 117 first; the internal invariant rules out the second clause.
Created by: dbf0ab5 (L-010)
Blast radius: one condition in GenerateAsync.
Risk: Low: no reachable input changes outcome.
Action: simplify (`if (result.Report is null)`)
If wrongly removed: R-017 (only if CallModelAsync later stops validating)
Orphan tests: none
Lines: 1

## 3. Promotion candidates

- Deployment cart Clear button (`DeploymentCartPanel.razor:10-15`, `HeroRoster.razor:300`, `HeroSearchResults.razor:183`): deliberate UX that R-013/R-014 do not name. The user confirmed it should stay (U-003, 2026-12-14): add it to R-013's statement through the requirements stage.
- Cart chip "×" remove control (`DeploymentCartPanel.razor:34-37`): R-013/R-014 name "Remove" controls in the table rows; the chip control is a second remove path that the SPEC does not list. Recommend naming it in R-013 rather than deleting it.

## 4. Doc drift

- SPEC.md R-007 (`to_build`) vs `src/SuperHeroOps.Ingestion.Heroes/Program.cs`: no temp-file and atomic swap (line 103 writes `heroes.json` in place); exits 0 even when `fetchErrors > 0` (line 49); no `JsonException` catch (line 139); retries 4xx (lines 130-137); sleeps after the final attempt (line 144); no `HeroSeedRecord` tests. This carries over from `TRIM-REPORT-6551b40.md` §4; CLOSE-OUT.md:86 records the user's deferral, but SPEC.md still lists R-007 under `to_build`. See U-005.
- SPEC.md DC-09: "upserted on explicit Generate/Regenerate". Code auto-generates uncached reports and has no button (`DeployReports.razor:157-173`; L-014, L-015).
- SPEC.md DC-10: reports route "(capped at 5 heroIds)". Code caps at 4 (`DeploymentSelection.cs:9`).
- SPEC.md DEC-2 and the `components` entry for DeployReports ("explicit per-hero Gemini report generation") still describe the Generate/Regenerate button and the max-5 cap that L-014/L-015 replaced.
- SPEC.md R-013, R-014 and R-017 statements were edited in place by d0a2cbb and 5ae5271. `version` stays 1.0 and `change_log` has no entry, so the edits are invisible to anyone reading the SPEC version.
- SPEC.md stale evidence refs: `ServiceCollectionExtensions.cs` (constraint at line 297, component at 335) and `CrimeCategoryWeights.cs` (R-003 evidence, component at 322) were deleted by T-005/T-006. R-002 cites `DeployCompare.razor:136-138` and DC-08 cites `DeployCompare.razor:ComputeAndPersistScoresAsync`; both pieces of logic now live in `Services/DeploymentScores.cs`.
- SPEC.md `assumptions_and_debt` line 306 says the README will describe "cached/explicit Step 3 reports"; README.md:19-21 now (correctly) describes automatic generation.
- `.env.example:12` says "(Phase 5+)", a stale phase reference with no meaning in the SPEC or the README.
- README.md: no drift found against code at HEAD.

## 5. Test findings

### TT-005 Collapse five NormalizeRoster facts into one R-004 table test

Location: src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:51-105
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one `[Theory]` with `MemberData` covering relative, tied, single, all-zero, and empty rosters; name it `NormalizeRoster_R004_*`; also drop the unused `ImagePath = "images/heroes/test.jpg"` in the `MakeHero` helper at line 20)
Lines: 22

### TT-006 Merge the two HeroReportDisclaimer tests into one R-006 theory

Location: src/SuperHeroOps.Core.Tests/HeroReportDisclaimerTests.cs:8-26
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (one `[Theory]` over non-empty, empty, whitespace, null asserting `EndsWith(Text)`, matching R-006's single criterion; name it `AppendTo_R006_*`)
Lines: 6

### TT-007 Retry-path test exceeds T1 depth for R-008

Location: src/SuperHeroOps.Integration.Tests/IngestionAndConfigTests.cs:98-127
Class: UNCLEAR (named R008, but no R-008 acceptance criterion covers retry; R-008's two criteria are the clean reload and the rollback)
Rule: T1 tier rule ("Test the acceptance criteria of Must items"; failure-mode tests are T2 depth)
Tied to: none
Action: drop, or keep and add a retry criterion to R-008 through the requirements stage (the DEC-5 tier deviation could justify one)
Lines: 30

## 6. Clarity findings

### TC-008 Build deploy-step URLs in one place

Location: src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:314-315, HeroSearchResults.razor:192-193, DeployDetails.razor:100-101, DeployCompare.razor:28,148, DeployReports.razor:27
Rule: CL5
What: `$"deploy/{AreaId}/{step}?{BuildHeroIdsQuery(...)}"` is assembled inline in 6 places, while `DeploymentSelection` already centralizes the hero-search and results URLs.
Serves: R-013, R-014, R-015, R-016, R-017
Action: deduplicate (add `DeploymentSelection.BuildDeployStepUrl(areaId, step, heroIds)`, and make the identical `GoToDeploy` methods in HeroRoster/HeroSearchResults call it)
Risk: Low: URL strings are asserted by the R013/R014/R015 bUnit tests.
Lines: 12

### TC-009 Share the per-area crime-type aggregation and arrest-rate formula

Location: src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor:73,91-96; DeployReports.razor:249-263; Services/DeploymentScores.cs:18-22; Home.razor:110; Services/CrimeSummary.cs:10
Rule: CL5
What: The `GroupBy(PrimaryType) → Count/Arrests` query for one area appears 3 times, and `TotalIncidents == 0 ? 0 : 100.0 * Arrests / TotalIncidents` appears 3 times.
Serves: R-011, R-012, R-016, R-017
Action: deduplicate (one area-breakdown query helper in `Services/`, and one arrest-rate function reused by Home, NeighborhoodDetail and CrimeSummary)
Risk: Medium: the query must stay translatable to SQL; R011/R012/R016/R017 tests cover the outputs.
Lines: 25

### TC-010 Extract the shared deploy-step guard markup

Location: src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:12-38, DeployCompare.razor:12-38, DeployReports.razor:12-37
Rule: CL5
What: The not-found, loading, no-heroes-selected and "Selection capped" branches are repeated verbatim across all three deploy steps.
Serves: R-015, R-016, R-017
Action: deduplicate (one `DeployStepGuard` component taking area, heroes, capped flag and `ChildContent`)
Risk: Medium: changes the render tree of three pages that bUnit tests assert on.
Lines: 40

### TC-011 Extract shared cart, matching, and hero table from the two hero pages

Location: src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:111-167,202-209,241-244,290-316,318-329; HeroSearchResults.razor:56-114,139-155,173-204
Rule: CL5 (by user decision 2026-12-14 on U-004; two copies only)
What: Cart state setup, `AddToCart`/`RemoveFromCart`/`ClearCart`/`GoToDeploy`, `Matches`/`Contains`, and the 11-column hero table with Add/Remove buttons are written twice.
Serves: R-013, R-014, R-019
Action: deduplicate (move `Matches` into `DeploymentSelection`, put the cart handling in a small shared class or base component, and extract a `HeroSelectionTable` component; resolves SPEC.md open question at line 424)
Risk: Medium: touches both selection pages that the R013/R014 bUnit tests drive through aria-label selectors, which must stay identical.
Lines: 80

## 7. Log entries that failed TR4, SPECULATIVE decisions, and the code each produced

- No entry fails TR4 outright: all 15 are active, ACTUAL, and every cited commit (ee3dea3, 6aa1585, a6e1a29, 647412f, 51dfb2f, 8d8a1cd, 70683ab, 96687b0, dbf0ab5, 44f23ae) exists in `git log`. No SPECULATIVE decisions.
- Status lines that are stale (L1 allows editing only these):
  - L-010 (explicit Generate/Regenerate button, max-5 cap): superseded in part by L-014 and L-015 but still `active`.
  - L-014 ("keeping ... an explicit Regenerate button"): superseded by L-015 but still `active`.
  - L-008 (`localhost:5433`): the port was superseded by L-011 but is still `active`.
- Type mismatch: L-014 and L-015 are typed CHANGE, but they rewrote the R-013/R-014/R-017 SPEC statements. Under the log standard a SPEC change is a scope change and needs a PLAN_CHANGE entry with a SPEC version bump. Code produced: `DeploymentCartPanel.razor`, cart flow in HeroRoster/HeroSearchResults, auto-generate in DeployReports (5ae5271, d0a2cbb). The user instruction justifies the code; the record is what is incomplete.
- L-014/L-015 Evidence says "User instruction on 2026-12-13" without a quote or a commit hash. It passes L4 as a dated instruction; adding d0a2cbb / 5ae5271 would make it checkable.

## 8. UNKNOWN items

User answers, 2026-12-14:
- U-003: keep the Clear button. Now a promotion candidate: add it to R-013 through the requirements stage.
- U-004: extract. Now TC-011.
- U-005: resolved 2026-12-14. The user chose to narrow R-007 to the write guard and move the rest to later (SPEC 1.1, L-016, L-017). Original finding, kept for the record: user believed R-007 was done. Re-checked at HEAD 320cc82: the last commit to touch `Ingestion.Heroes` is 70683ab (a readability split). `Program.cs` still writes in place (line 103), returns 0 regardless of `fetchErrors` (line 49), has no `JsonException` catch (line 139), retries 4xx (lines 130-137), and always delays after an attempt (line 144). No `HeroSeedRecord` tests exist. Still open: the user to confirm whether the work lives somewhere else (another branch or an unpushed change), or to choose between building it and moving it to `later`.

- U-003 Cart Clear button (`DeploymentCartPanel.razor:10-15`, `OnClear` parameter, `ClearCart` in HeroRoster.razor:300 and HeroSearchResults.razor:183, about 12 lines). No R-ID names it, L-015 does not mention it, and no test exercises it. Question: Did you ask for the Deployment Cart's "Clear" button? If yes, it should be added to R-013. If no, should it be deleted?
- U-004 Duplicated selection logic between HeroRoster.razor and HeroSearchResults.razor: cart state, `AddToCart`/`RemoveFromCart`/`ClearCart`/`GoToDeploy`, `Matches`/`Contains`, and the 11-column hero table (about 80 lines). There are 2 copies, so CL5 is not yet breached, but SPEC.md:424 leaves this as an open question. Question: Should the shared cart/match logic and the hero table be extracted now (into `DeploymentSelection` and a shared table component), or left duplicated and the SPEC open question closed as "leave"?
- U-005 R-007 status. Question: Should R-007 move from `to_build` to `later` (making the close-out deferral official), or stay in `to_build` for a future slice?

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-14">
  <check n="1" result="pass">All 5 code, 3 test and 3 clarity findings carry every field of their format; each Rule names B1/B4/B5/B7/B11, the T1 tier rule, CL4 or CL5.</check>
  <check n="2" result="pass">Every SUSPECT (T-016..T-020) cites the grep or diff that found no requirement and no other reference.</check>
  <check n="3" result="pass">REQUIRED units trace through R-IDs in SPEC components, SLICE entries L-009/L-010/L-012, or commits; none is REQUIRED only because it has tests.</check>
  <check n="4" result="na">No ORPHAN tests: no SUSPECT unit has a dedicated test.</check>
  <check n="5" result="pass">Ratio 25.3% (996/3930), under the 35% cap; tier depth checked (TT-007 is the only depth breach; R-007/R-019 should items have no tests); no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">Only docs/trim/ changed: TRIM-REPORT.md was renamed to TRIM-REPORT-6551b40.md and a new TRIM-REPORT.md was written.</check>
  <summary>Final check at HEAD 320cc82 (T1, SPEC 1.0). All 7 to_delete items are confirmed gone. 41 units are REQUIRED and 3 are EVIDENCED by L-014/L-015/L-012. 5 small SUSPECT items remain (about 15 lines): a no-op appsettings.Development.json, redundant [Parameter] attributes, an unused CancellationToken, a duplicate json_object default, and an unreachable IsValid re-check. Tests: 25.3% ratio, two B11 consolidations and one R-008 retry test that goes beyond T1 depth (about 60 lines). The UX changes pushed deploy-URL building, crime aggregation and deploy-step guards past the third occurrence (TC-008..TC-010). The main doc drift is SPEC.md, which still describes the max-5 cap and the Generate/Regenerate button, with no version bump for the R-013/R-014/R-017 edits; R-007 remains unbuilt in to_build. Left UNKNOWN: Clear button origin, whether to extract the HeroRoster/HeroSearchResults duplication, and where R-007 belongs.</summary>
</gate_report>

## 10. Execution status (2026-12-14, HEAD eed4ba1)

Added after the review so a fresh 05b-trim-execute session can resume from the files. Sections 1-9 are the review as written; this section records what happened next.

### Applied before the execute prompt was loaded

| Finding | Result | Commit | Log |
|---|---|---|---|
| T-016 | applied | cd95dfc | L-018 |
| T-017 | applied | cd95dfc | L-018 |
| T-018 | applied | cd95dfc | L-018 |
| T-019 | applied | cd95dfc | L-018 |
| T-020 | applied | cd95dfc | L-018 |
| TC-008 | applied | cd95dfc | L-020 |
| TT-005 | applied | cd95dfc | L-019 |
| TT-006 | applied | cd95dfc | L-019 |
| TC-011 | applied (user confirmed 2026-12-14) | 1b90361 | L-021 |
| TT-007 | applied as "keep and add an R-008 criterion", approved 2026-12-14 | 1b90361 | L-022, L-027 |

Out-of-stage work done on user instruction in the same commits: SPEC 1.1 and the R-007 write guard (cd95dfc; L-016, L-017), and SPEC 1.2 (1b90361; L-022). SPEC 1.1 and 1.2 resolved most of the section 4 doc drift and both promotion candidates in section 3.

### Deviations from the execute prompt (record in the close-out)

1. TE3: findings were bundled into two commits (cd95dfc, 1b90361) instead of one `trim: ID` commit each; the user asked for the single commit. History is not rewritten.
2. Role and TE2: the R-007 guard adds behavior, and SPEC 1.1/1.2 change requirements; both belong to the build and requirements stages and were done on user instruction.
3. TE1: TT-007 was applied before approval. Resolved: approved 2026-12-14 (L-027).
4. TE6: tests outside any finding were renamed (`Categorize_R001_*`, `Categorize_R002_*`, `R017_GeminiService_ShortCircuitsWhenApiKeyUnset`). They came from the naming note in section 1. Resolved: the user chose to keep them (L-027).
5. Phase 2.1: no characterization test was written before TC-011, whose Serves list includes R-019 (a should item with no test). This conflicts with the T1 rule that tests for should items are a finding. Resolved: the user accepted the gap (L-027).
6. Phase 2.6: L-018 to L-021 were written before their commits existed, so they cite no hash. L1 forbids editing them; the table above maps each to its commit.
7. Phase 0: work was done on `main`, not a `trim/` branch.
8. Phase 3: no batch report was sent for the applied set.

### Applied through the execute prompt (on `main`, by the user's choice)

| Finding | Result | Commit | Log |
|---|---|---|---|
| TC-009 | applied | eed4ba1 | L-026 |

### Not applied

| ID | Result | Reason |
|---|---|---|
| TC-010 | declined (not approved, 2026-12-14; L-027) | Repeated markup rather than logic, and extracting it changes the render tree of three tested pages. |

### Noticed (not findings; the first three are logged as PROPOSAL entries L-023 to L-025)

- L-023: `.env.example:12` still says "(Phase 5+)".
- L-024: SPEC evidence refs cite line numbers that drift (for example `HeroRoster.razor:72,146`); `File:Symbol` refs would not.
- L-025: build warning NU1903 for Microsoft.Extensions.Validation 10.0.13, pulled in by the floating `Microsoft.AspNetCore.Mvc.Testing 10.0.*` (and `bunit 2.*`) in the integration test project.
- L-028: the zero check on "% of area total" in `NeighborhoodDetail.razor` cannot trigger.
- No entry (no action proposed): L-008 (port 5433) and L-010/L-014 (Generate/Regenerate button) are only partly superseded by L-011 and L-015, so their Status lines stay `active`; the later entries carry the change.
