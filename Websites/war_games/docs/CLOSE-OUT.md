# Close-out: JOSHUA-83

Date: 2026-12-07
SPEC version: 0.4
Tier: T1

## Baseline vs final

| Measure | Baseline (`84e76b5`) | Final (`af21c5a`) | Delta |
| --- | --- | --- | --- |
| Tests passed | 32 | 25 | -7 |
| Tests failed | 0 | 0 | 0 |
| Tests skipped | 0 | 0 | 0 |
| Suite runtime (`node --test`) | 411.3 ms (wall: 561 ms) | 382.9 ms (wall: 496 ms) | -28.4 ms |
| Coverage (`node --test --experimental-test-coverage`, `core/` + `tests/play.js`) | 97.96% lines, 92.44% branches, 96.30% funcs | 97.01% lines, 90.60% branches, 95.06% funcs | -0.95 pp lines |
| Source lines (physical, 14 shipped files) | 1073 (JS-only: 945; non-blank: 960) | 1076 (JS-only: 948; non-blank: 962) | +3 (+3 JS; +2 non-blank) |
| Test lines (physical, `tests/`) | 370 (non-blank: 327) | 296 (non-blank: 261) | -74 (-66 non-blank) |
| Test-to-implementation ratio | 34.5% (JS-only: 39.2%; non-blank: 34.1%) | 27.5% (JS-only: 31.2%; non-blank: 27.1%) | -7.0 pp (-8.0 pp JS-only) |
| Shipped payload bytes | 42,371 bytes | 42,856 bytes | +485 bytes (ceiling: 133,120) |
| File count (code + test) | 28 (14 source, 14 test) | 26 (14 source, 12 test) | -2 test files |
| Dependency count | 0 | 0 | 0 |
| Deepest call / inheritance chain | 9-frame non-recursive; 0 inheritance | 9-frame non-recursive; 0 inheritance | 0 |

## Requirement coverage

| R-ID | Priority | Verification | Result |
| --- | --- | --- | --- |
| R-001 | must | `tests/world.test.js`: `R-001 an accessible object or direction gets its world response`; `R-001 rejected commands explain why and leave the world unchanged` | pass |
| R-002 | must | `tests/plot.test.js`: `R-002 each film milestone sets its own flag, ending at the WOPR greeting`; `R-002 skipping a prerequisite is blocked with a hint` | pass |
| R-003 | must | `tests/world.test.js`: `R-003 a taken item moves from the room into the inventory`; `R-003 the gated exit blocks movement and describes the obstacle` | pass |
| R-004 | must | `tests/plot.test.js`: `R-004 a wrong or disconnected logon is not recognized`; Phase 2 logon gate in `R-002 each film milestone sets its own flag, ending at the WOPR greeting` | pass |
| R-005 | must | `tests/wopr.test.js`: `R-005 a secondary game is steered back to Global Thermonuclear War`; `R-005 choosing Global Thermonuclear War asks for a side and sets up the theater` | pass |
| R-006 | must | `tests/wopr.test.js`: `R-006 enemy cities are accepted as primary then secondary targets`; `R-006 an unrecognized target rejects the whole line and asks again`; `tests/geo.test.js`: `R-006 arcs start and end on their projected cities`; `tests/tracks.test.js`: `R-006 accepted targets launch missile, bomber, and retaliation tracks`; `tests/tracks.test.js`: `R-006 tracks advance with each tick and stop at their destination` | pass |
| R-007 | must | `tests/escalation.test.js`: `R-007 DEFCON steps down at each quarter of the flight`; `R-007 the 10-second countdown expires into a launch`; `R-007 a launched run accepts only system commands` | pass |
| R-008 | must | `tests/tictactoe.test.js`: `R-008 the exhaustive search resolves every opening to a draw`; `tests/climax.test.js`: `R-008 zero players at DEFCON 2 or 1 ends in no winner and DEFCON 5`; `R-008 the climax is not offered above DEFCON 2` | pass |
| R-009 | must | `tests/cues.test.js`: `R-009 dialing and connecting emit their sound cues`; `R-009 MUTE toggles the sound setting` (browser Web Audio manually verified in L-031) | pass |
| R-010 | must | `tests/reboot.test.js`: `R-010 BAUD changes the rate only to an allowed value`; `R-010 REBOOT restores the boot state and keeps player settings` (browser teletype pacing and Esc flush manually verified in L-029) | pass |
| R-011 | should | Not required in automated T1 suite (`SPEC.md` constraint line 123 restricts `node --test` to Must R-001–R-010); manually verified in browser (`L-043`: `DEBUG` toggles drawer) | pass (manual, T1 Should) |
| D-013 (constraint) | given | `tests/size.test.js`: `D-013 shipped HTML, CSS, and JS stay within 130 KB` | pass |

## Trim results

| Finding | Result | Commit / Reason |
| --- | --- | --- |
| T-001 | applied | `193afe0` (`L-048`) |
| TT-001 | applied | `0724075` (`L-049`) |
| TT-002 | applied | `de2f819` (`L-050`) |
| TT-003 | applied | `a6bb1f0` (`L-051`) |
| TT-004 | applied | `a9bae43` (`L-052`) |
| TT-005 | applied | `c4f3990` (`L-053`) |
| TC-001 | applied | `8a133f2` (`L-054`) |
| TC-002 | applied | `7550ea8` (`L-055`) |

## Not touched, and why

- **Unapplied findings**: None (8 of 8 findings in `docs/trim/TRIM-REPORT.md` were applied).
- **UNKNOWN items**: None.
- **Evidenced behaviors retained without SPEC promotion**:
  - Welcome message on page load and `REBOOT` (`core/engine.js:7-9, 69`, `shell/main.js:50`, `shell/audio.js:44`) — kept per active user-instructed `CHANGE` entry `L-045`.
  - Live clock and non-zero cancellation at `NUMBER OF PLAYERS:` (`core/wopr.js:100-105, 212`) — kept per active user-answered `DECISION` entry `L-038`.
  - `LOOK AT` verb synonym (`core/world.js:4`) and space-separated `TIC TAC TOE` (`core/wopr.js:103`) — kept per active user-instructed `CHANGE` entries `L-046` and `L-041`.

## Open items

- **Open PROPOSAL entries**: None (all three proposals `L-016`, `L-021`, `L-034` were accepted and built in `L-045`, `L-046`, `L-047`, though their proposal entries lacked user-instruction citations in `Evidence` per L9).
- **Promotion candidates** (for a future SPEC update if desired): boot/reboot welcome message (`L-045`), live-clock / non-zero cancellation at `NUMBER OF PLAYERS:` (`L-038`), and input phrasing refinements (`L-041`, `L-046`).
- **Doc drift**: `SPEC.md` R-011 Criterion 1 mentions "state transitions" and Criterion 2 mentions streaming counts/heuristics while `snapshot()` (matching DC-04 and D-012) displays current state and post-search counts.
- **Unanswered questions**: None.

## Gate report

<gate_report stage="close_out" date="2026-12-07">
  <check n="1" result="pass">node --test passes at HEAD af21c5a: 25 passed, 0 failed, 0 skipped (382.9 ms).</check>
  <check n="2" result="pass">All 10 Must requirements (R-001 to R-010) and D-013 pass in node --test; Should requirement R-011 verified manually in L-043.</check>
  <check n="3" result="pass">Baseline and final measures used the same node --test, --experimental-test-coverage, and line/byte counting commands.</check>
  <check n="4" result="pass">All 8 findings (T-001, TT-001 to TT-005, TC-001 to TC-002) have applied results and CHANGE entries L-048 to L-055.</check>
  <check n="5" result="pass">No unapplied findings remain; evidenced behaviors kept are listed under Not touched, and why.</check>
  <check n="6" result="pass">Past log entries L-001 to L-055 were not edited; only new entries L-048 to L-056 were appended.</check>
  <check n="7" result="pass">README.md created at Websites/war_games/README.md strictly from HEAD and SPEC.md with no non_goals or later items.</check>
  <summary>Closed out JOSHUA-83 at SPEC v0.4 (Tier T1) with all 8 trim findings applied (1 code simplification, 5 test trim/rewrite findings, 2 clarity fixes), reducing test lines from 370 to 296 (-74 lines; test ratio 27.5% of all source and 31.2% of JS-only source) while keeping all 25 Must acceptance tests green (97.01% core line coverage, 42,856 shipped bytes). Created README.md and docs/CLOSE-OUT.md and appended CLOSE entry L-056. Minor SPEC promotion candidates (welcome message, climax prompt edge rules) and R-011 phrasing drift remain documented as open items.</summary>
</gate_report>
