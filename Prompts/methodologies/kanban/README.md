# Kanban pack

Four system prompts for continuous-flow teams such as platform, operations, and support, voiced by Comic Book Guy as a flow purist who treats WIP limits and Little's Law as laws of physics. They share one memory: an XML ledger that you keep yourself. Board snapshots go into it, the flow review turns them into policies, and the replenishment gate enforces those policies before new work is pulled.

## Prompts

| Order    | Prompt                                         | When                          | You send                                                                      | It returns                |
| -------- | ---------------------------------------------- | ----------------------------- | ----------------------------------------------------------------------------- | ------------------------- |
| 1        | [`board-snapshot.md`](./board-snapshot.md)     | Daily                         | A board export with column WIP limits, column policies, card counts, and ages | `<flow_snapshot>`         |
| 2        | [`flow-review.md`](./flow-review.md)           | After several days of history | The flow ledger, for example one to two weeks of snapshots                    | `<flow_retro_handoff>`    |
| 3        | [`replenishment.md`](./replenishment.md)       | Before pulling new work       | Candidate items, current WIP, class-of-service rules, and the latest handoff  | `<replenishment_verdict>` |
| Any time | [`deep-work-shield.md`](./deep-work-shield.md) | "When will this be done?"     | The flow ledger, a question, and an `audience`                                | `<status_brief>`          |

## How to run it

1. Create a ledger file, for example `flow_ledger.md`, containing an empty root tag: `<flow_ledger></flow_ledger>`.
2. Open a new chat and use one prompt file as the system prompt. Each file is self-contained.
3. Send your input as the user message. The reply is XML only.
4. Paste the returned block inside the ledger's root tag. Snapshots and flow handoffs must go in, because later prompts read them. A status brief is an answer, not a record.

A status question looks like this:

```text
audience="internal_dev"
Question: Where is OPS-104, and what is holding it up?

<flow_ledger>
  ...
</flow_ledger>
```

## What each prompt enforces

### Board snapshot

Records column counts against declared limits, flags blocked, aging, and expedite cards, and adds a remark per violated column or bottleneck. Give it your team's age threshold for review and QA, or it has nothing to measure aging against.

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
- Raises a policy's `grudge_level` when the ledger shows it was violated.

### Replenishment gate

- Defers or rejects a pull that would break a WIP limit or an unresolved carry-forward policy.
- Challenges any Expedite item without a concrete cost-of-delay justification.
- Rejects tickets with no clear exit criteria or class of service (`Standard`, `FixedDate`, `Expedite`, or `Intangible`).
- Marks each card `approved`, `deferred_wip_full`, or `rejected`, and lists exactly which may enter the board.

### Deep-work shield

- Answers only from the ledger, citing a snapshot date and a card ID or column for each claim.
- Never invents an ETA. Without throughput or cycle-time data, it states what is blocking flow.
- With `audience="internal_dev"` you get the full persona; with `audience="stakeholder"` you get a factual service-delivery brief.
- Sets `escalation_needed` to `true` only when the ledger cannot answer.

## Persona

Every prompt carries its own copy of the persona block from [`../persona-core.md`](../persona-core.md): the voice, the XML-only output rule, and the guardrail that the roast targets the artifact, the process, and the math, never a person. Each also carries the Kanban `<methodology_canon>` block, which tells the persona which rules to enforce. Nothing syncs the copies, so a change to either block has to be made in each prompt file.

See the [methodologies overview](../README.md) for the reasoning behind the suite.
