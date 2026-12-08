# Close-out: Code_Matrix

Date: 2026-12-07
SPEC version: 0.2
Tier: T1

## Baseline vs final

Measured at HEAD 208efa0. The final figures include four changes made after the trim (L-045 to L-048), so they differ from the trim-only figures (1429 source lines, 381 test lines, 44 tests).

| Measure | Baseline | Final |
| --- | --- | --- |
| Tests passed / failed / skipped | 58 / 0 / 0 | 46 / 0 / 0 |
| Runtime | 1.38 s | 3.63 s |
| Coverage | no tool installed | no tool installed |
| Source lines | 1713 (9 files) | 1439 (7 files) |
| Test lines | 430 (6 files) | 429 (7 files) |
| Test-to-implementation ratio | 25.1% | 29.8% |
| Tracked files in the project | 36 | 37 |
| Runtime dependencies | 3, no manifest | 3, pinned in requirements.txt |
| Test-only dependencies | 2 (pytest, Pillow) | 2 |
| Deepest call chain | 9 | 8: main > render_start_screen > start_new_run > start_tier_round > fetch_session_batch > generate_batch > _fallback_result > load_fallback_batch |
| Deepest inheritance chain | 1 | 1 |

The runtime rose mainly because the new award test starts the Streamlit app.

## Requirement coverage

"Manual" means the Chrome checks in L-010 to L-016, accepted by the user on 2026-12-07, and the user's own browser run on 2026-12-07 after the trim ("it works as it should").

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | must | `test_r001_language_tier_lookup`; manual | pass |
| R-002 | must | `test_r002_five_tier_roster_and_whitespace_excluded` (34 languages, L-009) | pass |
| R-003 | must | manual | pass |
| R-004 | must | manual | pass |
| R-005 | must | manual | pass |
| R-006 | must | manual | pass |
| R-007 | must | manual | pass |
| R-008 | must | `test_r008_valid_batch_and_r012_token_cost_telemetry`, `test_r008_malformed_and_unfair_batches_retry_once_then_fallback`, `test_r008_transient_failure_recovers_on_single_retry`, `test_r008_code_sent_as_a_list_of_lines_keeps_its_indentation` | pass |
| R-009 | must | `test_r009_missing_api_key_falls_back_with_zero_tokens`, `test_r009_fallback_bank_structure_and_language_priority`, `test_r009_fallback_cycle_offset_rotates_the_batch`, `test_r009_r013_batch_cap_exhaustion_forces_fallback_with_zero_extra_tokens` | pass |
| R-010 | must | `test_r010_polyglot_vs_single_badge_rules`, `test_r010_six_base_badge_pngs_are_1200x675`, `test_r010_award_quotes_the_roast_of_the_awarded_tier` | pass |
| R-011 | must | manual | pass |
| R-012 | must | `test_r012_accuracy_and_rpm_metrics`, `test_r012_post_mortem_rows_for_zero_to_three_strikes`; manual | pass |
| R-013 | should | `test_r013_access_gate_disabled_when_unset`, `test_r013_access_gate_blocks_invalid_and_unlocks_valid` | pass |
| R-014 | should | manual | pass |

## Trim results

| Finding | Result | Commit or reason |
| --- | --- | --- |
| T-001 spike harness | applied | d12a7bf |
| T-002 unused progression rules | applied | ec59693 |
| T-003 unread component fields | applied | c0d5d95 |
| T-004 guards on internal data | applied | 92af418 |
| T-005 unused token split | applied | 709475b |
| T-006 arcade argument defaults | applied | b38cfde |
| T-007 GEMINI_MODEL override | applied | 6840667 |
| T-008 `.parsed` fallback | applied | 95cdddf |
| T-009 silent batch cap default | applied | b0a8b46 |
| T-010 unused path parameters | applied | 5e590d1 |
| T-011 repeated strips | applied in part | 40355a6; access-code strip kept for a retained R-013 test |
| T-012 defaults on own dicts | applied | 3180fa8 |
| TT-001 polyglot progression test | applied | ec59693 |
| TT-002 escalation test | applied | ec59693 |
| TT-003 duplicated bank test | applied | 6cd4171 |
| TT-004 guard assertions | applied | 92af418 |
| TT-005 gate-disabled test | declined | user kept the R-013 tests |
| TT-006 gate lock/unlock test | declined | user kept the R-013 tests |
| TT-007 refill comparison test | applied | 9da6a8d |
| TT-008 absent-key assertions | applied | 8adf670 |
| TT-009 self-computed cost assertion | applied | b6a42b2 |
| TC-001 long playing screen function | applied | c6bf4a2 |
| TC-002 exception tuple | applied | a4a2cda |
| TC-003 implicit return after rerun | applied | 7cfbbed |

22 of 24 findings applied (one in part), 2 declined, 0 blocked.

Changes after the trim, outside the findings: 831af9f (example secrets file, L-046), 776bea2 (award quote, L-045), c7bd89c (requirements.txt, L-047), d4eb34e (snippet length in the response schema, L-048).

## Not touched, and why

- TT-005, TT-006: the user chose to keep the access-gate tests.
- T-011, remainder: removing the access-code strip would break `test_r013_access_gate_disabled_when_unset`.
- U-1: `images/*.jpeg` kept on the user's instruction.
- U-2: resolved; the user accepts manual checks for the JavaScript behavior.
- U-3: unresolved. `tests/test_badge_assets.py` imports Pillow, which arrives through streamlit and has no DECISION entry.
- Untraced code the review did not flag: the fallback defaults listed in L-043.

## Open items

Open proposals (none built):

- L-041: token price constants are $0.075 / $0.30 per 1M. Google's price page, read as a summary, and third-party listings give $0.25 / $1.50, so the displayed cost is too low.
- L-042: a negative batch cap is accepted and behaves as zero. Recommended: reject the proposal.
- L-043: remaining fallback defaults. Recommended: reject the proposal.
- L-044: rename `DEFAULT_MODEL`.
- L-049: limit defect categories in the response schema.
- L-050: failed live attempts use tokens without counting toward the batch cap.

Promotion candidates for the SPEC:

- P-1: the 34-language roster (L-009).
- P-2: 10 offline snippets per language, dealt only in the chosen language (L-018).
- P-3: the 80 px mouse-drag threshold.
- P-4: environment variables as a configuration source.

Doc drift:

- SPEC R-002, DC-03 and the goal say 32 languages; the code has 34.
- DESIGN D-005 and PLAN S-001/S-002 describe a 20- then 50-snippet bank that cycles across languages.
- PLAN SP-001, S-002 and S-003 done checks name files or tests the trim removed.
- PLAN S-002 and S-005 interfaces list component fields removed by T-003.
- PLAN Notes still mention the `GEMINI_MODEL` override removed by T-007.

Unverified:

- The SPEC requires Python 3.11 or later; the tests ran on 3.10.6. The pinned requirements resolve for 3.11 but the app has not been run on it.
- The SPEC success measure is a public URL; the app has not been deployed.

## Gate report

<gate_report stage="close_out" date="2026-12-07">
<check n="1" result="pass">`python -m pytest tests -q` at 208efa0: 46 passed.</check>
<check n="2" result="pass">All 14 active R-IDs have a test or a user-accepted manual check; R-003 to R-007, R-011 and R-014 are manual only.</check>
<check n="3" result="pass">Same command, interpreter and line-count method as BASELINE.md.</check>
<check n="4" result="pass">All 24 findings have a result; every applied one has a CHANGE entry (L-019 to L-037).</check>
<check n="5" result="pass">T-011's remainder is the only unapplied code and is listed.</check>
<check n="6" result="pass">`git diff 84e76b5` on the log removes no lines; only later PROPOSAL Status lines changed.</check>
<check n="7" result="pass">README.md written from the code at HEAD; its controls, buttons and settings were checked against source, and it names no non_goals or later items.</check>
<summary>Closed SPEC 0.2 with 22 of 24 findings applied and 2 declined, plus four follow-up changes. Source fell from 1713 to 1439 lines; 46 tests pass at 29.8% of implementation. Open: six proposals, four promotion candidates, SPEC/DESIGN/PLAN drift, U-3, and no run on Python 3.11 or a public deployment.</summary>
</gate_report>
