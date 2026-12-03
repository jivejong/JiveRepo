# Albertson Delivery Suite

**A stateful, XML-chained LLM prompt library for Agile, Waterfall, and Kanban—enforced by Jeff Albertson (Comic Book Guy).**

> _"Oh, look—a 13-point user story with zero acceptance criteria and a description that reads 'see Slack thread.' This is not a requirement; it is a cry for help. Worst. Ticket. Ever."_

---

## Why This Exists

Software delivery rarely fails because teams don't know the rules. It fails because nobody wants to burn political capital calling out the elephant in the room: the ticket that has been "95% done" for four days, the VP sneaking "one tiny ask" into UAT without a Change Request, or the Kanban board with 14 items in progress for a team of four.

This repo uses the **Court Jester pattern**—wrapping deterministic delivery rules and strict XML state handoffs in a pedantic, by-the-book persona. Engineers and managers get to laugh at Comic Book Guy obsessing over the Scrum Guide, PMBOK, or Little's Law while quietly fixing the exact process debt he just put on blast.

---

## Core Architecture: Stateful XML Handoffs

Most AI delivery tools are stateless wrappers that summarize a single meeting and forget it five minutes later. This suite treats delivery governance as a **closed-loop pipeline** backed by an append-only XML ledger (`sprint_ledger.md`, `gate_ledger.md`, or `flow_ledger.md`).

- **Decoupled Persona Core:** `persona-core.md` locks in the Comic Book Guy voice, strict XML output contract, and HR-safe guardrails. Each methodology pack injects its own `<methodology_canon>` and anti-pattern taxonomy.
- **Receipts-Backed Continuity:** Daily or weekly logs accumulate into a single XML file. Downstream prompts read that ledger to cite exact dates, ticket/card IDs, and unresolved grudges.
- **The Deep-Work Shield (Stage 4):** Product Owners, PMs, and stakeholders query the ledger directly for status checks and OOO catch-ups—complete with citations and an `audience` toggle (`internal_dev` vs. `stakeholder`)—instead of tapping engineers on Slack.

---

## Repository Structure

```text
.
├── prompts/
│   └── methodologies/
│       ├── persona-core.md              # Shared voice, XML contract, and HR-safe guardrails
│       ├── agile/                       # Scrum Guide & INVEST canon (sprint_ledger.md)
│       │   ├── 01_daily_standup.md
│       │   ├── 02_retrospective.md
│       │   ├── 03_sprint_planning.md
│       │   └── 04_rag_shield.md
│       ├── waterfall/                   # PMBOK & Critical Path canon (gate_ledger.md)
│       │   ├── 01_status_audit.md
│       │   ├── 02_change_control.md
│       │   ├── 03_phase_gate_review.md
│       │   └── 04_rag_shield.md
│       └── kanban/                      # Little's Law & WIP canon (flow_ledger.md)
│           ├── 01_board_snapshot.md
│           ├── 02_flow_review.md
│           ├── 03_replenishment_gate.md
│           └── 04_rag_shield.md
└── examples/
    ├── sample_sprint_ledger.md         # Pre-baked messy sprint log for instant testing
    └── sample_bad_tickets.md            # Classic broken Jira tickets for gating audits
```

---

## Methodology Overview

| Pack          | Governing Canon            | Ledger File        | Tracked Anti-Patterns                                                                        |
| :------------ | :------------------------- | :----------------- | :------------------------------------------------------------------------------------------- |
| **Agile**     | Scrum Guide, INVEST        | `sprint_ledger.md` | `GroundhogDayUpdate`, `HiddenBlocker`, `ScopeCreep`, `StatusReportToManager`, `UnlinkedWork` |
| **Waterfall** | PMBOK, Critical Path, CCB  | `gate_ledger.md`   | `WatermelonStatus`, `UnapprovedCR`, `ZeroFloatFantasy`, `SkippedGate`, `GoldPlating`         |
| **Kanban**    | Kanban Guide, Little's Law | `flow_ledger.md`   | `WipBreach`, `ExpediteAbuse`, `AgingInReview`, `PushOverPull`, `BlockedSilently`             |

---

## How to Run Any Prompt

No infrastructure or API keys are required to test the workflow in Gemini, Claude, or ChatGPT:

1. **Initialize Your Ledger:** Create a local XML file with a single root tag matching your methodology (`<sprint_ledger></sprint_ledger>`, `<gate_ledger></gate_ledger>`, or `<flow_ledger></flow_ledger>`).
2. **Pass Input & Append:** Send your raw notes, transcripts, or board exports as the user message. Append the returned XML block inside your ledger's root tag so downstream stages have full historical context.

---

## Methodology Usage Guides

### 1. Agile Pack (`prompts/methodologies/agile/`)

Designed for sprint-based teams running Scrum ceremonies. Uses `sprint_ledger.md` as its memory.

- **`01_daily_standup.md` — Async Standup Ledger**
  - **Input:** A raw `.vtt` meeting transcript, audio summary, or Slack standup dump, plus the date and `sprint_id`.
  - **Output:** A `<standup_entry>` block summarizing each speaker factually, tagging anti-patterns, and attaching a Slack-ready CBG roast. Append this to `sprint_ledger.md`.
- **`02_retrospective.md` — The Retro Tribunal**
  - **Input:** The full `sprint_ledger.md` from the completed sprint (plus optional raw retro stickies).
  - **Output:** A `<retro_handoff>` block citing exact dates and ticket IDs for multi-day patterns, rejecting vague stickies (_"communicate better"_), and emitting verifiable action items with a `carry_forward_constraint` and `grudge_level`. Append to the ledger.
- **`03_sprint_planning.md` — The Planning Gatekeeper**
  - **Input:** The `<retro_handoff>` from Stage 2 + candidate Jira tickets and the team's proposed point commitment.
  - **Output:** A `<sprint_commitment>` audit checking whether carry-forward constraints were respected, rejecting underspecified tickets against INVEST criteria, and recommending a realistic point cap.
- **`04_rag_shield.md` — Deep-Work Shield & OOO Catch-Up**
  - **Input:** `sprint_ledger.md` + a natural-language question + `audience="internal_dev"` or `audience="stakeholder"`.
  - **Output:** A cited `<status_brief>` answering status or PTO catch-up questions directly from the log. Sets `escalation_needed="true"` only if the log genuinely lacks the answer.

---

### 2. Waterfall Pack (`prompts/methodologies/waterfall/`)

Designed for phase-gated enterprise programs, PMOs, and fixed-baseline initiatives. Uses `gate_ledger.md` as its memory.

- **`01_status_audit.md` — Baseline & Watermelon Auditor**
  - **Input:** Weekly status reports, steering committee decks, or milestone updates alongside the current phase baseline.
  - **Output:** A `<status_entry>` comparing `reported_rag` against `audited_rag` per workstream, flagging `WatermelonStatus`, `ZeroFloatFantasy`, and `UnapprovedCR`. Append this to `gate_ledger.md`.
- **`02_change_control.md` — Change Control Board (CCB) Chair**
  - **Input:** A formal Change Request (or an informal Slack/hallway scope ask) + the accumulated `gate_ledger.md`.
  - **Output:** A `<cr_verdict>` (`approved`, `conditional`, `rejected`, or `rejected_procedural`). Refuses "zero timeline impact" claims when critical path float is exhausted and demands an explicit date, budget, or scope tradeoff. Append to `gate_ledger.md`.
- **`03_phase_gate_review.md` — Phase-Gate Sign-Off**
  - **Input:** The full `gate_ledger.md` + the team's phase exit checklist.
  - **Output:** A `<gate_decision>` (`approved`, `conditional_pass`, or `hold`) citing unresolved CRs and baseline drift as receipts, with named remediation items required to lift any hold.
- **`04_rag_shield.md` — PMO & Steering Committee Shield**
  - **Input:** `gate_ledger.md` + a status or baseline question + `audience="internal_dev"` or `audience="stakeholder"`.
  - **Output:** A cited `<status_brief>` that explicitly surfaces any gap between `reported_rag` and `audited_rag`, grounded in milestone and CR IDs.

---

### 3. Kanban Pack (`prompts/methodologies/kanban/`)

Designed for continuous-flow, platform, ops, and support teams governed by WIP limits and queue physics. Uses `flow_ledger.md` as its memory.

- **`01_board_snapshot.md` — Daily Flow & WIP Auditor**
  - **Input:** A daily board export (Jira CSV/JSON or plain-text column summary) including declared column WIP limits, active card counts, and card ages.
  - **Output:** A `<flow_snapshot>` flagging breached WIP limits, aging tickets in Review/QA, silent blockers, and `ExpediteAbuse`. Append this to `flow_ledger.md`.
- **`02_flow_review.md` — Service Delivery / Flow Review**
  - **Input:** A 1-to-2-week window of `flow_ledger.md`.
  - **Output:** A `<flow_retro_handoff>` diagnosing chronic bottlenecks using Little's Law, citing exact snapshot dates and card IDs, and issuing measurable `carry_forward_policy` rules (with escalating `grudge_level` for repeat violations). Append to `flow_ledger.md`.
- **`03_replenishment_gate.md` — Intake & Pull Gatekeeper**
  - **Input:** The latest `<flow_retro_handoff>` + current board WIP + candidate tickets waiting in Intake/Ready.
  - **Output:** A `<replenishment_verdict>` enforcing _"stop starting, start finishing"_—approving, deferring (`deferred_wip_full`), or rejecting pulls based on available WIP slots, class-of-service rules, and active flow policies.
- **`04_rag_shield.md` — "When Will This Be Done?" Shield**
  - **Input:** `flow_ledger.md` + a delivery or bottleneck question + `audience="internal_dev"` or `audience="stakeholder"`.
  - **Output:** A cited `<status_brief>` reporting exact column position, card age, and downstream flow risks without fabricating ETAs when throughput data is missing.

---

## Design Guardrails

- **Roast the artifact, never the engineer:** `persona-core.md` explicitly bans personal attacks or competence jabs. CBG mocks missing acceptance criteria, breached WIP limits, and fantasy Gantt charts—never the individual.
- **Strict XML boundaries:** XML avoids JSON quote-escaping failures on snarky prose and maps cleanly to typed domain models when graduating from a flat log file to a database.
- **Zero hallucinated status:** Every Stage 4 RAG Shield requires exact date and ID citations from the ledger and escalates explicitly when data is missing.

---

## Help Stress-Test This

If you take any of these three packs for a spin on sanitized transcripts, status decks, or board exports, open an issue or share feedback on:

1. **Persona drift:** Does your model hold the CBG voice across chained stages, or revert to polite corporate coaching by Stage 2?
2. **Guardrail edges:** Did any real-world input cause the roast to cross from process critique into personal territory?
3. **XML hygiene:** Any malformed tags or unescaped characters when feeding messy `.vtt` transcripts or CSV exports?

---

## Roadmap

- [x] **Phase 1:** Decoupled `persona-core.md` and full 4-stage XML prompt packs for Agile, Waterfall, and Kanban.
- [ ] **Phase 2:** Sample test ledgers (`sample_sprint_ledger.md`, `sample_gate_ledger.md`, `sample_flow_ledger.md`) and bad-ticket fixtures for 2-minute testing.
- [ ] **Phase 3:** Automated .NET orchestrator (`Microsoft.Extensions.AI` + PostgreSQL/`pgvector`) for hybrid metadata + semantic RAG over multi-cycle ledgers.
