# Working rules for Fred Sanford Memorial Data Center

## Lock

tier: T2
situation: greenfield
style: systems_low_level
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

- [given | technical] Mid-Tower PC: i5, 32GB RAM (2 DIMM slots), 1TB SSD, 3TB HDD; runs Proxmox, K3s, and DuckDB.
- [given | technical] Lenovo Tiny M73 #1: i5, 16GB RAM, 256GB SSD — dedicated Postgres server.
- [given | technical] Lenovo Tiny M73 #2: i5, 8GB RAM, 1TB HDD, 8TB external USB HDD — dedicated S3 storage node.
- [given | technical] Spare RPi3 (1GB RAM) available for offloaded infrastructure.
- [given | technical] Existing RPi3 is dedicated to Force_Balance_Pipeline and must not be repurposed.
- [given | technical] Kyverno is used as the FinOps policy engine.
- [chosen | technical] Open-source or permissive-license components only; no paid software licenses.
- [chosen | technical] Local-first operation; internet access required only for container image pulls, portless remote admin access, and optional AI API token ingestion.
- [chosen | technical] Small lab data volume (<100GB active database and billing exports); no sub-second latency SLA beyond T2 stability.
- [given | environment] Appetite: 65 hours maximum (6-7 sessions; Must MVP 4 sessions).
- [chosen | environment] Runs on home LAN with a $0/month recurring cloud/SaaS cost ceiling.
- [chosen | environment] Public repository hosted on Git/GitHub using standard Linux/CLI tooling.
- [given | working] Design and build stages are handed off to Antigravity.
- [chosen | working] No separate planning-versus-coding model split required.
- [chosen | working] Conventional commits to main or feature branches with a pre-push secret-scanning check.
- [chosen | working] Human review gate at the end of Design and before merging each walking-skeleton milestone.
