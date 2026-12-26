# WorstPlanEver (C#)

The familiar half of the experiment: the .NET build that the Go build gets compared against.

## Description

The C# implementation of [WorstPlanEver](../README.md). The project README covers what the
tool does, its options, exit codes, configuration and warnings.

## Design/Architecture

`Program.cs` wires things together and `Cli/CliApp.cs` runs the
[shared pipeline](../README.md#designarchitecture):

- **`Scanners/`** finds the scanners on `PATH` and runs them as subprocesses.
- **`Normalization/`** reads SARIF with source-generated `System.Text.Json`, then
  deduplicates, extracts snippets and caps the AI payload.
- **`Auditor/`** embeds the prompts from `../prompts/` into the assembly, so the tool runs
  from any directory. It calls Gemini through `Microsoft.Extensions.AI.IChatClient`, strips
  markdown fences and validates the `<terraform_audit>` XML with `XDocument`.
- **`Rendering/`** and **`ExitGate.cs`** print the result and pick the exit code.

## Quick start

Run from `WorstPlanEver/csharp/`:

```powershell
dotnet build WorstPlanEver.slnx
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --dry-run
```

## Requirements

The .NET 11 SDK, plus the [shared requirements](../README.md#requirements).

## Usage

Set your key for live audits:

```powershell
$env:GEMINI_API_KEY = "your-api-key"
```

Full developer audit:

```powershell
dotnet run --project WorstPlanEver -- analyze ../examples/bad-lint-slop
```

Concise pull-request comment in Markdown:

```powershell
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --mode ci --format markdown
```

Raw audit XML:

```powershell
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --format xml
```

See the [option table](../README.md#usage) for the rest.

## Tests

```powershell
dotnet test WorstPlanEver.slnx
```

The xUnit suite runs offline with mock SARIF fixtures and a fake `IChatClient`. It needs no
`tflint`, `trivy` or `GEMINI_API_KEY`.

## Layout

```text
csharp/
├── WorstPlanEver.slnx
├── WorstPlanEver/          the tool
│   ├── Program.cs          composition root
│   ├── Models.cs           shared enums and records
│   ├── ExitGate.cs         severity threshold to exit code
│   ├── Cli/                command line and pipeline
│   ├── Scanners/           PATH lookup, process runner, orchestrator
│   ├── Normalization/      SARIF models, normalizer, snippets, capper
│   ├── Auditor/            prompt loader, XML parser, Gemini auditor
│   └── Rendering/          audit and dry-run output
├── WorstPlanEver.Tests/    offline xUnit tests
├── docs/                   design, plan, trim report, close-out, engineering log
├── SPEC.md                 requirements
└── AGENTS.md               working rules
```
