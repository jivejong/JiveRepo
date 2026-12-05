# Agile pack

Four system prompts for teams that work in sprints, voiced by Comic Book Guy as a by-the-book delivery auditor. They share one memory: an XML ledger that you keep yourself. Standups and retros go into it, planning reads what the retro demanded, and status questions are answered from it with citations.

## Prompts

| Order    | Prompt                                         | When                     | You send                                                      | It returns            |
| -------- | ---------------------------------------------- | ------------------------ | ------------------------------------------------------------- | --------------------- |
| 1        | [`daily-standup.md`](./daily-standup.md)       | Each standup             | A transcript or notes, with the sprint ID and date            | `<standup_entry>`     |
| 2        | [`sprint-retro.md`](./sprint-retro.md)         | End of the sprint        | The sprint ledger                                             | `<retro_handoff>`     |
| 3        | [`sprint-planning.md`](./sprint-planning.md)   | Start of the next sprint | The `<retro_handoff>`, candidate tickets, and proposed points | `<sprint_commitment>` |
| Any time | [`deep-work-shield.md`](./deep-work-shield.md) | Someone asks for status  | The sprint ledger, a question, and an `audience`              | `<status_brief>`      |

## How to run it

1. Create a ledger file, for example `sprint_ledger.md`, containing an empty root tag: `<sprint_ledger></sprint_ledger>`.
2. Open a new chat and use one prompt file as the system prompt. Each file is self-contained.
3. Send your input as the user message. The reply is XML only.
4. Paste the returned block inside the ledger's root tag. Standup entries and retro handoffs must go in, because later prompts read them. A status brief is an answer, not a record.

A status question looks like this:

```text
audience="stakeholder"
Question: Is PROJ-123 still blocked?

<sprint_ledger>
  ...
</sprint_ledger>
```

## What each prompt enforces

### Daily standup

Summarizes each speaker factually, lists their tickets and blockers, tags anti-patterns, and adds one remark per speaker. It closes with a one-line verdict on the standup.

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
- Raises an item's `grudge_level` when the ledger shows a previous retro's action is still unresolved.

### Sprint planning

- Checks every carry-forward constraint against the proposed sprint.
- Marks tickets `approved`, `needs_refinement`, or `rejected`, using INVEST criteria. A ticket without measurable acceptance criteria or with vague sizing is not approved.
- Recommends a point cap when the commitment ignores open blockers or carry-over work.

### Deep-work shield

- Answers only from the ledger, citing a date and ticket ID for each claim.
- With `audience="internal_dev"` you get the full persona; with `audience="stakeholder"` you get a crisp executive brief.
- When the ledger cannot answer, it says what is missing, proposes one question for the next standup, and sets `escalation_needed` to `true`.

## Between sprints

If you start a fresh ledger for each sprint, copy the last `<retro_handoff>` into the new one. Without it, the next retro cannot see that an action item is overdue.

## Persona

Every prompt carries its own copy of the persona block from [`../persona-core.md`](../persona-core.md): the voice, the XML-only output rule, and the guardrail that the roast targets the artifact, the process, and the math, never a person. Each also carries the agile `<methodology_canon>` block, which tells the persona which rules to enforce. Nothing syncs the copies, so a change to either block has to be made in each prompt file.

See the [methodologies overview](../README.md) for the reasoning behind the suite.
