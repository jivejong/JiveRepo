# WorstPlanEver (Go)

## Purpose

WorstPlanEver is a command-line Terraform static analysis orchestrator that runs local `tflint` and `trivy` scanners against a target directory, normalizes and deduplicates their SARIF findings with surrounding HCL source snippets, optionally generates a Jeff Albertson (Comic Book Guy) audit report via the Gemini API, and exits with a severity-gated status code.

## Prerequisites

- Go 1.27+ (matching `go.mod`)
- At least one of `tflint` or `trivy` installed and available on `PATH` (if one is absent, the tool warns on stderr and continues with the other; if neither is found, it exits with code `2`)
- A Gemini API key in `GEMINI_API_KEY` when running without `--dry-run` against directories that produce findings

## Setup

Build the standalone binary from `WorstPlanEver/go/`:

```bash
go build -o WorstPlanEver ./cmd/worstplanever
```

On Windows PowerShell:

```powershell
go build -o WorstPlanEver.exe ./cmd/worstplanever
```

Prompt assets (`internal/prompts/assets/persona-core.md` and `internal/prompts/assets/terraform-auditor.xml`) are embedded into the binary via `embed.FS`. If the shared prompt files under `../prompts/` change, re-sync them before building:

```bash
go generate ./internal/prompts/...
```

## Usage

```bash
WorstPlanEver analyze [path] [flags]
```

`[path]` defaults to `.` and must be an existing directory.

### Flags

| Flag | Values | Default | Description |
| --- | --- | --- | --- |
| `--mode` | `dev`, `ci` | `dev` | Commentary tone (`dev` full persona snark; `ci` concise pull-request brief) |
| `--format` | `console`, `markdown`, `xml` | `console` | Output format (`xml` emits `<terraform_audit>` for live/zero-finding runs and `<normalized_findings>` for `--dry-run`) |
| `--fail-on` | `critical`, `high`, `medium`, `low`, `none` | `high` | Minimum finding severity that triggers exit code `1` |
| `--dry-run` | boolean | `false` | Output normalized findings without calling Gemini or requiring `GEMINI_API_KEY` |
| `--model` | string | `gemini-3.1-flash-lite` | Gemini model ID |

### Exit codes

- `0`: Pass (no findings, or no finding meets `--fail-on`, or `--fail-on none`)
- `1`: At least one normalized finding meets or exceeds `--fail-on`
- `2`: Missing scanners, invalid path/flags, fatal scanner failure, missing `GEMINI_API_KEY`, or AI/XML error

### Examples

Dry-run against a Terraform directory without calling the Gemini API:

```bash
WorstPlanEver analyze ./path/to/terraform --dry-run --format console
```

Generate a Markdown PR audit report in CI mode:

```bash
GEMINI_API_KEY=your-key WorstPlanEver analyze ./path/to/terraform --mode ci --format markdown --fail-on high
```

## Configuration

| Environment Variable | Required | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | Only when `--dry-run` is `false` and findings > 0 | API key passed to the Google GenAI Go SDK (`google.golang.org/genai`) |
