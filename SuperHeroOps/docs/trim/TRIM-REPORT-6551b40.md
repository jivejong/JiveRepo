Repo HEAD: 6551b40e40b46a832ef75c558328df56db6342c2
Scope: full
Tier: T1 (SPEC.md:14, visibility=public; documented deviations for bounded external retries and repo-root .env loading)
SPEC version: 1.0
Log: present (docs/EngineeringLog.md, narrative format; standard docs/ENGINEERING_LOG.md absent)
Lines: source 3589, tests 232, ratio 6.5%

> Line count basis: `.cs`, `.razor`, `.css`, and `.js` files under `src/` excluding generated EF `Migrations/`, vendored `wwwroot/lib/bootstrap/`, `bin/`, and `obj/`. Counting `.cs` and `.razor` only: source 2871, tests 232, ratio 8.1% (well under B12's 35% cap).
> Tools used (TR2): PowerShell `Select-String`, `git`, and `.csproj` inspection. `vulture`, `knip`, `ts-prune`, `depcheck`, and `rg` are not installed (not installed per TR1/TR2). No builds or tests were run (TR1).

## 1. Summary

- **Tier used:** T1 (`SPEC.md:14`)
- **Documents found and used:** `SPEC.md` (v1.0), `README.md`, `docs/EngineeringLog.md`, `docs/KICKOFF/SPEC.audit.md`, `SuperHeroOps.slnx`, `docker-compose.yml`, `.gitignore`, `.env.example`, 6 `.csproj` manifests, git history (`SuperHeroOps/`). Frozen gitignored drafts (`docs/HANDOFF.md`, `docs/SCHEMA.md`) noted as historical per `SPEC.md` DEC-3. `.env` skipped. Absent: `DESIGN.md`, `PLAN.md`, `docs/ENGINEERING_LOG.md`, `AGENTS.md`, `CHANGELOG`, ADRs, coverage reports, prior `docs/trim/TRIM-REPORT.md`.
- **Classification counts (code units):**
  - `REQUIRED`: 38 units (Core domain/scoring/disclaimer, Data DbContext/areas/seed/env/migrations, Ingestion.Crime core, Ingestion.Heroes core, Web pages/layout/Gemini service, `.gitignore`, `docker-compose.yml`, `.env.example`, required NuGet packages)
  - `EVIDENCED`: 0 standalone units (all deliberate retained behaviors either trace directly to active `R-001`–`R-020` or are flagged under `UNKNOWN` where `DEC-8` conflicts with `<later>`)
  - `SUSPECT`: 15 code findings (`T-001`–`T-015`, covering all 7 `SPEC.md` `to_delete` items plus 8 newly found bloat/dead-code items)
  - `UNKNOWN`: 2 items (`U-001`, `U-002` — v2.0 schema columns `CrimeIncident.Latitude`/`Longitude` and `Hero.ImagePath`)
- **Test findings:** 4 (`TT-001`–`TT-004`, all `REDUNDANT` under B11; 0 `ORPHAN`, 0 `COUPLED`, 0 `UNCLEAR`)
- **Clarity findings (on REQUIRED code):** 7 (`TC-001`–`TC-007`)
- **Estimated lines removable:** ~252 lines total (~198 source/CSS/config lines across `T-001`–`T-015` + ~54 test lines across `TT-001`–`TT-004`)

## 2. Code findings

### T-001 Remove leftover Blazor template About link and scoped `.top-row` / `.top-row.auth` CSS

Location: src/SuperHeroOps.Web/Components/Layout/MainLayout.razor:28-30; src/SuperHeroOps.Web/Components/Layout/MainLayout.razor.css:61-83,99-105,120-135
What: Leftover ASP.NET template `<div class="top-row px-4">` linking to `learn.microsoft.com/aspnet/core/` and its scoped `.top-row` / `.top-row.auth` CSS rules (both marked `to_delete` in `SPEC.md` DEC-8).
Rule: B1, B7
Why suspect: `SPEC.md:391-392` lists both items in `<to_delete>`; `Select-String` across `src/` shows `learn.microsoft.com` only at `MainLayout.razor:29`, `.top-row.auth` only at `MainLayout.razor.css:126`, and `top-row` in `MainLayout.razor` only at line 28 (`NavMenu.razor:1` uses its own scoped `NavMenu.razor.css`).
Created by: 50f3294
Blast radius: `MainLayout.razor` layout header only; zero tests or other components reference it.
Risk: Low: removing the template row and its scoped rules leaves `article` padding intact once line 132 keeps `article`.
Action: delete
If wrongly removed: none (R-020 explicitly requires removing the template About link).
Orphan tests: none
Lines: 44

### T-002 Remove unused Blazor template CSS rules in `app.css`

Location: src/SuperHeroOps.Web/wwwroot/app.css:27-60
What: Unused default Blazor template styling for `.valid.modified`, `.invalid`, `.validation-message`, `.blazor-error-boundary`, `.darker-border-checkbox`, and `.form-floating`.
Rule: B1, B7
Why suspect: `Select-String` across `src/SuperHeroOps.Web/**/*.razor` returns 0 matches for `EditForm`, `ValidationMessage`, `ErrorBoundary`, `validation-message`, `blazor-error-boundary`, `darker-border-checkbox`, and `form-floating`; no R-ID calls for Blazor forms validation or error boundaries.
Created by: 50f3294
Blast radius: `wwwroot/app.css` only; no Razor component uses any of these classes.
Risk: Low: zero DOM elements match any of these selectors.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 34

### T-003 Remove leftover Phase 1b ad-hoc summary queries from crime ingestion CLI

Location: src/SuperHeroOps.Ingestion.Crime/Program.cs:155-188
What: Three post-ingestion database queries (`topTypes`, `topAreas`, and hardcoded `Garfield Ridge` community area 56) printed after `"Crime ingestion complete."`.
Rule: B1
Why suspect: `SPEC.md` `R-008` requires fetching, migrating, seeding 77 areas, and reloading `crime_incidents` with no post-ingest diagnostic analytics; `Select-String` shows `garfieldRidgeCount`/`topTypes`/`topAreas` appear only at `Program.cs:157-187`, matching the one-time Phase 1b sanity check in `docs/EngineeringLog.md:57,81`.
Created by: 50f3294
Blast radius: Console stdout of `SuperHeroOps.Ingestion.Crime` after DB reload completes; zero callers or tests.
Risk: Low: runs strictly after ingestion completes and has no database side effects.
Action: delete
If wrongly removed: none (R-008 ingestion behavior is unaffected).
Orphan tests: none
Lines: 34

### T-004 Remove unreachable `Hero.ImagePath` `<img>` rendering branches in three Razor pages

Location: src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:140-147; src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor:83-90; src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:38-45
What: Three `@if (!string.IsNullOrEmpty(hero.ImagePath))` branches rendering `<img>` tags that never execute (all three marked `to_delete` in `SPEC.md` DEC-8).
Rule: B1, B7
Why suspect: `SPEC.md:387-389` lists all three branches in `<to_delete>`; `HeroSeedRecord.cs:58` hardcodes `ImagePath: null`, and inspecting `seed-data/heroes.json` confirms 0 of 566 heroes have a non-null `ImagePath`.
Created by: 50f3294 (HeroRoster.razor), be89eaa (DeployDetails.razor), 94c5be1 (HeroSearchResults.razor)
Blast radius: Avatar cell/header markup in `HeroRoster.razor`, `HeroSearchResults.razor`, and `DeployDetails.razor`; always falls through to `.hero-avatar-placeholder`.
Risk: Low: dead branch replacement keeps the exact rendered placeholder markup required by `R-019`.
Action: simplify
If wrongly removed: R-019 (if placeholder `<span>` were accidentally dropped; keeping the `<span>` preserves R-019).
Orphan tests: none
Lines: 21

### T-005 Inline single-caller `ServiceCollectionExtensions.AddSuperHeroOpsDbContext`

Location: src/SuperHeroOps.Data/ServiceCollectionExtensions.cs:1-21
What: Extension class with one call site that duplicates Npgsql/snake_case configuration from `SuperHeroOpsDbContextOptionsFactory` and declares an unused `connectionString = null` parameter.
Rule: B2, B5
Why suspect: `Select-String` for `AddSuperHeroOpsDbContext` across `src/` shows a single caller (`src/SuperHeroOps.Web/Program.cs:15`), which passes no `connectionString`; no `DESIGN.md` names this extension class.
Created by: 50f3294
Blast radius: `src/SuperHeroOps.Web/Program.cs:15` (replace with inline `builder.Services.AddDbContextFactory<SuperHeroOpsDbContext>(...)`).
Risk: Low: direct 4-line inline at the single call site preserves identical `IDbContextFactory` registration.
Action: inline
If wrongly removed: R-010 (if `IDbContextFactory` registration were omitted from `Web/Program.cs`).
Orphan tests: none
Lines: 17

### T-006 Inline single-caller `CrimeCategoryWeights` into `InterventionScoring`

Location: src/SuperHeroOps.Core/Scoring/CrimeCategoryWeights.cs:1-20
What: Separate public static helper class holding the `ByCategory` dictionary with only one call site in the solution.
Rule: B2
Why suspect: `Select-String` for `CrimeCategoryWeights` across `src/` (including `SuperHeroOps.Core.Tests`) shows a single reference at `src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:16`; no `DESIGN.md` names this class.
Created by: 50f3294
Blast radius: `src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:16` only; zero test or Web references.
Risk: Low: moving `ByCategory` into a private static field on `InterventionScoring` is behavior-preserving and verified by `InterventionScoringTests`.
Action: inline
If wrongly removed: R-003 (if weight mappings were altered during inlining).
Orphan tests: none
Lines: 10

### T-007 Remove default ASP.NET template "Development Mode" instructions in `Error.razor`

Location: src/SuperHeroOps.Web/Components/Pages/Error.razor:16-25
What: Boilerplate ASP.NET template paragraphs explaining how to toggle `ASPNETCORE_ENVIRONMENT=Development`.
Rule: B1
Why suspect: `SPEC.md` `R-020` requires fallback routing to `/Error`, not framework tutorial copy; no doc or requirement mentions Development Mode instructions.
Created by: 50f3294
Blast radius: `/Error` page HTML only; keeps error heading and `RequestId` display.
Risk: Low: static template prose with no logic or callers.
Action: delete
If wrongly removed: none (R-020 `/Error` route remains intact).
Orphan tests: none
Lines: 10

### T-008 Remove dead Blazor template icon CSS rules in `NavMenu.razor.css`

Location: src/SuperHeroOps.Web/Components/Layout/NavMenu.razor.css:41-47
What: Unused template CSS classes `.bi-plus-square-fill-nav-menu` and `.bi-list-nested-nav-menu` (marked `to_delete` in `SPEC.md` DEC-8).
Rule: B1, B7
Why suspect: `SPEC.md:390` lists lines 41-47 in `<to_delete>`; `Select-String` across `src/` shows 0 references outside `NavMenu.razor.css` itself.
Created by: 50f3294
Blast radius: `NavMenu.razor.css` only; `NavMenu.razor` uses only `.bi-house-door-fill-nav-menu`.
Risk: Low: unreferenced scoped CSS rules.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 8

### T-009 Remove unused default Blazor template `@using` directives in `_Imports.razor`

Location: src/SuperHeroOps.Web/Components/_Imports.razor:1-3,7-8
What: Five unused global Razor `@using` directives (`System.Net.Http`, `System.Net.Http.Json`, `Microsoft.AspNetCore.Components.Forms`, `Microsoft.AspNetCore.Components.Web.Virtualization`, `Microsoft.JSInterop`).
Rule: B7
Why suspect: `Select-String` across all `.razor` files in `src/SuperHeroOps.Web` returns 0 matches for `HttpClient`, `GetFromJsonAsync`, `PostAsJsonAsync`, `EditForm`/Forms components, `Virtualize`, and `IJSRuntime`/`JSInvokable`.
Created by: 50f3294
Blast radius: Razor compilation scope in `SuperHeroOps.Web` only; immediately verified by build.
Risk: Low: no Razor component references types from these namespaces.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 5

### T-010 Fix or remove inaccurate and code-restating comments

Location: src/SuperHeroOps.Core/HeroReport.cs:9; src/SuperHeroOps.Web/Program.cs:11,28,32; src/SuperHeroOps.Core/Hero.cs:12-13
What: Factually wrong `// Stored as JSONB` comment on a `text` column (`SPEC.md` DEC-3), three default ASP.NET template comments restating the next line in `Web/Program.cs`, and `Hero.cs:12-13` claiming `ImagePath` is wired through the UI (invalidated by `T-004`).
Rule: B6
Why suspect: `Migrations/20260911160807_InitialCreate.cs:81` defines `risk_assessment` as `text` (not `jsonb`), `SPEC.md:367` (DEC-3) explicitly directs fixing `HeroReport.cs:9`, and `Web/Program.cs:11,28,32` merely restate standard builder/middleware calls.
Created by: 50f3294 (Program.cs, Hero.cs), 8b3dfb1 (HeroReport.cs comment edit)
Blast radius: Comments only; zero runtime or compile impact.
Risk: Low: comments have no runtime behavior.
Action: simplify
If wrongly removed: none.
Orphan tests: none
Lines: 5

### T-011 Remove redundant direct `Npgsql.EntityFrameworkCore.PostgreSQL` package reference

Location: src/SuperHeroOps.Ingestion.Crime/SuperHeroOps.Ingestion.Crime.csproj:8-10
What: Direct NuGet reference to `Npgsql.EntityFrameworkCore.PostgreSQL` already supplied transitively by `SuperHeroOps.Data` (marked `to_delete` in `SPEC.md` DEC-8).
Rule: B1, B8
Why suspect: `SPEC.md:393` lists line 9 in `<to_delete>`; `Select-String` for `Npgsql` across `src/SuperHeroOps.Ingestion.Crime/*.cs` returns 0 matches.
Created by: 50f3294
Blast radius: `SuperHeroOps.Ingestion.Crime.csproj` only; transitive dependency comes from `SuperHeroOps.Data.csproj:13`.
Risk: Low: no direct `Npgsql` API usage in `Ingestion.Crime`.
Action: delete
If wrongly removed: R-008 (only if `SuperHeroOps.Data` stopped referencing `Npgsql`, which it requires).
Orphan tests: none
Lines: 3

### T-012 Remove single-value optional parameters in `HeroSeedLoader` and `SuperHeroOpsDbContextOptionsFactory`

Location: src/SuperHeroOps.Data/HeroSeedLoader.cs:13,34,41; src/SuperHeroOps.Data/SuperHeroOpsDbContextOptionsFactory.cs:20,23
What: Optional parameters (`seedFilePath = null`, `cancellationToken = default` on `HeroSeedLoader.LoadIfEmptyAsync`; `connectionString = null` on `SuperHeroOpsDbContextOptionsFactory.Build`) that no caller ever supplies, plus `public` visibility on `ResolveDefaultSeedFilePath`.
Rule: B5
Why suspect: `Select-String` shows `HeroSeedLoader.LoadIfEmptyAsync` has one caller (`Web/Program.cs:25`, passes only `db`), `ResolveDefaultSeedFilePath` is called only at `HeroSeedLoader.cs:41`, and `SuperHeroOpsDbContextOptionsFactory.Build` has two callers (`SuperHeroOpsDbContextFactory.cs:10`, `Ingestion.Crime/Program.cs:122`), neither passing `connectionString`.
Created by: 50f3294
Blast radius: Signature cleanup in `HeroSeedLoader.cs` and `SuperHeroOpsDbContextOptionsFactory.cs`; zero caller edits required.
Risk: Low: all existing call sites already omit these parameters.
Action: simplify
If wrongly removed: R-010 (if a future test wanted to inject a custom `seedFilePath`; not required by `SPEC.md` R-010).
Orphan tests: none
Lines: 3

### T-013 Remove dead `SuperHeroOps.sln` fallback checks in repo-root discovery

Location: src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:51; src/SuperHeroOps.Ingestion.Heroes/Program.cs:137
What: Upward directory search checks for legacy `SuperHeroOps.sln` alongside `SuperHeroOps.slnx`.
Rule: B4, B7
Why suspect: Directory listing confirms only `SuperHeroOps.slnx` exists (.NET 10 SDK format, `docs/EngineeringLog.md:65`); `SuperHeroOps.sln` does not exist in the repository.
Created by: 50f3294
Blast radius: `FindRepoRoot()` in `EnvFileLoader.cs` and `Ingestion.Heroes/Program.cs`.
Risk: Low: `SuperHeroOps.slnx` check immediately matches the repo root.
Action: delete
If wrongly removed: none (unless the solution were converted back to `.sln`).
Orphan tests: none
Lines: 2

### T-014 Remove unused `coverlet.collector` package reference in `SuperHeroOps.Core.Tests`

Location: src/SuperHeroOps.Core.Tests/SuperHeroOps.Core.Tests.csproj:11
What: Default `dotnet new xunit` coverage collector package with no usage, script, CI step, or requirement.
Rule: B1, B8
Why suspect: `Select-String` for `coverlet` across `SuperHeroOps/` matches only `SuperHeroOps.Core.Tests.csproj:11`; no requirement in `SPEC.md` or decision in `docs/EngineeringLog.md` requests coverage collection.
Created by: 50f3294
Blast radius: `SuperHeroOps.Core.Tests.csproj` only; does not affect `dotnet test` execution.
Risk: Low: standard `xunit` and `Microsoft.NET.Test.Sdk` run tests without `coverlet.collector`.
Action: delete
If wrongly removed: none (coverage collection is not required at T1).
Orphan tests: none
Lines: 1

### T-015 Remove unused `Error` property on `SuperheroApiResponse`

Location: src/SuperHeroOps.Ingestion.Heroes/SuperheroApiResponse.cs:13
What: Deserialized DTO property `Error` that is never read anywhere in `SuperHeroOps.Ingestion.Heroes`.
Rule: B7
Why suspect: `Select-String` for `\bError\b` across `src/SuperHeroOps.Ingestion.Heroes/*.cs` matches only its own declaration (`SuperheroApiResponse.cs:13`) and `Console.Error` (`Program.cs:32`).
Created by: 50f3294
Blast radius: `SuperheroApiResponse.cs` only; `System.Text.Json` ignores unmapped JSON properties by default.
Risk: Low: unused DTO property.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 1

## 3. Promotion candidates

- **`Start New Analysis` terminal link (`src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:70-72`):** Deliberately kept in `SPEC.md` DEC-2, but not explicitly named in `R-017`'s `<statement>` or verification criteria. Recommend adding it to `R-017` via the requirements stage.
- **Zero-scoreable-categories empty state (`src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:40-47`):** Displays a clear explanation when a community area has incidents only in unscored crime categories. Deliberate UX edge case for `R-002`/`R-016`; recommend adding it to `R-016`'s acceptance criteria.
- **Upward repo-root resolution (`EnvFileLoader.cs:47-58`, `HeroSeedLoader.cs:13-29`, `Ingestion.Heroes/Program.cs:133-145`):** Allows running `dotnet run` from any working directory by walking up from `AppContext.BaseDirectory` to `SuperHeroOps.slnx` / `seed-data/heroes.json`. Recommend documenting explicitly in `R-009`/`R-010`.

## 4. Doc drift

- **`SPEC.md` `R-017` (`to_build`) vs `DeployReports.razor` + `GeminiHeroReportService.cs` + `SuperHeroOpsDbContext.cs`:** SPEC requires max-5 `heroIds` cap, ensuring `InterventionScore` rows exist before generation, cached `HeroReport` recall with composite UNIQUE index on `(community_area_id, hero_id)`, explicit Generate/Regenerate button click, missing-key short-circuit inside the service, 30s `HttpClient.Timeout`, sanitized `ILogger` logging, 2xx-only malformed-JSON retry, `StateHasChanged()` after completion, and unit tests for `GeminiHeroReportService`/`EnvFileLoader`/`HeroSeedRecord`. Current code accepts unbounded `heroIds`, auto-fires Gemini calls in `OnAfterRenderAsync` with no button or cache recall, lacks a UNIQUE index on `hero_reports`, has no missing-score guard, omits `StateHasChanged()` after `generatingReports = false`, inherits the 100s default timeout, logs nothing while swallowing all exceptions (also contradicting `GeminiHeroReportService.cs:14`'s `"log and move on"` comment), blindly retries every `null` failure (including 4xx), and has 0 tests outside `SuperHeroOps.Core.Tests`.
- **`SPEC.md` `R-016` (`to_build`) vs `DeployCompare.razor` + `SuperHeroOpsDbContext.cs`:** SPEC requires an SSR prerender write guard, composite UNIQUE index on `(community_area_id, hero_id, crime_category)`, and batched score lookup. Current code upserts inside `OnParametersSetAsync` under default `InteractiveServer` prerendering (writing twice per load), defines a non-unique index on `(community_area_id, hero_id)`, and runs N+1 `FirstOrDefaultAsync` lookups.
- **`SPEC.md` `R-008` (`to_build`) vs `SuperHeroOps.Ingestion.Crime/Program.cs`:** SPEC requires a single DB transaction clearing `intervention_scores`, `hero_reports`, and `crime_incidents` before batched inserts, plus `JsonException` handling, no 4xx retry, and no trailing retry sleep. Current code deletes only `crime_incidents` outside a transaction, does not clear `intervention_scores` or `hero_reports`, omits `JsonException` catch, retries 4xx responses, and sleeps after the final failed attempt.
- **`SPEC.md` `R-007` (`to_build`) vs `SuperHeroOps.Ingestion.Heroes/Program.cs`:** SPEC requires atomic temp-file swap replacing `seed-data/heroes.json` only when `fetchErrors == 0` and at least one hero was kept (exiting non-zero otherwise), plus `JsonException` handling, no 4xx retry, no trailing retry sleep, and `HeroSeedRecord` unit tests. Current code overwrites `seed-data/heroes.json` in place unconditionally, exits 0 on partial/failed runs, omits `JsonException` catch, retries 4xx, sleeps after the final attempt, and has no unit tests.
- **`SPEC.md` `R-009` (`to_build`) vs `.env.example`:** SPEC requires `.env.example` to document `GEMINI_MODEL` and unit tests for `EnvFileLoader`; `.env.example:1-21` omits `GEMINI_MODEL` and no tests exist.
- **`README.md:13-20` vs `HeroRoster.razor`, `DeployCompare.razor`, `DeployReports.razor`:** README describes hero selection only as browsing a roster (omits default autocomplete search and `/heroes/{AreaId}/results`), describes an explicit "Confirm a deployment" step (`/compare` computes on load with no confirm button), and describes manual report generation (current code auto-generates on load; `MainLayout.razor:22-23` currently says "automatically generated reports", which will need updating once `R-017` restores the explicit button).

## 5. Test findings

> Test budget & tier check: 232 test lines vs 3589 source lines = **6.5%** (8.1% on `.cs`/`.razor` only), well under B12's 35% cap. All 38 existing test cases in `SuperHeroOps.Core.Tests` verify `must` requirements (`R-001`–`R-006`) through observable public behavior with zero mocks — matching T1 depth (no `should` or failure-mode excess). Note: existing test method names predate `SPEC.md` and do not include `R-001`–`R-006` in their names, but `SPEC.md` explicitly links every method to its R-ID (so none is `UNCLEAR`). No `ACCEPTANCE` test is flagged below; all four findings are `REDUNDANT` consolidations under B11.

### TT-001 Consolidate six separate `RawScore` `[Fact]` tests into one table-driven `[Theory]`

Location: src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:29-75
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior
Lines: 32

### TT-002 Drop duplicate `NormalizeRoster_BestHeroInRosterScores100` test

Location: src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:77-87
Class: REDUNDANT
Rule: B11
Tied to: none
Action: drop
Lines: 11

### TT-003 Fold `ProjectedEffectPercent_ClampsOutOfRangeInputs` into `ProjectedEffectPercent_IsLinearUpToCeiling`

Location: src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:154-162
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior
Lines: 7

### TT-004 Fold `Categorize_IsCaseInsensitive` into `Categorize_MapsKnownPrimaryTypesToExpectedCategory`

Location: src/SuperHeroOps.Core.Tests/CrimeTypeCategorizerTests.cs:36-41
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior
Lines: 4

## 6. Clarity findings

### TC-001 Split monolithic top-level script in `SuperHeroOps.Ingestion.Crime/Program.cs`

Location: src/SuperHeroOps.Ingestion.Crime/Program.cs:18-153
Rule: CL2, CL3
What: The top-level body runs ~135 lines (excluding suspect lines 155–188) mixing paginated Socrata fetching, record validation/mapping, schema migration + area seeding, and batched DB replacement in one flow.
Serves: R-008
Action: split
Risk: Low: extracting named local/static functions (`FetchAllPagesAsync`, `ParseIncidents`, `ReloadIncidentsAsync`) preserves exact CLI behavior.
Lines: 40

### TC-002 Split `ComputeAndPersistScoresAsync` in `DeployCompare.razor`

Location: src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:128-187
Rule: CL2, CL3
What: A 60-line method literally named with "And" that queries crime counts, computes roster-normalized scores, and runs nested N+1 DB upserts across 3 control levels.
Serves: R-016
Action: split
Risk: Medium: directly touches Step 2 persistence, which is also targeted by `R-016` hardening.
Lines: 30

### TC-003 Split `GenerateReports` in `DeployReports.razor`

Location: src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:132-188
Rule: CL2, CL3
What: A 57-line method with 3 control nesting levels combining API-key checking, crime-summary loading, Gemini calls, `HeroReport` DB upserts, and UI state notifications.
Serves: R-017, R-018
Action: split
Risk: Medium: directly touches Step 3 report generation, which is also targeted by `R-017` rework.
Lines: 25

### TC-004 Split top-level script in `SuperHeroOps.Ingestion.Heroes/Program.cs`

Location: src/SuperHeroOps.Ingestion.Heroes/Program.cs:17-99
Rule: CL3
What: An 83-line top-level block combining env/token checks, the paced 1–731 fetch-and-classify loop, JSON serialization, and summary output.
Serves: R-007
Action: split
Risk: Low: standalone CLI; extracting the fetch loop and file write improves readability alongside `R-007` atomic-write hardening.
Lines: 25

### TC-005 Replace nested ternary in `Home.razor` `SortIndicator`

Location: src/SuperHeroOps.Web/Components/Pages/Home.razor:98
Rule: CL6
What: `SortIndicator` uses a nested ternary (`sortColumn == column ? (sortDescending ? "▼" : "▲") : ""`) where a guard clause reads directly.
Serves: R-011
Action: rewrite plainly
Risk: Low: pure 1-line UI indicator helper.
Lines: 4

### TC-006 Deduplicate `heroIds=` query-string builder across five Razor pages

Location: src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:99; HeroRoster.razor:293; HeroSearchResults.razor:171; DeployDetails.razor:106; DeployReports.razor:92
Rule: CL5
What: The identical `string.Join("&", ...Select(id => $"heroIds={id}"))` query-string construction is repeated in 5 separate pages.
Serves: R-013, R-014, R-015, R-016, R-017
Action: deduplicate
Risk: Low: pure string formatting helper.
Lines: 12

### TC-007 Deduplicate `(CommunityArea, selectedHeroes)` loading across three deploy pages

Location: src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:87-102; DeployCompare.razor:101-120; DeployReports.razor:101-114
Rule: CL5
What: Loading the target `CommunityArea` and ordered `selectedHeroes` from `AreaId` and `HeroIds` is duplicated verbatim in all 3 deploy step pages.
Serves: R-015, R-016, R-017
Action: deduplicate
Risk: Low: identical read-only EF Core lookup across all 3 pages.
Lines: 30

## 7. Log entries failing TR4 and SPECULATIVE decisions

- **Non-standard log format:** `docs/ENGINEERING_LOG.md` does not exist. `docs/EngineeringLog.md` is a narrative build log whose 18 entries in `Consolidated Decision Register` (lines 221–240) lack `L-xxx` IDs, `Status`, and `Basis` fields; consequently none satisfies TR4 standalone (all active behavior is justified via `SPEC.md` `R-001`–`R-020` instead).
- **`docs/EngineeringLog.md` Decision #8 (line 230) & line 132 (SPECULATIVE):** States `Hero.ImagePath` was left *"wired through the UI so a future fix... doesn't require another schema or UI change"*. Produced the 3 unreachable `<img>` branches (`T-004`, marked `to_delete` in `SPEC.md` DEC-8) and the unused `Hero.ImagePath` DB column (`U-002`).
- **`docs/EngineeringLog.md` Decision #13 (line 235) & lines 163, 255 (fails TR4 — contradicted by working tree):** Claims Step 3 keeps an explicit `"Generate Hero Reports"` button with no terminal button. Commit `94c5be1` removed the button, added auto-generation in `DeployReports.razor:119-130`, and added `"Start New Analysis"` (`DeployReports.razor:70-72`).
- **`docs/EngineeringLog.md` Decision #17 (line 239) (superseded by `SPEC.md` DEC-2 / `R-017`):** Claims no logging was added in the LLM path; contradicted by `GeminiHeroReportService.cs:14`'s `"log and move on"` comment and superseded by `R-017`'s sanitized `ILogger` requirement.
- **`docs/EngineeringLog.md:57,81` (verification note, not a requirement):** One-time Phase 1b Garfield Ridge sanity check left 34 lines of unrequested post-ingest DB queries in `src/SuperHeroOps.Ingestion.Crime/Program.cs:155-188` (`T-003`).
- **Commit `23c647b` (`(L-031)`):** Cites `L-031`, which does not exist in `docs/EngineeringLog.md` (fails TR4 checkable-evidence check).
- **`DESIGN.md`:** Absent (0 `DESIGN.md` decisions). All 12 reconciled decisions in `SPEC.md` (`DEC-1`–`DEC-12`) trace to active `R-IDs`/`DC-IDs`.

## 8. UNKNOWN items

### U-001 `CrimeIncident.Latitude` and `CrimeIncident.Longitude` columns and ingestion parsing

- **Location:** `src/SuperHeroOps.Core/CrimeIncident.cs:10-11`; `src/SuperHeroOps.Ingestion.Crime/SocrataCrimeRecord.cs:25-29`; `src/SuperHeroOps.Ingestion.Crime/Program.cs:95-100,108-109` (~14 lines)
- **Why unknown:** `Select-String` across `src/` shows zero runtime reads anywhere; `SPEC.md` lists map/GIS under `<later>` (v2.0) and labels these fields `class="speculative" requirement="none"`, whereas `SPEC.md` `DEC-8` explicitly chose to keep the DB columns for v2.0 and `DC-06` is in `<invariants_to_preserve>`.
- **Question for user:** Confirm whether `CrimeIncident.Latitude` and `CrimeIncident.Longitude` (and their Socrata parsing in `Ingestion.Crime`) should remain in place for v2.0 per `SPEC.md` `DEC-8`/`DC-06`, or be removed now (requiring a new EF Core migration)?

### U-002 `Hero.ImagePath` column and `seed-data/heroes.json` field

- **Location:** `src/SuperHeroOps.Core/Hero.cs:8-14`; `src/SuperHeroOps.Ingestion.Heroes/HeroSeedRecord.cs:4-7,11,58`; `src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:20`; `seed-data/heroes.json` (all 566 entries `null`)
- **Why unknown:** 0 of 566 heroes have a non-null `ImagePath`, and once `T-004` deletes the 3 unreachable Razor `<img>` branches, `Hero.ImagePath` has zero runtime reads. `SPEC.md` lists real portraits under `<later>` (v2.0) and labels `Hero.ImagePath` `class="speculative" requirement="none"`, whereas `SPEC.md` `DEC-8` explicitly chose to keep the nullable DB column for v2.0 and `DC-07` is in `<invariants_to_preserve>`.
- **Question for user:** Confirm whether `Hero.ImagePath` and `HeroSeedRecord.ImagePath` should remain in place for v2.0 per `SPEC.md` `DEC-8`/`DC-07`, or be removed now (requiring a new EF Core migration and updating `seed-data/heroes.json`)?

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-13">
  <check n="1" result="pass">All 15 T, 4 TT, and 7 TC findings contain every required schema field and cite a baseline (B1–B12), tier, or readability (CL1–CL6) rule.</check>
  <check n="2" result="pass">Every SUSPECT finding (T-001–T-015) cites Select-String/file inspection output showing no requirement and no references.</check>
  <check n="3" result="pass">All 38 REQUIRED units trace to SPEC.md R-001–R-020; no unit was marked REQUIRED based on code or test existence alone.</check>
  <check n="4" result="pass">0 ORPHAN tests exist; all 38 tests cover R-001–R-006 in SuperHeroOps.Core and every code finding records Orphan tests: none.</check>
  <check n="5" result="pass">Test ratio computed (232/3589 = 6.5%, under 35% cap), test depth matches T1 (must items only via observable behavior), and no ACCEPTANCE test is flagged.</check>
  <check n="6" result="pass">git status scoped to SuperHeroOps/ shows only docs/trim/TRIM-REPORT.md untracked (pre-existing edits exist outside SuperHeroOps/ in Batcave_IDS/).</check>
  <summary>Reviewed SuperHeroOps against SPEC.md v1.0 (Tier T1). Identified 15 SUSPECT code findings (~198 removable lines, including all 7 SPEC.md to_delete items plus dead app.css template styles, leftover Phase 1b crime-summary queries, two single-caller wrappers, unused _Imports directives, unused optional parameters, unused coverlet.collector, and unused DTO/comment debris), 4 REDUNDANT test consolidations (~54 lines), 7 clarity findings on REQUIRED code, and 6 doc-drift items (principally the 5 unbuilt SPEC to_build requirements). Left 2 v2.0 schema fields (CrimeIncident.Latitude/Longitude, Hero.ImagePath) as UNKNOWN because SPEC.md DEC-8/invariants_to_preserve conflict with SPEC.md later/speculative classifications.</summary>
</gate_report>
