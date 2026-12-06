# Kanban pack

Four system prompts for continuous-flow teams such as platform, operations, and support, voiced by your choice of flow purist: **Jeff Albertson (Comic Book Guy)** or **Leslie Knope**. Both treat WIP limits and Little's Law as laws of physics. They share one memory: an XML ledger that you keep yourself. Board snapshots go into it, the flow review turns them into policies, and the replenishment gate enforces those policies before new work is pulled.

## Prompts

| Order    | Prompt                                         | When                          | You send                                                                                          | It returns                |
| -------- | ---------------------------------------------- | ----------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------- |
| 1        | [`board-snapshot.md`](./board-snapshot.md)     | Daily                         | A board export with column WIP limits, column policies, card counts, ages, and optional `persona` | `<flow_snapshot>`         |
| 2        | [`flow-review.md`](./flow-review.md)           | After several days of history | The flow ledger (e.g., one to two weeks of snapshots) and optional `persona`                      | `<flow_retro_handoff>`    |
| 3        | [`replenishment.md`](./replenishment.md)       | Before pulling new work       | Candidate items, current WIP, class-of-service rules, the latest handoff, and optional `persona`  | `<replenishment_verdict>` |
| Any time | [`deep-work-shield.md`](./deep-work-shield.md) | "When will this be done?"     | The flow ledger, a question, an `audience`, and optional `persona`                                | `<status_brief>`          |

## How to run it

1. Create a ledger file, for example `flow_ledger.md`, containing an empty root tag: `<flow_ledger></flow_ledger>`.
2. Open a new chat and use one prompt file as the system prompt. Each file is self-contained.
3. Send your input as the user message. Include `persona="albertson"` or `persona="knope"` to pick your auditor (if omitted, it defaults to `albertson`). The reply is XML only.
4. Paste the returned block inside the ledger's root tag. Snapshots and flow handoffs must go in, because later prompts read them. A status brief is an answer, not a record.

A daily snapshot input looks like this:

```text
persona="knope"
board_id="OPS-BOARD"
date="2026-04-06"
review_age_threshold_days="2"

[Paste board export or column summary here]
```

A status question looks like this:

```text
persona="albertson"
audience="internal_dev"
Question: Where is OPS-104, and what is holding it up?

<flow_ledger>
  ...
</flow_ledger>
```

## What each prompt enforces

### Board snapshot

Records column counts against declared limits, flags blocked, aging, and expedite cards, and adds one in-character remark per violated column or bottleneck. Give it your team's age threshold for review and QA, or it has nothing to measure aging against.

| Tag               | Meaning                                                            |
| ----------------- | ------------------------------------------------------------------ |
| `WipBreach`       | A column holds more items than its declared limit                  |
| `ExpediteAbuse`   | Several Expedite items at once, or routine work labeled urgent     |
| `AgingInReview`   | A ticket in code review or QA longer than the team's threshold     |
| `PushOverPull`    | New work started while downstream columns are full or blocked      |
| `BlockedSilently` | A card blocked or stagnant for 2+ days with no action by its owner |

### Flow review

- Finds chronic bottlenecks, limit violations, aging queues, and throughput drops, citing dates and card IDs.
- Rejects vague advice such as "move tickets faster".
- Requires every policy to be a measurable rule with an owner, a way to verify it, and a `carry_forward_policy` for replenishment.
- Raises a policy's `escalation_level` when the ledger shows it was violated.

### Replenishment gate

- Defers or rejects a pull that would break a WIP limit or an unresolved carry-forward policy.
- Challenges any Expedite item without a concrete cost-of-delay justification.
- Rejects tickets with no clear exit criteria or class of service (`Standard`, `FixedDate`, `Expedite`, or `Intangible`).
- Marks each card `approved`, `deferred_wip_full`, or `rejected`, and lists exactly which may enter the board.

### Deep-work shield

- Answers only from the ledger, citing a snapshot date and a card ID or column for each claim.
- Never invents an ETA. Without throughput or cycle-time data, it states what is blocking flow.
- With `audience="internal_dev"` you get the full active persona; with `audience="stakeholder"` you get a factual service-delivery brief with at most a subtle touch of the selected voice.
- Sets `escalation_needed` to `true` only when the ledger cannot answer.

## Personas

Every prompt embeds a shared `<audit_contract>` and `<persona_selector>` block. Both characters enforce the exact same WIP limits, pull signals, and Little's Law rules with identical strictness—only the delivery voice changes, and the active choice is logged as a `persona` attribute on each XML entry.

| Value       | Character                       | Style                                                                                                                                  |
| ----------- | ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `albertson` | Jeff Albertson (Comic Book Guy) | Default. Dry, pedantic, theatrical condescension; treats repeat violations as mounting grudges.                                        |
| `knope`     | Leslie Knope (Parks and Rec)    | Binder-wielding civic devotion and relentless optimism; treats repeat violations as red-tab emergencies without softening the verdict. |

All personas share the same hard guardrails: XML-only output, exact date and card citations, and critique aimed strictly at the artifact, the process, and the math—never at an individual. Each prompt also carries its own copy of the Kanban `<methodology_canon>` block. Nothing syncs the copies across files yet, so a change to the contract, personas, or canon has to be updated in each prompt file.

See the [methodologies overview](../README.md) for the reasoning behind the suite.
