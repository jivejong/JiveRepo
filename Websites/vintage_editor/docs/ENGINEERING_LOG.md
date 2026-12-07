# Engineering log: Retro Notepad

Opened: 2026-12-06
SPEC version: 0.3
Lock: tier T1; situation greenfield; style minimalist_surgeon
Standard: engineering-log-standard 1.1

## L-001 A skin is data

Date: 2026-12-06
Stage: design
Type: DECISION
What: Each skin is a folder holding a stylesheet and a data file, listed once in a registry (D-001).
Why: Adding a skin must not change editor code.
Basis: ACTUAL
Evidence: SPEC constraint on adding skins; R-028 to R-030, R-049 to R-057; user accepted D-001 on 2026-12-06.
Traces: D-001, R-028, R-029, R-030
Status: active

## L-002 Edits use the browser's own undo

Date: 2026-12-06
Stage: design
Type: DECISION
What: Programmatic changes go through the browser's text-insertion command so Undo stays native (D-002). SP-001 must confirm it.
Why: Replacements must be undoable without a custom history.
Basis: ACTUAL
Evidence: R-011, R-022; user accepted D-002 on 2026-12-06.
Traces: D-002, SP-001, R-011, R-022
Status: active

## L-003 One caret locator with a drawn cursor

Date: 2026-12-06
Stage: design
Type: DECISION
What: A hidden text mirror locates the insertion point for the machine cursor and for scrolling into view (D-003). SP-002 must confirm it.
Why: Textarea caret styling cannot draw machine cursors, and Find and Go To need the same position.
Basis: ACTUAL
Evidence: R-017, R-023, R-034; user accepted D-003 on 2026-12-06.
Traces: D-003, SP-002, R-017, R-023, R-034
Status: active

## L-004 File access follows browser capability

Date: 2026-12-06
Stage: design
Type: DECISION
What: Write-back file pickers where present, otherwise a file input and a download (D-004).
Why: One code path serves every target without naming browsers.
Basis: ACTUAL
Evidence: R-005 to R-009; user accepted D-004 on 2026-12-06.
Traces: D-004, R-005, R-006, R-007, R-008
Status: active

## L-005 Recovery and preferences in localStorage

Date: 2026-12-06
Stage: design
Type: DECISION
What: The recovery copy and preferences are kept in localStorage under prefixed keys (D-005).
Why: A 1 MB document fits, and no requirement needs asynchronous storage.
Basis: ACTUAL
Evidence: R-003, R-032, R-045; user accepted D-005 on 2026-12-06.
Traces: D-005, R-003, R-032, R-045
Status: active

## L-006 In-page dialogs

Date: 2026-12-06
Stage: design
Type: DECISION
What: Confirmations, prompts and find/replace use in-page dialogs (D-006).
Why: A file chooser must still open after a confirmation, and Find needs a match-case control.
Basis: ACTUAL
Evidence: R-001, R-005, R-019; user accepted D-006 on 2026-12-06.
Traces: D-006, R-001, R-005, R-019
Status: active

## L-007 Hand-written service worker

Date: 2026-12-06
Stage: design
Type: DECISION
What: The app is cached by a hand-written service worker, and a new version takes over on the next launch (D-007).
Why: Offline use is required and libraries are forbidden.
Basis: ACTUAL
Evidence: R-047, R-048; user chose next-launch updates and accepted D-007 on 2026-12-06.
Traces: D-007, R-047, R-048
Status: active

## L-008 The folder is published as it is, by hand

Date: 2026-12-06
Stage: design
Type: DECISION
What: GitHub Pages serves the folder from its own repository with relative addresses, and the user mirrors it manually with no workflow (D-008).
Why: Install and offline use must work under a sub-path, and the user is avoiding workflows.
Basis: ACTUAL
Evidence: SPEC hosting and publishing constraints; user instruction of 2026-12-06.
Traces: D-008, R-047, R-048
Status: active

## L-009 SPEC 0.2 adds chosen constraints

Date: 2026-12-06
Stage: design
Type: PLAN_CHANGE
What: SPEC moved from 0.1 to 0.2, adding constraints for storage, file access, offline updates and manual publishing.
Why: The design stage records chosen technology as constraints.
Basis: ACTUAL
Evidence: SPEC.md change_log entry 0.2.
Traces: D-004, D-005, D-007, D-008
Status: active

## L-010 Plan cut from 30 slices to 5

Date: 2026-12-06
Stage: design
Type: PLAN_CHANGE
What: The plan was re-sliced into five multi-session slices with ticked steps, which waives the one-session slice limit.
Why: The user judged 30 slices too many for this project.
Basis: ACTUAL
Evidence: User instruction of 2026-12-06; PLAN.md gate report check 6.
Traces: S-001, S-002, S-003, S-004, S-005
Status: active

## L-011 Offline and publishing held to the end

Date: 2026-12-06
Stage: design
Type: PLAN_CHANGE
What: Offline, install and publishing moved to a held last slice, and SPEC moved from 0.2 to 0.3 to change the build order.
Why: The user chose to defer them.
Basis: ACTUAL
Evidence: User instruction of 2026-12-06; SPEC.md change_log entry 0.3.
Traces: S-005, R-047, R-048
Status: active


## L-012 SP-001 native undo spike passed

Date: 2026-12-06
Stage: build
Type: SPIKE
What: Confirmed document.execCommand insertText, delete, and undo preserve native undo across all four targets (D-002).
Why: R-011 and R-022 require menu-driven edits and Replace All to be undoable via native undo.
Basis: ACTUAL
Evidence: spikes/sp-001/index.html; user reported pass on 2026-12-06.
Traces: SP-001, D-002, R-011, R-022
Status: active

## L-013 SP-002 caret locator spike passed

Date: 2026-12-06
Stage: build
Type: SPIKE
What: Confirmed hidden mirror caret locator aligns block cursor across wrap, uppercase, proportional font, tabs, and scroll on all four targets (D-003).
Why: R-017, R-023, and R-034 require accurate caret coordinates for cursor drawing and scrolling.
Basis: ACTUAL
Evidence: spikes/sp-002/index.html; user reported pass on 2026-12-06.
Traces: SP-002, D-003, R-017, R-023, R-034
Status: active

## L-014 SP-003 font redistribution table completed

Date: 2026-12-06
Stage: build
Type: SPIKE
What: Recorded redistributable fonts for 8 machines and "none found" for Sinclair ZX81, TRS-80 Color Computer, and Coleco Adam.
Why: SPEC requires every bundled font to have a license allowing redistribution in a public repository.
Basis: ACTUAL
Evidence: docs/skins/fonts.md; user reported pass on 2026-12-06.
Traces: SP-003, D-001, R-029, R-030, R-049 to R-057
Status: active

## L-015 S-001 Spikes completed

Date: 2026-12-06
Stage: build
Type: SLICE
What: Completed SP-001, SP-002, and SP-003 spikes and recorded all results in DESIGN.md and PLAN.md.
Why: S-001 unblocks S-002, S-003, and S-004.
Basis: ACTUAL
Evidence: L-012, L-013, L-014; user reported spikes pass on 2026-12-06.
Traces: S-001, SP-001, SP-002, SP-003
Status: active


## L-016 S-002 Unskinned editor completed

Date: 2026-12-06
Stage: build
Type: SLICE
What: Built the unskinned plain-text editor covering file I/O, recovery copy, edit commands, find/replace, go to, time/date, word wrap, print, and shortcuts.
Why: Implements core editor functionality (R-001 to R-027) before adding the skin system in S-003.
Basis: ACTUAL
Evidence: node --test passed (6/6 tests); user reported step checks 2.1-2.8 pass on 2026-12-06.
Traces: S-002, R-001 to R-027
Status: active


## L-017 S-003 Skin system with IBM 5150 and C64 completed

Date: 2026-12-06
Stage: build
Type: SLICE
What: Built the data-driven skin system, IBM 5150 and C64 skins with local fonts, machine cursor overlay, boot screens, and Web Audio key clicks with mute.
Why: Implements R-028 to R-046 and the skin and mute commands of R-026.
Basis: ACTUAL
Evidence: node --test passed (6/6 tests); user approved sheets and confirmed skins on 2026-12-06.
Traces: S-003, D-001, D-003, R-026, R-028 to R-046
Status: active


## L-018 Fallback font for ZX81, TRS-80 CoCo, and Coleco Adam

Date: 2026-12-06
Stage: build
Type: DEVIATION
What: Used PxPlus IBM BIOS (CC BY-SA 4.0) for zx81, trs80coco, and adam because SP-003 found no standalone redistributable fonts for those three machines.
Why: User selected Option A on 2026-12-06 so all nine skins could be built with redistributable fonts.
Basis: ACTUAL
Evidence: User instruction "Option A" on 2026-12-06; docs/skins/fonts.md.
Traces: S-004, R-053, R-054, R-055
Status: active

## L-019 S-004 The other nine skins completed

Date: 2026-12-06
Stage: build
Type: SLICE
What: Added the nine remaining skins (vic20, amiga, apple2e, atari400, zx81, trs80coco, adam, bbcmicro, mac1984) and their redistributable fonts with zero changes under js/ or css/.
Why: Completes all eleven skins (R-049 to R-057) without touching editor code (D-001).
Basis: ACTUAL
Evidence: node --test passed (6/6 tests); user approved sheets and reported "all pass" on 2026-12-06.
Traces: S-004, D-001, R-049 to R-057
Status: active


## L-020 S-005 Offline, install, and publish completed

Date: 2026-12-06
Stage: build
Type: SLICE
What: Added the hand-written service worker, web app manifest, PNG icons, and .nojekyll; published and verified all requirements across all four targets.
Why: Completes R-047 and R-048 and finishes all planned slices in PLAN.md.
Basis: ACTUAL
Evidence: node --test passed (7/7 tests); docs/CHECKS.md has no fail; user reported "all pass" on 2026-12-06.
Traces: S-005, D-007, D-008, R-047, R-048
Status: active


## L-021 Close-out at SPEC 0.3

Date: 2026-12-06
Stage: close
Type: CLOSE
What: Closed out Retro Notepad at SPEC version 0.3; findings were waived at review close-out (0 applied of 14 reported in TRIM-REPORT.md).
Why: User issued CLOSE OUT after reviewing docs/trim/TRIM-REPORT.md.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md, docs/trim/TRIM-REPORT.md, node --test passed (7/7 tests, 157.7 ms), and user CLOSE OUT instruction on 2026-12-06.
Traces: L-020
Status: active
