# Engineering log: WorstPlanEver

Opened: 2026-12-04
SPEC version: 0.1
Lock: tier T1; situation greenfield; style idiomatic_pragmatist
Standard: engineering-log-standard 2

## L-001 Never invoke `tflint --init` automatically

Date: 2026-12-04
Stage: design
Type: DECISION
What: Execute only `tflint --format=sarif` in the target directory and never invoke `tflint --init` automatically.
Why: Preserves zero-network `--dry-run` (`R-007`), avoids plugin download timeouts, and respects the no-auto-install non-goal.
Basis: ACTUAL
Evidence: SPEC.md R-002, R-004, R-007, external scanners and 60s timeout constraints; user selected Option A on 2026-12-04.
Traces: D-001, R-002, R-004, R-007
Status: active

## L-002 Format-aware `--dry-run` output for `DC-01`

Date: 2026-12-04
Stage: design
Type: DECISION
What: Render `DC-01` normalized findings according to `--format` (`console`, `markdown`, or `<normalized_findings>` XML) when `--dry-run` is enabled, reserving `DC-02` `<terraform_audit>` for AI runs.
Why: Satisfies both `R-007` offline normalized output and `R-013` format selection without fabricating AI commentary fields.
Basis: ACTUAL
Evidence: SPEC.md R-007, R-013, DC-01, DC-02; user selected Option A on 2026-12-04.
Traces: D-002, R-007, R-013
Status: active

## L-003 Use Go standard library for terminal rendering

Date: 2026-12-04
Stage: design
Type: DECISION
What: Render `console` output with Go standard library `text/tabwriter` and structured plain text rather than `charmbracelet/lipgloss`.
Why: Minimizes external dependencies under `T1` and keeps output deterministic in CI logs and offline unit tests.
Basis: ACTUAL
Evidence: SPEC.md R-013 and CLI/terminal rendering constraint; user selected Option A on 2026-12-04.
Traces: D-003, R-013
Status: active

## L-004 Sync prompt assets via `//go:generate` Go helper for `embed.FS`

Date: 2026-12-04
Stage: design
Type: DECISION
What: Sync `../prompts/persona-core.md` and `../prompts/terraform-auditor.xml` into `internal/prompts/assets/` using a `//go:generate` Go helper, committing synced copies with a unit-test parity guard.
Why: Satisfies standalone `embed.FS` embedding without `..` paths while keeping `go build` and `go test` self-contained across Windows and Linux.
Basis: ACTUAL
Evidence: SPEC.md R-008, R-010, R-012 and embed.FS prompt assets constraint; user selected Option A on 2026-12-04.
Traces: D-004, R-008, R-010, R-012
Status: active

## L-005 Deterministic SARIF-to-`DC-01` severity and relative-path normalization

Date: 2026-12-04
Stage: design
Type: DECISION
What: Map SARIF findings to `DC-01` severities via `properties.tags` → `properties.security-severity` CVSS → SARIF `level` (`error`→High, `warning`→Medium, `note`/`none`→Low), and normalize `FilePath` to clean forward-slash paths relative to target dir.
Why: Provides uniform 4-tier severities for `R-011` exit gating and `R-014` top-25 sorting with stdlib `encoding/json` and deterministic `R-005` deduplication across OS separators.
Basis: ACTUAL
Evidence: SPEC.md R-005, R-011, R-014, DC-01, and encoding/json constraint; user selected Option A on 2026-12-04.
Traces: D-005, R-005, R-011, R-014
Status: active

## L-006 Linear internal-package architecture with isolated mockable boundaries

Date: 2026-12-04
Stage: design
Type: DECISION
What: Organize `WorstPlanEver/Go/` as a single Go module with `cmd/worstplanever` and seven `internal/` packages (`cli`, `app`, `scanner`, `normalizer`, `prompts`, `ai`, `render`) behind narrow `scanner.Runner` and `ai.Auditor` interfaces.
Why: Satisfies swappable AI SDK, idiomatic Go naming, and offline fixture-based unit test constraints while isolating slices cleanly for `T1`.
Basis: ACTUAL
Evidence: SPEC.md R-001–R-014, DC-01–DC-03, and swappable genai/offline testing/naming constraints; user selected Option A on 2026-12-04.
Traces: D-006, R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011, R-012, R-013, R-014
Status: active
