# Trim Baseline: SuperHeroOps

Date: 2026-12-13
Repo HEAD: 6551b40e40b46a832ef75c558328df56db6342c2
Branch: main
SPEC version: 1.0
Tier: T1

## Measures

| Measure | Baseline |
| --- | --- |
| Tests passed | 38 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Test runtime | 0.65s (`dotnet test` VSTest execution; 24.77s wall incl. compile) |
| Solution build | Green (`dotnet build SuperHeroOps.slnx --no-restore -m:1 -p:UseSharedCompilation=false`, 0 warnings, 0 errors, 8.38s) |
| Coverage | N/A (not collected; no coverage workflow configured at T1) |
| Source lines | 3589 (`.cs`/`.razor`/`.css`/`.js` under `src/`, excl. generated `Migrations/`, vendored `wwwroot/lib/bootstrap/`, `bin/`, `obj/`; `.cs`/`.razor` only: 2871) |
| Test lines | 232 (`.cs` under `src/SuperHeroOps.Core.Tests/`) |
| Test-to-implementation ratio | 6.5% (8.1% on `.cs`/`.razor` only; cap 35%) |
| File count | 49 measured files (46 source + 3 test); 121 total git-tracked files in `SuperHeroOps/` |
| Dependency count | 8 NuGet `PackageReference` entries across 6 `.csproj` files (7 unique packages: `Npgsql.EntityFrameworkCore.PostgreSQL` x2, `EFCore.NamingConventions`, `Microsoft.EntityFrameworkCore.Design`, `Microsoft.NET.Test.Sdk`, `xunit`, `xunit.runner.visualstudio`, `coverlet.collector`) |
| Deepest call chain (in-project) | 5 (`DeployCompare.OnParametersSetAsync` -> `ComputeAndPersistScoresAsync` -> `InterventionScoring.NormalizeRoster` -> `InterventionScoring.RawScore` -> `CrimeCategoryWeights.ByCategory`) |
| Deepest inheritance chain (in-project) | 2 (`MainLayout` -> `LayoutComponentBase` -> `ComponentBase`) |
