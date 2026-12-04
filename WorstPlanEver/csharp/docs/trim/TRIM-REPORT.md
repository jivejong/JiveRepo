Repo HEAD: 66ba168d7b38940cae3a5c0ffd1f55f0f0ad4adf (working tree includes uncommitted S-005)
Scope: full
Tier: T1 (SPEC.md)
SPEC version: 0.1
Log: present
Lines: source 1457, tests 905, ratio 62.1%

## 1. Summary

- Tier used: `T1` (`SPEC.md` and `AGENTS.md` lock).
- Analysis tools checked (TR2): `vulture`, `knip`, `ts-prune`, `depcheck`, `dotnet-outdated`, `roslynator`, `jb`, `sharplab` are not installed; PowerShell `Select-String` reference searches were used without installing tools.
- Code units classified (32 units across 24 source files, 2 embedded prompts, 4 production packages, 3 test packages):
  - REQUIRED: 25
  - EVIDENCED: 1 (`SatelliteResourceLanguages=en` via `L-010`)
  - SUSPECT: 6 (`T-001`–`T-006`)
  - UNKNOWN: 0
- Test units classified (19 test methods / 37 xUnit cases across 5 test files):
  - ACCEPTANCE: 11 methods (covering all 11 Must R-IDs `R-001`–`R-011`)
  - ORPHAN: 0
  - COUPLED: 2 (`TT-001`, `TT-002`)
  - REDUNDANT: 5 (`TT-003`–`TT-007`, including 3 partial trims of Should-item cases inside Must tests)
  - UNCLEAR: 1 (`TT-008`, `D-003` failure mode beyond T1 depth)
- Clarity findings on REQUIRED/EVIDENCED code: 2 (`TC-001`, `TC-002`).
- Estimated lines removable: 395 total (85 source from `T-001`–`T-006`, 215 test from `TT-001`–`TT-008`, ~95 test from `TC-001` deduplication).
- Test ratio note (B12): Current ratio is 62.1% (905 / 1,457), over the 35% cap. Applying all `TT-001`–`TT-008`, `TC-001`, and `T-001`–`T-006` reduces the ratio to ~43.4% (~595 / 1,372). The 35% cap cannot be met without removing Must ACCEPTANCE tests, so no ACCEPTANCE test is flagged.

## 2. Code findings

Ordered by lines removed divided by risk.

### T-001 Consolidate single-call-site static renderers and drop ReportRenderer.RenderZeroFindings forwarding wrapper
Location: WorstPlanEver/Rendering/ReportRenderer.cs:11-31, WorstPlanEver/Rendering/ZeroFindingsRenderer.cs:1-19, WorstPlanEver/Rendering/ConsoleReportRenderer.cs:1-40, WorstPlanEver/Rendering/MarkdownReportRenderer.cs:1-29, WorstPlanEver/Rendering/XmlReportRenderer.cs:1-29
What: Four static renderer classes each have exactly one call site inside `ReportRenderer`, and `ReportRenderer.RenderZeroFindings` only forwards its arguments to `ZeroFindingsRenderer.Render`.
Rule: B2, B3
Why suspect: `Select-String` across all `.cs` files returns 2 hits each (declaration + 1 call site in `ReportRenderer.cs`) for `ZeroFindingsRenderer` (`:30`), `ConsoleReportRenderer` (`:24`), `MarkdownReportRenderer` (`:18`), and `XmlReportRenderer` (`:21`), and 0 hits in `DESIGN.md`; `ReportRenderer.cs:29-30` is a 1-line forwarding wrapper (`=> ZeroFindingsRenderer.Render(format, output)`).
Created by: L-009 (c4a4595), L-014 (uncommitted S-005 working tree)
Blast radius: `ReportRenderer.cs` only; zero direct callers in `CliApp`, `Program`, or `WorstPlanEver.Tests`.
Risk: Low: Internal consolidation into private static methods inside `ReportRenderer.cs` (matching `DryRunRenderer.cs`) with no behavior or public API change.
Action: inline
If wrongly removed: R-008, R-009, R-013
Orphan tests: none
Lines: 34

### T-002 Remove unused IReportRenderer interface and reportRenderer parameter
Location: WorstPlanEver/Rendering/ReportRenderer.cs:5-11, WorstPlanEver/Cli/CliApp.cs:20,26,55,99,145, WorstPlanEver/Program.cs:7-8
What: `IReportRenderer` has a single implementation (`ReportRenderer`) and `CliApp.RunAsync`'s `reportRenderer` parameter is never varied by any caller or test.
Rule: B2, B5
Why suspect: `Select-String IReportRenderer` returns 7 hits across `ReportRenderer.cs` and `CliApp.cs` and 0 hits in `WorstPlanEver.Tests`; `Select-String reportRenderer` shows only `Program.cs:7-8` passing `new ReportRenderer()`, duplicating `CliApp.cs:26`'s `?? new ReportRenderer()` default. Although `D-001` originally planned `IReportRenderer` as a test seam, `TextWriter stdout` already provides the seam, leaving the interface unextended and unmocked.
Created by: L-001, L-014 (uncommitted S-005 working tree)
Blast radius: `Program.cs`, `CliApp.cs`, `ReportRenderer.cs`; zero test callers pass `reportRenderer`.
Risk: Low: No alternative implementation or test double exists; calling static `ReportRenderer` directly preserves identical `TextWriter` output.
Action: inline
If wrongly removed: R-008, R-009, R-013
Orphan tests: none
Lines: 16

### T-003 Remove unused IDryRunRenderer interface and dryRunRenderer parameter
Location: WorstPlanEver/Rendering/DryRunRenderer.cs:6-11, WorstPlanEver/Cli/CliApp.cs:17,25,52,96, WorstPlanEver/Program.cs:6,8
What: `IDryRunRenderer` is an unrequested single-implementation interface threaded through `Program` and `CliApp` that no caller or test ever varies.
Rule: B2, B5
Why suspect: `Select-String IDryRunRenderer` returns 0 hits in `DESIGN.md` and 6 hits across `DryRunRenderer.cs` and `CliApp.cs` (0 hits in `WorstPlanEver.Tests`); `Program.cs:6` instantiates `new DryRunRenderer()` to pass what `CliApp.cs:25` already creates by default.
Created by: L-012 (01b2e4a)
Blast radius: `Program.cs`, `CliApp.cs`, `DryRunRenderer.cs`; zero test callers pass `dryRunRenderer`.
Risk: Low: No alternative implementation or test double exists; calling static `DryRunRenderer.Render` directly preserves identical `TextWriter` output.
Action: inline
If wrongly removed: R-007, R-013
Orphan tests: none
Lines: 14

### T-004 Inline single-call-site GeminiClientFactory static factory class
Location: WorstPlanEver/Auditor/GeminiClientFactory.cs:1-22, WorstPlanEver/Cli/CliApp.cs:151
What: `GeminiClientFactory` is a 22-line static factory file wrapping a 6-line `GEMINI_API_KEY` check and `new Client(apiKey: apiKey).AsIChatClient(modelId)` call with only one call site.
Rule: B2
Why suspect: `Select-String GeminiClientFactory` returns 2 hits total (declaration and 1 call site at `CliApp.cs:151`, 0 in `WorstPlanEver.Tests`) and 0 hits in `DESIGN.md`; `SP-001` (`L-008`) confirmed `Google.GenAI` exposes `AsIChatClient` natively so no custom adapter class is needed.
Created by: L-013 (66ba168)
Blast radius: `CliApp.cs:151`; tested indirectly through `CliApp.RunAsync` in `S004AuditorTests`.
Risk: Low: Inlining as a private static method in `CliApp.cs` preserves identical error message and client construction.
Action: inline
If wrongly removed: R-008
Orphan tests: none
Lines: 12

### T-005 Inline single-call-site AuditRequestBuilder static helper class
Location: WorstPlanEver/Auditor/AuditRequestBuilder.cs:1-40, WorstPlanEver/Auditor/TerraformAuditor.cs:14
What: `AuditRequestBuilder` is a standalone 40-line static helper class called from only one site inside the 25-line `TerraformAuditor`.
Rule: B2
Why suspect: `Select-String AuditRequestBuilder` returns 2 hits total (declaration and 1 call site at `TerraformAuditor.cs:14`, 0 in `WorstPlanEver.Tests`) and 0 hits in `DESIGN.md`.
Created by: L-013 (66ba168)
Blast radius: `TerraformAuditor.cs:14`; zero direct callers in tests or other modules.
Risk: Low: Moving `BuildUserPrompt` and `BuildFindingElement` into `TerraformAuditor` as private static methods preserves identical XML output.
Action: inline
If wrongly removed: R-008, R-012, R-014
Orphan tests: none
Lines: 8

### T-006 Replace unused max parameter in FindingCapper.Cap with a constant
Location: WorstPlanEver/Normalization/FindingCapper.cs:7
What: `FindingCapper.Cap` accepts an optional `int max = 25` parameter that no caller ever varies.
Rule: B5
Why suspect: `Select-String "FindingCapper\.Cap"` finds 2 call sites (`CliApp.cs:154` and `S003NormalizationAndDryRunTests.cs:156`), both passing no second argument; `SPEC.md` `R-014` specifies a fixed cap of 25 with no CLI flag or config key.
Created by: L-012 (01b2e4a)
Blast radius: `FindingCapper.cs:7`; zero callers pass `max`.
Risk: Low: Replacing the parameter with `private const int MaxFindings = 25;` leaves all callers unchanged.
Action: simplify
If wrongly removed: R-014
Orphan tests: none
Lines: 1

## 3. Promotion candidates

1. **Strict fail-fast AI XML validation (exit `2`, no retries)** (`D-003`, `L-003`, `WorstPlanEver/Auditor/AuditXmlParser.cs`): `SPEC.md` `R-008` requires conforming `DC-02` output and missing-key failure, but does not state exit-code/stderr behavior for malformed AI XML. Promote to an `R-008` acceptance criterion in `SPEC.md`.
2. **Format-aware `--dry-run` rendering (`console`, `markdown`, `xml` `<findings>` schema)** (`D-003`, `L-003`, `WorstPlanEver/Rendering/DryRunRenderer.cs`): `SPEC.md` `R-007` does not specify how `--dry-run` interacts with `--format` or define the `<findings>` XML schema. Promote to `R-007` / `DC-01` in `SPEC.md`.
3. **Format-aware zero-findings output including `DC-02` `<terraform_audit>` XML** (`L-009`, `L-014`, `WorstPlanEver/Rendering/ZeroFindingsRenderer.cs`): `SPEC.md` `R-009` says "zero-findings pass message" without specifying `DC-02` XML compliance under `--format xml`. Promote to `R-009` / `R-013`.
4. **CVSS `security-severity` / explicit `severity` / `tags` SARIF severity mapping and merge precedence** (`D-004`, `L-004`, `WorstPlanEver/Normalization/SarifNormalizer.cs`): Exact CVSS thresholds (`>=9.0`, `>=7.0`, `>=4.0`) and metadata-preserving dedupe rules live only in `DESIGN.md`. Promote to `DC-01` / `R-005`.
5. **English-only satellite resource assemblies (`<SatelliteResourceLanguages>en</SatelliteResourceLanguages>`)** (`L-010`, `WorstPlanEver.csproj:9`, `WorstPlanEver.Tests.csproj:8`): Deliberate user-requested build constraint absent from `SPEC.md`. Promote to `SPEC.md` `<constraints>` if permanent.

## 4. Doc drift

1. **`SPEC.md` `<assumptions_and_debt>` (lines 158–163) and `<open_questions>` (lines 166–168)**: All 6 assumptions remain marked `status="open"` and 3 open questions (`PublishAot=true`, automatic `tflint --init`, embedded prompt resources) remain open in `SPEC.md` even though `DESIGN.md` resolved and `S-001`–`S-005` implemented all of them.
2. **`PLAN.md` `S-005` description (line 54)**: Mentions "severity badges" in `ConsoleReportRenderer`, whereas `DC-02` (`AuditFinding`) has no per-finding severity field and `ConsoleReportRenderer.cs:32-38` renders only `PASS`/`FAIL` verdict badges.
3. **Uncommitted `S-005` working tree and tracked `bin/`/`obj/` files**: `docs/ENGINEERING_LOG.md` records `L-014` (`S-005` complete), while git `HEAD` is still `66ba168` (`S-004`) and `S-005` files remain uncommitted alongside tracked build artifacts under `bin/` and `obj/`.

## 5. Test findings

Current test budget: 905 test lines / 1,457 source lines = 62.1% (B12 cap: 35% = 510 lines). Ordered worst class first (`COUPLED`, `REDUNDANT`, `UNCLEAR`/Tier T1). Zero ACCEPTANCE tests are flagged.

### TT-001 Drop Should-item unit test for FindingCapper
Location: WorstPlanEver.Tests/S003NormalizationAndDryRunTests.cs:134-164
Class: COUPLED
Rule: B10, Tier T1
Tied to: none
Action: drop
Lines: 31

### TT-002 Drop internal TerraformAuditor unit test duplicating end-to-end R-008/R-012 coverage
Location: WorstPlanEver.Tests/S004AuditorTests.cs:24-65
Class: COUPLED
Rule: B10, B11, Tier T1
Tied to: none
Action: drop
Lines: 42

### TT-003 Drop redundant S001 zero-findings test and its sole-use StubLocator/NoOpRunner
Location: WorstPlanEver.Tests/S001CliAndExitGateTests.cs:23-43,74-83
Class: REDUNDANT
Rule: B11, B12
Tied to: none
Action: drop
Lines: 31

### TT-004 Drop S005 zero-findings multi-format test duplicating R-009 and testing Should R-013
Location: WorstPlanEver.Tests/S005EndToEndRenderingTests.cs:81-122
Class: REDUNDANT
Rule: B11, Tier T1
Tied to: none
Action: drop
Lines: 42

### TT-005 Trim Should R-012/R-013 cases from S005 end-to-end test (keep Must R-008 console case with fenced XML)
Location: WorstPlanEver.Tests/S005EndToEndRenderingTests.cs:14-15,53,55-68
Class: REDUNDANT
Rule: Tier T1, B12
Tied to: none
Action: drop
Lines: 24

### TT-006 Trim Should R-013 format cases from S003 dry-run test (keep Must R-007 console case)
Location: WorstPlanEver.Tests/S003NormalizationAndDryRunTests.cs:168-169,197-206
Class: REDUNDANT
Rule: Tier T1, B12
Tied to: none
Action: drop
Lines: 14

### TT-007 Trim Should R-012/R-013 rows from S001 unrecognized-option test (keep Must R-011 --fail-on)
Location: WorstPlanEver.Tests/S001CliAndExitGateTests.cs:60-61
Class: REDUNDANT
Rule: Tier T1
Tied to: none
Action: drop
Lines: 2

### TT-008 Drop malformed AI XML failure-mode test beyond Tier T1 depth
Location: WorstPlanEver.Tests/S004AuditorTests.cs:67-95
Class: UNCLEAR
Rule: Tier T1, B12
Tied to: none
Action: drop
Lines: 29

Note on `TT-002`: Wrap the mock AI XML in `S005EndToEndRenderingTests.cs:25-36` in `` ```xml ... ``` `` fences so `DC-02` fence stripping remains verified through observable CLI behavior once `TT-002` is dropped.

## 6. Clarity findings

### TC-001 Deduplicate test doubles and temp-directory helpers repeated across S002–S005
Location: WorstPlanEver.Tests/S002ScannerOrchestratorTests.cs:161-186, WorstPlanEver.Tests/S003NormalizationAndDryRunTests.cs:214-231, WorstPlanEver.Tests/S004AuditorTests.cs:153-216, WorstPlanEver.Tests/S005EndToEndRenderingTests.cs:124-184
Rule: CL5
What: `CreateTempTerraformDir` appears in 4 test files, `SingleLocator` and `FixedRunner` are copy-pasted verbatim in 3 test files, and `CreateSingleFindingOrchestrator` and `FakeChatClient` are copy-pasted verbatim in 2 test files (~105 lines of repeated setup).
Serves: R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-011
Action: deduplicate
Risk: Low: Test-only extraction into a shared internal `TestFixtures.cs`; zero production code touched.
Lines: 95

### TC-002 Replace obfuscated padding chain in snippet line-number assertion
Location: WorstPlanEver.Tests/S003NormalizationAndDryRunTests.cs:125
Rule: CL6
What: `$"{expectedFirst,2}".TrimStart().PadLeft(expectedLast.ToString().Length) + " |"` pads to width 2, immediately strips that padding with `TrimStart()`, then pads again with `PadLeft(...)`.
Serves: R-006
Action: rewrite plainly
Risk: Low: Single-line test assertion cleanup (`$"{expectedFirst.ToString().PadLeft(expectedLast.ToString().Length)} |"`).
Lines: 1

## 7. Log entries failing TR4 and SPECULATIVE decisions

- Log entries failing TR4: None. All 13 active entries (`L-001`–`L-006`, `L-008`–`L-014`) have `Basis: ACTUAL` and verifiable evidence (`SPEC.md` v0.1, `prompts/terraform-auditor.xml` line 2, `dotnet --list-sdks` showing `11.0.100`, matching test counts 8/16/24/31/37 across `S001`–`S005`, and `<SatelliteResourceLanguages>en</SatelliteResourceLanguages>` in both `.csproj` files). `L-007` is `superseded by L-008`.
- SPECULATIVE decisions: None (`D-001`–`D-006` all have `Basis: ACTUAL` and active R-ID traces).

## 8. UNKNOWN items

None.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-03">
  <check n="1" result="pass">All 6 T, 8 TT, and 2 TC findings contain every required field and name a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">Every SUSPECT finding (T-001..T-006) cites exact Select-String reference search output across source, tests, and DESIGN.md.</check>
  <check n="3" result="pass">No unit was marked REQUIRED based on test coverage or existence alone; each traces to active R-001..R-014, DC-01..DC-03, SPEC constraints, or D-001..D-006.</check>
  <check n="4" result="pass">Zero ORPHAN tests exist; every code finding explicitly records Orphan tests: none.</check>
  <check n="5" result="pass">Test ratio computed (905/1457 = 62.1% > 35% cap), Tier T1 depth enforced against Should and failure-mode tests, 0 ACCEPTANCE tests flagged, and ~43.4% post-trim floor reported.</check>
  <check n="6" result="pass">Only docs/trim/TRIM-REPORT.md was created by this review; pre-existing uncommitted S-005 and tracked bin/obj changes from the prior build session were left untouched.</check>
  <summary>Reviewed WorstPlanEver/csharp (SPEC v0.1, Tier T1, 1457 source lines, 905 test lines, 62.1% ratio). Found 6 low-risk code findings (85 source lines: unused IDryRunRenderer/IReportRenderer seams, 4 single-caller static renderers plus B3 forwarding method, single-caller GeminiClientFactory and AuditRequestBuilder, unused max param), 8 test findings (215 test lines: coupled/redundant tests and Should/failure-mode tests beyond Tier T1), and 2 clarity findings (96 test lines: CL5 fixture duplication across S002-S005 and CL6 padding one-liner). Zero SPECULATIVE decisions, zero failed TR4 log entries, zero UNKNOWN items. Even after all trims, remaining Must acceptance tests sit at ~43.4% ratio, above the 35% B12 cap, so trimming stops without removing any acceptance test.</summary>
</gate_report>
