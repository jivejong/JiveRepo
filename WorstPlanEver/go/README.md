# WorstPlanEver (Go)

The learning half of the experiment: the same tool again, in a language that makes you handle
every error to its face.

## Description

The Go implementation of [WorstPlanEver](../README.md). The project README covers what the
tool does, its options, exit codes, configuration and warnings.

## Design/Architecture

`cmd/worstplanever` wires things together and `internal/app` runs the
[shared pipeline](../README.md#designarchitecture):

- **`internal/scanner`** runs the scanners with `os/exec` and `errgroup`.
- **`internal/normalizer`** reads SARIF, deduplicates, extracts snippets and caps the AI
  payload.
- **`internal/ai`** calls Gemini through the `google.golang.org/genai` SDK behind a small
  `Auditor` interface, then parses the XML reply.
- **`internal/render`** prints the result.

Prompts are embedded with `embed.FS` from `internal/prompts/assets/`, a copy of `../prompts/`,
so the binary runs from any directory.

## Quick start

Run from `WorstPlanEver/go/`.

macOS or Linux:

```bash
go build -o WorstPlanEver ./cmd/worstplanever
./WorstPlanEver analyze ../examples/bad-security-nightmare --dry-run
```

Windows PowerShell:

```powershell
go build -o WorstPlanEver.exe ./cmd/worstplanever
.\WorstPlanEver.exe analyze ..\examples\bad-security-nightmare --dry-run
```

## Requirements

Go 1.27+ (matching `go.mod`), plus the [shared requirements](../README.md#requirements).

## Usage

Full developer audit:

```bash
GEMINI_API_KEY=your-api-key ./WorstPlanEver analyze ../examples/bad-lint-slop
```

Concise pull-request comment in Markdown:

```bash
GEMINI_API_KEY=your-api-key ./WorstPlanEver analyze ../examples/bad-security-nightmare --mode ci --format markdown
```

See the [option table](../README.md#usage) for the rest.

If you change the shared prompts under `../prompts/`, sync them before building:

```bash
go generate ./internal/prompts/...
```

## Tests

```bash
go test ./...
```

The tests run offline with mock SARIF, a mock scanner runner and a mock auditor.

## Layout

```text
go/
├── cmd/worstplanever/    entry point
├── internal/
│   ├── cli/              cobra command and flag checks
│   ├── app/              pipeline and exit codes
│   ├── scanner/          scanner execution
│   ├── normalizer/       SARIF, dedup, snippets, cap
│   ├── ai/               Gemini client and XML parsing
│   ├── render/           output
│   └── prompts/          embedded prompts and sync tool
├── docs/                 design, plan, trim report, close-out, engineering log
├── SPEC.md               requirements
└── AGENTS.md             working rules
```
