# Trim Report: WorstPlanEver (Go)

Repo HEAD: 2b708e1196ee06c69e2d005237b418f916d95106
Scope: full
Tier: T1 (SPEC.md)
SPEC version: 0.2
Log: present
Lines: source 1294, tests 991, ratio 76.6%

## 1. Summary

- **Tier used:** T1 (`SPEC.md` line 13, `AGENTS.md` line 5).
- **Analysis tools (TR2):** `staticcheck`, `deadcode`, `golangci-lint`, `ineffassign`, `unparam`, `unused`, and `go` were not found on PATH; none were installed. Reference checks used PowerShell `Select-String`.
- **Code classifications:** 53 REQUIRED, 3 EVIDENCED, 6 SUSPECT (`T-001`–`T-006`), 0 UNKNOWN.
- **Test classifications:** 9 Must ACCEPTANCE test groups (+ 1 EVIDENCED `D-004` asset-parity test), 1 ORPHAN (`TT-001`), 2 COUPLED (`TT-002`–`TT-003`), 8 REDUNDANT / T1 tier-depth excess (`TT-004`–`TT-011`), 0 UNCLEAR.
- **Clarity findings:** 2 (`TC-001`–`TC-002`, ~14 lines changed).
- **Estimated lines removable:** **466 lines total** (**44** source lines across `T-001`–`T-006` + **422** test lines across `TT-001`–`TT-011`).
- **Test ratio (B12):** Currently `991 / 1294 = 76.6%` (exceeds B12's 35% cap of 453 lines). Applying all `T` and `TT` findings reduces tests to `~569 / 1250 = 45.5%`; all remaining tests are Must ACCEPTANCE tests (`R-001`–`R-011`) plus the `D-004`-mandated parity check (`TestR010_EmbeddedAssetParity`), so no further tests are flagged on ratio alone.

## 2. Code findings

Ordered by lines removed divided by risk (all Low risk, descending by lines removed).

### T-001 Remove unrequested trailing-XML token scanner `checkNoTrailingXML`
Location: internal/ai/xml.go:4,8,49-56,95-108
What: Replaces `xml.NewDecoder` + `checkNoTrailingXML` (plus `bytes` and `io` imports) with `xml.Unmarshal([]byte(cleaned), &doc)`.
Rule: B1, B2
Why suspect: `Select-String -Path SPEC.md,docs/KICKOFF/DESIGN.md,docs/KICKOFF/PLAN.md,docs/ENGINEERING_LOG.md -Pattern "trailing|checkNoTrailingXML"` returned 0 matches (`PLAN.md` S-006 specifies `encoding/xml` unmarshal); `Select-String` across `internal/**/*.go` and `cmd/**/*.go` returned only its definition (`internal/ai/xml.go:95`) and single call site (`internal/ai/xml.go:54`), with zero test coverage.
Created by: 3a735d0, L-014
Blast radius: `internal/ai/xml.go` only (`ParseAuditXML`).
Risk: Low: `xml.Unmarshal` validates `<terraform_audit>` XML well-formedness and matches `PLAN.md` S-006; no test exercises trailing tokens.
Action: simplify
If wrongly removed: None (no active R-ID requires rejecting trailing tokens after `</terraform_audit>`; `R-008`/`DC-02` only require parsing `<terraform_audit>`).
Orphan tests: none
Lines: 19

### T-002 Remove unrequested file-line cache in snippet extraction
Location: internal/normalizer/snippets.go:15-26,47-62
What: Removes the `cache map[string][]string` map threaded through `attachSnippets`, `extractSnippet`, and `readFileLines` and reads each target `.tf` file directly.
Rule: B1
Why suspect: `Select-String -Path SPEC.md,docs/KICKOFF/DESIGN.md,docs/ENGINEERING_LOG.md -Pattern "cache"` returned 0 matches; no performance requirement, benchmark, or log entry justifies caching local `.tf` reads at T1.
Created by: 3a735d0, L-010
Blast radius: Private helpers in `internal/normalizer/snippets.go` only.
Risk: Low: Identical snippet output; only removes in-memory per-call caching of local `.tf` files.
Action: simplify
If wrongly removed: None (`R-006` has no latency or I/O-count criterion).
Orphan tests: none
Lines: 7

### T-003 Remove duplicate internal `--mode` error check in `prompts.modeInstruction`
Location: internal/prompts/prompts.go:64-67,94-103
What: Drops the `error` return and `default` error branch from `modeInstruction` since `cli.validateConfig` already rejects invalid `--mode` values at the boundary.
Rule: B4, T1
Why suspect: `Select-String -Pattern "modeInstruction|BuildUserPrompt"` across `cmd/` and `internal/` shows only one production caller (`internal/app/app.go:89`), which is only reached after `internal/cli/cli.go:80` restricts `cfg.Mode` to `"dev"` or `"ci"`. T1 validates external input at the boundary and trusts internal data.
Created by: 3a735d0, L-013
Blast radius: `internal/prompts/prompts.go` (`BuildUserPrompt`, `modeInstruction`) and `internal/prompts/prompts_test.go:66`.
Risk: Low: Boundary validation in `internal/cli/cli.go:80` already enforces `R-012` invalid `--mode` rejection.
Action: simplify
If wrongly removed: R-012 (only if a future non-CLI caller bypassed `cli.validateConfig`).
Orphan tests: TestR012_R014_BuildUserPrompt/"invalid mode" (internal/prompts/prompts_test.go:66)
Lines: 7

### T-004 Inline single-call-site wrapper `newRootCommand`
Location: internal/cli/cli.go:23,35-44
What: Inlines `newRootCommand` into `Execute` instead of forwarding all 7 parameters verbatim to `newAnalyzeCommand`.
Rule: B2, B3
Why suspect: `Select-String -Path docs/KICKOFF/DESIGN.md,internal/**/*.go,cmd/**/*.go -Pattern "newRootCommand"` returned 0 matches in `DESIGN.md` and only 1 call site (`internal/cli/cli.go:23`); inlining keeps `Execute` at ~19 lines (well under CL3's 40-line cap).
Created by: 3a735d0, L-008
Blast radius: `internal/cli/cli.go` only (`Execute`).
Risk: Low: Pure local inline with identical Cobra command construction.
Action: inline
If wrongly removed: None (identical behavior).
Orphan tests: none
Lines: 6

### T-005 Delete redundant internal `apiKey` check in `ai.NewGeminiAuditor`
Location: internal/ai/gemini.go:21-23
What: Deletes `if strings.TrimSpace(apiKey) == ""` inside `NewGeminiAuditor`, which duplicates boundary validation in `app.runAIAudit`.
Rule: B4, T1
Why suspect: `Select-String -Pattern "NewGeminiAuditor"` across `cmd/` and `internal/` shows only one production reference (`cmd/worstplanever/main.go:13`), invoked exclusively by `internal/app/app.go:93` after `internal/app/app.go:80-83` already trims and rejects empty `GEMINI_API_KEY`. T1 validates external input at the boundary and trusts internal data.
Created by: 3a735d0, L-014
Blast radius: `internal/ai/gemini.go` and `internal/ai/ai_test.go:62-66`.
Risk: Low: `app.runAIAudit` enforces `R-008`'s missing-key error before `NewGeminiAuditor` is ever called.
Action: delete
If wrongly removed: R-008 (only if a future caller bypassed `app.runAIAudit`).
Orphan tests: TestR008_NewGeminiAuditorValidation (internal/ai/ai_test.go:62-66)
Lines: 3

### T-006 Remove constant-valued `limit` parameter and `limit <= 0` guard from `normalizer.CapForAI`
Location: internal/normalizer/normalizer.go:107-112, internal/app/app.go:23,88
What: Hardcodes `maxAIFindings = 25` inside `normalizer.CapForAI`, dropping the `limit int` parameter and unreachable `limit <= 0` branch.
Rule: B5, B4
Why suspect: `Select-String -Pattern "CapForAI|maxAIFindings"` across `cmd/` and `internal/` shows every call passes `25` (`internal/app/app.go:88`, `internal/normalizer/normalizer_test.go:102`, `internal/prompts/prompts_test.go:52`); `SPEC.md` `R-014` specifies a fixed cap of 25 with no CLI flag or config key in `DC-03`.
Created by: 3a735d0, L-010
Blast radius: `internal/normalizer/normalizer.go`, `internal/app/app.go`, `internal/normalizer/normalizer_test.go`, `internal/prompts/prompts_test.go`.
Risk: Low: Sole production caller always passes `25`.
Action: simplify
If wrongly removed: R-014 (none unless cap becomes user-configurable later).
Orphan tests: none
Lines: 2

## 3. Promotion candidates

- **`<normalized_findings>` XML dry-run contract (`internal/render/render.go:26-41,238-256`):** Deliberate EVIDENCED behavior (`D-002`, `L-002`) for `--dry-run --format xml` and zero-findings dry-run XML. Recommend adding as `DC-04` (and updating `R-013` criterion 2) in `SPEC.md` via the requirements stage rather than deleting.
- **Non-directory target path rejection (`internal/app/app.go:43-46`):** Deliberate T1 boundary validation (`PLAN.md` S-001) rejecting regular files passed as `<path>`, while `SPEC.md` `R-001` only mentions nonexistent paths. Recommend adding a criterion to `R-001` rather than deleting.
- **Unreadable-file empty snippet fallback (`internal/normalizer/snippets.go:51-55`):** Deliberate `PLAN.md` S-003 behavior returning an empty `CodeSnippet` when a SARIF-referenced file cannot be read on disk. Recommend adding to `SPEC.md` `R-006` rather than deleting.

## 4. Doc drift

- **`README.md` missing:** No `README.md` exists yet in `WorstPlanEver/go/` (to be generated at T1 close-out).
- **`SPEC.md` `R-013` vs `D-002`:** `SPEC.md` `R-013` criterion 2 states `--format xml` emits only `DC-02` XML (`<terraform_audit>`), whereas `--dry-run --format xml` emits `<normalized_findings>` per `D-002` (`L-002`).
- **`SPEC.md` C#/.NET carryover text:** `SPEC.md` `<later>` line 140 still lists "Porting the orchestrator to Go as a separate learning exercise", `<open_questions>` line 165 asks about `PublishAot=true`, `<gate_report>` lines 177/183 reference C#/.NET 11, and lines 157–163 leave confirmed assumptions marked `status="open"` (with an unmatched `</assumptions_and_debt>` closing tag on line 163).
- **`go.mod` indirect marker:** `go.mod:26` lists `google.golang.org/genai v1.80.0 // indirect` even though `internal/ai/gemini.go:9` imports it directly.

## 5. Test findings

Test budget: `991` test lines vs `1294` source lines (`76.6%`), exceeding B12's `35%` cap (`453` lines) by `538` lines. At tier `T1`, only acceptance criteria of `Must` items (`R-001`–`R-011`) should be tested through observable behavior; tests for `Should` items (`R-012`–`R-014`) and extra failure modes exceed tier depth. Ordered worst class first (`ORPHAN` → `COUPLED` → `REDUNDANT`).

After removing `TT-001`–`TT-011` (`-422` lines), `~569` test lines remain (`45.5%` of `1250` post-trim source lines, or `44.0%` of `1294`). All remaining tests are Must `ACCEPTANCE` tests (`R-001`–`R-011`) plus `TestR010_EmbeddedAssetParity` (`D-004`/`L-004`); per `<test_budget>`, no ACCEPTANCE test is flagged on ratio alone.

### TT-001 Remove orphan `TestR008_NewGeminiAuditorValidation`
Location: internal/ai/ai_test.go:4,62-66
Class: ORPHAN
Rule: B10
Tied to: T-005
Action: delete with its code
Lines: 7

### TT-002 Drop `TestR012_R014_BuildUserPrompt` (Should items + coupled internal XML)
Location: internal/prompts/prompts_test.go:5-6,12,38-99
Class: COUPLED
Rule: T1 (Must-only acceptance tests), B10, B12
Tied to: none
Action: drop
Lines: 65

### TT-003 Drop failure-mode subtests in `TestR008_ParseAuditXML`
Location: internal/ai/ai_test.go:25,33-37,42-47
Class: COUPLED
Rule: T1 (Must-only acceptance tests), B10, B12
Tied to: none
Action: drop
Lines: 12

### TT-004 Drop redundant `internal/render/render_test.go`
Location: internal/render/render_test.go:1-149
Class: REDUNDANT
Rule: B11, T1 (Must-only acceptance tests), B12
Tied to: none
Action: drop
Lines: 149

### TT-005 Trim redundant and timeout subtests from `TestR002_R003_R004_Execute`
Location: internal/scanner/scanner_test.go:43,48,54-56,67-87,99-130,136-160
Class: REDUNDANT
Rule: B11, T1 (Must-only acceptance tests), B10, B12
Tied to: none
Action: drop
Lines: 85

### TT-006 Drop redundant `TestR001_TargetPathValidation`
Location: internal/app/app_test.go:67-98
Class: REDUNDANT
Rule: B11, T1 (Must-only acceptance tests), B12
Tied to: none
Action: drop
Lines: 32

### TT-007 Drop redundant `TestR011_ExceedsThreshold`
Location: internal/normalizer/normalizer_test.go:113-134
Class: REDUNDANT
Rule: B11, B12
Tied to: none
Action: drop
Lines: 22

### TT-008 Drop Should-item test `TestR014_CapForAI`
Location: internal/normalizer/normalizer_test.go:93-111
Class: REDUNDANT
Rule: T1 (Must-only acceptance tests), B12
Tied to: none
Action: drop
Lines: 19

### TT-009 Trim `R-013` format subtests and unused `t.Setenv` from `TestR007_R009_R013_DryRunAndZeroFindings`
Location: internal/app/app_test.go:6,169,177,186,189-190,192-193,217-224
Class: REDUNDANT
Rule: T1 (Must-only acceptance tests), B12
Tied to: none
Action: drop
Lines: 18

### TT-010 Trim `R-013` format and auditor-failure subtests from `TestR008_R013_LiveAuditPipeline`
Location: internal/app/app_test.go:247,255-257,284-288
Class: REDUNDANT
Rule: T1 (Must-only acceptance tests), B12
Tied to: none
Action: drop
Lines: 10

### TT-011 Trim `R-012`/`R-013` Should-item rows from `TestR001_R011_R012_R013_CLIValidation`
Location: internal/cli/cli_test.go:34-35,37
Class: REDUNDANT
Rule: T1 (Must-only acceptance tests), B12
Tied to: none
Action: drop
Lines: 3

## 6. Clarity findings

### TC-001 Flatten 4-level nesting in `addRunFindings`
Location: internal/normalizer/normalizer.go:130-146
Rule: CL3
What: Deduplication nests 4 levels (`for run` → `for res` → `if idx, ok` → `if severityRank(...)`) where an early-`continue` guard clause on `!ok` keeps nesting at 3 levels.
Serves: R-005
Action: flatten
Risk: Low: Equivalent control flow preserving deduplication and higher-severity replacement semantics.
Lines: 8

### TC-002 Replace multi-step case-conversion expression in `ExceedsThreshold`
Location: internal/normalizer/normalizer.go:118
Rule: CL6
What: `severityRank(Severity(strings.ToUpper(failOn[:1]) + strings.ToLower(failOn[1:])))` combines byte slicing, two string transforms, and a type conversion in one expression instead of a plain case-insensitive severity lookup.
Serves: R-011
Action: rewrite plainly
Risk: Low: Equivalent severity rank lookup via plain `switch strings.ToLower(failOn)`.
Lines: 6

## 7. Log entries that failed TR4 and SPECULATIVE decisions

- **SPECULATIVE decisions:** None (`D-001`–`D-006` all have `Basis: ACTUAL` and trace to active R-IDs).
- **Log entries failing TR4:**
  - **`L-011`** (`DEVIATION`, `Status: active`): Claims `ai.Auditor` and `getenv` remain omitted from `cli.Execute` and `app.Run` and cites `internal/app/app.go` line 29 (now `TargetPath string` in `Config`). Both parameters were wired in `S-006` (`L-014`); `Status` was never updated to `superseded by L-014`. Code produced: none (temporary deferral already replaced).
  - **`L-007`** (`DEVIATION`, `Status: active`): Cites `internal/app/app.go` lines 15–22 (now imports/constants; `Config` is at lines 28–35) and `internal/cli/cli.go` lines 16–28, and states `ctx`, `getenv`, `runner`, and `auditor` are omitted from `cli.Execute` and `app.Run`. The omitted-parameters portion was superseded by `L-009` and `L-014` without updating `Status`; placing `Config` in `internal/app` remains in effect (justified by Go's acyclic package rule under `D-006`).

## 8. UNKNOWN items

None.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-04">
  <check n="1" result="pass">All 19 findings (T-001..T-006, TT-001..TT-011, TC-001..TC-002) include every required field and name a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">Every SUSPECT finding cites Select-String search output showing no requirement and no extra references; missing Go analysis tools noted per TR2.</check>
  <check n="3" result="pass">No unit was classified REQUIRED on test or code existence; all REQUIRED units trace to active R-IDs, DCs, SPEC constraints, or TR4-valid DESIGN decisions.</check>
  <check n="4" result="pass">Orphan test TT-001 is listed under T-005, and the orphan "invalid mode" subtest of TT-002 is listed under T-003.</check>
  <check n="5" result="pass">Test ratio computed (991/1294 = 76.6%, over B12 35% cap), depth checked against T1 (Should items and failure modes flagged), and zero Must ACCEPTANCE tests are findings.</check>
  <check n="6" result="pass">git status confirms only docs/trim/TRIM-REPORT.md is added in WorstPlanEver/go.</check>
  <summary>Reviewed WorstPlanEver/go at HEAD 2b708e1 against SPEC v0.2 (tier T1). Found 6 low-risk SUSPECT code items (44 source lines removable), 11 test findings (422 test lines removable, cutting ratio from 76.6% to ~45.5% without touching Must ACCEPTANCE tests), 2 clarity findings (CL3, CL6), 3 promotion candidates, 4 doc-drift items, and 2 stale active DEVIATION log entries (L-007, L-011). Zero UNKNOWN items.</summary>
</gate_report>
