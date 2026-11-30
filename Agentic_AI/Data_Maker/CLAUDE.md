# Working rules for synthetic-data-generator

## Lock

tier: T1
situation: greenfield
style: minimalist_surgeon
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

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- (given, technical) LLM is Gemini 3.1 Flash-Lite, model code gemini-3.1-flash-lite (stable).
- (chosen, technical) Language is Python.
- (chosen, technical) The LLM writes rows directly; no LLM-written rules or generator configs.
- (chosen, technical) Rows are generated in batches.
- (chosen, technical) Single table only this run.
- (chosen, technical) Build rather than buy; no external data sources as input.
- (chosen, technical) Rows the fixer cannot repair are dropped; a run may deliver fewer than N rows; rows outside the judge's sample may reach the CSV unjudged.
- (chosen, technical) For fictional domains, realism falls back to the model's own knowledge.
- (chosen, technical) API key is read from an environment variable and never written to the CSV, the report, or the repo.
- (chosen, technical) No dependency or license restriction beyond the model's client library.
- (chosen, technical) No performance budget.
- (chosen, technical) Model client library is google-genai (Python SDK).
- (chosen, environment) Runs on the author's workstation, online.
- (chosen, environment) No cost ceiling per run.
- (chosen, environment) Tooling: git with a public GitHub repo.
- (given, environment) Appetite 11 hours max; target 5–6 sessions of about 2 hours
- (chosen, working) Rigor tier T1, even though other developers may use it on request.
- (chosen, working) Coding agent is Claude Code, the only agent on this project.
- (chosen, working) Opus medium plans; Sonnet medium codes.
- (chosen, working) Weekday commits and pushes only after 6 PM.
- (chosen, working) Review at each build-plan phase gate.
- (chosen, working) Agent persona names (Stan Lee, Comic Book Guy, The Borg) stay in the public repo.
- (given, working) BRAINSTORM.md is archived: excluded from downstream stages and from publication.
