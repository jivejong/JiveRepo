# DESIGN: WorstPlanEver (SPEC version: 0.2)

## Shape

1. Two projects in `WorstPlanEver/csharp/`: executable `WorstPlanEver` and xUnit test suite `WorstPlanEver.Tests`, using manual composition in `Program` (no DI container).
2. `Cli`: parses `analyze <path>` and options (`DC-03`), validates path (`R-001`) and option enums (`R-011`–`R-013`), and maps exit codes `0`, `1`, and `2`.
3. `Scanners`: locates `tflint` and `trivy` via `IScannerLocator` (`R-003`), fast-paths directories with zero `*.tf` files (`R-002`), and runs available scanners concurrently via `IProcessRunner` under a 60s timeout (`R-002`, `R-004`).
4. `Normalization`: deserializes SARIF 2.1.0 with source-generated `System.Text.Json`, maps severities (`DC-01`), deduplicates on `(FilePath, StartLine, RuleId)` (`R-005`), extracts ±3-line snippets capped at 25 lines (`R-006`), and sorts/caps top 25 findings with omitted count (`R-014`).
5. `Auditor`: loads embedded `persona-core.md` and `terraform-auditor.xml` (`R-010`), builds `<audit_request>` with `--mode` (`R-012`), invokes `IChatClient` (`R-008`), skips on `--dry-run` (`R-007`) or zero findings (`R-009`), and parses/validates `<terraform_audit>` XML (`DC-02`).
6. `Rendering`: renders `console` (`Spectre.Console`), `markdown`, or `xml` for full audits (`R-013`), dry-runs (`R-007`), and zero-findings passes (`R-009`).
7. `ExitGate`: evaluates all normalized findings against `--fail-on` to return exit code `0` or `1` (`R-011`).
8. Data flow: `CLI args → Path & Scanner Check → Parallel SARIF Capture → NormalizedFinding[] → [Zero-Findings | Dry-Run | AI AuditReport] → Renderer → ExitGate`.

## Decisions

### D-001 Single-assembly linear pipeline with thin test seams

Decision: Implement `WorstPlanEver` as one executable project with six linear pipeline components wired manually in `Program` behind thin interfaces (`IScannerLocator`, `IProcessRunner`, `IChatClient`, `IReportRenderer`), tested directly by `WorstPlanEver.Tests`.
Options: Multi-project clean architecture with DI (unnecessary boilerplate for a T1 single-command CLI) | Single project with `Microsoft.Extensions.Hosting` (adds hosting package overhead not required by any R-ID)
Why: Satisfies all requirements and offline xUnit testing with the fewest assemblies and dependencies while preserving future Native AOT compatibility.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011, R-012, R-013, R-014 | constraint: xUnit offline testing, AOT-compatible libraries, PascalCase C# naming
Revisit when: A second entry point (such as the deferred MCP server) requires shared library packaging.
Status: active

### D-002 Target .NET 11 runtime and Process.RunAndCaptureTextAsync gated by spike

Decision: Retain `net11.0` and `Process.RunAndCaptureTextAsync` per `SPEC.md` and gate implementation on `SP-001` verifying the .NET 11 SDK and API surface on the build host.
Options: Switch to `net10.0` with classic `Process` async stream capture (alters a `given` constraint and requires Requirements change mode under D5)
Why: Preserves the given runtime and chosen subprocess constraints without silently changing `SPEC.md` while addressing that only SDK `10.0.115` is currently installed on the machine.
Basis: ACTUAL
Traces: R-002, R-004 | constraint: Language and runtime (.NET 11 / net11.0, C# 15), Process.RunAndCaptureTextAsync
Revisit when: `SP-001` shows .NET 11 SDK or `Process.RunAndCaptureTextAsync` is unavailable or incompatible with required packages.
Status: active

### D-003 Fail-fast AI XML validation and format-aware dry-run rendering

Decision: Strip markdown fences and parse AI responses strictly with `XDocument` against `DC-02` (exiting `2` with stderr diagnostics and no retries on failure), and render `--dry-run` normalized findings in the requested `--format` (`console` Spectre table+snippets, `markdown` list+snippets, `xml` normalized `<findings>`) while still applying `--fail-on`.
Options: Fall back to raw LLM text in `console`/`markdown` on parse failure (weakens `DC-02` guarantee in `R-008` and hides CI failures) | Emit JSON-only for `--dry-run` (ignores `--format` for users previewing terminal or Markdown output)
Why: Enforces `DC-02` and `R-013` well-formed XML guarantees under T1's no-retry assumption and keeps `--dry-run` consistent with `--format` and `--fail-on`.
Basis: ACTUAL
Traces: R-007, R-008, R-011, R-013, DC-02, DC-03 | constraint: Spectre.Console rendering
Revisit when: Tier escalates to T2 and structured-output retry policies are added.
Status: active

### D-004 Scanner-first zero-tf fast-path, CVSS-backed SARIF severity mapping, and deterministic deduplication

Decision: Verify scanner presence on `PATH` first (exit `2` if zero installed), short-circuit to zero-findings exit `0` when `<target>` contains zero `*.tf` files recursively, map SARIF severity via `rule.properties.security-severity` CVSS thresholds (`>=9.0` Critical, `>=7.0` High, `>=4.0` Medium, `<4.0` Low; or explicit severity property/tag) with `result.level` fallback (`error`→High, `warning`→Medium, `note`/`none`→Low), and deduplicate on normalized POSIX relative `(FilePath, StartLine, RuleId)` keeping highest severity and richest metadata.
Options: Always invoke scanners on empty directories and map severity strictly from SARIF `result.level` (collapses Trivy `CRITICAL` and `HIGH` because both emit `level="error"`, breaking `--fail-on critical` and Critical-first ranking)
Why: Preserves exact `R-002`/`R-003` precedence, distinguishes all four `DC-01` severities for `R-011`/`R-014`, and guarantees deterministic `R-005` deduplication.
Basis: ACTUAL
Traces: R-002, R-003, R-005, R-006, R-011, R-014, DC-01 | constraint: System.Text.Json source-generated SARIF deserialization
Revisit when: A third scanner is added whose SARIF severity metadata uses a different property schema.
Status: active

### D-005 Embedded prompt placeholder substitution and XML audit request payload

Decision: Embed `../prompts/persona-core.md` and `../prompts/terraform-auditor.xml` as assembly `<EmbeddedResource>` items, assemble the system prompt by replacing `<!-- Include prompts/methodologies/persona-core.md here -->` (failing fast if missing), and send the top ≤25 findings as `<audit_request mode="{dev|ci}" omitted_findings_count="{N}">` with numbered HCL snippets.
Options: Pass `persona-core.md` and `terraform-auditor.xml` as separate system messages with a JSON user payload (ignores the existing XML include placeholder and `mode`/`omitted_findings_count` contract in `terraform-auditor.xml`)
Why: Directly matches the existing prompt assets and guarantees the `R-010` safety guardrail, `R-012` audience mode, and `R-014` omitted-findings count are always present.
Basis: ACTUAL
Traces: R-008, R-010, R-012, R-014, DC-02 | constraint: Embedded prompt assets, shared persona-core.md guardrail
Revisit when: Prompt assets migrate away from XML placeholder inclusion.
Status: active

### D-006 Concurrent scanner execution and IChatClient-only Gemini adapter boundary

Decision: Run `tflint --format=sarif` (with `WorkingDirectory = <target>`, never invoking `tflint --init`) and `trivy config --format sarif <target>` concurrently via `Task.WhenAll` under a shared 60s timeout (timeout → exit `2`), and isolate `Google.GenAI` behind `IChatClient` (using a built-in extension if verified by `SP-001`, otherwise a thin `GeminiChatClient : IChatClient` wrapper).
Options: Pass `--chdir` + `--recursive` to `tflint` and unconditionally write a custom `IChatClient` wrapper (introduces unrequested recursive `tflint` scanning and risks duplicating official SDK integration)
Why: Matches the exact SPEC scanner commands, enforces `R-002`/`R-004` timeouts and exit-code semantics (`tflint` 0/2 vs fatal; `trivy` 0 vs fatal), and keeps `Auditor` provider-agnostic.
Basis: ACTUAL
Traces: R-002, R-003, R-004, R-008, DC-03 | constraint: tflint/trivy subprocesses, Microsoft.Extensions.AI (IChatClient) backed by Google.GenAI
Revisit when: Multi-directory recursive `tflint` scanning or a second LLM provider is added.
Status: active

## Spikes

### SP-001 Verify .NET 11 SDK, Process.RunAndCaptureTextAsync, and Google.GenAI IChatClient API

Blocks: D-002, D-006, S-001
Timebox: one session
Exit: `dotnet --list-sdks` includes `11.x`, a minimal `net11.0` console build compiles and calls `Process.RunAndCaptureTextAsync` with a `CancellationToken`, and `Google.GenAI` + `Microsoft.Extensions.AI` restore cleanly with a confirmed `IChatClient` wiring path (native extension vs thin adapter).
Result: Passed on `.NET 11.0.100` (2026-12-03). `dotnet --list-sdks` includes `11.0.100 [C:\Program Files\dotnet\sdk]`; `Process.RunAndCaptureTextAsync(ProcessStartInfo startInfo, CancellationToken cancellationToken = default)` (returning `Task<ProcessTextOutput>` with `ExitStatus.ExitCode`, `ExitStatus.Canceled`, `StandardOutput`, `StandardError`) compiled and ran cleanly on `net11.0` when both `RedirectStandardOutput = true` and `RedirectStandardError = true` are set on `ProcessStartInfo` (omitting either throws `InvalidOperationException`). `Google.GenAI` `2.3.0` + `Microsoft.Extensions.AI` `11.0.1` restored and compiled cleanly on `net11.0`, exposing `Microsoft.Extensions.AI.GoogleGenAIExtensions.AsIChatClient(Client client, string? defaultModelId = null)` returning `Microsoft.Extensions.AI.GoogleGenAIChatClient` (no custom adapter needed).

## Assumptions

- Tier is T1: boundary validation, clear errors, Must-requirement tests; no HTTP/LLM retries or config file system (`SPEC.md` open assumption).
- Defaults from `SPEC.md`: model `gemini-3.1-flash-lite` (reading `GEMINI_API_KEY` from environment or local `.env`), subprocess timeout `60s`, snippet window ±3 lines capped at 25 lines, AI payload cap top 25 findings, `--fail-on high`, `--mode dev`, `--format console`.
- Native AOT (`PublishAot=true`) is deferred to `later` for v0.1; code still uses AOT-safe `System.CommandLine` and source-generated `System.Text.Json`.
- `tflint --init` is never invoked automatically; host/CI environments pre-initialize `tflint` plugins and provide `tflint`/`trivy` on `PATH` for live runs (unit tests run offline with mock SARIF fixtures).

## Open questions

None. (All design-blocking questions are resolved or captured in `SP-001`.)

## Rejected (do not revisit without new evidence)

- Multi-project clean architecture / `Microsoft.Extensions.Hosting` DI container: unnecessary indirection and dependency weight for a T1 single-command CLI.
- Raw LLM text fallback on malformed XML: violates `DC-02` validation (`R-008`) and hides failures in CI.
- JSON-only `--dry-run` output: ignores user `--format` selection during local/CI dry-runs.
- SARIF `result.level`-only severity mapping: collapses Trivy `CRITICAL` and `HIGH` severities.
- Separate system messages + JSON findings payload: conflicts with `terraform-auditor.xml`'s include placeholder and XML attribute contract.
- Automatic `tflint --init` or implicit `tflint --recursive`: outside SPEC scope; host/CI owns plugin setup.
- Enforcing `PublishAot=true` in v0.1: deferred to `later` to avoid third-party SDK trimming friction.
