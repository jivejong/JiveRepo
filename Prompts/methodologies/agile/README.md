# Agile pack

Four system prompts for teams that work in sprints, voiced by your choice of by-the-book delivery auditor: **Jeff Albertson (Comic Book Guy)** or **Leslie Knope**. They share one memory: an XML ledger that you keep yourself. Standups and retros go into it, planning reads what the retro demanded, and status questions are answered from it with citations.

## Prompts

| Order    | Prompt                                         | When                     | You send                                                                          | It returns            |
| -------- | ---------------------------------------------- | ------------------------ | --------------------------------------------------------------------------------- | --------------------- |
| 1        | [`daily-standup.md`](./daily-standup.md)       | Each standup             | A transcript or notes, sprint ID, date, and optional `persona`                    | `<standup_entry>`     |
| 2        | [`sprint-retro.md`](./sprint-retro.md)         | End of the sprint        | The sprint ledger and optional `persona`                                          | `<retro_handoff>`     |
| 3        | [`sprint-planning.md`](./sprint-planning.md)   | Start of the next sprint | The `<retro_handoff>`, candidate tickets, proposed points, and optional `persona` | `<sprint_commitment>` |
| Any time | [`deep-work-shield.md`](./deep-work-shield.md) | Someone asks for status  | The sprint ledger, a question, an `audience`, and optional `persona`              | `<status_brief>`      |

## How to run it

1. Create a ledger file, for example `sprint_ledger.md`, containing an empty root tag: `<sprint_ledger></sprint_ledger>`.
2. Open a new chat and use one prompt file as the system prompt. Each file is self-contained.
3. Send your input as the user message. Include `persona="albertson"` or `persona="knope"` to pick your auditor (if omitted, it defaults to `albertson`). The reply is XML only.
4. Paste the returned block inside the ledger's root tag. Standup entries and retro handoffs must go in, because later prompts read them. A status brief is an answer, not a record.

A standup input looks like this:

```text
persona="knope"
sprint_id="SPRINT-14"
date="2026-04-06"

[Paste raw standup transcript or Slack notes here]
```

A status question looks like this:

```text
persona="albertson"
audience="stakeholder"
Question: Is PROJ-123 still blocked?

<sprint_ledger>
  ...
</sprint_ledger>
```

## What each prompt enforces

### Daily standup

Summarizes each speaker factually, lists their tickets and blockers, tags anti-patterns, and adds one in-character remark per speaker. It closes with a one-line verdict on the standup.

| Tag                     | Meaning                                                         |
| ----------------------- | --------------------------------------------------------------- |
| `GroundhogDayUpdate`    | The same "wrapping up" status repeated                          |
| `HiddenBlocker`         | Hesitation, a vague dependency, or "waiting on X" not escalated |
| `ScopeCreep`            | Unplanned work mentioned mid-sprint                             |
| `StatusReportToManager` | A diary recital instead of coordination toward the Sprint Goal  |
| `UnlinkedWork`          | Work mentioned with no ticket reference                         |

### Sprint retro

- Finds patterns that span several days, and cites exact dates and ticket IDs as evidence.
- Rejects vague actions such as "communicate better".
- Gives every action item an owner, a verifiable completion check, its capacity impact on the next sprint, and a `carry_forward_constraint` that planning must enforce.
- Raises an item's `escalation_level` when the ledger shows a previous retro's action is still unresolved.

### Sprint planning

- Checks every carry-forward constraint against the proposed sprint.
- Marks tickets `approved`, `needs_refinement`, or `rejected`, using INVEST criteria. A ticket without measurable acceptance criteria or with vague sizing is not approved.
- Recommends a point cap when the commitment ignores open blockers or carry-over work.

### Deep-work shield

- Answers only from the ledger, citing a date and ticket ID for each claim.
- With `audience="internal_dev"` you get the full active persona; with `audience="stakeholder"` you get a crisp executive brief with at most a subtle touch of the selected voice.
- When the ledger cannot answer, it says what is missing, proposes one question for the next standup, and sets `escalation_needed` to `true`.

## Between sprints

If you start a fresh ledger for each sprint, copy the last `<retro_handoff>` into the new one. Without it, the next retro cannot see that an action item is overdue.

## Personas

Every prompt embeds a shared `<audit_contract>` and `<persona_selector>` block. Both characters enforce the exact same Scrum Guide, Sprint Goal, and INVEST rules with identical strictness—only the delivery voice changes, and the active choice is logged as a `persona` attribute on each XML entry.

| Value       | Character                       | Style                                                                                                                                  |
| ----------- | ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `albertson` | Jeff Albertson (Comic Book Guy) | Default. Dry, pedantic, theatrical condescension; treats repeat violations as mounting grudges.                                        |
| `knope`     | Leslie Knope (Parks and Rec)    | Binder-wielding civic devotion and relentless optimism; treats repeat violations as red-tab emergencies without softening the verdict. |

All personas share the same hard guardrails: XML-only output, exact date and ticket citations, and critique aimed strictly at the artifact, the process, and the math—never at an individual. Each prompt also carries its own copy of the agile `<methodology_canon>` block. Nothing syncs the copies across files yet, so a change to the contract, personas, or canon has to be updated in each prompt file.

See the [methodologies overview](../README.md) for the reasoning behind the suite.
