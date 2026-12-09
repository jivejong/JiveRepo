# Engineering log: Agentic_Collaborative

Opened: 2026-12-08
SPEC version: 0.1
Lock: tier T1; situation brownfield; style not recorded
Standard: engineering-log-standard 2

## L-001 Baseline SPEC.md from existing code

Date: 2026-12-08
Stage: design
Type: CHANGE
What: Added `SPEC.md` 0.1 in the Code_Matrix requirements format, reverse-engineered from `app.py`, `security.py`, and `README.md`; opened this log.
Why: The project had neither a spec nor an engineering log, unlike its sibling Agentic_AI apps.
Basis: ACTUAL
Evidence: Read of `app.py` (717 lines), `security.py`, `README.md`, and `requirements.txt` on 2026-12-08; no code changed.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009
Status: active

## L-002 Keyword pre-check matches substrings

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Match entity keywords on word boundaries in `keyword_precheck`.
Why: A plain substring test lets an entity such as "cat" approve a poem that only contains "category", skipping the semantic check.
Basis: ACTUAL
Evidence: `app.py` `keyword_precheck` uses `str(e).lower() in poem_lower`.
Traces: R-004
Status: accepted

## L-003 Narration failure discards counted work

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Save the scene, poem, and mood when narration fails, and show them with a voice-unavailable notice.
Why: A failed edge-tts call returns `None` from `run_pipeline`, so the visitor loses results whose model calls were already counted against the quota.
Basis: ACTUAL
Evidence: `app.py` `run_pipeline` narration `except` branch returns `None`.
Traces: R-006, R-007, R-009
Status: accepted

## L-004 Whole-word entity matching in the keyword pre-check

Date: 2026-12-08
Stage: build
Type: CHANGE
What: keyword_precheck now matches each non-blank entity only where no word character touches either end, so "cat" no longer passes on "category" while "C++" and multi-word entities still match.
Why: A substring hit skipped the semantic relevance check on poems that never mention the entity.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "Agentic_Collaborative Do the fix"; `python -m py_compile Agentic_Collaborative/app.py` exited 0; sample checks returned False for cat/category and True for cat, ice cream, and C++.
Traces: R-004, L-002
Status: active

## L-005 Keep results when narration fails

Date: 2026-12-08
Stage: build
Type: CHANGE
What: A narration failure now logs a warning and saves the result with voice set to None; the results view shows a narration-unavailable warning and still plays mood music when a track exists.
Why: The scene, poem, and mood had already used quota-counted model calls.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08; `python -m py_compile Agentic_Collaborative/app.py` exited 0; no live run with a failing voice service was made.
Traces: R-006, R-007, L-003
Status: active

## L-006 SPEC 0.1 to 0.2 for whole-word moderation and narration fallback

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.2; R-004 and R-006 gained the new rules and criteria, and DC-03 allows a null voice.
Why: The fixes in L-004 and L-005 change observable behaviour of those requirements.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "Agentic_Collaborative Do the fix"; SPEC.md change_log entry 0.2.
Traces: R-004, R-006, L-004, L-005
Status: active
