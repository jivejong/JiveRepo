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

## L-007 Place Config in internal/app and defer unused Run/Execute parameters

Date: 2026-12-04
Stage: build
Type: DEVIATION
What: Defined `Config` in `internal/app` instead of `internal/cli`, and omitted `ctx`, `getenv`, `runner`, and `auditor` parameters from `cli.Execute` and `app.Run` for `S-001`.
Why: Prevents a Go package import cycle between `internal/cli` and `internal/app` while avoiding unused parameters (`B7`) before `S-002` and `S-006` introduce those dependencies.
Basis: ACTUAL
Evidence: `internal/app/app.go` lines 15–22, `internal/cli/cli.go` lines 16–28, and `PLAN.md` S-001 Interfaces.
Traces: S-001, D-006, DC-03
Status: active

## L-008 Complete S-001 CLI walking skeleton & input validation

Date: 2026-12-04
Stage: build
Type: SLICE
What: Initialized module `worstplanever` with `spf13/cobra` and implemented `cmd/worstplanever`, `internal/cli`, and `internal/app` validating `DC-03` flags and target directory paths.
Why: Delivers the `S-001` CLI entry point and boundary validation for missing/non-directory paths and invalid flag values.
Basis: ACTUAL
Evidence: `go test -v ./internal/cli/... ./internal/app/...` passed; `go test ./...` passed; `go build -o WorstPlanEver.exe ./cmd/worstplanever` succeeded and `.\WorstPlanEver.exe analyze ./does-not-exist` wrote the path error to stderr and exited `2`.
Traces: S-001, R-001, R-011, R-012, R-013
Status: active

## L-009 Complete S-002 parallel scanner orchestration & degradation

Date: 2026-12-04
Stage: build
Type: SLICE
What: Implemented `internal/scanner` (`Runner`, `ExecRunner`, `RawOutput`, `Execute`) using `golang.org/x/sync/errgroup` with a 60s timeout and wired it into `internal/app`, `internal/cli`, and `cmd/worstplanever`.
Why: Executes `tflint` and `trivy` in parallel when `.tf` files exist, degrades with a warning when one scanner is missing, exits `2` on zero scanners or fatal scanner failures, and exits `0` on zero `.tf` files.
Basis: ACTUAL
Evidence: `go test -v ./internal/scanner/... ./internal/app/...` passed all 8 `TestR002_R003_R004_Execute` and 7 `internal/app` subtests; `go test ./...` and `go build -o WorstPlanEver.exe ./cmd/worstplanever` succeeded.
Traces: S-002, R-002, R-003, R-004
Status: active

## L-010 Complete S-003 SARIF normalization, dedup, snippets & severity gating

Date: 2026-12-04
Stage: build
Type: SLICE
What: Implemented `internal/normalizer` (`Normalize`, `CapForAI`, `ExceedsThreshold`) with `D-005` severity/path mapping, `(FilePath, StartLine, RuleId)` deduplication, 25-line-capped HCL snippets, and `app.Run` exit gating.
Why: Normalizes `tflint` and `trivy` SARIF outputs into `DC-01` findings, prepares top-25 AI payloads, and enforces `--fail-on` exit code `1` thresholds.
Basis: ACTUAL
Evidence: `go test -v ./internal/normalizer/... ./internal/app/...` passed all 4 `internal/normalizer` test functions and 10 `internal/app` subtests; `go test -count=1 ./...` and `go build -o WorstPlanEver.exe ./cmd/worstplanever` succeeded.
Traces: S-003, R-005, R-006, R-011, R-014
Status: active

## L-011 Continue deferring ai.Auditor and getenv in app.Run and verify S-004 without live AI package

Date: 2026-12-04
Stage: build
Type: DEVIATION
What: Kept `ai.Auditor` and `getenv` omitted from `cli.Execute` and `app.Run` while wiring `stdout`, verifying `R-007` and `R-009` with `GEMINI_API_KEY` unset and short-circuit returns until `S-006` introduces `internal/ai`.
Why: Preserves `L-007` (`B7` no unused parameters or unbuilt `internal/ai` package in `S-004`) while wiring `stdout` to `render` for `S-004`.
Basis: ACTUAL
Evidence: `internal/app/app.go` line 29, `internal/cli/cli.go` line 21, `internal/app/app_test.go` `TestR007_R009_R013_DryRunAndZeroFindings`, and `L-007`.
Traces: S-004, L-007, R-007, R-009, D-006
Status: active

## L-012 Complete S-004 dry-run mode & zero-findings short-circuit

Date: 2026-12-04
Stage: build
Type: SLICE
What: Implemented `internal/render` (`RenderZeroFindings`, `RenderDryRun`) for `console`, `markdown`, and `xml`, and wired zero-findings pass and `--dry-run` short-circuits with `stdout` through `internal/cli` and `internal/app`.
Why: Delivers `R-007` offline `DC-01` dry-run output across `R-013` formats and `R-009` zero-findings short-circuit with zero external AI calls.
Basis: ACTUAL
Evidence: `go test -v ./internal/render/... ./internal/app/...` passed all 7 `internal/render` subtests and 16 `internal/app` subtests; `go test -count=1 ./...` and `go build -o WorstPlanEver.exe ./cmd/worstplanever` succeeded.
Traces: S-004, R-007, R-009, R-013
Status: active

## L-013 Complete S-005 embedded prompt sync, guardrail & audience modes

Date: 2026-12-04
Stage: build
Type: SLICE
What: Implemented `internal/prompts` (`BuildSystemPrompt`, `BuildUserPrompt`) and `internal/prompts/sync` via `//go:generate`, syncing `persona-core.md` and `terraform-auditor.xml` into `embed.FS` with `<safety_guardrail>`, `dev`/`ci` mode, and `omitted_findings_count` support.
Why: Satisfies `R-010` artifact-only guardrail enforcement, `R-012` audience tone switching, `R-014` omitted count encoding, and `D-004` standalone `embed.FS` packaging.
Basis: ACTUAL
Evidence: `go generate ./internal/prompts/...` exited `0`; `go test -v ./internal/prompts/...` passed all 5 tests/subtests; `go test -count=1 ./...` and `go build -o WorstPlanEver.exe ./cmd/worstplanever` succeeded.
Traces: S-005, R-010, R-012, R-014, D-004
Status: active

## L-014 Complete S-006 Gemini AI auditor, DC-02 XML parser & report renderers

Date: 2026-12-04
Stage: build
Type: SLICE
What: Implemented `internal/ai` (`AuditReport`, `Auditor`, `NewGeminiAuditor` via `google.golang.org/genai`, and fence-stripping `ParseAuditXML`), `render.RenderAuditReport` (`console`, `markdown`, `xml`), and end-to-end live audit wiring across `internal/app`, `internal/cli`, and `cmd/worstplanever`.
Why: Completes `R-008` persona audit generation, `R-013` output formatting, missing `GEMINI_API_KEY` exit `2` validation, and mock `ai.Auditor` zero-call verification for `S-004` (`L-011`).
Basis: ACTUAL
Evidence: `go test -race -count=1 ./...` passed all 7 tested packages offline (`ai`, `app`, `cli`, `normalizer`, `prompts`, `render`, `scanner`) and `go build -o WorstPlanEver.exe ./cmd/worstplanever` exited `0`.
Traces: S-006, R-008, R-013, D-003, D-006, L-011
Status: active

## L-015 Bump SPEC version to 0.2 for default model gemini-3.1-flash-lite

Date: 2026-12-04
Stage: build
Type: PLAN_CHANGE
What: Bumped `SPEC.md` from version `0.1` to `0.2`, updating `DC-03` default `--model` to `gemini-3.1-flash-lite` across `SPEC.md`, `docs/KICKOFF/DESIGN.md`, and `docs/KICKOFF/PLAN.md`.
Why: Reflects the user's decision to adopt `gemini-3.1-flash-lite` as the default Gemini model after verifying live API execution.
Basis: ACTUAL
Evidence: User instruction on 2026-12-04; `SPEC.md` v0.2 `change_log`, `docs/KICKOFF/DESIGN.md` line 82, and `docs/KICKOFF/PLAN.md` line 18.
Traces: R-008, DC-03, S-001, S-006
Status: active

## L-016 Update default --model flag to gemini-3.1-flash-lite

Date: 2026-12-04
Stage: build
Type: CHANGE
What: Updated the `--model` Cobra flag default and test fixtures in `internal/cli` and `internal/app` from `gemini-2.5-flash` to `gemini-3.1-flash-lite`.
Why: Aligns the shipped CLI default with `SPEC.md` v0.2 `DC-03`.
Basis: ACTUAL
Evidence: `internal/cli/cli.go` line 70; `go test -race -count=1 ./...` passed all 7 tested packages and `go build -o WorstPlanEver.exe ./cmd/worstplanever` exited `0`.
Traces: R-008, DC-03, L-015
Status: active

## L-017 Re-sync embedded prompt assets after terraform-auditor.xml update

Date: 2026-12-04
Stage: build
Type: CHANGE
What: Re-ran `go generate ./internal/prompts/...` to sync the updated `../prompts/terraform-auditor.xml` into `internal/prompts/assets/terraform-auditor.xml`.
Why: Keeps embedded prompt assets byte-identical to `../prompts/` per `D-004` after the user added an explicit `<finding>` tag/attribute rule.
Basis: ACTUAL
Evidence: `go generate ./internal/prompts/...` exited `0`; `go test -race -count=1 ./...` passed all 7 tested packages including `TestR010_EmbeddedAssetParity`.
Traces: R-010, D-004, S-005
Status: active


## L-018 Trim low-risk code bloat and clarity findings (T-001..T-006, TT-001, TC-001..TC-002)

Date: 2026-12-04
Stage: trim
Type: CHANGE
What: Applied T-001 through T-006, orphan TT-001, and clarity findings TC-001 and TC-002 across ai, app, cli, normalizer, and prompts packages.
Why: Removed unrequested trailing-XML scanning, snippet file caching, single-call-site wrapper, duplicate internal validations, and constant-valued parameter while flattening addRunFindings and simplifying ExceedsThreshold.
Basis: ACTUAL
Evidence: Commit d939704 (-36 source lines, -15 test lines); `go test -v -count=1 -cover ./...` passed (18 top-level / 61 subtests, 0 failed, 0 skipped).
Traces: R-005, R-006, R-008, R-011, R-012, R-014, L-008, L-010, L-013, L-014
Status: active

## L-019 Trim redundant and non-T1 tests (TT-002..TT-011)

Date: 2026-12-04
Stage: trim
Type: CHANGE
What: Applied TT-002 through TT-011 across ai, app, cli, normalizer, prompts, render, and scanner tests, deleting internal/render/render_test.go and dropping Should-item, failure-mode, and duplicate tests.
Why: Brings test depth in line with tier T1 (Must acceptance criteria only) and reduces test-to-implementation ratio from 76.6% to 44.6% without dropping any Must acceptance test.
Basis: ACTUAL
Evidence: Commit 7af75de (-415 test lines, -1 test file); `go test -v -count=1 -cover ./...` passed (11 top-level / 20 subtests, 0 failed, 0 skipped, 2.86s).
Traces: R-001, R-002, R-003, R-004, R-007, R-008, R-009, R-011, R-012, R-013, R-014, L-008, L-009, L-010, L-012, L-013, L-014
Status: active

## L-020 Close out WorstPlanEver Go (SPEC v0.2)

Date: 2026-12-04
Stage: close
Type: CLOSE
What: Closed out SPEC version 0.2 at tier T1 with all 19 of 19 findings from TRIM-REPORT.md applied (T-001..T-006, TT-001..TT-011, TC-001..TC-002).
Why: Full test suite is green at HEAD with all Must requirements (R-001..R-011) verified and README.md and docs/CLOSE-OUT.md generated.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md, README.md, and `go test -v -count=1 -cover ./...` passed at HEAD bad8a07 (11 top-level / 20 subtests, 0 failed, 0 skipped, 2.94s).
Traces: L-019
Status: active
