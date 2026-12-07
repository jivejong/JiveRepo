# Close-out: Retro Notepad

Date: 2026-12-06
SPEC version: 0.3
Tier: T1

## Final measures

| Measure | Value at HEAD (`cee099a`) |
| --- | --- |
| Tests passed | 7 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Test runtime | 157.7 ms (`node --test`) |
| Coverage | N/A (no coverage tool installed; constraint forbids installed test packages) |
| Source lines | 2,193 |
| Test lines | 108 |
| Test-to-implementation ratio | 4.9% |
| File count | 48 source files, 3 test files (51 total) |
| Dependency count | 0 |

## Requirement coverage

Browser-only acceptance criteria are verified manually across all four target browsers in `docs/CHECKS.md` per `AGENTS.md`; pure logic, asset completeness, and file line limits are additionally verified by `node --test`.

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-002 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-003 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-004 | must | `tests/limits.test.js` (`R-004 constraint: no source file exceeds 300 lines`) + `docs/CHECKS.md` (4 targets) | pass |
| R-005 | must | `tests/text.test.js` (`R-005 decodeUtf8 accepts UTF-8 and rejects invalid or NUL bytes`) + `docs/CHECKS.md` (4 targets) | pass |
| R-006 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-007 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-008 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-009 | must | `tests/text.test.js` (`R-009 line endings preserve first detected style`) + `docs/CHECKS.md` (4 targets) | pass |
| R-010 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-011 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-012 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-013 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-014 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-015 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-016 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-017 | must | `tests/text.test.js` (`R-017 R-019 findNext wraps and respects matchCase`) + `docs/CHECKS.md` (4 targets) | pass |
| R-018 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-019 | must | `tests/text.test.js` (`R-017 R-019 findNext wraps and respects matchCase`) + `docs/CHECKS.md` (4 targets) | pass |
| R-020 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-021 | must | `tests/text.test.js` (`R-021 replaceSpan spans first to last match and treats $ literally`) + `docs/CHECKS.md` (4 targets) | pass |
| R-022 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-023 | must | `tests/text.test.js` (`R-023 parseLineNumber and lineStart clamp and reject invalid input`) + `docs/CHECKS.md` (4 targets) | pass |
| R-024 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-025 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-026 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-027 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-028 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-029 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-030 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-031 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-032 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-033 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-034 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-035 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-036 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-037 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-038 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-039 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-040 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-041 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-042 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-043 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-044 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-045 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-046 | must | `docs/CHECKS.md` (4 targets) | pass |
| R-047 | must | `docs/CHECKS.md` (Chrome Win, Safari iPhone, Chrome Android; Firefox Win N/A per R-047) | pass |
| R-048 | must | `tests/sw-files.test.js` (`R-048 sw.js FILES includes every app asset, index.html, and manifest`) + `docs/CHECKS.md` (4 targets) | pass |
| R-049 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-050 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-051 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-052 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-053 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-054 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-055 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-056 | should | `docs/CHECKS.md` (4 targets) | pass |
| R-057 | should | `docs/CHECKS.md` (4 targets) | pass |

## Trim results

| Finding | Result | Note |
| --- | --- | --- |
| T-001 | declined | declined at review close-out |
| T-002 | declined | declined at review close-out |
| T-003 | declined | declined at review close-out |
| T-004 | declined | declined at review close-out |
| T-005 | declined | declined at review close-out |
| T-006 | declined | declined at review close-out |
| T-007 | declined | declined at review close-out |
| TC-001 | declined | declined at review close-out |
| TC-002 | declined | declined at review close-out |
| TC-003 | declined | declined at review close-out |
| TC-004 | declined | declined at review close-out |
| TC-005 | declined | declined at review close-out |
| TC-006 | declined | declined at review close-out |
| TC-007 | declined | declined at review close-out |

## Not touched, and why

- `T-001` (`js/document.js` unused `onChange`): declined at review close-out.
- `T-002` (`sw.js` precaching font license/README files): declined at review close-out.
- `T-003` (`js/dialogs.js` unused `title` parameter): declined at review close-out.
- `T-004` (`js/caret.js` dead `lineCache`): declined at review close-out.
- `T-005` (`js/commands/*.js` unused command `id`): declined at review close-out.
- `T-006` (`js/commands/edit.js` duplicate EOL regex): declined at review close-out.
- `T-007` (`js/text.js` unused `replaceSpan().count`): declined at review close-out.
- `TC-001` (`js/menu.js` nested ternary): declined at review close-out.
- `TC-002` (`js/skins.js` `createSkinManager` name): declined at review close-out.
- `TC-003` (`js/commands/edit.js` duplicated clipboard guard): declined at review close-out.
- `TC-004` (`js/menu.js` `createMenubar` length): declined at review close-out.
- `TC-005` (`js/dialogs.js` `showModalDialog` length): declined at review close-out.
- `TC-006` (`js/boot.js` `showBoot` length): declined at review close-out.
- `TC-007` (`js/main.js` `init` length): declined at review close-out.
- UNKNOWN items: none.
- Untraced code: none.

## Open items

- Open PROPOSAL entries: none.
- Promotion candidates: none.
- Doc drift (from `docs/trim/TRIM-REPORT.md` section 4):
  - `docs/skins/fonts.md` still shows SP-003 draft status, lists `none found` for `zx81`/`trs80coco`/`adam` without noting `L-018` (`PxPlus IBM BIOS`), and lists `TopazDouble` (MIT) for Amiga while `fonts/amiga-topaz/` ships `Topaz_a500_v1.0.ttf` (`rewtnull/amigafonts`, GPL-FE).
  - `docs/KICKOFF/PLAN.md` (lines 16, 267) and `AGENTS.md` (line 22) still label `S-005` as held after `L-020`.
  - `SPEC.md` `open_questions` still lists four resolved `blocks="design"` questions.
  - `docs/KICKOFF/PLAN.md` Step 2.5 references `toEditorText` for Paste whereas `js/commands/edit.js:44` inlines the regex (`T-006`).
- Unanswered questions: none.

## Gate report

<gate_report stage="close_out" date="2026-12-06">
  <check n="1" result="pass">node --test passed at HEAD cee099a (7/7 passed, 0 failed, 0 skipped, 157.7 ms).</check>
  <check n="2" result="pass">All 57 active R-IDs (47 must, 10 should) are verified via node --test and docs/CHECKS.md four-target checks.</check>
  <check n="3" result="pass">Final measures recorded at HEAD cee099a (no BASELINE.md present).</check>
  <check n="4" result="pass">All 14 findings (T-001 to T-007, TC-001 to TC-007) marked declined at review close-out; 0 applied so 0 CHANGE entries required.</check>
  <check n="5" result="pass">All 14 unapplied findings listed under Not touched, and why.</check>
  <check n="6" result="pass">Only L-021 appended to docs/ENGINEERING_LOG.md; no past entry edited.</check>
  <check n="7" result="pass">README.md generated at project root matching verified HEAD codebase and SPEC.md with no non_goals or later items.</check>
  <summary>Closed out Retro Notepad (SPEC 0.3, T1) at HEAD cee099a with 7/7 automated tests green and 57/57 requirements passing in docs/CHECKS.md. All 14 trim review findings (7 code, 7 clarity) were waived at review close-out. Created README.md and docs/CLOSE-OUT.md, and logged L-021. Only minor historical doc drift in kickoff/font docs remains open.</summary>
</gate_report>
