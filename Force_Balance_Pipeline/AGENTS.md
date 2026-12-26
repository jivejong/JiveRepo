# Working rules for Force_Balance_Pipeline

## Lock

tier: T2
situation: existing
style: idiomatic_pragmatist
Run /clean-code-build with this lock. The rules below sit on top of it.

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

- Maintain docs/ENGINEERING-LOG.md under the log standard in /clean-code-build.

## Sessions

- Start every session with /clean-code-build. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- [observed, environment] Databricks Free Edition with a daily compute quota; Job 1 was slowed to every 2 hours for that reason.
- [observed, environment] Bridge, agent and publisher need a logged-on Windows desktop and run from the working tree.
- [observed, environment] The probe runs under systemd on a Raspberry Pi with Restart=always.
- [observed, technical] Volume: 60 events per scan; the broker queues up to 50,000 messages and expires an absent session after 10 days.
- [observed, technical] The agent and publisher skip 03:xx UTC, reserved for the quota reset and Job 2.
- [observed, technical] Each job task is limited to 2,400 s, the agent task to 45 minutes and the publisher task to 30 minutes.
- [observed, technical] The recursive cooldown walk is limited to 500 levels.
- [observed, technical] Web services bind to 127.0.0.1 only.
- [observed, working] JiveRepo is the development home; a push to main mirrors this folder to its own GitHub repo, where CI runs.
- [given, environment] The live system is off by default and runs only for a live demonstration.
- [given, working] The user runs every git command, including untracking files.
- [observed, working] The project's engineering log is docs/ENGINEERING-LOG.md (hyphen). Continue that file; do not open a second one.
