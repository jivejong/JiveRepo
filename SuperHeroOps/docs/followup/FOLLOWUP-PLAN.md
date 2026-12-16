Repo HEAD: 23534628c1a544c4075d9d01dea4ec6cf47078b1
Tier: T1
SPEC version: 1.4
Open items: 16
Dispositions: hygiene 3, spec 7, doc 0, cleanup 6, small_fix 0, route_to_2a 0

## 1. Summary

- **Basis:** Verified at repo HEAD `2353462` (last `SuperHeroOps/` commit `2132683`, `SPEC.md` v1.4, Tier T1). `docs/CLOSE-OUT.md` was written at `SPEC.md` v1.2; two post-close-out commits (`5de7f7e`, `2132683`) already satisfied two listed items (`FU-001`, `FU-002`).
- **Counts by Type:** PROPOSAL 7 (`FU-007`, `FU-011`–`FU-016`), PROMOTE 3 (`FU-008`–`FU-010`), DOC_DRIFT 5 (`FU-001`, `FU-002`, `FU-004`–`FU-006`), QUESTION 1 (`FU-003`).
- **Counts by Disposition:** hygiene 3, spec 7, doc 0, cleanup 6, small_fix 0, route_to_2a 0.
- **Estimated total lines changed:** ~153 lines (`SPEC.md` ~129, `NeighborhoodAndHeroPagesTests.cs` ~20, `SuperHeroOps.Integration.Tests.csproj` ~2, `.env.example` 1, `NeighborhoodDetail.razor` 1). Adding ~20 test lines keeps the test-to-implementation ratio around ~25.5% (~31.3% `.cs`/`.razor`), below B12's 35% cap.
- **Expected SPEC version bump:** Yes (`1.4` -> `1.5`) if any `PROMOTE` item (`FU-008`, `FU-009`, `FU-010`) is approved, as each amends an active requirement statement and verification criterion. Non-normative SPEC drift/evidence fixes (`FU-004`–`FU-007`) require no separate bump and can share the v1.5 `<change_log>` entry if bundled.

## 2. Follow-up items

### FU-001 Close already-resolved DC-04 and DEC-4 atomic-swap drift note

Source: CLOSE-OUT.md:130 (DC-04, DEC-4, L-031)
Type: DOC_DRIFT
Disposition: hygiene
What: Close the `Fixed after close-out` note stating DC-04 and DEC-4 described an atomic swap of `heroes.json` that the code does not do.
Current state: Already satisfied at HEAD (`5de7f7e`, `SPEC.md` v1.3, `L-031`). `SPEC.md:245` (`DC-04`) now states `rewritten in place only on clean ingestion runs (R-007; the atomic swap is in later)` and `SPEC.md:374` (`DEC-4`) records the partial supersession matching `src/SuperHeroOps.Ingestion.Heroes/Program.cs:116` (`File.WriteAllTextAsync`).
Recommended action: close
Proposed SPEC change: none
Target files: none
Risk: Low: already resolved in `SPEC.md` v1.3; closing only removes the stale note from `docs/CLOSE-OUT.md`.
Lines: 0

### FU-002 Close already-satisfied R-015 Step 1 4-hero cap verification gap

Source: CLOSE-OUT.md:49,128 (R-015)
Type: DOC_DRIFT
Disposition: hygiene
What: Close the partial-coverage note stating R-015 tested one hero only and did not assert the 4-hero cap on Step 1.
Current state: Already satisfied at HEAD (`2132683`, `L-033`). `src/SuperHeroOps.Integration.Tests/NeighborhoodAndHeroPagesTests.cs:168-196` (`R015_DeployDetails_Displays13BioFieldsAndNavigatesToCompare`) now navigates with 5 `heroIds` and asserts 4 cards in `.hero-card-grid-4 .card`, in addition to asserting the 1-hero `.hero-card-grid-1` layout, all 13 bio fields, `"—"` placeholder, and navigation to Step 2.
Recommended action: close
Proposed SPEC change: none
Target files: none
Risk: Low: verification already exists in the test suite; closing updates `docs/CLOSE-OUT.md` only.
Lines: 0

### FU-003 Decide disposition of R-017 live browser walkthrough gap

Source: CLOSE-OUT.md:51,128 (R-017)
Type: QUESTION
Disposition: hygiene
What: Decide how to resolve the unperformed R-017 criterion 3 live browser walkthrough from Step 2 to Step 3.
Current state: Verified at HEAD: `SPEC.md:187` requires a live browser walkthrough from Step 2 to Step 3 verifying auto-generation, fractional columns, and status-banner transition; `src/SuperHeroOps.Integration.Tests/DeployAndShellTests.cs:86-160` verifies criteria 1 and 2 via bUnit with mocked HTTP, and no log entry records a live browser walkthrough on Gemini.
Recommended action: answer
Proposed SPEC change: none
Target files: none
Risk: Low: requires user direction only (run live walkthrough with Docker Postgres + `GEMINI_API_KEY`, accept bUnit coverage and close/defer, or amend R-017 criterion 3).
Lines: 0

### FU-004 Update SPEC.md project-count constraint from 6 to 7

Source: CLOSE-OUT.md:133 (SPEC.md:297)
Type: DOC_DRIFT
Disposition: spec
What: Fix the `SPEC.md` technical constraint that states 6 projects target .NET 10 when the solution has 7.
Current state: Verified at HEAD: `SPEC.md:297` reads `All 6 projects target .NET 10 (net10.0)...`, while `SuperHeroOps.slnx:3-9` lists 7 projects (`Core`, `Core.Tests`, `Data`, `Ingestion.Crime`, `Ingestion.Heroes`, `Integration.Tests`, `Web`), all targeting `net10.0` in their `.csproj` files (`SuperHeroOps.Integration.Tests` added in `L-012`).
Recommended action: fix doc
Proposed SPEC change: In `SPEC.md:297`, change `All 6 projects target .NET 10 (net10.0)` to `All 7 projects target .NET 10 (net10.0)`.
Target files: SPEC.md
Risk: Low: factual count update matching `SuperHeroOps.slnx`.
Lines: 1

### FU-005 Add CrimeStats to SPEC.md components inventory

Source: CLOSE-OUT.md:134 (SPEC.md:320-369, L-026)
Type: DOC_DRIFT
Disposition: spec
What: Record `CrimeStats` (`src/SuperHeroOps.Web/Services/CrimeStats.cs`) in `SPEC.md` `<components>`.
Current state: Verified at HEAD: `src/SuperHeroOps.Web/Services/CrimeStats.cs:6-21` exists (extracted in TC-009 / `L-026`, commit `eed4ba1`) and provides `LoadTypeTotalsAsync` and `ArrestRatePercent` for `Home`, `NeighborhoodDetail`, `DeploymentScores`, `DeployReports`, and `CrimeSummary`, but `SPEC.md:320-369` omits it.
Recommended action: fix doc
Proposed SPEC change: In `SPEC.md` `<components>` after `DeploymentScores` (`SPEC.md:358`), add `<component class="required" requirement="R-011, R-012, R-016, R-017" ref="src/SuperHeroOps.Web/Services/CrimeStats.cs:CrimeStats">Shared per-area crime-type totals query (sorted by count descending) and arrest-rate percentage helper.<evidence>Used by Home, NeighborhoodDetail, DeploymentScores, DeployReports, and CrimeSummary (L-026).</evidence></component>`.
Target files: SPEC.md
Risk: Low: component inventory update only; no behavior or requirement changes.
Lines: 1

### FU-006 Move built requirements out of SPEC.md to_build into invariants_to_preserve

Source: CLOSE-OUT.md:132 (SPEC.md:385-391)
Type: DOC_DRIFT
Disposition: spec
What: Clear `R-007`, `R-008`, `R-009`, `R-016`, and `R-017` from `SPEC.md` `<to_build>` now that all five are built.
Current state: Verified at HEAD: `SPEC.md:385-391` still lists `<ref id="R-007"/>`, `<ref id="R-008"/>`, `<ref id="R-009"/>`, `<ref id="R-016"/>`, and `<ref id="R-017"/>` under `<to_build>`, even though all five are implemented (`L-009`, `L-010`, `L-017`) and verified (`L-012`, `L-030`).
Recommended action: fix doc
Proposed SPEC change: In `SPEC.md:385-427`, replace `<to_build>...</to_build>` with `<to_build/>` and add `<ref id="R-007"/>`, `<ref id="R-008"/>`, `<ref id="R-009"/>`, `<ref id="R-016"/>`, and `<ref id="R-017"/>` into `<invariants_to_preserve>` in R-ID order.
Target files: SPEC.md
Risk: Low: execution directive cleanup matching shipped state.
Lines: 10

### FU-007 Replace line-number evidence refs in SPEC.md with File:Symbol refs (L-024)

Source: CLOSE-OUT.md:125 (L-024)
Type: PROPOSAL
Disposition: spec
What: Replace line-number `ref="File:line..."` pointers in `SPEC.md` with `File:Symbol` (or file-level) references so edits stop drifting them.
Current state: Verified at HEAD: `docs/ENGINEERING_LOG.md:285-295` (`Status: open`). `SPEC.md` contains 101 `ref="...:\d"` line-number references; for example `SPEC.md:211-212` (`R-019`) still cites `HeroRoster.razor:72,146` and `HeroSearchResults.razor:89` even though TC-011 moved the table placeholder to `HeroSelectionTable.razor` and `L-033` shifted `HeroRoster.razor` lines.
Recommended action: fix doc
Proposed SPEC change: Rewrite all 101 `ref="File:line..."` attributes in `SPEC.md` to `File:Symbol` (for C# types/members) or file/section refs (for `.razor`, `.md`, `.csproj`, `.env.example`, `docker-compose.yml`, `.gitignore`), updating `R-019` evidence to cite `HeroRoster.razor`, `HeroSelectionTable.razor`, `DeploymentCartPanel.razor`, and `DeployDetails.razor`.
Target files: SPEC.md
Risk: Low: non-normative evidence metadata only; no requirements or code change.
Lines: 101

### FU-008 Promote Step 3 Start New Analysis link into SPEC.md R-017

Source: CLOSE-OUT.md:129 (TRIM-REPORT-6551b40.md:238, DEC-2)
Type: PROMOTE
Disposition: spec
What: Promote the Step 3 `Start New Analysis` link (`href="/"`) kept by DEC-2 into `SPEC.md` `R-017`.
Current state: Verified at HEAD: `src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:79-81` renders `<a class="btn btn-primary" href="/">Start New Analysis</a>`, and `SPEC.md:372` (`DEC-2`) explicitly keeps it, but `SPEC.md:181-193` (`R-017`) omits it from `<statement>` and `<verification>`.
Recommended action: promote to SPEC
Proposed SPEC change: Bump `SPEC.md` version `1.4` -> `1.5` (shared with approved `PROMOTE` items) and amend `R-017` (`SPEC.md:183-188`): append to `<statement>` `, and render a "Start New Analysis" link to / at the bottom of the page.`; add `<criterion>Given a valid area and one or more selected heroes on /deploy/{AreaId}/reports, when rendered, then a "Start New Analysis" link pointing to / is displayed.</criterion>`; record the change in `<change_log>`.
Target files: SPEC.md
Risk: Low: documents existing DEC-2 behavior; adding a criterion to `must` R-017 implies a 1-line link assertion in `DeployAndShellTests.cs` to maintain full T1 coverage.
Lines: 4

### FU-009 Promote Step 2 zero-scoreable-categories empty state into SPEC.md R-016

Source: CLOSE-OUT.md:129 (TRIM-REPORT-6551b40.md:239)
Type: PROMOTE
Disposition: spec
What: Promote the Step 2 empty-state message for areas with no scoreable crime categories into `SPEC.md` `R-016`.
Current state: Verified at HEAD: `src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:48-55` renders `"No scoreable crime categories in @area.Name's real 90-day data window..."` instead of an empty comparison table when `categoriesPresent.Count == 0` (and `OnAfterRenderAsync:135` writes zero `InterventionScore` rows). `SPEC.md:170-180` (`R-016`) does not state this behavior.
Recommended action: promote to SPEC
Proposed SPEC change: Bump `SPEC.md` version `1.4` -> `1.5` (shared) and amend `R-016` (`SPEC.md:172-175`): append to `<statement>` `When the area has zero incidents in any scoreable crime category, display an explicit "No scoreable crime categories" notice instead of an empty table and persist zero InterventionScore rows.`; add `<criterion>Given a community area whose 90-day incidents fall only in unmapped crime types (or zero incidents), when /deploy/{AreaId}/compare?heroIds=... loads, then the synthetic banner and "No scoreable crime categories" notice render with no comparison table and zero InterventionScore rows persisted.</criterion>`; record the change in `<change_log>`.
Target files: SPEC.md
Risk: Low: documents existing `R-002`/`R-016` edge-case UI; adding a criterion to `must` R-016 implies adding a zero-scoreable-category case to `R016_DeployCompare_*` in `DeployAndShellTests.cs` for full T1 coverage.
Lines: 4

### FU-010 Promote upward repo-root resolution into SPEC.md R-009 and R-010

Source: CLOSE-OUT.md:129 (TRIM-REPORT-6551b40.md:240)
Type: PROMOTE
Disposition: spec
What: Promote upward directory discovery from `AppContext.BaseDirectory` for `.env` and `seed-data/heroes.json` into `SPEC.md` `R-009` and `R-010`.
Current state: Verified at HEAD: `src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:51-61` and `src/SuperHeroOps.Ingestion.Heroes/Program.cs:165-176` walk upward from `AppContext.BaseDirectory` to `SuperHeroOps.slnx`, and `src/SuperHeroOps.Data/HeroSeedLoader.cs:13-29` walks upward from `AppContext.BaseDirectory` to `seed-data/heroes.json`. `SPEC.md` `R-009` (`line 105`) and `R-010` (`line 117`) do not mention working-directory-independent upward resolution.
Recommended action: promote to SPEC
Proposed SPEC change: Bump `SPEC.md` version `1.4` -> `1.5` (shared) and amend `R-009` (`SPEC.md:105-109`) and `R-010` (`SPEC.md:117-120`): in `R-009` `<statement>`, specify resolving the repo root by walking upward from `AppContext.BaseDirectory` to `SuperHeroOps.slnx` (returning silently if absent) and add `<criterion>Given an entry point launched from a working directory outside the repo root, when EnvFileLoader.LoadFromRepoRootIfPresent runs, then it resolves .env upward from AppContext.BaseDirectory via SuperHeroOps.slnx rather than the current working directory.</criterion>`; in `R-010` `<statement>`, specify locating `seed-data/heroes.json` by walking upward from `AppContext.BaseDirectory` (throwing if not found) and add `<criterion>Given an empty PostgreSQL database and a working directory outside the repo root, when HeroSeedLoader.LoadIfEmptyAsync runs, then it locates seed-data/heroes.json upward from AppContext.BaseDirectory and seeds all 566 heroes.</criterion>`; record the change in `<change_log>`.
Target files: SPEC.md
Risk: Low: documents existing startup resolution behavior already exercised when tests run from `bin/Debug/net10.0/`.
Lines: 8

### FU-011 Remove stale "(Phase 5+)" comment from .env.example (L-023)

Source: CLOSE-OUT.md:124 (L-023)
Type: PROPOSAL
Disposition: cleanup
What: Delete the stale `(Phase 5+)` phrase from the `GEMINI_API_KEY` comment in `.env.example`.
Current state: Verified at HEAD: `docs/ENGINEERING_LOG.md:273-283` (`Status: open`). `.env.example:11` still reads `# Required for Gemini report generation in SuperHeroOps.Web (Phase 5+).` (line 12 is `GEMINI_API_KEY=`).
Recommended action: cleanup
Proposed SPEC change: none
Target files: .env.example
Risk: Low: comment-only edit; preserves all variable names checked by `R009_EnvFileLoader_PreservesShellEnvAndEnvExampleDocumentsAllVars`.
Lines: 1

### FU-012 Remove unreachable totalIncidents == 0 check in NeighborhoodDetail.razor (L-028)

Source: CLOSE-OUT.md:127 (L-028)
Type: PROPOSAL
Disposition: cleanup
What: Remove the unreachable `totalIncidents == 0 ? 0 :` guard inside the crime-type breakdown projection in `NeighborhoodDetail.razor`.
Current state: Verified at HEAD: `docs/ENGINEERING_LOG.md:333-343` (`Status: open`). `src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor:97-103` runs `grouped.Select(...)` over SQL `GROUP BY` results from `CrimeStats.LoadTypeTotalsAsync`, where every group has `Count >= 1`, so `totalIncidents > 0` whenever the lambda runs (B4).
Recommended action: cleanup
Proposed SPEC change: none
Target files: src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor
Risk: Low: SQL `GROUP BY` guarantees `Count >= 1` for every projected row, so removing the ternary changes no observable behavior.
Lines: 1

### FU-013 Complete R-011 Home sort-order assertions for all columns and directions

Source: CLOSE-OUT.md:45,128 (R-011)
Type: PROPOSAL
Disposition: cleanup
What: Extend `R011_Home_DisplaysAll77AreasAndTogglesSortOrder` to click the Total Incidents header and assert ascending/descending toggles across Name, Total Incidents, Arrests, and Arrest Rate.
Current state: Verified at HEAD: `src/SuperHeroOps.Integration.Tests/NeighborhoodAndHeroPagesTests.cs:13-43` never clicks `thead th[1]` (Total Incidents) and only asserts descending-then-ascending toggle on `thead th[0]` (Name), leaving Total Incidents, Arrests, and Arrest Rate ascending toggles unasserted against `SPEC.md:129`.
Recommended action: cleanup
Proposed SPEC change: none
Target files: src/SuperHeroOps.Integration.Tests/NeighborhoodAndHeroPagesTests.cs
Risk: Low: test-only observable assertions inside the existing R-011 test method (B10/B11/B12 compliant; no production code change).
Lines: 8

### FU-014 Complete R-012 NeighborhoodDetail assertions for totals and arrest rate

Source: CLOSE-OUT.md:46,128 (R-012)
Type: PROPOSAL
Disposition: cleanup
What: Extend `R012_NeighborhoodDetail_DisplaysBreakdownLinkAndNotFound` to assert area total incidents (`3`), arrests (`1`), arrest rate (`33.3%`), and both breakdown rows (`THEFT` count 2, `BATTERY` count 1).
Current state: Verified at HEAD: `src/SuperHeroOps.Integration.Tests/NeighborhoodAndHeroPagesTests.cs:46-70` asserts area name, `href="heroes/56"`, 2 rows, and `THEFT`, without asserting the rendered totals, arrest rate, or breakdown counts required by `SPEC.md:136-138`.
Recommended action: cleanup
Proposed SPEC change: none
Target files: src/SuperHeroOps.Integration.Tests/NeighborhoodAndHeroPagesTests.cs
Risk: Low: test-only observable assertions inside the existing R-012 test method (B10/B11/B12 compliant; no production code change).
Lines: 6

### FU-015 Exercise Deployment Cart Clear action in R-013 HeroRoster test

Source: CLOSE-OUT.md:47,128 (R-013)
Type: PROPOSAL
Disposition: cleanup
What: Extend `R013_HeroRoster_SupportsAutocompleteSearchAndCrossPageChecklist` to click the Deployment Cart `Clear` button and assert the cart empties to `(0 / 4)`.
Current state: Verified at HEAD: `src/SuperHeroOps.Integration.Tests/NeighborhoodAndHeroPagesTests.cs:73-123` exercises per-hero remove (`button[aria-label='Remove Hero 01']`) but never clicks the `Clear` button (`src/SuperHeroOps.Web/Components/DeploymentCartPanel.razor:10-12`) required by `SPEC.md:145`.
Recommended action: cleanup
Proposed SPEC change: none
Target files: src/SuperHeroOps.Integration.Tests/NeighborhoodAndHeroPagesTests.cs
Risk: Low: test-only observable assertion inside the existing R-013 test method (B10/B11/B12 compliant; no production code change).
Lines: 6

### FU-016 Pin integration test packages to clear NU1903 warning (L-025)

Source: CLOSE-OUT.md:126 (L-025)
Type: PROPOSAL
Disposition: cleanup
What: Replace floating package versions `bunit 2.*` and `Microsoft.AspNetCore.Mvc.Testing 10.0.*` with exact versions that clear the `NU1903` advisory (`GHSA-rqwp-67g9-2w53` on `Microsoft.Extensions.Validation 10.0.13`).
Current state: Verified at HEAD: `docs/ENGINEERING_LOG.md:297-307` (`Status: open`). `src/SuperHeroOps.Integration.Tests/SuperHeroOps.Integration.Tests.csproj:11-12` still uses `bunit` `2.*` and `Microsoft.AspNetCore.Mvc.Testing` `10.0.*`; `docs/CLOSE-OUT.md:17` reports 1 build warning (`NU1903`) in the integration test project.
Recommended action: cleanup
Proposed SPEC change: none
Target files: src/SuperHeroOps.Integration.Tests/SuperHeroOps.Integration.Tests.csproj
Risk: Medium: exact patched versions depend on NuGet availability at execute time; if the latest `Microsoft.AspNetCore.Mvc.Testing` still depends on vulnerable `Microsoft.Extensions.Validation`, clearing `NU1903` requires either an explicit transitive `PackageReference` override (B8) or deferral.
Lines: 2

## 3. Out-of-scope note

Trim findings (`T-xxx`, `TT-xxx`, `TC-xxx`) and trim `UNKNOWN` items (`U-xxx`) are out of scope for Stage 6 and were excluded (run `05a`/`05b` for trimming).

## 4. Questions for the user

1. **FU-003 (R-017 live browser walkthrough):** Should we (a) run the live browser walkthrough against local Docker Postgres and a live `GEMINI_API_KEY` during execute to satisfy R-017 criterion 3, (b) accept bUnit criteria 1–2 as sufficient and close/defer criterion 3, or (c) amend `SPEC.md` R-017 to drop the manual browser-walkthrough criterion?
   - User answer (2026-12-15): (a) run the live browser walkthrough against local Docker Postgres and a live `GEMINI_API_KEY` during execute to satisfy R-017 criterion 3.
2. **FU-016 (L-025 NU1903 package pins):** If pinning `bunit` and `Microsoft.AspNetCore.Mvc.Testing` to their latest exact versions still leaves `NU1903` on transitive `Microsoft.Extensions.Validation`, do you approve adding an explicit patched `PackageReference` for `Microsoft.Extensions.Validation` in `SuperHeroOps.Integration.Tests.csproj` (B8), or should `FU-016` pin only the two direct packages and defer `NU1903`?
   - User answer (2026-12-15): approved adding an explicit patched `PackageReference` for `Microsoft.Extensions.Validation` in `SuperHeroOps.Integration.Tests.csproj` (B8) if pinning `bunit` and `Microsoft.AspNetCore.Mvc.Testing` alone does not clear `NU1903`.

User approvals recorded (2026-12-15): all items (`FU-001`..`FU-016`) approved, including Medium-risk `FU-016` (`NU1903`).

## 5. Gate report

<gate_report stage="followup_review" date="2026-12-15">
  <check n="1" result="pass">All 16 open items in docs/CLOSE-OUT.md (4 proposals, 5 verification gaps, 3 promotions, 1 fixed-after-close-out note, 3 SPEC drift items) appear as FU-001..FU-016; zero trim findings pulled in.</check>
  <check n="2" result="pass">Every FU-001..FU-016 entry includes all 10 required fields and cites verified Current state at HEAD 2353462 (SuperHeroOps HEAD 2132683), flagging FU-001 and FU-002 as already satisfied.</check>
  <check n="3" result="pass">All 3 PROMOTE items (FU-008..FU-010) include exact SPEC.md statement edits and T1 Given/When/Then verification criteria (0 small_fix items).</check>
  <check n="4" result="na">No behavioral proposals among open items (0 small_fix, 0 route_to_2a).</check>
  <check n="5" result="pass">Both decision-blocked items (FU-003, FU-016) are listed with exact questions in Section 4.</check>
  <check n="6" result="pass">git status shows only SuperHeroOps/docs/followup/FOLLOWUP-PLAN.md added.</check>
  <summary>Triaged 16 open items from SuperHeroOps/docs/CLOSE-OUT.md at HEAD 2353462 (SPEC 1.4, Tier T1): 3 hygiene (2 already satisfied post-close-out: FU-001 DC-04/DEC-4, FU-002 R-015 Step 1 cap; 1 decision question: FU-003 R-017 live walkthrough), 7 spec (3 drift fixes FU-004..FU-006, L-024 File:Symbol ref rewrite FU-007, 3 promotions FU-008..FU-010), 0 doc, 6 cleanup (L-023, L-028, R-011/R-012/R-013 partial test assertions, L-025 NU1903 package pins), 0 small_fix, and 0 route_to_2a. User answers are needed for FU-003 and FU-016 before executing them.</summary>
</gate_report>
