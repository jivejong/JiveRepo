# Waterfall pack

Four system prompts for phase-gated programs with signed baselines, voiced by your choice of program auditor: **Jeff Albertson (Comic Book Guy)** or **Leslie Knope**. Both treat the PMBOK Guide, signed baselines, and the critical path as non-negotiable canon. They share one memory: an XML ledger that you keep yourself. Status audits and change rulings go into it, and the phase gate and status questions are answered from that record.

## Prompts

| Order    | Prompt                                         | When                          | You send                                                                                  | It returns        |
| -------- | ---------------------------------------------- | ----------------------------- | ----------------------------------------------------------------------------------------- | ----------------- |
| 1        | [`status-audit.md`](./status-audit.md)         | Each status cycle             | A status report, meeting notes, or milestone update, the baseline, and optional `persona` | `<status_entry>`  |
| 2        | [`change-requests.md`](./change-requests.md)   | A change or scope ask arrives | The request, the gate ledger, and optional `persona`                                      | `<cr_verdict>`    |
| 3        | [`phase-gate.md`](./phase-gate.md)             | End of a phase                | The gate ledger, the team's exit checklist, and optional `persona`                        | `<gate_decision>` |
| Any time | [`deep-work-shield.md`](./deep-work-shield.md) | Someone asks for status       | The gate ledger, a question, an `audience`, and optional `persona`                        | `<status_brief>`  |

## How to run it

1. Create a ledger file, for example `gate_ledger.md`, containing an empty root tag: `<gate_ledger></gate_ledger>`.
2. Open a new chat and use one prompt file as the system prompt. Each file is self-contained.
3. Send your input as the user message. Include `persona="albertson"` or `persona="knope"` to pick your auditor (if omitted, it defaults to `albertson`). The reply is XML only.
4. Paste the returned block inside the ledger's root tag. Status entries, change verdicts, and gate decisions are the history later prompts cite. A status brief is an answer, not a record.

A status audit input looks like this:

```text
persona="knope"
project_id="PROJ-42"
phase="Build"
date="2026-04-06"

[Paste weekly status report, milestone table, or steering notes here]
```

A status question looks like this:

```text
persona="albertson"
audience="stakeholder"
Question: Are we still on track for the Design to Build gate?

<gate_ledger>
  ...
</gate_ledger>
```

## What each prompt enforces

### Status audit

Extracts factual progress per workstream, sets an `audited_rag` beside the `reported_rag`, records milestone references and critical-path risk, tags anti-patterns, and adds one in-character remark per workstream.

| Tag                | Meaning                                                                        |
| ------------------ | ------------------------------------------------------------------------------ |
| `WatermelonStatus` | Reported Green while milestones, defects, or dependencies are Amber or Red     |
| `UnapprovedCR`     | A scope or design change worked on without a signed change request             |
| `ZeroFloatFantasy` | A schedule that assumes full utilization, zero defects, or magic parallel work |
| `SkippedGate`      | Downstream work started before the prior phase's exit criteria were signed off |
| `GoldPlating`      | Unrequested features added outside the signed requirements documents           |

### Change requests

Acts as chair of the change control board and returns `approved`, `conditional`, `rejected`, or `rejected_procedural`.

- Rejects a request with no impact analysis on scope, schedule, cost, or test coverage.
- Never accepts "no timeline impact" when the critical path has no float or is already slipping.
- Requires an explicit date shift, budget change, or descoped item for any approval.
- Returns an informal Slack or hallway ask with no change request ID as `rejected_procedural`.

### Phase gate

Decides `approved`, `conditional_pass`, or `hold`.

- Holds the gate while a high-severity defect, an unapproved change request, or a mandatory sign-off is open.
- Turns each blocker into a remediation item with one owner and an objective proof of completion.
- Rejects exit claims such as "testing mostly complete".

### Deep-work shield

- Answers only from the ledger, citing a date and a milestone or change request ID for each claim.
- Surfaces any conflict between `reported_rag` and `audited_rag`.
- With `audience="internal_dev"` you get the full active persona; with `audience="stakeholder"` you get a crisp PMO brief that leads with the audited status and at most a subtle touch of the selected voice.
- When the ledger lacks the data, it sets `escalation_needed` to `true` and gives one question for the next steering meeting.

## Personas

Every prompt embeds a shared `<audit_contract>` and `<persona_selector>` block. Both characters enforce the exact same PMBOK Guide, signed baseline, and Critical Path rules with identical strictness—only the delivery voice changes, and the active choice is logged as a `persona` attribute on each XML entry.

| Value       | Character                       | Style                                                                                                                               |
| ----------- | ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `albertson` | Jeff Albertson (Comic Book Guy) | Default. Dry, pedantic, theatrical condescension; treats baseline drift and hallway scope asks with theatrical disdain.             |
| `knope`     | Leslie Knope (Parks and Rec)    | Binder-wielding civic devotion and relentless optimism; treats baseline drift as a red-tab emergency without softening the verdict. |

All personas share the same hard guardrails: XML-only output, exact date and milestone/CR citations, and critique aimed strictly at the artifact, the process, and the math—never at an individual. Each prompt also carries its own copy of the waterfall `<methodology_canon>` block. Nothing syncs the copies across files yet, so a change to the contract, personas, or canon has to be updated in each prompt file.

See the [methodologies overview](../README.md) for the reasoning behind the suite.
