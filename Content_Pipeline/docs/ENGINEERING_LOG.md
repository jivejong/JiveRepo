# Engineering log: publishing_orchestrator

Opened: 2026-12-30
SPEC version: 0.4
Lock: tier T1; situation greenfield; style functional_purist
Standard: engineering-log-standard 2

## L-001 One program, separate modules

Date: 2026-12-30
Stage: design
Type: DECISION
What: Build one command-line program whose modules share only the plan and bundle formats.
Why: Every step is short, run by one user on one PC, and must be rerunnable on its own.
Basis: ACTUAL
Evidence: Creator's choice in the design session, 2026-12-30. DESIGN.md D-001 traces it to R-007, R-028.
Traces: D-001, R-007, R-028
Status: active

## L-002 Two containers from one image

Date: 2026-12-30
Stage: design
Type: DECISION
What: Run a worker without publishing credentials and a publisher that holds them.
Why: R-024 requires that scanning, curation and packaging are denied the credential. Read-only mounts also enforce that source files are never changed.
Basis: ACTUAL
Evidence: Creator's choice in the design session, 2026-12-30. DESIGN.md D-002 traces it to R-001, R-024, R-029.
Traces: D-002, R-001, R-024, R-029
Status: active

## L-003 SQLite, opened by the worker only

Date: 2026-12-30
Stage: design
Type: DECISION
What: Keep all records in one SQLite file on a Docker volume that only the worker mounts.
Why: There is one writer and one user. A Docker volume avoids locking problems on Windows file shares.
Basis: ACTUAL
Evidence: Creator's choice in the design session, 2026-12-30. DESIGN.md D-003 traces it to R-010, R-011, R-013, R-025.
Traces: D-003, R-010, R-011, R-013, R-025
Status: active

## L-004 Claude Haiku 5.5 behind one function

Date: 2026-12-30
Stage: design
Type: DECISION
What: Use Claude Haiku 5.5 for curation and drafting, and keep all provider code in one place.
Why: About 1,000 full-size requests cost an estimated $0.80, inside the $1 monthly limit.
Basis: ACTUAL
Evidence: Creator's choice in the design session, 2026-12-30. DESIGN.md D-004 traces it to R-002, R-006, R-015, R-027.
Traces: D-004, R-002, R-006, R-015, R-027
Status: active

## L-005 Fixed Bluesky record ID per plan item

Date: 2026-12-30
Stage: design
Type: DECISION
What: Derive the Bluesky record ID from the plan item and create the post under it, so a second attempt is refused.
Why: A run can stop after posting and before the receipt is written.
Basis: ACTUAL
Evidence: Creator's choice in the design session, 2026-12-30. DESIGN.md D-005 traces it to R-023.
Traces: D-005, R-023
Status: active

## L-006 Ratify and approve need a typed confirmation

Date: 2026-12-30
Stage: design
Type: DECISION
What: The creator types the plan or bundle ID in an interactive terminal; ratification also stores a hash of the plan's items.
Why: The hash catches hand-edited status and later edits. The prompt stops an agent from ratifying by accident, though not a determined one.
Basis: ACTUAL
Evidence: Creator's choice in the design session, 2026-12-30. DESIGN.md D-006 traces it to R-008, R-018.
Traces: D-006, R-008, R-018
Status: active

## L-007 The model picks snippets; the program copies them

Date: 2026-12-30
Stage: design
Type: DECISION
What: The model returns a file and line range, and the program copies those lines from the pinned commit.
Why: Snippets are exact by construction. The R-016 check still covers paths and numbers in the prose.
Basis: ACTUAL
Evidence: Creator's choice in the design session, 2026-12-30. DESIGN.md D-007 traces it to R-006, R-016, R-017.
Traces: D-007, R-006, R-016, R-017
Status: active

## L-008 SPEC raised from 0.3 to 0.4

Date: 2026-12-30
Stage: design
Type: PLAN_CHANGE
What: Reddit repeats are tracked per subreddit, and plan items gain subreddit, optional content category and optional thumbnail time. S-002 checks the new Reddit rule.
Why: The 0.3 rule refused posting one article to two subreddits. The angle-notes rule needs a category before curation exists.
Basis: ACTUAL
Evidence: Creator's instruction, 2026-12-30; SPEC.md change_log entry 0.4.
Traces: R-025, R-027, R-021, S-002
Status: active
