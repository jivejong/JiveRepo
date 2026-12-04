# Trim Baseline: WorstPlanEver

Date: 2026-12-03
Repo HEAD: 6c2ed2cfd814cfe9b610bcee228ba73f1092cdde
Branch: main
SPEC version: 0.1
Tier: T1

## Measures

| Measure | Baseline |
| --- | --- |
| Tests passed | 37 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Test runtime | 138 ms (`WorstPlanEver.Tests.dll`, `net11.0`) |
| Coverage | n/a (no coverage tool installed) |
| Source lines | 1,457 |
| Test lines | 905 |
| Test-to-implementation ratio | 62.1% |
| File count (`.cs`) | 29 (24 source, 5 test) |
| Dependency count (NuGet) | 7 (4 production, 3 test) |
| Deepest call chain | 9 (`Program` -> `CliApp.RunAsync` -> `CreateAnalyzeCommand` -> `ExecuteAnalyzeAsync` -> `RunAuditAsync` -> `TerraformAuditor.AuditAsync` -> `AuditXmlParser.Parse` -> `ParseFinding` -> `RequireAttribute`) |
| Deepest inheritance chain | 2 (`AuditFatalException` / `ScannerFatalException` -> `Exception` -> `Object`; domain classes are `sealed` with <=1 interface) |

## Command

`$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'; $env:DOTNET_SKIP_FIRST_TIME_EXPERIENCE='1'; dotnet test WorstPlanEver.slnx -m:1 --no-restore`
