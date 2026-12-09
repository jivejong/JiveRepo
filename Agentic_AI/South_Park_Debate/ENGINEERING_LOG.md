# Engineering log: South_Park_Debate

Opened: 2026-12-08
SPEC version: 0.1
Lock: tier T1; situation brownfield; style not recorded
Standard: engineering-log-standard 2

## L-001 Baseline SPEC.md from existing code

Date: 2026-12-08
Stage: design
Type: CHANGE
What: Added `SPEC.md` 0.1 in the Code_Matrix requirements format, reverse-engineered from `app.py`, `security.py`, `tests/test_security.py`, and `README.md`; opened this log.
Why: The project had neither a spec nor an engineering log, unlike its sibling Agentic_AI apps.
Basis: ACTUAL
Evidence: Read of `app.py` (714 lines), `security.py`, test names in `tests/test_security.py`, `README.md`, and `requirements.txt` on 2026-12-08; no code changed.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011
Status: active

## L-002 Lock app and the billable-operation counter disagree with the test

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Decide whether Lock app resets `billable_operations`, then align `security.py` or `test_lock_app_clears_authorization_usage_and_saved_results`.
Why: `_SESSION_KEYS_TO_CLEAR` does not include `billable_operations`, while the test asserts it reads 0 after locking; resetting it would let a visitor refill the quota by locking and signing in again.
Basis: SPECULATIVE
Evidence: `security.py` `_SESSION_KEYS_TO_CLEAR`; `tests/test_security.py:185-196`. The test could not be run: `python -m unittest tests.test_security` fails at import because the locally installed OpenTelemetry SDK does not import under Python 3.10.
Traces: R-011
Status: accepted

## L-003 SPEC 0.1 to 0.2: Lock app resets the call count

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.2 so R-011 requires Lock app to reset the session's billable-operation count to 0.
Why: The user answered the open question from L-002.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "It should reset the count"; SPEC.md change_log entry 0.2.
Traces: R-011, L-002
Status: active

## L-004 Lock app resets billable_operations

Date: 2026-12-08
Stage: build
Type: CHANGE
What: render_access_controls now sets billable_operations to 0 after clearing the protected session keys.
Why: Matches the user's decision and the existing assertion in test_lock_app_clears_authorization_usage_and_saved_results.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08; `python -m py_compile South_Park_Debate/security.py` exited 0; the unit tests still cannot import locally because the installed OpenTelemetry SDK fails under Python 3.10.
Traces: R-011, L-002
Status: active
