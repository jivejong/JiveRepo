# Engineering log: No_Cap

Opened: 2026-12-08
SPEC version: 0.1
Lock: tier T1; situation brownfield; style not recorded
Standard: engineering-log-standard 2

## L-001 Baseline SPEC.md from existing code

Date: 2026-12-08
Stage: design
Type: CHANGE
What: Added `SPEC.md` 0.1 in the Code_Matrix requirements format, reverse-engineered from `nocap.py`, `security.py`, and `README.md`; opened this log.
Why: The project had neither a spec nor an engineering log, unlike its sibling Agentic_AI apps.
Basis: ACTUAL
Evidence: Read of `nocap.py` (589 lines), `security.py`, and `README.md` on 2026-12-08; no code changed.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007
Status: active

## L-002 No requirements.txt

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Add `requirements.txt` listing `streamlit` and `requests`.
Why: It is the only Agentic_AI app without one; the README installs packages by hand, and Streamlit Community Cloud reads dependencies from that file.
Basis: ACTUAL
Evidence: Folder listing on 2026-12-08; `README.md` setup step `pip install streamlit requests`.
Traces: R-006
Status: accepted

## L-003 Model output rendered as unescaped HTML

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Escape the term and the model's summary, origin, example, and warning with `html.escape` before inserting them into the result card.
Why: The card is built with `unsafe_allow_html=True`, so markup in a submitted term or model output is rendered as HTML.
Basis: ACTUAL
Evidence: `nocap.py` result-card f-string.
Traces: R-003, DC-01
Status: accepted

## L-004 Score not validated against the verdict band

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Clamp `score` to 0..100 and check it falls in its verdict's band (bussin 70-100, mid 35-69, unc 0-34).
Why: The score drives the bar width and colour directly; an out-of-range or mismatched score draws a misleading card.
Basis: ACTUAL
Evidence: `nocap.py` reads `result.get("score", 50)` with no validation.
Traces: R-003, DC-01
Status: accepted

## L-005 Add requirements.txt

Date: 2026-12-08
Stage: build
Type: CHANGE
What: Added requirements.txt listing streamlit and requests, and pointed the README setup and project layout at it.
Why: Every sibling app ships one and Streamlit Community Cloud reads dependencies from it.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "No Cap - add requirements.txt"; `No_Cap/requirements.txt` and `No_Cap/README.md`.
Traces: R-006, L-002
Status: active

## L-006 SPEC 0.1 to 0.2 after adding requirements.txt

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.2, added requirements.txt to the host constraint, and removed the missing-file assumption.
Why: L-005 resolved it; no requirement changed.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "No Cap - add requirements.txt"; SPEC.md change_log entry 0.2.
Traces: R-006, L-005
Status: active

## L-007 Escape model output and the term in the result card

Date: 2026-12-08
Stage: build
Type: CHANGE
What: The result card now passes the term, summary, origin, example, and warning through html.escape, and an unknown verdict falls back to mid before it is used as a CSS class.
Why: The card is rendered with unsafe_allow_html=True, so unescaped text could inject markup.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "No- Cap, do the fix"; `python -m py_compile No_Cap/nocap.py` exited 0.
Traces: R-003, L-003
Status: active

## L-008 Clamp the score into its verdict band

Date: 2026-12-08
Stage: build
Type: CHANGE
What: Added VERDICT_BANDS and clamp_score so a missing, non-numeric, or out-of-band score is pulled into the verdict's band (non-numeric uses the band midpoint).
Why: The verdict is the classifier's categorical decision, so the bar must agree with it.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08; clamp_score(150, "bussin") returned 100, (-5, "unc") 0, ("abc", "mid") 52, (50, "bussin") 70.
Traces: R-003, L-004
Status: active

## L-009 SPEC 0.2 to 0.3 for score bands and plain-text rendering

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.3; R-003 gained the score-band, unknown-verdict, and plain-text rules with two new criteria.
Why: The user approved the fixes in L-007 and L-008, which change R-003's observable behaviour.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "No- Cap, do the fix"; SPEC.md change_log entry 0.3.
Traces: R-003, L-007, L-008
Status: active
