# Worst.Plan.Ever

Terraform scanners report problems that are easy to scroll past. This one has a comic shop
clerk read them out to you.

## Description

WorstPlanEver is a command-line tool that runs `tflint` and `trivy` against a Terraform
directory, merges their findings with the surrounding source lines, and exits with a
severity-gated status code. It can also ask Gemini to write the audit report in the voice of
Jeff Albertson, the Comic Book Guy from The Simpsons.

It recommends fixes and never edits your Terraform files.

## Implementations

The same tool is built twice, to learn a new language (**Go**, a core language in DevOps and
infrastructure tooling) by comparing it with a familiar one (**C#**) on the exact same
problem.

- **[C#](csharp/README.md):** .NET 11, the reference baseline.
- **[Go](go/README.md):** Go 1.27, built as a single static binary.

Each follows its own copy of the specification (v0.2, Tier `T1`):
[C#](csharp/SPEC.md) and [Go](go/SPEC.md).

## Design/Architecture

Both implementations run the same pipeline:

1. **Scan.** Find `tflint` and `trivy` on `PATH` and run them concurrently with a 60-second
   timeout. A directory with no `*.tf` files reports zero findings without running them.
2. **Normalize.** Parse their SARIF 2.1.0 output, map severities to Critical, High, Medium
   or Low, and merge duplicates sharing a file, line and rule. Each finding gets ±3 lines of
   numbered source, capped at 25 lines.
3. **Audit.** Send the 25 most severe findings to Gemini, with a count of any left out, and
   validate the XML reply strictly, with no retries. Zero findings and `--dry-run` skip this
   step.
4. **Render and gate.** Print the report as console text, Markdown or XML, then check every
   finding against `--fail-on`.

Both builds embed the same two files from `prompts/`: `persona-core.md`, which holds the
voice and the rule that criticism targets the infrastructure and never the person, and
`terraform-auditor.xml`, which defines the XML the model must return.

### C# and Go side by side

| Aspect | C# | Go |
|---|---|---|
| **Runtime and packaging** | .NET 11 (`net11.0`) executable | Go 1.27 single static binary |
| **CLI parsing** | `System.CommandLine` | `github.com/spf13/cobra` |
| **Subprocess and concurrency** | `Process`, `Task.WhenAll`, `CancellationToken` | `os/exec`, `errgroup`, `context.WithTimeout` |
| **SARIF JSON and audit XML** | Source-generated `System.Text.Json`, `XDocument` | `encoding/json`, `encoding/xml` |
| **AI integration** | `Google.GenAI` behind `IChatClient` | `google.golang.org/genai` behind a local `ai.Auditor` interface |
| **Prompt embedding** | `<EmbeddedResource>` linked from `../../prompts/` | `go:generate` sync into `embed.FS` |
| **Terminal rendering** | `Spectre.Console` | `text/tabwriter` and plain text |
| **Error handling** | Exceptions, caught at the boundary and mapped to exit codes | Returned `error` values, mapped to exit codes |
| **Offline tests** | xUnit with mock SARIF and a fake `IChatClient` | `testing`, table-driven, with mock `Runner` and `Auditor` |
| **Footprint** | 1,445 source and 581 test lines (24 `.cs` files) | 1,258 source and 561 test lines (17 `.go` files) |

## Quick start

A dry run needs one scanner and no API key. Pick a build.

C#:

```powershell
cd csharp
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --dry-run
```

Go (Windows PowerShell):

```powershell
cd go
go build -o WorstPlanEver.exe ./cmd/worstplanever
.\WorstPlanEver.exe analyze ..\examples\bad-security-nightmare --dry-run
```

The example has problems on purpose, so expect exit code `1`.

## Requirements

- The .NET 11 SDK for C#, or Go 1.27+ for Go
- `tflint`, `trivy` or both on `PATH`. With only one, the tool warns and carries on. With
  neither, it exits `2`.
- Any `tflint` plugins you need, already initialized. The tool never runs `tflint --init`.
- A Gemini API key, only for a live audit that has findings

## Configuration

| Variable | Needed for | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Live audits with findings | Gemini API key. Never commit it. |

The C# build also reads this from a `.env` file in the working directory when the variable is
unset. The Go build reads the environment only.

## Usage

```text
WorstPlanEver analyze [path] [options]
```

| Argument or option | Values | Default | Description |
|---|---|---|---|
| `path` | directory | `.` | Terraform directory to analyze |
| `--mode` | `dev`, `ci` | `dev` | `dev` for full persona snark, `ci` for a concise pull-request brief |
| `--format` | `console`, `markdown`, `xml` | `console` | Output format |
| `--fail-on` | `critical`, `high`, `medium`, `low`, `none` | `high` | Lowest severity that causes exit code `1` |
| `--dry-run` | flag | `false` | Print normalized findings without calling Gemini |
| `--model` | Gemini model ID | `gemini-3.1-flash-lite` | Model for the audit |

| Exit code | Meaning |
|---|---|
| `0` | Pass: no findings, `--fail-on none`, or nothing meets the threshold |
| `1` | At least one finding meets or exceeds `--fail-on` |
| `2` | Invalid arguments or path, no scanner found, scanner failure or timeout, missing API key, or an AI or XML error |

How you invoke it depends on the build: see [C#](csharp/README.md#usage) or
[Go](go/README.md#usage).

## Layout

```text
WorstPlanEver/
├── csharp/      C# implementation
├── go/          Go implementation
├── prompts/     shared persona guardrail and auditor prompt
└── examples/    sample Terraform: bad-lint-slop, bad-security-nightmare, good-mint-state
```

## Skills and Technologies Demonstrated

- One specification implemented in C# and Go
- CLI design with severity-gated exit codes for CI
- Concurrent subprocess orchestration with timeouts
- SARIF parsing, deduplication and source extraction
- LLM integration with a strict XML contract and a shared guardrail prompt
- Offline testing with mocked scanners and AI clients

## Notes

- **A live audit sends snippets of your Terraform to Gemini**, including any hardcoded
  secrets that sit near a finding. Use `--dry-run` to keep your code on your machine.
- With `--dry-run --format xml`, the root element is `<findings>` in the C# build and
  `<normalized_findings>` in the Go build.

## Attribution

- Scanners: [TFLint](https://github.com/terraform-linters/tflint) and
  [Trivy](https://trivy.dev)
- Report generation: [Google Gemini](https://ai.google.dev)
- Jeff Albertson and The Simpsons belong to their owners. This is a non-commercial portfolio
  project, not affiliated with or endorsed by Fox or Disney.
- License: [MIT](license)
