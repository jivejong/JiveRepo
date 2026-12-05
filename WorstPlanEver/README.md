# Worst.Plan.Ever

WorstPlanEver is a command-line Terraform static analysis orchestrator and audit report generator. It runs local `tflint` and `trivy` scanners against a Terraform directory, normalizes and deduplicates their SARIF 2.1.0 findings with numbered HCL source snippets, optionally generates an audit report in the Jeff Albertson (Comic Book Guy) persona via Gemini, and exits with a severity-gated status code (`0` pass, `1` threshold breached, `2` fatal error).

## Why Two Versions (C# and Go)?

This repository contains two complete implementations of the same specification (`SPEC.md` v0.2, Tier `T1`) — one in **C# (.NET 11)** and one in **Go (1.27)**.

The goal is hands-on learning: using a familiar language (**C#**) as a reference baseline to learn a new language (**Go**) — a core language in DevOps and infrastructure tooling — by comparing how each ecosystem handles CLI parsing, subprocess orchestration, concurrency, JSON/XML serialization, embedded assets, error handling, and offline testing on the exact same problem.

## Repository Layout

```text
WorstPlanEver/
├── csharp/      # C# (.NET 11) implementation — see csharp/README.md
├── go/          # Go (1.27) implementation — see go/README.md
├── prompts/     # Shared persona guardrail (persona-core.md) & auditor prompt (terraform-auditor.xml)
└── examples/    # Sample Terraform directories for testing
    ├── bad-lint-slop/
    ├── bad-security-nightmare/
    └── good-mint-state/
```

## C# vs Go: Pattern & Stack Comparison

Both implementations share the same CLI contract (`WorstPlanEver analyze [path] --mode --format --fail-on --dry-run --model`), the same `prompts/` assets, and the same `examples/` fixtures.

| Aspect                       | C# ([`csharp/`](./csharp/README.md))                                | Go ([`go/`](./go/README.md))                                           |
| ---------------------------- | ------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| **Runtime & packaging**      | .NET 11 (`net11.0`) executable                                      | Go 1.27 single static binary                                           |
| **CLI parsing**              | `System.CommandLine`                                                | `github.com/spf13/cobra`                                               |
| **Subprocess & concurrency** | .NET `Process` + `Task.WhenAll` + `CancellationToken` (60s timeout) | `os/exec` + `golang.org/x/sync/errgroup` + `context.WithTimeout` (60s) |
| **SARIF JSON & Audit XML**   | Source-generated `System.Text.Json` + `System.Xml.Linq.XDocument`   | Stdlib `encoding/json` + `encoding/xml`                                |
| **AI integration**           | `Google.GenAI` behind `Microsoft.Extensions.AI.IChatClient`         | `google.golang.org/genai` behind a small local `ai.Auditor` interface  |
| **Prompt embedding**         | MSBuild `<EmbeddedResource>` linked directly from `../../prompts/`  | `//go:generate` sync helper + `embed.FS` (`internal/prompts/assets/`)  |
| **Terminal rendering**       | `Spectre.Console`                                                   | Stdlib `text/tabwriter` + plain structured text                        |
| **Error handling**           | Exceptions + explicit boundary catches mapped to exit codes         | Explicit `error` return values + boundary exit-code mapping            |
| **Offline tests**            | `xUnit` with mock SARIF fixtures & fake `IChatClient`               | Stdlib `testing` table-driven tests with mock `Runner` & `Auditor`     |
| **Post-trim footprint**      | 1,398 source / 581 test lines (24 `.cs` files)                      | 1,258 source / 561 test lines (17 `.go` files)                         |

## Quick Start

Both versions require at least one of `tflint` or `trivy` on `PATH` (and `GEMINI_API_KEY` for non-`--dry-run` runs with findings).

### Run the C# version

```powershell
cd csharp
dotnet build WorstPlanEver.slnx
dotnet run --project WorstPlanEver -- analyze ../examples/bad-security-nightmare --dry-run
```

See [csharp/README.md](./csharp/README.md) for full C# usage, options, and tests.

### Run the Go version

```powershell
cd go
go build -o WorstPlanEver.exe ./cmd/worstplanever
.\WorstPlanEver.exe analyze ..\examples\bad-security-nightmare --dry-run
```

See [go/README.md](./go/README.md) for full Go usage, flags, and configuration.

## Shared Assets

- **`prompts/persona-core.md`** and **`prompts/terraform-auditor.xml`**: Shared voice, artifact-only critique guardrail, and `<terraform_audit>` XML output contract embedded into both builds.
- **`examples/`**: Three Terraform test cases — `bad-lint-slop` (lint issues), `bad-security-nightmare` (security misconfigurations), and `good-mint-state` (clean baseline).
