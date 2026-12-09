# Close-out: Who Killed Flash

Date: 2026-12-08
SPEC version: 0.2
Tier: T1

## Baseline vs final

The project has no test suite (L-030). "Checks" are a temporary headless Chrome behaviour script run outside the repository and not committed. Its 94-check version was run on a snapshot of the baseline commit and on the final code.

| Measure | Baseline | Final |
|---|---|---|
| Checks passed / failed / skipped | 92 / 2 / 0 | 94 / 0 / 0 |
| Runtime | about 15 s | about 14 s |
| Coverage | no tool | no tool |
| Source lines (JS, CSS, HTML) | 3955 | 3553 |
| Test lines | 0 | 0 |
| Test-to-implementation ratio | 0% | 0% |
| Source files | 23 | 21 |
| Dependencies | 0 | 0 |
| Deepest call chain | 6 | 6 |

The two baseline failures are the keyboard bugs fixed here: audio staying locked after a keyboard "Skip Intro" (L-033) and Tab sticking while the switch is flipped (L-056). BASELINE.md records the earlier 71-check run (70 / 1).

## Requirement coverage

No requirement has a committed test; the user accepted this on 2026-12-08. Every row was checked in headless Chrome only.

| R-ID | Priority | What verified it | Result |
|---|---|---|---|
| R-001 | must | four hotspots award keyframe 1; a dead battery awards nothing | pass |
| R-002 | must | third pad awards keyframe 3; a repeated pad awards nothing | pass |
| R-003 | must | captions shown while muted | pass |
| R-004 | must | only "Show frame time" awards keyframe 2 | pass |
| R-005 | must | January 2015 awards keyframe 4; another month awards nothing | pass |
| R-006 | must | 15th close awards keyframe 5; 14 closes or a crash do not | pass |
| R-007 | must | memo slots and battery reset; popup count zero after restart | pass |
| R-008 | must | no hint after two fails, hint after the third | pass |
| R-009 | must | vault closed at four keyframes, open at five | pass |
| R-010 | must | dead icon shown, selecting it does nothing, controls return | pass |
| R-011 | must | five frames before the flip-back, six after | pass |
| R-012 | must | verdict appears after the sixth keyframe | pass, with the accepted gap in L-031 |
| R-013 | must | no identity text before the verdict; aliases painted in the art were not read | pass |
| R-014 | must | all six pairs match DC-02 | pass |
| R-015 | must | victim line is last in the verdict and absent before it | pass |
| R-016 | must | six empty frames; only the earned frame fills; a repeat changes nothing | pass |
| R-017 | must | intro on load; "Enter" at 8 s opens the foyer | pass |
| R-018 | must | "Skip Intro" opens the foyer; other clicks do not | pass |
| R-019 | must | no audio before a click; mouse and keyboard unlock it | pass |
| R-020 | must | master gain 0, kept across rooms | pass |
| R-021 | must | no intro, popup, menu or trail animation; the flight still moves | pass |
| R-022 | should | wall touch restarts; no win at 29 s, win at 30 s | pass, with the accepted gap in L-031 |
| R-023 | should | muted five-step win; wrong pad restarts | pass |
| R-024 | should | stall observed; miss restarts; two targets win | pass |
| R-025 | should | a missed game adds no fail | pass |
| R-026 | must | all five doors open; a floor click does nothing | pass |
| R-027 | must | "← Foyer" returns from rooms and the vault; timeline kept | pass |
| R-028 | must | fail count kept after leaving and returning | pass |
| R-029 | must | memo restarts on return | pass |
| R-030 | must | battery empties at 90 s, or 30 s with the plugin | pass |
| R-031 | should | stamps match earned clues; close returns; painted aliases were not read | pass |
| R-032 | must | 5 s gain ramp scheduled; stops on toggle and on leave; not heard | pass |
| R-033 | must | spring animation, hover shape change and trail present; trail fade not measured | pass |
| R-034 | must | loop stops on toggle and on leave; whether the three sounds are distinct was not heard | pass |
| R-035 | must | player style changes at January 2015 | pass |
| R-036 | must | picture changes with the month and repeats for the same month | pass |
| R-037 | must | meter two thirds at 10 s; crash at 30 s | pass |
| R-038 | must | at least 10 popups in 10 s; none after crash or win | pass |
| R-039 | must | nothing runs before "Start" | pass |

## Trim results

20 of 22 findings applied. There are no earlier trim reports.

| Finding | Result | Commit or reason |
|---|---|---|
| T-001 | applied | 8203dc3 |
| T-002 | applied | 8203dc3 |
| T-003 | applied | 8203dc3 |
| T-004 | applied | 8203dc3, as part of removing the region viewer (L-034) |
| T-005 | applied | 8203dc3 |
| T-006 | applied | 8203dc3 |
| T-007 | applied | 8203dc3 |
| T-008 | applied | 8203dc3 |
| T-009 | applied | 8203dc3 |
| T-010 | applied | 8203dc3 |
| T-011 | applied | 8203dc3 |
| T-012 | declined | Medium risk; only Low risk was approved |
| T-013 | applied | 8203dc3 |
| T-014 | applied | 8203dc3 |
| TC-001 | applied | 8203dc3 |
| TC-002 | applied | 8203dc3 |
| TC-003 | applied | 8203dc3 |
| TC-004 | declined | Medium risk; only Low risk was approved |
| TC-005 | applied | 8203dc3 |
| TC-006 | applied | 8203dc3 |
| TC-007 | applied | 8203dc3 |
| TC-008 | applied | 8203dc3 |

The findings went into one commit, not one commit each. Documents were reconciled in a28b7c6.

## Not touched, and why

- **T-012** (guards in the Memo, Server Ward and Simon loops): Medium risk, not approved.
- **TC-004** (54-line timing game factory): Medium risk, not approved.
- **Verdict cancelled by "← Foyer" within 1.5 s**, and **flight won by hiding the tab**: accepted by the user (L-031).
- **`!ctx` check in `voice()`**: kept by T-009; the click unlock has since made it unreachable (L-057).
- **Literal 96 in the ball position in `drawFrame`**: it is the formula in PLAN S-004 and outside the lines TC-007 named.
- **`createIntroDom` and the Projection Room `enter`**, slightly over 40 lines: not raised by the review.

## UNKNOWN items

| Item | Answer (user, 2026-12-08) |
|---|---|
| U-1 region viewer | Remove it if the game does not need it; removed. |
| U-2 test depth | No tests, accepted. |
| U-3 verify scripts | They are outside the repository, in Gemini's local data. They no longer run, because they use the removed viewer and attributes. |
| U-4 crash count | Either moment is acceptable; SPEC 0.2. |

## Open items

- **Open proposal:** L-057.
- **Promotion candidates** (TRIM-REPORT.md section 3): art-fix patches, Server Ward decoy buttons, plugin-gated memo hotspots and letter link, wrong-month fails, and the design answers on hints, summaries and Simon tones.
- **After-verdict controls:** answered by the user during design, not recorded in SPEC.md, not built.
- **SPEC open_questions** still lists questions that DESIGN.md has answered.
- **Static host:** not chosen.
- **Not verified:** Firefox, and the 60 fps constraint on the user's machine.
- **Doc drift:** none of the TRIM-REPORT.md section 4 items remains unrecorded. Items 1 and 2 are accepted, 3 is fixed, and 4 to 7 are reconciled in the documents.

## Gate report

<gate_report stage="close_out" date="2026-12-08">
  <check n="1" result="pass">94 of 94 checks pass on the final code; there is no test suite.</check>
  <check n="2" result="na">No committed tests, accepted by the user (L-030); all 39 R-IDs were checked by script, with the limits noted above.</check>
  <check n="3" result="pass">The same 94-check script ran on the baseline snapshot and the final code.</check>
  <check n="4" result="pass">All 22 findings have a result; applied ones have CHANGE entries L-034 to L-053.</check>
  <check n="5" result="pass">T-012 is listed under "Not touched, and why".</check>
  <check n="6" result="pass">The only change to a past log entry is the Status of L-055.</check>
  <check n="7" result="pass">README.md written from the final code; it documents no non-goal or later item.</check>
  <summary>Closed at SPEC 0.2: 20 of 22 findings applied, source down from 3955 to 3553 lines, two keyboard bugs fixed, region viewer removed, documents reconciled. Open: two Medium-risk findings declined, one proposal, the promotion candidates, no committed tests, Firefox and 60 fps unverified, and no host chosen.</summary>
</gate_report>
