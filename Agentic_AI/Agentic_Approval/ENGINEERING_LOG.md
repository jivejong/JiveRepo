# Engineering log: Agentic_Approval

Opened: 2026-12-08
SPEC version: 0.1
Lock: tier T1; situation brownfield; style not recorded
Standard: engineering-log-standard 2

## L-001 Baseline SPEC.md from existing code

Date: 2026-12-08
Stage: design
Type: CHANGE
What: Added `SPEC.md` 0.1 in the Code_Matrix requirements format, reverse-engineered from `app.py`, `security.py`, `telemetry.py`, and `README.md`; opened this log.
Why: The project had neither a spec nor an engineering log, unlike its sibling Agentic_AI apps.
Basis: ACTUAL
Evidence: Read of `app.py` (946 lines), `security.py`, `telemetry.py`, `README.md`, and `requirements.txt` on 2026-12-08; no code changed.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011, R-012
Status: active

## L-002 Peg scoring rubric is uncalibrated

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Give Peg's marital-risk prompt a banded rubric with calibration examples, as Al's household-compatibility prompt already has.
Why: Peg's prompt is only "Rate 1-10 (1=Harmless, 10=Catastrophic)", so routing between safe, warning, and rage bands may vary between runs of the same idea.
Basis: SPECULATIVE
Evidence: `app.py` `score_idea`; no repeated-run measurement taken.
Traces: R-004
Status: accepted

## L-003 Unused exile_until session key

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Remove the `exile_until` session key.
Why: It is initialised and reset but never read; the exile countdown is a blocking 10-second loop.
Basis: ACTUAL
Evidence: `app.py` session init and `exile` stage.
Traces: R-007
Status: accepted

## L-004 Calibrated Peg marital-risk rubric

Date: 2026-12-08
Stage: build
Type: CHANGE
What: Replaced Peg's one-line 1-10 prompt with a banded rubric (1-2 harmless, 3-4 eye roll, 5-7 serious fight, 8-10 catastrophe) and three calibration examples, mirroring Al's prompt.
Why: The bands line up with the routing thresholds (2 or less safe, 3-7 warning, 8-10 rage) so Peg's route is steadier between runs.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "Go ahead and make the fixes"; `python -m py_compile Agentic_Approval/app.py` exited 0; no live scoring run was made.
Traces: R-004, L-002
Status: active

## L-005 Remove unused exile_until session key

Date: 2026-12-08
Stage: build
Type: CHANGE
What: Removed exile_until from session initialisation and from the exile stage.
Why: It was never read.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08; `python -m py_compile Agentic_Approval/app.py` exited 0.
Traces: R-007, L-003
Status: active

## L-006 SPEC 0.1 to 0.2 after the approved fixes

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.2 and removed the two assumptions that L-004 and L-005 resolved.
Why: The fixes closed them; no requirement changed.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "Go ahead and make the fixes"; SPEC.md change_log entry 0.2.
Traces: R-004, R-007, L-004, L-005
Status: active
