# Engineering log: Agentic_Adversarial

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
Evidence: Read of `app.py` (682 lines), `security.py`, `README.md`, and `requirements.txt` on 2026-12-08; no code changed.
Traces: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011
Status: active

## L-002 Sugar and fat limit units do not match the local data

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Decide whether the sidebar limits are per serving or per 100 g, then relabel the sliders or normalise the retrieved values.
Why: The sliders say "g per serving" while vector-tier records report "per 100g (USDA)", and web and model tiers report a standard serving, so Marge compares mixed units.
Basis: ACTUAL
Evidence: `app.py` sidebar sliders and `lookup_in_vector_store` return value `serving_size: "per 100g (USDA)"`.
Traces: R-005, R-006, DC-02
Status: accepted

## L-003 Homer interference round consumes a negotiation round

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Decide whether a round in which Homer interferes should count toward the max-rounds limit.
Why: Interference ends the round with `continue` before Marge decides, so a 1-round negotiation can end with no ruling at all.
Basis: ACTUAL
Evidence: `app.py` main loop, Homer branch ending in `continue`.
Traces: R-003, R-008
Status: accepted

## L-004 Dead chaos_context passed to Marge

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Remove `chaos_context`, or pass Homer's interference into a later round's decision so Marge can resist it as the prompt intends.
Why: The value is always "Homer did not interfere this round." because interference skips the decision step, so the "Do NOT be swayed by Homer" instruction never has context.
Basis: ACTUAL
Evidence: `app.py` sets `chaos_context` once per round and only reaches `agent_marge_decide` when Homer did not interfere.
Traces: R-003, R-006
Status: accepted

## L-005 SPEC 0.1 to 0.2 for per-100 g units and Homer round accounting

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.2: limits and retrieved values are per 100 g, and a Homer-interference round no longer consumes a negotiation round.
Why: The user answered both open questions from L-002 and L-003.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "Should be per 100g" and "No, it should not"; SPEC.md change_log entry 0.2.
Traces: R-003, R-005, R-006, L-002, L-003
Status: active

## L-006 Express all nutrition values and limits per 100 g

Date: 2026-12-08
Stage: build
Type: CHANGE
What: Relabelled the sugar and fat sliders and Marge's rules as per 100 g, and asked the web and model-knowledge tiers to return per-100 g values with serving_size "per 100g".
Why: The local pantry data is per 100 g, so every tier and the limits now share that unit.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08; `python -m py_compile Agentic_Adversarial/app.py` exited 0.
Traces: R-005, R-006, L-002
Status: active

## L-007 Marge rules on Homer's item in the same round

Date: 2026-12-08
Stage: build
Type: CHANGE
What: After Homer interferes, Bart switches to Homer's item and the round continues to pre-screen, retrieval, and Marge's ruling instead of ending; chaos_context now tells Marge that Homer pushed the item.
Why: The user ruled that an interference round must not count toward the max rounds; reusing the round also gives the "Do NOT be swayed by Homer" instruction real context, which addresses L-004.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08; `python -m py_compile Agentic_Adversarial/app.py` exited 0; no live run was made.
Traces: R-003, L-003, L-004
Status: active

## L-008 SPEC 0.2 to 0.3 for the sensible-snack check

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.3 with new requirement R-012 and references from R-003, R-010, and DC-03.
Why: The user asked for a check between an agent's pick and the negotiation.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: Bart's and Homer's picks "sometimes come out as a non-food item or something that doesn't make sense like 'desert topping'"; asked for a check in between. SPEC.md change_log entry 0.3.
Traces: R-003, R-010, R-012
Status: active

## L-009 Sensible-snack check for Homer's pick and Bart's alternatives

Date: 2026-12-08
Stage: build
Type: CHANGE
What: Added make_sensible_snack, one JSON model call that rewrites a candidate into a plain-English everyday snack for a junk or lighter goal, used on Homer's pantry pick and Bart's alternative, with a caption when it rewrites.
Why: Raw USDA descriptions and odd agent picks reached the negotiation; the visitor's own request is left alone so the pre-screen hard deny still works.
Basis: ACTUAL
Evidence: `python -m py_compile Agentic_Adversarial/app.py` exited 0; no live run was made.
Traces: R-003, R-012, L-008
Status: active

## L-010 Rank Homer's pool on comparable units

Date: 2026-12-08
Stage: design
Type: PROPOSAL
What: Rank Homer's pool by sugar alone, or by sugar plus a normalised fat value, instead of grams of sugar plus milligrams of cholesterol.
Why: The current top 20 are brains and egg yolks, so the snack check has to replace nearly every pick; this changes the R-003 rule, so it needs your approval.
Basis: ACTUAL
Evidence: pandas nlargest(20) on Sugar + Cholesterol over nutritional_data.csv on 2026-12-08 returned only BEEF, VEAL, PORK, LAMB brain rows and EGG rows.
Traces: R-003, R-012
Status: accepted

## L-011 SPEC 0.3 to 0.4 for Homer's donut-weighted pick

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Bumped SPEC.md to 0.4; R-003 now draws half of Homer's picks from pantry donuts and the rest from the top 20 by sugar and fat-proxy percentile ranks.
Why: The user chose sugar with fat and asked for donuts to be more likely.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "Homer should be sugar with fat so there is a stronger likelyhood of donut". SPEC.md change_log entry 0.4.
Traces: R-003, L-010
Status: active

## L-012 Percentile junk score and donut share for Homer

Date: 2026-12-08
Stage: build
Type: CHANGE
What: Homer's junk score is now the sum of Sugar and Cholesterol percentile ranks, and HOMER_DONUT_CHANCE = 0.5 of picks come from the 8 pantry doughnut rows with sugar above 0.
Why: Percentiles stop milligrams of cholesterol swamping grams of sugar; even so, the best donut row ranked only 34th, so ranking alone could not make donuts likely.
Basis: ACTUAL
Evidence: User instruction on 2026-12-08: "Homer should be sugar with fat so there is a stronger likelyhood of donut". `python -m py_compile Agentic_Adversarial/app.py` exited 0; the new top 20 is toffee, cookies, cake, ice cream, eclairs, and breakfast sandwiches, with no organ meats.
Traces: R-003, L-010
Status: active
