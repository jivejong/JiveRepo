# WorstPlanEver (C#)

Command-line Terraform static analysis orchestrator and audit report generator. Runs `tflint` and `trivy` concurrently, normalizes and deduplicates SARIF 2.1.0 findings with numbered HCL source snippets, and renders an infrastructure audit report in the Jeff Albertson (Comic Book Guy) persona with severity-gated exit codes.

## Prerequisites

- **.NET 11 SDK** (`net11.0`)
- **Static analysis scanners on `PATH`:** `tflint` and/or `trivy`
  - If one scanner is missing, `WorstPlanEver` warns to `stderr` and continues with the other.
  - If neither scanner is installed, it writes an error to `stderr` and exits `2`.
  - `tflint --init` is never invoked automatically; initialize any required `tflint` plugins beforehand.
- **`GEMINI_API_KEY` environment variable** (or a local `.env` file in the working directory) for live AI audits (not required for `--dry-run` or directories with zero findings).

## Usage

```powershell
# Build
dotnet build WorstPlanEver.slnx

# Dry-run without calling Gemini (no GEMINI_API_KEY required)
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --dry-run

# Full developer audit (console output)
$env:GEMINI_API_KEY = "your-api-key"
dotnet run --project WorstPlanEver -- analyze ../examples/bad-lint-slop

# Concise CI pull-request comment in Markdown
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --mode ci --format markdown

# Raw DC-02 XML output
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --format xml
```

### Command & Options

```text
WorstPlanEver analyze [path] [options]
```

| Argument / Option | Values | Default | Description |
| --- | --- | --- | --- |
| `path` | Directory path | `.` | Target directory containing Terraform (`*.tf`) files |
| `--mode` | `dev`, `ci` | `dev` | `dev` for full persona snark; `ci` for concise PR review |
| `--format` | `console`, `markdown`, `xml` | `console` | Output rendering format |
| `--fail-on` | `critical`, `high`, `medium`, `low`, `none` | `high` | Minimum finding severity that triggers exit code `1` |
| `--dry-run` | flag (`bool`) | `false` | Emit normalized findings without calling the AI service |
| `--model` | Gemini model ID | `gemini-3.1-flash-lite` | Model passed to `Google.GenAI` via `IChatClient` |

### Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Pass (zero findings, `--fail-on none`, or no finding meets the `--fail-on` threshold) |
| `1` | One or more normalized findings meet or exceed `--fail-on` |
| `2` | Invalid arguments/path, neither scanner found on `PATH`, fatal scanner error/timeout, missing `GEMINI_API_KEY`, or invalid AI XML |

## Pipeline Behavior

1. **Scanner orchestration (`Scanners/`):** Checks `PATH` for `tflint` and `trivy`, short-circuits to zero findings if `<path>` contains no `*.tf` files recursively, and executes available scanners concurrently (`tflint --format=sarif` and `trivy config --format sarif <path>`) under a 60-second timeout.
2. **Normalization (`Normalization/`):** Parses SARIF 2.1.0 with source-generated `System.Text.Json`, maps severities (`Critical`, `High`, `Medium`, `Low`) via CVSS `security-severity` / explicit properties / tags / `result.level`, deduplicates on POSIX relative `(FilePath, StartLine, RuleId)`, attaches ±3-line numbered HCL snippets capped at 25 lines, and caps AI payloads to the top 25 findings by severity (reporting the omitted count).
3. **AI audit (`Auditor/`):** Embeds `../prompts/persona-core.md` and `../prompts/terraform-auditor.xml` into the assembly, enforces the artifact-only critique guardrail, calls Gemini through `Microsoft.Extensions.AI.IChatClient`, strips optional markdown fences, and validates `<terraform_audit>` XML strictly with `XDocument` (fail-fast, no retries). Zero findings and `--dry-run` skip all AI calls.
4. **Rendering & exit gating (`Rendering/`, `ExitGate.cs`):** Renders `console` (`Spectre.Console`), `markdown`, or well-formed `xml`, then evaluates all normalized findings against `--fail-on`.

## Testing

The `xUnit` suite runs completely offline using mock SARIF fixtures and a fake `IChatClient` (no `tflint`, `trivy`, or `GEMINI_API_KEY` needed):

```powershell
dotnet test WorstPlanEver.slnx
```

## Project Layout

```text
WorstPlanEver/csharp/
├── WorstPlanEver.slnx
├── SPEC.md                        # Requirements specification (v0.1, Tier T1)
├── AGENTS.md                      # Working rules and constraints
├── docs/
│   ├── KICKOFF/                   # DESIGN.md and PLAN.md
│   ├── trim/                      # TRIM-REPORT.md and BASELINE.md
│   ├── CLOSE-OUT.md               # Final close-out report
│   └── ENGINEERING_LOG.md         # Decision, slice, trim, and close-out log
├── WorstPlanEver/
│   ├── Program.cs                 # Composition root
│   ├── Models.cs                  # Shared enums and records
│   ├── ExitGate.cs                # Severity-threshold exit code evaluator
│   ├── Cli/                       # System.CommandLine entry point and pipeline
│   ├── Scanners/                  # PATH lookup, .NET 11 ProcessRunner, orchestrator
│   ├── Normalization/             # Source-gen SARIF models, normalizer, snippets, capper
│   ├── Auditor/                   # Embedded prompt loader, XML parser, Gemini auditor
│   └── Rendering/                 # Console/Markdown/XML audit & dry-run renderers
└── WorstPlanEver.Tests/           # Offline xUnit acceptance suite (S001–S005 + TestFixtures)
```
