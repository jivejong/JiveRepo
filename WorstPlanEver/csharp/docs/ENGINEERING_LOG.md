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