# Engineering log: WorstPlanEver

Opened: 2026-12-03
SPEC version: 0.1
Lock: tier T1; situation greenfield; style idiomatic_pragmatist
Standard: engineering-log-standard 2

## L-001 Single-assembly linear pipeline with thin test seams

Date: 2026-12-03
Stage: design
Type: DECISION
What: Structure `WorstPlanEver` as one executable project with six linear pipeline components wired manually in `Program` behind thin interfaces (`IScannerLocator`, `IProcessRunner`, `IChatClient`, `IReportRenderer`), tested by `WorstPlanEver.Tests`.
Why: Satisfies all requirements and offline xUnit testing with the fewest assemblies and dependencies while keeping Native AOT compatibility.
Basis: ACTUAL
Evidence: SPEC.md v0.1 R-001..R-014, xUnit offline testing and AOT constraints; user selection on 2026-12-03.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011, R-012, R-013, R-014, D-001
Status: active

## L-002 Target .NET 11 runtime and Process.RunAndCaptureTextAsync gated by spike

Date: 2026-12-03
Stage: design
Type: DECISION
What: Retain `net11.0` and `Process.RunAndCaptureTextAsync` per SPEC.md and gate implementation on spike `SP-001`.
Why: Preserves given runtime and chosen subprocess constraints without editing SPEC.md while accounting for `dotnet --list-sdks` currently showing only `10.0.115`.
Basis: ACTUAL
Evidence: SPEC.md v0.1 runtime/subprocess constraints, `dotnet --list-sdks` output (`10.0.115`), user selection on 2026-12-03.
Traces: R-002, R-004, D-002, SP-001
Status: active

## L-003 Fail-fast AI XML validation and format-aware dry-run rendering

Date: 2026-12-03
Stage: design
Type: DECISION
What: Parse fence-stripped AI XML strictly with `XDocument` against `DC-02` (failing fast with exit code `2` and no retries), and render `--dry-run` normalized findings in the requested `--format` while still applying `--fail-on`.
Why: Guarantees valid XML for `R-013` under T1's no-retry assumption and keeps `--dry-run` consistent with `--format` and `--fail-on`.
Basis: ACTUAL
Evidence: SPEC.md v0.1 R-007, R-008, R-011, R-013, DC-02, DC-03; user selection on 2026-12-03.
Traces: R-007, R-008, R-011, R-013, D-003
Status: active

## L-004 Scanner-first zero-tf fast-path, CVSS-backed SARIF severity mapping, and deterministic deduplication

Date: 2026-12-03
Stage: design
Type: DECISION
What: Check scanner presence first (exit `2` if zero), short-circuit to zero findings when `<target>` has zero `*.tf` files, map SARIF severity via CVSS `security-severity` with `result.level` fallback, and deduplicate on normalized POSIX relative `(FilePath, StartLine, RuleId)`.
Why: Preserves `R-002`/`R-003` precedence, distinguishes all four `DC-01` severities for `R-011`/`R-014`, and guarantees deterministic `R-005` deduplication.
Basis: ACTUAL
Evidence: SPEC.md v0.1 R-002, R-003, R-005, R-006, R-011, R-014, DC-01; user selection on 2026-12-03.
Traces: R-002, R-003, R-005, R-006, R-011, R-014, D-004
Status: active

## L-005 Embedded prompt placeholder substitution and XML audit request payload

Date: 2026-12-03
Stage: design
Type: DECISION
What: Embed `../prompts/persona-core.md` and `../prompts/terraform-auditor.xml`, substitute `<!-- Include prompts/methodologies/persona-core.md here -->` at runtime (failing fast if missing), and send top ≤25 findings as `<audit_request mode="{dev|ci}" omitted_findings_count="{N}">`.
Why: Matches the existing prompt assets verbatim and guarantees the `R-010` guardrail, `R-012` audience mode, and `R-014` omitted count.
Basis: ACTUAL
Evidence: SPEC.md v0.1 R-008, R-010, R-012, R-014, DC-02, embedded-resource constraint; `prompts/terraform-auditor.xml` line 2; user selection on 2026-12-03.
Traces: R-008, R-010, R-012, R-014, D-005
Status: active

## L-006 Concurrent scanner execution and IChatClient-only Gemini adapter boundary

Date: 2026-12-03
Stage: design
Type: DECISION
What: Run `tflint --format=sarif` (`WorkingDirectory = <target>`, without `tflint --init`) and `trivy config --format sarif <target>` concurrently under a 60s timeout, and isolate `Google.GenAI` behind `IChatClient` (native extension or thin adapter confirmed in `SP-001`).
Why: Matches SPEC scanner commands and exit semantics while keeping `Auditor` decoupled from the Gemini SDK.
Basis: ACTUAL
Evidence: SPEC.md v0.1 R-002, R-003, R-004, R-008, DC-03, scanner and `IChatClient` constraints; user selection on 2026-12-03.
Traces: R-002, R-003, R-004, R-008, D-006, SP-001
Status: active


## L-007 SP-001 verifies Google.GenAI IChatClient wiring and confirms .NET 11 SDK blocker

Date: 2026-12-03
Stage: build
Type: SPIKE
What: `Google.GenAI` 2.3.0 natively provides `Microsoft.Extensions.AI.GoogleGenAIExtensions.AsIChatClient(Client, string?)` returning `GoogleGenAIChatClient`, while `.NET 11` (`11.x` SDK) and `Process.RunAndCaptureTextAsync` are unavailable on this host (`10.0.115` only).
Why: Confirms no custom `IChatClient` adapter is needed for `D-006` and triggers the `D-002` / `PLAN.md` stop condition before starting `S-001`.
Basis: ACTUAL
Evidence: `dotnet --list-sdks` -> `10.0.115`; scratch `net10.0` reflection/compile run (`Process.RunAndCapture* count on net10.0: 0`; `Google.GenAI` `2.3.0` + `Microsoft.Extensions.AI` `11.0.1` compiled `new Client(apiKey: ...).AsIChatClient("gemini-2.5-flash")` -> `GoogleGenAIChatClient`).
Traces: R-002, R-004, R-008, D-002, D-006, SP-001
Status: superseded by L-008

## L-008 SP-001 passes on .NET 11.0.100 with Process.RunAndCaptureTextAsync and Google.GenAI

Date: 2026-12-03
Stage: build
Type: SPIKE
What: Verified `.NET 11.0.100`, `Process.RunAndCaptureTextAsync(ProcessStartInfo, CancellationToken)` returning `ProcessTextOutput` (requiring both `RedirectStandardOutput = true` and `RedirectStandardError = true`), and `Google.GenAI` `2.3.0` + `Microsoft.Extensions.AI` `11.0.1` `AsIChatClient` wiring on `net11.0`.
Why: Satisfies all `SP-001` exit criteria under `D-002` and `D-006`, unblocking `S-001` with `net11.0` intact and no custom `IChatClient` adapter.
Basis: ACTUAL
Evidence: `dotnet --list-sdks` -> `11.0.100`; `net11.0` scratch `dotnet run --no-restore` -> `ExitCode: 0`, `Canceled: False`, `Stdout: 11.0.100`, `IChatClient: Microsoft.Extensions.AI.GoogleGenAIChatClient`.
Traces: R-002, R-004, R-008, D-002, D-006, SP-001, L-007
Status: active


## L-009 S-001 completes walking skeleton, CLI validation, zero-findings pass, and exit gate

Date: 2026-12-03
Stage: build
Type: SLICE
What: Scaffolded `WorstPlanEver.slnx`, `WorstPlanEver`, and `WorstPlanEver.Tests` with embedded prompts, `System.CommandLine` `analyze` validation, `ZeroFindingsRenderer`, and `ExitGate.Evaluate`.
Why: Establishes the runnable `S-001` CLI walking skeleton and verifies `R-001`, `R-009`, `R-011`, `R-012`, and `R-013` before adding scanner orchestration.
Basis: ACTUAL
Evidence: `dotnet test -m:1 --no-restore --filter Category=S001` -> 8 passed, 0 failed; `dotnet test -m:1 --no-restore` -> 8 passed, 0 failed; `dotnet run --no-restore --project WorstPlanEver -- analyze ./nonexistent` -> stderr error + exit code 2.
Traces: R-001, R-009, R-011, R-012, R-013, DC-01, DC-03, D-001, S-001
Status: active


## L-010 Restrict satellite resource assemblies to English

Date: 2026-12-03
Stage: build
Type: CHANGE
What: Added `<SatelliteResourceLanguages>en</SatelliteResourceLanguages>` to `WorstPlanEver.csproj` and `WorstPlanEver.Tests.csproj` and cleaned stale localized output directories from `bin/`.
Why: Eliminates unused non-English NuGet satellite resource folders from build outputs as requested by the user.
Basis: ACTUAL
Evidence: User request on 2026-12-03; clean rebuild `dotnet test -m:1 --no-restore` -> 8 passed, 0 failed, with zero localized subfolders in `bin/Debug/net11.0/`.
Traces: S-001
Status: active


## L-011 S-002 adds parallel scanner orchestration, PATH degradation, and fatal handling

Date: 2026-12-03
Stage: build
Type: SLICE
What: Implemented `PathScannerLocator`, `ProcessRunner` (via `Process.RunAndCaptureTextAsync`), and `ScannerOrchestrator` with `PATH` degradation, zero-`.tf` fast-path, 60s timeout, and `CliApp` wiring.
Why: Satisfies `R-002`, `R-003`, and `R-004` under `D-002`, `D-004`, and `D-006` while keeping offline `xUnit` verification deterministic.
Basis: ACTUAL
Evidence: `dotnet test -m:1 --no-restore --filter Category=S002` -> 8 passed, 0 failed; `dotnet test -m:1 --no-restore` -> 16 passed, 0 failed.
Traces: R-002, R-003, R-004, D-001, D-002, D-004, D-006, S-002
Status: active


## L-012 S-003 adds SARIF 2.1.0 normalization, snippets, capping, and dry-run rendering

Date: 2026-12-03
Stage: build
Type: SLICE
What: Implemented source-generated `SarifJsonContext`, `SarifNormalizer` (CVSS/tag/level severity mapping, POSIX paths, deduplication), `SnippetExtractor`, `FindingCapper`, and `DryRunRenderer` (`console`/`markdown`/`xml`) wired into `CliApp`.
Why: Satisfies `R-002`, `R-005`, `R-006`, `R-007`, `R-011`, `R-013`, and `R-014` under `D-003` and `D-004` while keeping `WorstPlanEver.Tests` offline.
Basis: ACTUAL
Evidence: `dotnet test WorstPlanEver.slnx -m:1 --no-restore --filter Category=S003` -> 8 passed, 0 failed; `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 24 passed, 0 failed.
Traces: R-002, R-005, R-006, R-007, R-011, R-013, R-014, DC-01, DC-03, D-001, D-003, D-004, S-003
Status: active


## L-013 S-004 adds embedded prompt assembly, Gemini IChatClient auditor, and DC-02 XML parsing

Date: 2026-12-03
Stage: build
Type: SLICE
What: Implemented `PromptLoader`, `AuditRequestBuilder`, `AuditXmlParser`, `GeminiClientFactory`, and `TerraformAuditor` wired into `CliApp` with `Google.GenAI` and `Microsoft.Extensions.AI`.
Why: Satisfies `R-008`, `R-009`, `R-010`, `R-012`, and `R-014` under `D-003`, `D-005`, and `D-006` while keeping `IChatClient` tests offline.
Basis: ACTUAL
Evidence: `dotnet test WorstPlanEver.slnx -m:1 --no-restore --filter Category=S004` -> 7 passed, 0 failed; `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 31 passed, 0 failed.
Traces: R-008, R-009, R-010, R-012, R-014, DC-02, DC-03, D-001, D-003, D-005, D-006, S-004
Status: active


## L-014 S-005 adds AuditReport renderers and completes end-to-end pipeline wiring

Date: 2026-12-03
Stage: build
Type: SLICE
What: Implemented `ConsoleReportRenderer`, `MarkdownReportRenderer`, `XmlReportRenderer`, and `ReportRenderer` (`IReportRenderer`) wired into `CliApp` and `Program` with offline end-to-end tests.
Why: Completes `R-008`, `R-009`, `R-011`, `R-012`, and `R-013` across `console`, `markdown`, and `xml` outputs under `D-001` and `D-003`.
Basis: ACTUAL
Evidence: `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 37 passed, 0 failed; `dotnet build WorstPlanEver.slnx -m:1 --no-restore` -> 0 errors, 0 warnings.
Traces: R-008, R-009, R-011, R-012, R-013, DC-02, DC-03, D-001, D-003, S-005
Status: active


## L-015 Trim T-001 consolidates single-caller static renderers into ReportRenderer

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Inlined `ZeroFindingsRenderer`, `ConsoleReportRenderer`, `MarkdownReportRenderer`, and `XmlReportRenderer` into `ReportRenderer` and removed the `RenderZeroFindings` forwarding wrapper.
Why: Resolved `T-001` (`B2`, `B3`) by eliminating four single-call-site static renderer classes and a one-line argument-forwarding method.
Basis: ACTUAL
Evidence: Commit `3c752e3` (-25 lines net, 4 files deleted); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 37 passed, 0 failed, 0 skipped.
Traces: R-008, R-009, R-013, L-009, L-014
Status: active


## L-016 Trim T-002 removes unused IReportRenderer seam and parameter

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Removed `IReportRenderer`, made `ReportRenderer` static, and dropped the unused `reportRenderer` parameter from `CliApp.RunAsync` and `Program`.
Why: Resolved `T-002` (`B2`, `B5`) because `TextWriter stdout` already provides the output test seam and zero callers varied `reportRenderer`.
Basis: ACTUAL
Evidence: Commit `814f8f1` (-12 lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 37 passed, 0 failed, 0 skipped.
Traces: R-008, R-009, R-013, L-001, L-014
Status: active


## L-017 Trim T-003 removes unused IDryRunRenderer interface and parameter

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Removed `IDryRunRenderer`, made `DryRunRenderer` static, and dropped `dryRunRenderer` from `CliApp.RunAsync` and `Program`.
Why: Resolved `T-003` (`B2`, `B5`) because `IDryRunRenderer` was unnamed in `DESIGN.md`, had one implementation, and was never varied.
Basis: ACTUAL
Evidence: Commit `a709c05` (part of -22 lines net across T-003..T-006); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 37 passed, 0 failed, 0 skipped.
Traces: R-007, R-013, L-012
Status: active


## L-018 Trim T-004 inlines single-call-site GeminiClientFactory into CliApp

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Inlined `GeminiClientFactory.Create` as `CliApp.CreateGeminiClient` and deleted `GeminiClientFactory.cs`.
Why: Resolved `T-004` (`B2`) because `GeminiClientFactory` had only one call site and was unnamed in `DESIGN.md`.
Basis: ACTUAL
Evidence: Commit `a709c05` (part of -22 lines net across T-003..T-006); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 37 passed, 0 failed, 0 skipped.
Traces: R-008, L-013
Status: active


## L-019 Trim T-005 inlines single-call-site AuditRequestBuilder into TerraformAuditor

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Inlined `AuditRequestBuilder` into `TerraformAuditor` as private static methods and deleted `AuditRequestBuilder.cs`.
Why: Resolved `T-005` (`B2`) because `AuditRequestBuilder` had only one call site and was unnamed in `DESIGN.md`.
Basis: ACTUAL
Evidence: Commit `a709c05` (part of -22 lines net across T-003..T-006); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 37 passed, 0 failed, 0 skipped.
Traces: R-008, R-012, R-014, L-013
Status: active


## L-020 Trim T-006 replaces unused FindingCapper.Cap max parameter with constant

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Replaced the optional `int max = 25` parameter on `FindingCapper.Cap` with `private const int MaxFindings = 25`.
Why: Resolved `T-006` (`B5`) because no caller or test varied the 25-finding cap specified by `R-014`.
Basis: ACTUAL
Evidence: Commit `a709c05` (part of -22 lines net across T-003..T-006); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 37 passed, 0 failed, 0 skipped.
Traces: R-014, L-012
Status: active


## L-021 Trim TT-001 drops Should-item FindingCapper unit test

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Dropped `R014_FindingCapper_CapsAtTop25BySeverityAndReportsOmittedCount` from `S003NormalizationAndDryRunTests.cs`.
Why: Resolved `TT-001` (`B10`, Tier T1) because `R-014` is a Should requirement beyond T1 Must-only test depth and coupled to internal `FindingCapper`.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-014, L-012
Status: active


## L-022 Trim TT-002 drops coupled TerraformAuditor unit test

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Dropped `R008_R012_R014_TerraformAuditor_SendsModeAndOmittedCountAndParsesFenceStrippedXml` from `S004AuditorTests.cs` while preserving fence-stripped `DC-02` verification in `S005EndToEndRenderingTests.cs`.
Why: Resolved `TT-002` (`B10`, `B11`, Tier T1) because it duplicated end-to-end `R-008` coverage and tested Should items `R-012`/`R-014` beyond T1 depth.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-008, R-012, R-014, L-013
Status: active


## L-023 Trim TT-003 drops redundant S001 zero-findings test and stub doubles

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Dropped `R009_ZeroFindings_WritesPassMessageAndExits0` along with its sole-use `StubLocator` and `NoOpRunner` from `S001CliAndExitGateTests.cs`.
Why: Resolved `TT-003` (`B11`, `B12`) because `S004AuditorTests.R009_CliApp_ZeroFindings_MakesZeroAiCallsAndExits0` already verifies `R-009` including zero AI calls.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-009, L-009
Status: active


## L-024 Trim TT-004 drops S005 multi-format zero-findings test

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Dropped `R009_R013_ZeroFindings_RendersValidOutputAcrossAllFormats` from `S005EndToEndRenderingTests.cs`.
Why: Resolved `TT-004` (`B11`, Tier T1) because its console case duplicated `R-009` coverage in `S004` and its `markdown`/`xml` cases tested Should item `R-013` beyond T1 depth.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-009, R-013, L-014
Status: active


## L-025 Trim TT-005 trims Should R-012/R-013 cases from S005 end-to-end test

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Simplified `S005EndToEndRenderingTests.cs` to a single Must `R-008` `[Fact]` (`R008_EndToEndAnalyze_RendersFenceStrippedAuditReportAndAppliesExitGate`).
Why: Resolved `TT-005` (Tier T1, `B12`) by dropping Should `R-012`/`R-013` format and mode branches while keeping Must `R-008` observable output and fence stripping verified.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-008, R-011, R-012, R-013, L-014
Status: active


## L-026 Trim TT-006 trims Should R-013 format cases from S003 dry-run test

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Simplified `S003NormalizationAndDryRunTests.cs` dry-run test to Must `R-007` (`R007_DryRunCli_RendersNormalizedFindingsWithoutApiKeyAndAppliesExitGate`).
Why: Resolved `TT-006` (Tier T1, `B12`) by removing Should `R-013` `markdown`/`xml` branches while preserving Must `R-007` and `R-011` verification.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-007, R-011, R-013, L-012
Status: active


## L-027 Trim TT-007 trims Should R-012/R-013 rows from S001 unrecognized-option test

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Simplified `S001CliAndExitGateTests.cs` unrecognized-option test to Must `R-011` (`R011_UnrecognizedFailOnValue_WritesErrorToStderrAndExits2`).
Why: Resolved `TT-007` (Tier T1) by removing Should `R-012` (`--mode`) and `R-013` (`--format`) test rows.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-011, R-012, R-013, L-009
Status: active


## L-028 Trim TT-008 drops malformed AI XML failure-mode test beyond Tier T1

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Dropped `R008_CliApp_MalformedAiXml_WritesErrorToStderrAndExits2` from `S004AuditorTests.cs`.
Why: Resolved `TT-008` (Tier T1, `B12`) because malformed AI XML handling is a `D-003` failure mode outside `SPEC.md` `R-008` acceptance criteria and exceeds T1 test depth.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-008, D-003, L-013
Status: active


## L-029 Trim TC-001 deduplicates test fixtures and doubles across S002-S005

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Extracted shared `CreateTempTerraformDir`, `CreateSingleFindingOrchestrator`, `MapScannerLocator`, `DelegateProcessRunner`, `FixedProcessRunner`, and `FakeChatClient` into `WorstPlanEver.Tests/TestFixtures.cs`.
Why: Resolved `TC-001` (`CL5`) by eliminating test-helper duplication repeated across four test files without changing test behavior.
Basis: ACTUAL
Evidence: Commit `b6eff73` (part of -324 test lines net); `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-011, L-011, L-012, L-013, L-014
Status: active


## L-030 Trim TC-002 rewrites snippet line-number padding assertion plainly

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Replaced `$"{expectedFirst,2}".TrimStart().PadLeft(expectedLast.ToString().Length) + " |"` with `$"{expectedFirst.ToString().PadLeft(expectedLast.ToString().Length)} |"` in `S003NormalizationAndDryRunTests.cs`.
Why: Resolved `TC-002` (`CL6`) by replacing an obfuscated pad-trim-pad chain with a plain string expression.
Basis: ACTUAL
Evidence: Commit `b6eff73`; `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped.
Traces: R-006, L-012
Status: active


## L-031 Untrack and gitignore bin/ and obj/ build outputs

Date: 2026-12-03
Stage: trim
Type: PROPOSAL
What: Add `.gitignore` rules for `bin/` and `obj/` and untrack compiled build outputs under `WorstPlanEver/` and `WorstPlanEver.Tests/`.
Why: Running `dotnet test` modifies 31 tracked binary/cache files in `git status`, creating noise during commits.
Basis: ACTUAL
Evidence: `git status --short` after `dotnet test` shows 31 modified files under `WorstPlanEver/bin/`, `WorstPlanEver/obj/`, `WorstPlanEver.Tests/bin/`, and `WorstPlanEver.Tests/obj/`.
Traces: L-009
Status: accepted


## L-032 Add C# .gitignore for bin and obj build outputs

Date: 2026-12-03
Stage: trim
Type: CHANGE
What: Added `WorstPlanEver/csharp/.gitignore` ignoring `bin/`, `obj/`, `TestResults/`, `.vs/`, and `*.user` to stop build-output churn in git.
Why: Implements accepted proposal `L-031` per user instruction on 2026-12-03.
Basis: ACTUAL
Evidence: User instruction on 2026-12-03 ("We should do a gitignore file"); `WorstPlanEver/csharp/.gitignore`.
Traces: L-031
Status: active


## L-033 Close out WorstPlanEver v0.1 after trim

Date: 2026-12-03
Stage: close
Type: CLOSE
What: Closed out `SPEC.md` v0.1 at Tier T1 with 16 of 16 trim findings applied (`T-001`–`T-006`, `TT-001`–`TT-008`, `TC-001`–`TC-002`) plus accepted proposal `L-031`.
Why: All approved trims and `.gitignore` hygiene changes are green and verified at Tier T1 depth.
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`, `docs/trim/TRIM-REPORT.md`, `docs/trim/BASELINE.md`, and `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped (122 ms) at `84cab07`.
Traces: L-032
Status: active


## L-034 Bump SPEC to v0.2 for gemini-3.1-flash-lite default model and .env fallback

Date: 2026-12-04
Stage: build
Type: PLAN_CHANGE
What: Bumped `SPEC.md` from v0.1 to v0.2, changing the default model in `DC-03` from `gemini-2.5-flash` to `gemini-3.1-flash-lite` and documenting local `.env` fallback for `GEMINI_API_KEY`.
Why: Reflects the user's requested model switch and `.env` key setup on 2026-12-04.
Basis: ACTUAL
Evidence: User instruction on 2026-12-04; `SPEC.md` v0.2 `<change_log>` and `DC-03`.
Traces: R-008, DC-03
Status: active


## L-035 Switch default model to gemini-3.1-flash-lite, add .env fallback, and verify live

Date: 2026-12-04
Stage: build
Type: CHANGE
What: Updated `CliApp.cs` (`DefaultModel = "gemini-3.1-flash-lite"`, `GetEnvironmentVariableOrDotEnv`), `.gitignore` (`.env`), `SPEC.md`, `DESIGN.md`, and `README.md`.
Why: Aligns code and docs with `SPEC.md` v0.2 and enables local `.env` key loading without adding external dependencies.
Basis: ACTUAL
Evidence: `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed, 0 skipped (125 ms); live `WorstPlanEver.exe analyze ..\examples\bad-security-nightmare` (with temporary `trivy.cmd` SARIF shim) -> rendered DC-02 audit report and exited `1`.
Traces: R-008, DC-03, L-034
Status: active


## L-036 Tighten DC-02 finding schema rule in terraform-auditor.xml

Date: 2026-12-04
Stage: build
Type: CHANGE
What: Added an explicit rule in `WorstPlanEver/prompts/terraform-auditor.xml` requiring every `<finding>` to include non-empty `rule_id`, `file`, and positive integer `line` attributes plus non-empty `<cbg_roast>` and `<recommended_fix>` child elements.
Why: Prevents `gemini-3.1-flash-lite` from omitting `<cbg_roast>` on larger multi-finding payloads as observed during live testing on `examples/bad-security-nightmare`.
Basis: ACTUAL
Evidence: User instruction on 2026-12-04; `dotnet test WorstPlanEver.slnx -m:1 --no-restore` -> 22 passed, 0 failed; live `WorstPlanEver.exe analyze ..\examples\bad-security-nightmare` -> rendered audit report and exited `1`.
Traces: R-008, DC-02, D-003
Status: active
