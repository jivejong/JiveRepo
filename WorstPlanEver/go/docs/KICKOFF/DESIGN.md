# DESIGN: WorstPlanEver (SPEC version: 0.1)

## Shape

Single Go module (`WorstPlanEver/Go/`) compiled to standalone binary `WorstPlanEver`.
`cmd/worstplanever` invokes `internal/cli` (`spf13/cobra`), which parses/validates `DC-03` flags and target directory (`R-001`, `R-011`–`R-013`) and maps pipeline outcomes to exit codes `0`/`1`/`2`.
`internal/app` coordinates a linear pipeline: scanner lookup → `.tf` check & parallel scan → normalize → optional AI audit → render → severity gate.
`internal/scanner` locates `tflint` and `trivy` on `PATH` (`R-003`), degrades with stderr warning on one missing binary or exits `2` on zero, and executes available scanners via `errgroup` + 60s timeout (`R-002`, `R-004`) behind a `Runner` interface.
`internal/normalizer` parses SARIF JSON (`encoding/json`), normalizes relative paths and severities, deduplicates `(FilePath, StartLine, RuleId)` (`R-005`), attaches +/-3-line HCL snippets capped at 25 lines (`R-006`), and builds top-25 severity-capped payloads with omitted count (`R-014`).
`internal/prompts` embeds synced `persona-core.md` and `terraform-auditor.xml` via `embed.FS` and assembles guardrail-enforced system prompts (`R-010`) with `dev`/`ci` mode instructions (`R-012`).
`internal/ai` exposes a narrow `Auditor` interface backed by `google.golang.org/genai`, checks `GEMINI_API_KEY` only when auditing non-empty findings (`R-008`, `R-009`), strips Markdown fences, and parses `DC-02` XML (`encoding/xml`).
`internal/render` renders `DC-02` reports (`console` via `text/tabwriter`, `markdown`, raw `xml`) and format-aware `DC-01` dry-run output (`R-007`, `R-013`).

## Decisions

### D-001 Never invoke `tflint --init` automatically

Decision: Execute only `tflint --format=sarif` with working directory set to the target path and never run `tflint --init`.
Options: Run `tflint --init` when not dry-run (adds network risk inside 60s timeout and splits dry-run vs live behavior) | Always run `tflint --init` (violates `R-007` zero-network `--dry-run`)
Why: Preserves strict offline execution for `--dry-run` (`R-007`), avoids download timeouts, and aligns with the no-auto-install non-goal while surfacing uninitialized plugin errors via `R-004`.
Basis: ACTUAL
Traces: R-002, R-004, R-007 | constraint: external scanners, 60s timeout
Revisit when: Users require zero-setup execution on uninitialized `.tflint.hcl` repos and `R-007` permits plugin network calls.
Status: active

### D-002 Format-aware `--dry-run` output for `DC-01`

Decision: Render `DC-01` normalized findings according to `--format` (`console` text table/snippets, `markdown` report, `<normalized_findings>` XML) when `--dry-run` is enabled, reserving `DC-02` `<terraform_audit>` strictly for AI runs.
Options: Always emit JSON in dry-run (ignores `--format` under `R-013`) | Emit stub `DC-02` XML with empty roasts (fabricates AI fields and drops `DC-01` severity/source tool)
Why: Satisfies both `R-007` (normalized output with zero AI calls) and `R-013` (honoring `--format`) without fabricating AI fields.
Basis: ACTUAL
Traces: R-007, R-013 | DC-01, DC-02
Revisit when: External automation requires a fixed JSON schema for `--dry-run`.
Status: active

### D-003 Use Go standard library for terminal rendering

Decision: Render `console` output using Go stdlib `text/tabwriter` and structured plain text instead of `charmbracelet/lipgloss`.
Options: `charmbracelet/lipgloss` (adds dependency tree and ANSI/width handling in CI logs and unit tests)
Why: Minimizes external dependencies for `T1`, guarantees deterministic output across terminals, CI, and offline tests, and directly satisfies the stdlib option in the rendering constraint.
Basis: ACTUAL
Traces: R-013 | constraint: CLI and terminal rendering
Revisit when: Styled colorized terminal UI becomes an explicit requirement.
Status: active

### D-004 Sync prompt assets via `//go:generate` Go helper for `embed.FS`

Decision: Copy `../prompts/persona-core.md` and `../prompts/terraform-auditor.xml` into `internal/prompts/assets/` using a `//go:generate` Go tool, committing synced copies and checking parity in unit tests when `../prompts/` exists.
Options: Shell/Makefile pre-build copy with gitignored assets (breaks plain `go build`/`go test` and requires dual Windows/POSIX scripts)
Why: Satisfies the standalone `embed.FS` constraint without `..` embed paths while remaining cross-platform and keeping `go build`/`go test` runnable directly.
Basis: ACTUAL
Traces: R-008, R-010, R-012 | constraint: embed.FS prompt assets
Revisit when: Shared prompt assets are hosted inside the Go module or distributed as a Go package.
Status: active

### D-005 Deterministic SARIF-to-`DC-01` severity and relative-path normalization

Decision: Map SARIF findings to `DC-01` severities by precedence — rule `properties.tags` (`CRITICAL`/`HIGH`/`MEDIUM`/`LOW`), then `properties.security-severity` CVSS (`>=9.0` Critical, `>=7.0` High, `>=4.0` Medium, `<4.0` Low), then SARIF `level` (`error`→High, `warning`→Medium, `note`/`none`→Low) — and normalize `FilePath` to clean forward-slash paths relative to the target directory.
Options: Map SARIF `level="error"` to `Critical` (causes `tflint` lint errors to breach even `--fail-on critical`)
Why: Produces uniform 4-tier severities for `R-011` exit gating and `R-014` top-25 capping across `tflint` and `trivy` using stdlib `encoding/json`, while canonical paths keep `R-005` deduplication deterministic across OS separators.
Basis: ACTUAL
Traces: R-005, R-011, R-014 | DC-01 | constraint: encoding/json
Revisit when: A new scanner emits severity metadata outside tags, CVSS, and SARIF `level`.
Status: active

### D-006 Linear internal-package architecture with isolated mockable boundaries

Decision: Organize `WorstPlanEver/Go/` as a single Go module with `cmd/worstplanever` and seven `internal/` packages (`cli`, `app`, `scanner`, `normalizer`, `prompts`, `ai`, `render`) wired linearly behind narrow `scanner.Runner` and `ai.Auditor` interfaces.
Options: Flat single `main` package with function-variable hooks (couples CLI, SARIF/XML parsing, prompt embedding, and rendering in one namespace)
Why: Satisfies the swappable AI interface, idiomatic Go naming, and offline fixture-based unit test constraints while keeping every slice isolated for `T1` delivery.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011, R-012, R-013, R-014 | DC-01, DC-02, DC-03 | constraint: swappable genai interface, offline unit tests, naming conventions
Revisit when: Multiple subcommands or server modes (such as MCP) require separate command handlers.
Status: active

## Spikes

None.

## Assumptions

- Default AI model is `gemini-2.5-flash`, subprocess timeout is `60s`, source snippet window is `+/-3` lines capped at `25`, AI payload cap is top `25` findings by descending severity, and CLI defaults are `--mode dev`, `--format console`, `--fail-on high`: carried from open assumptions in `SPEC.md` v0.1.
- Scanner PATH availability (`R-003`) is checked before short-circuiting on zero `.tf` files (`R-002`): enforces `R-003` exit code `2` unconditionally when zero scanners are installed.

## Open questions

None.

## Rejected (do not revisit without new evidence)

- Automatic `tflint --init`: risks 60s timeout, violates `R-007` offline dry-run, conflicts with no-auto-install non-goal.
- `charmbracelet/lipgloss`: adds external dependency and ANSI/width complexity unnecessary for `T1`.
- Shell/Makefile-only prompt copy with gitignored assets: breaks standalone `go build`/`go test` across Windows and Linux.
- Mapping SARIF `level="error"` to `Critical`: equates `tflint` lint errors with critical security vulnerabilities.
- JSON-only or stub-`DC-02` dry-run output: either ignores `--format` or fabricates AI XML fields.
- Flat single-package `main` layout: blurs boundaries and degrades offline mock testability.
