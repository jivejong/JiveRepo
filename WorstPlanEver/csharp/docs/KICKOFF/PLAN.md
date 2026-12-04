# PLAN: WorstPlanEver (SPEC version: 0.1)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| --- | --- | --- | --- | --- | --- | --- |
| SP-001 | Verify .NET 11 SDK, `Process.RunAndCaptureTextAsync`, and `Google.GenAI` `IChatClient` API | R-002, R-004, R-008 | Confirmed SDK + API notes recorded in `DESIGN.md` and `ENGINEERING_LOG.md` | `dotnet --list-sdks` includes `11.x` and a scratch `net11.0` build compiles `Process.RunAndCaptureTextAsync` plus `Google.GenAI` + `Microsoft.Extensions.AI` with confirmed `IChatClient` wiring | S | none |
| S-001 | Walking skeleton: CLI scaffold, validation, zero-findings pass, and exit gate | R-001, R-009, R-011, R-012, R-013 | Runnable `WorstPlanEver analyze` CLI with passing unit tests | `dotnet test --filter Category=S001` passes AND `dotnet run --project WorstPlanEver -- analyze ./nonexistent` prints invalid path to stderr and exits `2` | S | SP-001 |
| S-002 | Parallel scanner orchestration, PATH degradation, zero-`.tf` fast-path, and fatal handling | R-002, R-003, R-004 | Offline-tested `tflint`/`trivy` runner wired into CLI pipeline | `dotnet test --filter Category=S002` passes (covering both scanners, 1 missing scanner warning, 0 scanners exit `2`, zero `.tf` exit `0`, fatal exit code, and 60s timeout) | M | S-001 |
| S-003 | SARIF 2.1.0 normalization, dedupe, HCL snippet extraction, capping, and `--dry-run` | R-002, R-005, R-006, R-007, R-011, R-013, R-014 | `WorstPlanEver analyze --dry-run` emits normalized findings with snippets and exit gating | `dotnet test --filter Category=S003` passes (mock `tflint`/`trivy` SARIF fixtures verify CVSS mapping, dedupe, lines 7–13 & 25-line cap, 40→25+15 cap, `--dry-run` formats without API key, and `--fail-on` exit `0`/`1`) | M | S-002 |
| S-004 | Embedded prompt assembly, Gemini `IChatClient` auditor, and strict `DC-02` XML parsing | R-008, R-009, R-010, R-012, R-014 | Offline-tested AI audit orchestrator with `persona-core.md` guardrail and `DC-02` parser | `dotnet test --filter Category=S004` passes (fake `IChatClient` verifies embedded guardrail, `mode=dev|ci`, `omitted_findings_count`, fence-stripped XML parsing, malformed XML → exit `2`, zero findings → 0 AI calls, missing `GEMINI_API_KEY` → exit `2`) | M | S-003 |
| S-005 | Full `AuditReport` renderers (`console`, `markdown`, `xml`) and end-to-end pipeline wiring | R-008, R-009, R-011, R-012, R-013 | Complete CLI rendering `console`, `markdown`, and raw `xml` reports end-to-end | `dotnet test` passes all suites (including end-to-end `console`/`markdown`/`xml` rendering with `XDocument.Parse` validation on `--format xml`) and `dotnet build` completes with zero errors | S | S-004 |

Total effort: 4.5 sessions (3×S = 1.5, 3×M = 3.0); no appetite constraint in SPEC.md.
Notes:
- Live end-to-end smoke runs against `../examples/*` require `tflint` and/or `trivy` on `PATH` and `GEMINI_API_KEY` (not currently installed on this workstation); all slice done checks run offline via `xUnit`.
- If `SP-001` finds `.NET 11` SDK or `Process.RunAndCaptureTextAsync` unavailable, stop and revisit `D-002` before starting `S-001`.

## SP-001 Verify .NET 11 SDK, `Process.RunAndCaptureTextAsync`, and `Google.GenAI` `IChatClient` API

Builds: Timeboxed verification confirming `11.x` SDK installation, the exact `Process.RunAndCaptureTextAsync` method signature/timeout behavior, and whether `Google.GenAI` exposes a native `IChatClient` extension or needs a thin adapter class.
Touches: Build environment only (disposable scratch project removed after recording results in `DESIGN.md` and `docs/ENGINEERING_LOG.md`).
Interfaces: `Process.RunAndCaptureTextAsync` (`D-002`), `Microsoft.Extensions.AI.IChatClient` backed by `Google.GenAI` (`D-006`, `R-008`).
Not in this slice: Production `WorstPlanEver` solution or code (`S-001`–`S-005`); `PublishAot=true` testing (`later`).

## S-001 Walking skeleton: CLI scaffold, validation, zero-findings pass, and exit gate

Builds: Solution and project scaffold (`WorstPlanEver`, `WorstPlanEver.Tests`) with embedded prompt resources (`../prompts/persona-core.md`, `../prompts/terraform-auditor.xml`); `analyze [path]` CLI parsing and validation rejecting missing paths (`R-001`) and unrecognized `--fail-on`, `--mode`, or `--format` values to stderr with exit `2` (`R-011`, `R-012`, `R-013`); `ExitGate` severity threshold evaluation returning `0` or `1` (`R-011`); stubbed zero-findings execution path emitting a zero-findings pass message and exiting `0` (`R-009`).
Touches: `Cli`, `ExitGate`, `Rendering` (zero-findings pass message), `WorstPlanEver.Tests`.
Interfaces: CLI command `WorstPlanEver analyze [path]` with `--mode`, `--format`, `--fail-on`, `--dry-run`, `--model` and exit codes `0`/`1`/`2` (`DC-03`, `D-001`); `Severity` enum (`Critical`, `High`, `Medium`, `Low`) and `FailOnThreshold` (`Critical`, `High`, `Medium`, `Low`, `None`) (`DC-01`, `R-011`); `ExitGate.Evaluate(IReadOnlyList<NormalizedFinding>, FailOnThreshold) -> int` (`R-011`).
Not in this slice: Subprocess scanner execution (`S-002`), SARIF parsing/snippets (`S-003`), AI client calls (`S-004`), full `AuditReport` renderers (`S-005`), config file loading (`non_goals` / T1).

## S-002 Parallel scanner orchestration, PATH degradation, zero-`.tf` fast-path, and fatal handling

Builds: `IScannerLocator` resolving `tflint` and `trivy` on `PATH` (handling Windows `.exe` and POSIX names); `IProcessRunner` wrapping `Process.RunAndCaptureTextAsync` with a shared 60-second timeout; `ScannerOrchestrator` that exits `2` when zero scanners exist (`R-003`), warns to stderr and continues when one scanner is absent (`R-003`), short-circuits to zero findings when `<target>` has zero `*.tf` files recursively (`R-002`, `D-004`), executes installed scanners concurrently (`tflint --format=sarif` with `WorkingDirectory = target` accepting exit `0`/`2`; `trivy config --format sarif <target>` accepting exit `0`) (`R-002`, `D-006`), and aborts with stderr diagnostics and exit `2` on fatal scanner exit codes or timeout (`R-004`).
Touches: `Scanners`, `Cli` (pipeline wiring), `WorstPlanEver.Tests`.
Interfaces: `IScannerLocator.FindExecutable(string name) -> string?` (`D-001`, `R-003`); `IProcessRunner.RunAsync(ProcessCommand, CancellationToken) -> Task<ProcessOutput>` (`D-001`, `D-002`, `R-002`, `R-004`); `ScannerOrchestrator.RunAsync(string targetDir, TextWriter stderr, CancellationToken) -> Task<IReadOnlyList<RawScannerOutput>>` (`D-004`, `D-006`, `R-002`, `R-003`, `R-004`).
Not in this slice: SARIF JSON deserialization (`S-003`), automatic `tflint --init` (`D-006` / Rejected), scanner binary auto-installation (`non_goals`).

## S-003 SARIF 2.1.0 normalization, dedupe, HCL snippet extraction, capping, and `--dry-run`

Builds: Source-generated `System.Text.Json` SARIF 2.1.0 models and `SarifNormalizer` mapping `tflint` and `trivy` outputs into `NormalizedFinding` (`DC-01`) with CVSS/property + `result.level` severity mapping (`D-004`), POSIX relative path normalization, and `(FilePath, StartLine, RuleId)` deduplication keeping highest severity and richest `HelpUri`/`Message` (`R-005`, `D-004`); `SnippetExtractor` attaching ±3-line numbered HCL context clamped to file bounds and capped at 25 lines (`R-006`); `FindingCapper` sorting by descending severity and capping at top 25 + `OmittedCount` (`R-014`); `--dry-run` renderer outputting normalized findings in `console` (`Spectre.Console`), `markdown`, or `xml` (`<findings>`) without AI calls or `GEMINI_API_KEY` (`R-007`, `R-013`, `D-003`) while applying `ExitGate` (`R-011`).
Touches: `Normalization`, `Rendering` (dry-run formats), `Cli` (pipeline wiring), `WorstPlanEver.Tests`.
Interfaces: `NormalizedFinding` record (`DC-01`), `SarifJsonContext : JsonSerializerContext` (`D-004`, `R-002`), `SarifNormalizer.Normalize(IReadOnlyList<RawScannerOutput>, string targetDir) -> IReadOnlyList<NormalizedFinding>` (`R-005`, `R-006`, `D-004`), `FindingCapper.Cap(IReadOnlyList<NormalizedFinding>, int max = 25) -> CappedFindings` (`R-014`), `IDryRunRenderer.Render(IReadOnlyList<NormalizedFinding>, OutputFormat, TextWriter)` (`R-007`, `R-013`, `D-003`).
Not in this slice: AI prompt assembly or `IChatClient` invocation (`S-004`), full `AuditReport` rendering (`S-005`), automatic HCL editing (`non_goals`).

## S-004 Embedded prompt assembly, Gemini `IChatClient` auditor, and strict `DC-02` XML parsing

Builds: `PromptLoader` reading embedded `persona-core.md` and `terraform-auditor.xml` and replacing `<!-- Include prompts/methodologies/persona-core.md here -->` (failing fast if missing) (`R-010`, `D-005`); `AuditRequestBuilder` serializing `<audit_request mode="{dev|ci}" omitted_findings_count="{N}">` with top ≤25 findings and snippets (`R-012`, `R-014`, `D-005`); `AuditXmlParser` stripping optional markdown fences and validating `<terraform_audit>` with `XDocument` (exit `2` + stderr diagnostic on malformed XML, no retries) (`R-008`, `DC-02`, `D-003`); `TerraformAuditor` calling `IChatClient` (`R-008`) only when findings are non-empty (`R-009`), validating `GEMINI_API_KEY` presence before live calls (`R-008`, `DC-03`), and `GeminiClientFactory` implementing the `SP-001`-confirmed `Google.GenAI` ↔ `IChatClient` wiring (`D-006`).
Touches: `Auditor`, `Cli` (`GEMINI_API_KEY` + `--model` wiring), `WorstPlanEver.Tests`.
Interfaces: `AuditReport` & `AuditFinding` records (`DC-02`), `PromptLoader.LoadSystemPrompt() -> string` (`R-010`, `D-005`), `AuditRequestBuilder.BuildUserPrompt(CappedFindings, AudienceMode) -> string` (`R-012`, `R-014`, `D-005`), `AuditXmlParser.Parse(string rawResponse) -> AuditReport` (`DC-02`, `D-003`), `TerraformAuditor.AuditAsync(CappedFindings, AudienceMode, CancellationToken) -> Task<AuditReport>` using `IChatClient` (`R-008`, `D-006`).
Not in this slice: Final `console`/`markdown`/`xml` rendering of `AuditReport` (`S-005`), retry/backoff policies (T1 assumption), RAG ledger persistence (`later`).

## S-005 Full `AuditReport` renderers (`console`, `markdown`, `xml`) and end-to-end pipeline wiring

Builds: `ConsoleReportRenderer` (`Spectre.Console` verdict panels, severity badges, per-finding roast + HCL fix), `MarkdownReportRenderer` (PR-ready Markdown with fenced `hcl` snippets), and `XmlReportRenderer` (emitting ONLY well-formed `DC-02` `<terraform_audit>` XML to stdout with zero extra prose/ANSI) (`R-008`, `R-013`, `D-003`); zero-findings pass rendering across all three formats (`R-009`, `R-013`); final `Program` pipeline connecting all six components and `ExitGate` (`R-011`, `D-001`) with end-to-end offline tests across modes, formats, and exit codes.
Touches: `Rendering`, `Cli`, `WorstPlanEver.Tests`.
Interfaces: `IReportRenderer.RenderAudit(AuditReport, OutputFormat, TextWriter)` and `IReportRenderer.RenderZeroFindings(OutputFormat, TextWriter)` (`R-008`, `R-009`, `R-013`, `DC-02`, `D-001`, `D-003`); `WorstPlanEver analyze` full CLI contract (`DC-03`, `R-011`, `R-012`, `R-013`).
Not in this slice: Native AOT publishing (`later`), GitHub PR API posting (`non_goals`), MCP server wrapper (`later`).

## Gate report (2026-12-03)

1. pass: All 14 active R-IDs (`R-001`–`R-014`) appear in at least one slice (`S-001`–`S-005`).
2. pass: Every slice (`SP-001`, `S-001`–`S-005`) traces to active R-IDs.
3. pass: All 6 design decisions (`D-001`–`D-006`) have `Basis: ACTUAL` and explicit R-ID/constraint traces.
4. pass: Design-blocking open questions are resolved (Native AOT deferred, no `tflint --init`) or converted to `SP-001`.
5. pass: All 12 `SPEC.md` constraints appear verbatim with basis in `AGENTS.md` `## Project constraints`.
6. pass: No slice is size `L` (3×`S`, 3×`M`; 4.5 sessions total).
7. na: Greenfield situation; no `to_delete` or `invariants_to_preserve` directives apply.
8. pass: `docs/ENGINEERING_LOG.md` drafted with `log_standard@2` header and `L-001`–`L-006` covering `D-001`–`D-006` (`SP-001` result will be appended when executed in build).
9. pass: Every slice (`SP-001`, `S-001`–`S-005`) has a full detail block and every `Interfaces` line cites D-IDs, R-IDs, or `DC-01`–`DC-03`.
Summary: Decided on a single-assembly linear C#/.NET 11 pipeline (`WorstPlanEver` + `WorstPlanEver.Tests`) with thin offline test seams, strict fail-fast `DC-02` XML validation, format-aware `--dry-run`, CVSS-backed SARIF severity mapping with `(FilePath, StartLine, RuleId)` deduplication, embedded prompt placeholder assembly, and concurrent `tflint`/`trivy` execution behind `IChatClient`. Gated `.NET 11` / `Process.RunAndCaptureTextAsync` / `Google.GenAI` verification on pre-build spike `SP-001`. Deferred `PublishAot=true`, MCP server mode, Go port, and RAG ledger persistence to `later`; excluded auto-fixing HCL, GitHub PR posting, scanner installation, and `tflint --init`. `SPEC.md` remains v0.1 unchanged.
