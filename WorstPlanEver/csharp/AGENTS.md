# Working rules for WorstPlanEver

## Lock

tier: T1
situation: greenfield
style: idiomatic_pragmatist
Apply the build prompt with this lock. The rules below sit on top of it.

## Sources of truth, in order

SPEC.md, then docs/KICKOFF/DESIGN.md, then docs/KICKOFF/PLAN.md.
Do NOT read docs/KICKOFF/BRAINSTORM.md. It is archived and non-authoritative.
If these conflict and the order does not resolve it, stop and ask.

## Scope discipline

- Build only active requirements in SPEC.md, one slice at a time, in PLAN order.
- Every change traces to a slice and an R-ID.
- Anything in SPEC non_goals and later, and anything in DESIGN Rejected, is off-limits.
- If the spec is ambiguous or silent on something you need, stop and ask. Do not guess.
- Existing situation: preserve every ID in invariants_to_preserve. Delete only what to_delete lists.

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- [given, technical] Language and runtime: C# (.NET 11 / net11.0, C# 15).
- [given, technical] External scanners orchestrated via local subprocesses: `tflint --format=sarif` (exit code 0 clean, exit code 2 findings detected, other codes fatal) and `trivy config --format sarif <dir>` (exit code 0 success, non-zero fatal).
- [given, technical] AI abstraction layer: `Microsoft.Extensions.AI` (`IChatClient`) backed by `Google.GenAI` for Gemini so providers remain swappable.
- [given, technical] Reuse the shared Albertson Delivery Suite `persona-core.md` voice and safety guardrail alongside a Terraform-specific methodology canon prompt.
- [chosen, technical] CLI argument parsing with `System.CommandLine` and terminal rendering with `Spectre.Console` to preserve future Native AOT compatibility.
- [chosen, technical] Subprocess execution uses .NET 11 `Process.RunAndCaptureTextAsync` with a 60-second cancellation timeout and parallel scanner execution.
- [chosen, technical] JSON deserialization uses `System.Text.Json` with source-generated `JsonSerializerContext` for SARIF 2.1.0 payloads.
- [given, environment] Runs locally on developer workstations and in headless CI runners where `tflint` and `trivy` are available on PATH.
- [given, working] Primary build agent: Antigravity, following the clean-code prompt pipeline (Stage 3 Design/Plan -> Stage 4 Build -> Stage 5 Trim).
- [given, working] Repository naming conventions: PascalCase for C# and Java projects, assemblies, folders, and files (`WorstPlanEver`, `WorstPlanEver.Tests`); snake_case for Python; kebab-case for Markdown files (excluding pipeline-mandated uppercase files such as SPEC.md, DESIGN.md, PLAN.md, AGENTS.md, and README.md).
- [chosen, working] Unit tests use `xUnit` with mock SARIF JSON fixtures so the test suite runs offline without invoking live scanners or external LLM APIs.
- [given, technical] Prompt assets (`../prompts/persona-core.md` and `../prompts/terraform-auditor.xml`) are compiled into the assembly as embedded resources so the binary runs standalone from any working directory.
