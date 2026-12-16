# Engineering log: Chord_Chart_Manager

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation existing; style unset
Standard: log_standard@2

Note: the earlier prose log is docs/EngineeringLog.md. It has no L-IDs and is to be merged into this log later by the owner.

## L-001 Owner approvals for the trim review

Date: 2026-12-15
Stage: trim
Type: DECISION
What: The owner approved the trim findings in docs/trim/TRIM-REPORT.md section 10, deferred the long-function clarity findings, and declined T-019, TT-013 and TT-014. The owner chose to promote the contrast tests to a requirement (R-127) and to keep an existing artist's spelling on save (R-128).
Why: Tier T1 tests MUST items only, but the owner kept the offline failure-mode tests because queue correctness protects gig use. Contrast and artist spelling were deliberate behavior the SPEC lacked.
Basis: ACTUAL
Evidence: docs/trim/TRIM-REPORT.md section 10, owner instructions of 2026-12-15 ("I approve your recommendations", "Go with A", "Add the fix to the execute step").
Traces: R-006, R-044, R-045, R-020, R-065, R-127, R-128
Status: active

## L-002 Trim work is batched into logical commits on main

Date: 2026-12-15
Stage: trim
Type: PLAN_CHANGE
What: The owner replaced one commit per finding with logical batches, worked on main: SPEC reconciliation, dead code, comments, guards, server and client deduplication, artist spelling, song-loading markers, and test trimming split into 9a to 9d. Batch 8 (T-001 with TT-001) stays one commit above 300 lines because its tests are its orphans.
Why: One commit per finding would give about 50 small commits for one project.
Basis: ACTUAL
Evidence: owner instructions of 2026-12-15 ("We will work in main", "Instead of doing these as one commit at a time, let's make logical batches", "that works").
Traces: L-001
Status: active

## L-003 T11 harness expected migrations 0001 to 0004 only

Date: 2026-12-15
Stage: trim
Type: CHANGE
What: app/test/t11-runner.cjs:124 now expects migrations 0001 to 0005. The assertion had failed the baseline run because 0005 (song_import_baselines) was added after the harness was last edited.
Why: A green baseline is required before any trim edit; the owner approved the one-line repair on 2026-12-15.
Basis: ACTUAL
Evidence: Commit "trim: fix T11 harness expectation for migration 0005"; `npm run test:t11` exit 0 with 159 unit, 9 API and 52 E2E tests passed; pytest 177 passed; docs/trim/BASELINE.md.
Traces: R-124, R-082
Status: active

## L-004 SPEC bumped to 1.1 for the trim decisions

Date: 2026-12-15
Stage: trim
Type: PLAN_CHANGE
What: docs/KICKOFF/SPEC.md moved from 1.0 to 1.1. DC-05 no longer lists the localStorage key ccm-invalidated-song:{id}; R-127 (text and focus contrast) and R-128 (existing artist spelling kept on save) were added, with DEC-20 and a change_log entry.
Why: T-001 removes the invalidation marker, so the device-storage contract had to change first; the contrast tests and the artist rule are deliberate behavior the SPEC lacked.
Basis: ACTUAL
Evidence: Commit "trim: SPEC 1.1 for the trim review decisions"; the SPEC parses as XML with 128 requirements (106 MUST, 22 SHOULD) and no unresolved execution_directives refs.
Traces: L-001, DC-05, R-068, R-127, R-128
Status: active
