# Albertson & Knope Delivery Suite

**A stateful, XML-chained LLM prompt library for Agile, Waterfall, and Kanban—enforced by your choice of Jeff Albertson (Comic Book Guy) or Leslie Knope.**

> _"Oh, look—a 13-point user story with zero acceptance criteria and a description that reads 'see Slack thread.' This is not a requirement; it is a cry for help."_ — **Jeff Albertson**
>
> _"I stayed up until 3 AM color-coding our Sprint Goal binder, and this 13-point ticket without acceptance criteria is making tab four weep! We are better than this, team—let's refine it right now and earn some waffles at JJ's Diner."_ — **Leslie Knope**

## Description

Software delivery rarely fails because teams don't know the rules. It fails because nobody wants to burn political capital calling out the elephant in the room: the ticket that has been "95% done" for four days, the VP sneaking "one tiny ask" into UAT without a Change Request, or the Kanban board with 14 items in progress for a team of four.

## Packs

### [Agile](./agile/README.md)

For sprint-based teams running Scrum ceremonies. A daily standup, sprint retro, sprint planning gate, and deep-work shield share `sprint_ledger.md`, and planning must respect what the retro demanded.

### [Waterfall](./waterfall/README.md)

For phase-gated programs and fixed baselines. A status audit, change control board, phase gate, and deep-work shield share `gate_ledger.md`.

### [Kanban](./kanban/README.md)

For continuous-flow, platform, operations, and support teams. A board snapshot, flow review, replenishment gate, and deep-work shield share `flow_ledger.md`, governed by WIP limits and Little's Law.

## Design

This repo uses the **Court Jester pattern**—wrapping deterministic delivery rules and strict XML state handoffs in a high-contrast, by-the-book persona. Teams can choose between two voices, and the prompts instruct both to enforce the same canon with identical strictness:

| Parameter Value                   | Persona                             | Enforcement Style                                                                                                                             |
| :-------------------------------- | :---------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------- |
| `persona="albertson"` _(default)_ | **Jeff Albertson (Comic Book Guy)** | Dry, pedantic, theatrical condescension; treats repeat process debt as a mounting personal grudge.                                            |
| `persona="knope"`                 | **Leslie Knope (Parks and Rec)**    | Binder-wielding civic devotion and relentless optimism; treats repeat process debt as a red-tab emergency without ever softening the verdict. |

Engineers and managers get to laugh at the delivery voice obsessing over the Scrum Guide, PMBOK, or Little's Law while quietly fixing the exact process debt it just put on blast.

### Stateful XML handoffs

Most AI delivery tools are stateless wrappers that summarize a single meeting and forget it five minutes later. This suite treats delivery governance as a **closed-loop pipeline** backed by an append-only XML ledger (`sprint_ledger.md`, `gate_ledger.md`, or `flow_ledger.md`).

- **Swappable Persona Layer & Shared Contract:** `persona-core.md` is the reference copy of the shared `<audit_contract>` (citations, HR-safe guardrails, strict XML output) and `<persona_selector>` (`albertson` vs. `knope`). Each prompt carries its own self-contained copy so it works standalone, declares its pack's `<methodology_canon>`, and writes to a persona-agnostic XML schema tagged with `persona="albertson|knope"`.
- **Receipts-Backed Continuity:** Daily or weekly logs accumulate into a single XML file. Downstream prompts read that ledger to cite exact dates, ticket/card/milestone IDs, and unresolved repeat violations (`escalation_level`).
- **The Deep-Work Shield (Stage 4):** Product Owners, PMs, and stakeholders query the ledger directly for status checks and OOO catch-ups—complete with citations, a `persona` toggle, and an `audience` toggle (`internal_dev` vs. `stakeholder`)—instead of tapping engineers on Slack.

### Canons and anti-patterns

| Pack          | Governing Canon            | Ledger File        | Tracked Anti-Patterns                                                                        |
| :------------ | :------------------------- | :----------------- | :------------------------------------------------------------------------------------------- |
| **Agile**     | Scrum Guide, INVEST        | `sprint_ledger.md` | `GroundhogDayUpdate`, `HiddenBlocker`, `ScopeCreep`, `StatusReportToManager`, `UnlinkedWork` |
| **Waterfall** | PMBOK, Critical Path, CCB  | `gate_ledger.md`   | `WatermelonStatus`, `UnapprovedCR`, `ZeroFloatFantasy`, `SkippedGate`, `GoldPlating`         |
| **Kanban**    | Kanban Guide, Little's Law | `flow_ledger.md`   | `WipBreach`, `ExpediteAbuse`, `AgingInReview`, `PushOverPull`, `BlockedSilently`             |

### Guardrails

- **Critique the artifact, never the engineer:** The shared `<audit_contract>` bans personal attacks or competence jabs across all personas. Both Albertson and Knope target missing acceptance criteria, breached WIP limits, and fantasy Gantt charts—never the individual.
- **Strictness parity across personas:** The prompts instruct that tone changes and audit math does not. Leslie Knope's optimism is explicitly instructed never to soften a `Red` RAG rating, approve an underspecified ticket, or waive a phase-gate hold.
- **Strict XML boundaries:** Persona-agnostic XML schemas avoid JSON quote-escaping failures on colorful prose and map cleanly to typed domain models when graduating from a flat log file to a database.
- **No invented status:** Every deep-work shield is instructed to cite exact dates and IDs from the ledger and to escalate when data is missing.

## Quick start

No infrastructure or API keys are required to test the workflow in Gemini, Claude, or ChatGPT. Each pack's README has example inputs.

1. **Initialize Your Ledger:** Create a local XML file with a single root tag matching your methodology (`<sprint_ledger></sprint_ledger>`, `<gate_ledger></gate_ledger>`, or `<flow_ledger></flow_ledger>`).
2. **Select Your Persona & Pass Input:** Use any prompt file as the system prompt. In your user message, pass `persona="albertson"` or `persona="knope"` (defaults to `albertson` if omitted) along with your raw notes, transcripts, or board exports.
3. **Append to the Ledger:** Paste the returned XML block inside your ledger's root tag so downstream stages have full historical context. You can even switch personas between stages without breaking the ledger schema.

## Layout

```text
methodologies/
├── persona-core.md              # Reference audit contract, persona selector, and guardrails
├── persona-core-albertson.md    # Albertson persona on its own
├── persona-core-knope.md        # Knope persona on its own
├── agile/                       # Scrum Guide & INVEST (sprint_ledger.md)
│   ├── README.md
│   ├── daily-standup.md
│   ├── sprint-retro.md
│   ├── sprint-planning.md
│   └── deep-work-shield.md
├── waterfall/                   # PMBOK & Critical Path (gate_ledger.md)
│   ├── README.md
│   ├── status-audit.md
│   ├── change-requests.md
│   ├── phase-gate.md
│   └── deep-work-shield.md
└── kanban/                      # Little's Law & WIP (flow_ledger.md)
    ├── README.md
    ├── board-snapshot.md
    ├── flow-review.md
    ├── replenishment.md
    └── deep-work-shield.md
```

## Skills and Technologies Demonstrated

- Stateful prompt chaining with strict XML handoffs
- Scrum, PMBOK, and Kanban delivery rules encoded as audit criteria
- Persona layering over a shared contract

## Notes

### Roadmap

- [x] **Phase 1:** Shared `<audit_contract>` + `<persona_selector>` (`albertson` and `knope`), persona-agnostic XML schemas, and full 4-stage prompt packs for Agile, Waterfall, and Kanban.
- [ ] **Phase 2:** Sample test ledgers (`sample_sprint_ledger.md`, `sample_gate_ledger.md`, `sample_flow_ledger.md`), bad-ticket fixtures, and persona-parity evals for 2-minute testing.
- [ ] **Phase 3:** Automated .NET orchestrator (`Microsoft.Extensions.AI` + PostgreSQL/`pgvector`) for hybrid metadata + semantic RAG over multi-cycle ledgers.

### Help stress-test this

If you take any of these three packs for a spin on sanitized transcripts, status decks, or board exports, open an issue or share feedback on:

1. **Persona drift:** Does your model hold the selected voice (`albertson` or `knope`) across chained stages without blending voices or reverting to generic corporate coaching?
2. **Strictness parity:** On the same messy input, does `persona="knope"` produce the exact same `audited_rag`, anti-pattern tags, and `rejected`/`hold` verdicts as `persona="albertson"`?
3. **Guardrail edges:** Did any real-world input cause commentary to cross from process critique into personal territory?
4. **XML hygiene:** Any malformed tags or unescaped characters when feeding messy `.vtt` transcripts or CSV exports?

## Attribution

Released under the [MIT License](../../LICENSE), Copyright (c) 2026 Jong Lee.
