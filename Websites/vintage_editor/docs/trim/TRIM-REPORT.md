# Trim Review Report: Retro Notepad

Repo HEAD: cee099afd30bc5cf7bc461d06ca88d2ad7f38aca
Scope: full
Tier: T1 (SPEC.md and AGENTS.md)
SPEC version: 0.3
Log: present (docs/ENGINEERING_LOG.md, L-001 to L-020)
Lines: source 2193, tests 108, ratio 4.9%

## 1. Summary

- Documents found and used: `SPEC.md` (v0.3), `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, `AGENTS.md`, `docs/CHECKS.md`, `docs/skins/fonts.md`, `package.json`, git history (`cee099a`). Not present: `README.md`, ADRs, `CHANGELOG`, issue/TODO files, earlier `docs/trim/` reports. Skipped archived non-authoritative files (`docs/KICKOFF/BRAINSTORM.md`, `docs/KICKOFF/SPEC.draft.md`) per `AGENTS.md`.
- Static analysis tools (TR2): `knip`, `ts-prune`, `depcheck`, and `vulture` are not installed; PowerShell `Select-String` grep across all source and test files was used as evidence.
- Tier used: T1 (from `SPEC.md` and `AGENTS.md`).
- Classifications:
  - REQUIRED: 42 source files (core modules, 4 command modules, 11 skin folders + registry, `index.html`, `manifest.webmanifest`, `sw.js`, `css/base.css`, `css/print.css`) and 7 tests (all ACCEPTANCE, covering Must items only).
  - EVIDENCED: 1 (`L-018` fallback font `PxPlus IBM BIOS` for `zx81`, `trs80coco`, `adam`).
  - SUSPECT: 7 code findings (`T-001` to `T-007`), 0 test findings.
  - CLARITY (on REQUIRED code): 7 clarity findings (`TC-001` to `TC-007`).
  - UNKNOWN: 0.
- Estimated lines removable: 40 lines across `T-001` to `T-007`.

## 2. Code findings

### T-001 Unused `onChange` listener mechanism in `js/document.js`

Location: js/document.js:10,12-16,33,43,48-51,63,66-69,71
What: `createDocument()` maintains a `listeners` Set, `notify()`, and an exported `onChange(fn)` method that nothing ever calls.
Rule: B7 (and B1: SPEC open_questions notes displaying file name/unsaved state was not asked for)
Why suspect: `Select-String` for `onChange` across `js/` and `tests/` returns only `js/document.js:66,71` (definition/export) and `skins.onChange` in `js/skins.js` and `js/main.js`; zero callers invoke `doc.onChange`.
Created by: L-016 (commit cee099a)
Blast radius: None (`doc.onChange` has 0 callers and 0 tests).
Risk: Low: zero callers; `markDirty()` simplifies to `revision += 1; state.dirty = true;`.
Action: delete
If wrongly removed: None (no active R-ID subscribes to document state changes).
Orphan tests: none
Lines: 16

### T-002 Precaching unreferenced font license and README files in `sw.js`

Location: sw.js:53,56,58,60,61,63,65,67,69
What: `sw.js` precaches nine `.txt`/`.md` license and README files under `fonts/` that the running app never fetches.
Rule: B1
Why suspect: R-048 requires every command, skin, font, and sound to work offline; no code in `index.html`, `css/`, `js/`, or `skins/` fetches any `.txt` or `.md` file under `fonts/`. They were listed only because `tests/sw-files.test.js` walks all files in `fonts/` without filtering by font extension.
Created by: L-020 (commit cee099a)
Blast radius: `sw.js` (`FILES` array) and `tests/sw-files.test.js` (update `collectAssets` to skip non-font `.txt`/`.md` files in `fonts/`); bump `VERSION` in `sw.js` per D-007.
Risk: Low: the browser never requests font license files at runtime.
Action: delete
If wrongly removed: None (R-048 offline fonts remain cached via `.ttf`/`.otf` entries).
Orphan tests: none
Lines: 9

### T-003 Unused `title` parameter and dead branch in `js/dialogs.js`

Location: js/dialogs.js:1,4-8
What: Private `showModalDialog` accepts a `title` option and builds a `<strong>` heading when truthy, but none of `confirm`, `alert`, or `prompt` passes `title`.
Rule: B5, B7
Why suspect: `Select-String` for `title` across `js/` matches only `js/dialogs.js:1,4,6`; `showModalDialog` is not exported and all three callers (`confirm`, `alert`, `prompt`) omit `title`.
Created by: L-016 (commit cee099a)
Blast radius: None (private function inside `js/dialogs.js`).
Risk: Low: unreachable branch with no callers.
Action: delete
If wrongly removed: None (no active R-ID asks for modal titles).
Orphan tests: none
Lines: 6

### T-004 Dead `lineCache` in `js/caret.js`

Location: js/caret.js:21,30,40-46
What: `locate()` unconditionally calls `syncStyle()`, which sets `lineCache = null`, so the `lineCache` hit branch is unreachable dead code.
Rule: B7 (dead branch) and B1 (non-functional caching with no stated speed target)
Why suspect: `Select-String` for `lineCache` in `js/caret.js` shows `lineCache = null` in `syncStyle()` (line 30) and `syncStyle()` called at the start of `locate()` (line 34) before `if (!lineCache || ...)` (line 40); the cache never hits.
Created by: L-016 (commit cee099a)
Blast radius: Internal to `createCaretLocator` in `js/caret.js`; callers (`js/find.js`, `js/commands/search.js`, `js/cursor.js`) use only `locate()` and `reveal()`.
Risk: Low: removing `lineCache` and computing `lineTop` directly preserves exact current behavior.
Action: simplify
If wrongly removed: R-017, R-023, R-034 (only if `lineTop` calculation were altered; direct computation is behaviorally identical).
Orphan tests: none
Lines: 5

### T-005 Unused `id` property on command objects

Location: js/commands/file.js:109-113, js/commands/edit.js:66-72,81, js/commands/search.js:21-24, js/commands/view.js:13,23,32
What: Every command object returned by `js/commands/*.js` defines an `id` property that no module reads.
Rule: B7
Why suspect: `Select-String` for `\.id\b` across `js/` returns only DOM element `id` assignments (`boot.js`, `cursor.js`, `find.js`) and `skin.id` (`boot.js`, `skins.js`, `commands/view.js`); zero references read `cmd.id`.
Created by: L-016, L-017 (commit cee099a)
Blast radius: `js/commands/file.js`, `js/commands/edit.js`, `js/commands/search.js`, `js/commands/view.js` (0 readers in `js/menu.js`, `js/main.js`, or `tests/`).
Risk: Low: property is never read.
Action: delete
If wrongly removed: None (R-026 and R-027 dispatch via `cmd.menu`, `cmd.label`, `cmd.shortcut`, `cmd.checked`, `cmd.run`).
Orphan tests: none
Lines: 4

### T-006 Duplicate line-ending normalization in `js/commands/edit.js`

Location: js/commands/edit.js:44
What: `runPaste()` repeats `clip.replace(/\r\n|\r/g, '\n')` inline instead of calling `toEditorText` from `js/text.js`.
Rule: B1 (duplicate utilities)
Why suspect: `Select-String` for `toEditorText` shows `js/text.js:21` already exports `toEditorText(text)` with the identical regex (and `PLAN.md` Step 2.5 specifies passing clipboard text through `toEditorText`), while `js/commands/edit.js:44` duplicates it inline.
Created by: L-016 (commit cee099a)
Blast radius: `runPaste()` in `js/commands/edit.js`.
Risk: Low: delegates to the identical, tested helper `toEditorText`.
Action: simplify
If wrongly removed: R-014 (Paste line-ending normalization).
Orphan tests: none
Lines: 0

### T-007 Unused `count` field returned by `replaceSpan()` in `js/text.js`

Location: js/text.js:65
What: `replaceSpan()` returns a `count` property that no production caller reads.
Rule: B7
Why suspect: `Select-String` for `count\b` across `js/` matches only `js/text.js:65`; its sole caller `js/find.js:96-102` reads only `span.start`, `span.end`, and `span.text`. `tests/text.test.js:36` asserts `count`, which under TR3 is not evidence of a requirement (R-021 does not display a match count).
Created by: L-016 (commit cee099a)
Blast radius: `js/text.js:65` and `tests/text.test.js:36` (update expected object).
Risk: Low: no production code reads `count`.
Action: simplify
If wrongly removed: None (R-021 does not require a replacement count).
Orphan tests: none
Lines: 0

## 3. Promotion candidates

None. All shipped features trace to active R-IDs (`R-001` to `R-057`) or `L-018` (active DEVIATION within `SPEC.md`).

## 4. Doc drift

- `README.md`: not yet present at project root (expected to be generated at T1 close-out).
- `docs/skins/fonts.md`: still says `Status: Drafted for SP-003. Font files are not downloaded until S-003 and S-004.`, still says `verify LICENSE in zip before S-003/S-004`, still lists `none found` for `zx81`, `trs80coco`, and `adam` without noting the `L-018` `PxPlus IBM BIOS` fallback, and lists `TopazDouble` (MIT) for Amiga whereas `fonts/amiga-topaz/` ships `Topaz_a500_v1.0.ttf` from `rewtnull/amigafonts` (GPL-FE).
- `docs/KICKOFF/PLAN.md` (lines 16, 267) and `AGENTS.md` (line 22): still mark `S-005` as `(held)` even though all S-005 steps are ticked and `L-020` closed S-005.
- `SPEC.md` (lines 572-579): `open_questions` still lists four `blocks="design"` questions resolved during Design and S-001/S-005.
- `docs/KICKOFF/PLAN.md` Step 2.5: states Paste passes text through `toEditorText`, whereas `js/commands/edit.js:44` inlines the regex (see `T-006`).

## 5. Test findings

None. All 7 tests across `tests/limits.test.js` (28 lines), `tests/sw-files.test.js` (34 lines), and `tests/text.test.js` (46 lines) are classified `ACCEPTANCE`:
- Total test lines: 108 vs 2193 source lines (4.9%, well under the 35% B12 cap).
- Tier T1 check: every test verifies an active Must requirement or SPEC constraint through observable behavior (`R-004` line-limit constraint, `R-005`, `R-009`, `R-017`, `R-019`, `R-021`, `R-023`, `R-048`). None tests Should items (`R-027`, `R-049`–`R-057`) or internal implementation details (B10/B11 clean).

## 6. Clarity findings

### TC-001 Nested ternary in `js/menu.js`

Location: js/menu.js:76
Rule: CL6
What: `cmd.checked ? (cmd.checked() ? '✓' : '') : ''` uses a nested ternary where optional chaining `cmd.checked?.() ? '✓' : ''` reads directly.
Serves: R-025, R-028, R-044
Action: rewrite plainly
Risk: Low: single-expression equivalence.
Lines: 1

### TC-002 Meaningless `Manager` suffix in `createSkinManager`

Location: js/skins.js:12, js/main.js:7,26
Rule: CL1
What: `createSkinManager` uses the banned generic word `Manager`, breaking the naming convention of `createEditor`, `createDocument`, `createStorage`, `createCursor`, and `createSound`.
Serves: R-028, R-031, R-032
Action: rename
Risk: Low: two references in `js/main.js`.
Lines: 3

### TC-003 Clipboard guard and error alert duplicated in three places

Location: js/commands/edit.js:9-18,26-34,38-49
Rule: CL5
What: `runCut`, `runCopy`, and `runPaste` each repeat the same `navigator.clipboard` capability check, `try/catch`, and `dialogs.alert(CLIPBOARD_MSG)` fallback.
Serves: R-012, R-013, R-014
Action: deduplicate
Risk: Low: extract a small local `withClipboard(method, fn)` helper inside `js/commands/edit.js`.
Lines: 15

### TC-004 `createMenubar` exceeds 40 lines

Location: js/menu.js:3-99
Rule: CL3
What: `createMenubar` is 97 lines long with two large inline DOM-construction loops for menu groups and menu items.
Serves: R-026, R-027
Action: split
Risk: Low: extract `buildGroup` and `buildItem` helpers inside `js/menu.js`.
Lines: 20

### TC-005 `showModalDialog` exceeds 40 lines

Location: js/dialogs.js:1-70
Rule: CL3
What: `showModalDialog` is 70 lines (64 even after `T-003`), mixing DOM construction, button wiring, and modal lifecycle in one function.
Serves: R-001, R-003, R-005, R-008, R-023
Action: split
Risk: Low: private to `js/dialogs.js`; extract DOM-building helper.
Lines: 20

### TC-006 `showBoot` exceeds 40 lines

Location: js/boot.js:1-65
Rule: CL3
What: `showBoot` is 65 lines, combining overlay/image DOM creation, reduced-motion vs timed line scheduling, and skip/cleanup handlers.
Serves: R-037, R-038, R-039, R-040, R-042
Action: split
Risk: Low: single module; extract overlay creation or line scheduling into a local helper.
Lines: 18

### TC-007 `init` exceeds 40 lines

Location: js/main.js:86-136
Rule: CL3
What: `init` is 51 lines, combining skin loading, command/menubar wiring, boot sequencing, recovery dialog handling, and service worker registration.
Serves: R-003, R-026, R-031, R-037, R-048
Action: split
Risk: Low: extract `offerRecovery()` helper inside `js/main.js`.
Lines: 20

## 7. Log entries that failed TR4 and SPECULATIVE decisions

- SPECULATIVE decisions: none (`D-001` to `D-008` are all `ACTUAL` and trace to active R-IDs).
- Log entries (`L-001` to `L-020`): all 20 are `active` with `Basis: ACTUAL` and check out. Note on `L-012` (SP-001) and `L-013` (SP-002): their cited spike files (`spikes/sp-001/index.html`, `spikes/sp-002/index.html`) no longer exist on disk because `PLAN.md` Steps 2.5 and 3.4 explicitly directed deleting those throwaway spikes after implementation; both entries also cite dated user pass reports (`2026-12-06`), and the resulting code traces directly to active R-IDs (`R-011`, `R-017`, `R-022`, `R-023`, `R-034`).

## 8. UNKNOWN items

None.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-06">
  <check n="1" result="pass">Every T and TC finding includes all required fields and names a B1-B12, tier, or CL1-CL6 rule.</check>
  <check n="2" result="pass">All 7 SUSPECT findings cite Select-String grep results and SPEC/PLAN checks; missing static tools (knip, ts-prune, depcheck, vulture) are noted.</check>
  <check n="3" result="pass">No unit was marked REQUIRED solely from tests or code existence; replaceSpan().count is flagged as T-007 despite its test assertion.</check>
  <check n="4" result="pass">0 ORPHAN tests; every code finding explicitly lists Orphan tests: none.</check>
  <check n="5" result="pass">Test ratio is 4.9% (108/2193, under 35% cap), all 7 tests cover T1 Must items only, and 0 ACCEPTANCE tests are flagged.</check>
  <check n="6" result="pass">git status shows only docs/trim/TRIM-REPORT.md created; no source, test, or build files touched.</check>
  <summary>Reviewed websites/vintage_editor at HEAD cee099a (SPEC 0.3, T1, 2193 source lines, 108 test lines, 4.9% ratio). Found 7 low-risk SUSPECT code findings (~40 lines removable: unused doc.onChange, 9 font license files precached in sw.js, unused dialog title param, dead caret lineCache, unused command ids, duplicate paste EOL regex, unused replaceSpan count), 0 test findings, 7 clarity findings (CL1/CL3/CL5/CL6), 5 doc-drift notes, and 0 UNKNOWN items.</summary>
</gate_report>
