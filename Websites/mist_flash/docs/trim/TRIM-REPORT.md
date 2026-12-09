# Trim report: Who Killed Flash

Repo HEAD: 0660a9ca757a24b7b5cfbfccd9cd1435f37a01a3
Scope: full
Tier: T1 (SPEC.md)
SPEC version: 0.1
Log: present
Lines: source 3955 (JS, CSS, HTML), tests 0, ratio 0%

Paths are relative to `Websites/mist_flash/`. Line numbers are at Repo HEAD.

## 1. Summary

Used: SPEC.md, AGENTS.md, docs/KICKOFF/DESIGN.md, docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, git log, `Websites/README.md`. Not present: project README, ADRs, CHANGELOG, TODO files, tests, coverage report. vulture, knip, ts-prune and depcheck are not installed; evidence is from grep, a class and function-length script, and reading all source.

| Classification (23 source files) | Count | Files |
|---|---|---|
| REQUIRED | 21 | all others |
| EVIDENCED | 0 | |
| SUSPECT | 1 | js/scenes/room.js |
| UNKNOWN | 1 | js/regionsView.js |

- Code findings: 14 (T-001 to T-014), about 209 lines removable. Most are parts of REQUIRED files.
- Test findings: 0 (no tests exist).
- Clarity findings: 8 (TC-001 to TC-008).
- Dependencies: 0.
- Four places where the game or a document does not match its own claims (section 4, items 1 to 4, break SPEC criteria).

## 2. Code findings

### T-001 Stop handles on one-shot voices

Location: js/audio.js:59-67, 92-101, 206-214
What: The click, whoosh and tone voices each build a `stop()` handle that no caller keeps.
Rule: B7
Why suspect: grep `voice(` shows booth.js:75, 125 and 148 discard the return value; only `fan` (memo.js:110) and `loop` (booth.js:56) are kept.
Created by: ea50d4f
Blast radius: booth.js callers only; PLAN S-002 says `voice()` returns a handle, so log a DEVIATION.
Risk: Low: the removed methods never run.
Action: delete
If wrongly removed: none (R-023 and R-034 use the sounds, not the handles)
Orphan tests: none
Lines: 30

### T-002 Teardown writes and guards nothing can observe

Location: js/scenes/intro.js:63, 65, 91, 93-97; foyer.js:39, 72; vault.js:28, 35, 53-56; booth.js:38, 50, 58, 241, 248; memo.js:133, 169, 227, 231; server.js:128, 147, 156, 261, 263-265; board.js:66-68; gallery.js:390, 393; projection.js:313-316
What: Timer and frame handles are reset to 0 and never read, and `leave()` guards against running before `enter()`.
Rule: B4, B7
Why suspect: router.js:19-22 calls `leave()` only on a scene it has entered; grep shows the only handle read as a value is memo `deadTimer`.
Created by: ea50d4f, 027fa14
Blast radius: every scene `leave()`. Keep each `clearTimeout`, `cancelAnimationFrame`, `unsubscribe` and `stop` call, and `deadTimer = 0` at memo.js:119.
Risk: Low: no value is read after the write.
Action: delete
If wrongly removed: R-029, R-032, R-034 (if a cancel call went with it)
Orphan tests: none
Lines: 30

### T-003 `data-*` attributes nothing reads

Location: js/hud.js:7-8, 77; js/scenes/board.js:12-14, 48, 57; booth.js:67; foyer.js:59; gallery.js:57, 68, 139, 237, 254; memo.js:68, 89, 178; projection.js:191; server.js:71; vault.js:20; verdict.js:15; js/stage.js:20
What: `data-region`, `-frame`, `-earned`, `-suspect`, `-alias`, `-pad`, `-tab`, `-view`, `-opt`, `-key` and `-patch` are set and never used.
Rule: B7
Why suspect: grep `dataset|[data-` finds reads only for `data-keep`, `data-color` and `data-era`.
Created by: 027fa14, ea50d4f
Blast radius: none in the repo. The uncommitted verify scripts may select on them (see U-3).
Risk: Low: no CSS or JS depends on them.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 23

### T-004 Unreachable fallback in the region viewer

Location: js/regionsView.js:62-74; style.css:95-102
What: The module handles being loaded without `?regions`, which cannot happen.
Rule: B4, B7
Why suspect: its only importer is main.js:22, inside `has('regions')`.
Created by: 027fa14
Blast radius: replace lines 62-74 with one `mountRegionsView` call; `.regions-hint` goes. Absorbed by U-1 if the viewer is removed.
Risk: Low: dead branch.
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 20

### T-005 `[hidden]` rules that repeat the browser default

Location: style.css:135-137, 632-634, 1052-1054, 1214-1216, 1246-1248
What: `.hud-hint`, `.memo-start`, `.gallery-fps`, `.board-stamp` and `.foyer-notice` set `display: none` on `[hidden]` although no rule gives them a `display` value.
Rule: B7
Why suspect: reading those five class rules finds no `display` for the browser default to override.
Created by: ea50d4f
Blast radius: style.css only. Keep the other `[hidden]` rules.
Risk: Low: the browser already hides these elements.
Action: delete
If wrongly removed: R-008, R-009, R-031 (an element could stay visible)
Orphan tests: none
Lines: 20

### T-006 Second set of navigation buttons on the Home tab

Location: js/scenes/gallery.js:65, 75-86, 366; style.css:1141-1144
What: "Enter Lab" and "Open Options" duplicate the Lab and Options buttons in the menu above them.
Rule: B1
Why suspect: grep `Enter Lab|Open Options` over all documents finds nothing; PLAN S-010 names one menu: Home, Lab, Options.
Created by: ea50d4f
Blast radius: `buildHomePanel` loses its `onTab` parameter.
Risk: Low: the menu still reaches every tab, and R-033 hover and spring behaviour stays on it.
Action: delete
If wrongly removed: R-033
Orphan tests: none
Lines: 16

### T-007 Unused placeholder room

Location: js/scenes/room.js:1-14; js/main.js:9
What: The generic image-only room is imported and never called.
Rule: B7
Why suspect: grep `createRoom` finds only the definition and the import.
Created by: 027fa14 (dead since ea50d4f)
Blast radius: main.js import line.
Risk: Low: no call site.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 15

### T-008 Fallbacks for data that is always present

Location: js/scenes/board.js:37, 44, 52; vault.js:23; verdict.js:16; foyer.js:60; gallery.js:280, 328; js/stage.js:22, 24, 49-51; js/killswitch.js:5, 13-14, 17; js/hud.js:68
What: Code guards against missing regions, colours, labels, the SVG symbol and the background image, all of which are fixed in the repo.
Rule: B4; T1 (trust internal data)
Why suspect: regions.js defines every looked-up id, every patch has `bg`, every text patch has `fg`, every scene with patches appends `.stage-bg`, and index.html defines `#dead-plugin`.
Created by: ea50d4f, 027fa14
Blast radius: local to each line.
Risk: Low: the data is constant.
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 14

### T-009 Audio fallbacks and double-stop flags

Location: js/audio.js:5, 30, 33-34, 167, 170, 180-181, 193, 228-230, 246
What: A `webkitAudioContext` fallback, a default tone pitch, unknown-voice checks and `stopped` flags cover cases that cannot occur.
Rule: B1, B4
Why suspect: SPEC targets latest Chrome and Firefox; every tone call passes `hz`; callers drop each handle after one `stop()`; `unlock` is registered `once`.
Created by: ea50d4f
Blast radius: audio.js only. Keep the `!ctx` check at line 246: it is reachable (section 4, item 3).
Risk: Low: no reachable path changes.
Action: simplify
If wrongly removed: R-019, R-032, R-034 (if `!ctx` went too)
Orphan tests: none
Lines: 10

### T-010 Internal guards in the state mutators

Location: js/state.js:16-17, 24, 30-31, 37-38, 44, 51-52
What: Mutators check argument ranges, types and no-op changes, and `on()` takes an event name that is always `'change'`.
Rule: B4, B5; T1 (trust internal data)
Why suspect: grep of all call sites shows literal room names, literal keyframe numbers, boolean arguments that always flip the value, and only `on('change', ...)`.
Created by: 027fa14, ea50d4f
Blast radius: six `on` call sites if renamed to `onChange(fn)`; PLAN S-001 names `on('change', fn)`, so log a DEVIATION. Keep the already-earned check in `awardKeyframe` (D-003).
Risk: Low: internal callers only.
Action: simplify
If wrongly removed: R-016 (the already-earned check)
Orphan tests: none
Lines: 8

### T-011 Invalid `font` declarations

Location: style.css:1038, 1049, 1067, 1131, 1137, 1158, 1183
What: `font: 700 13px/1 inherit` is invalid CSS, so the browser discards each of these seven declarations.
Rule: B7
Why suspect: grep `font:.*inherit`; `inherit` cannot be one part of the `font` shorthand.
Created by: ea50d4f
Blast radius: gallery styling only.
Risk: Low: deleting changes nothing on screen. Applying the intended sizes instead is a fix, not a trim (section 4, item 5).
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 7

### T-012 Guards already enforced by hidden, disabled or removed controls

Location: js/scenes/memo.js:151, 207; server.js:127-128, 164, 169, 175, 180, 220, 245; booth.js:116, 134, 147, 228
What: Handlers and loops re-check states that the UI makes unreachable, and `simon.playing` duplicates `awaitingInput`.
Rule: B4
Why suspect: Start buttons are hidden or disabled while running, popups are removed when a run ends, nothing in a tick can stop a run before the reschedule check, and `playing` is true only while `awaitingInput` is false.
Created by: ea50d4f
Blast radius: Memo, Server Ward and Simon loops.
Risk: Medium: inside timed interactions, with no automated tests.
Action: delete
If wrongly removed: R-001, R-006, R-023, R-038
Orphan tests: none
Lines: 12

### T-013 Router and bootstrap guards

Location: js/router.js:1, 16, 18, 24; js/main.js:23, 57
What: `show()` re-checks keyframe 6 and known scene ids, `main.js` checks a static element, and an arrow function only forwards to `hud.setScene`.
Rule: B3, B4
Why suspect: the only `show('verdict')` is vault.js:36, after `awardKeyframe(6)`; every `show()` id is in the scene map; `#stage` is in index.html.
Created by: 027fa14, ea50d4f
Blast radius: router.js, main.js.
Risk: Low: one verdict caller.
Action: simplify
If wrongly removed: R-012 (if a second caller is added later)
Orphan tests: none
Lines: 4

### T-014 Exports nothing imports

Location: js/audio.js:225; js/scenes/projection.js:62; js/regionsView.js:35
What: `master`, `drawFrame` and `mountRegionsView` are exported and used only inside their own files.
Rule: B7
Why suspect: grep of the three names finds no import.
Created by: 027fa14, ea50d4f
Blast radius: none. PLAN S-002 lists `master` as an export, so log a DEVIATION.
Risk: Low: keyword removal.
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 0

## 3. Promotion candidates

Deliberate behaviour that SPEC.md does not state. Add through the requirements stage; do not delete.

1. Art-fix patches, 48 overlays (D-009, L-009).
2. Server Ward decoys "Install now" and "Remind me later" (DESIGN Assumptions, user choice 2026-12-08).
3. Memo Study: two hotspots need the plugin, "Plugin required.", and the link to the original letter (DESIGN Assumptions).
4. Projection Room: a wrong confirm counts as one fail and resets the scrubber (DESIGN Assumptions).
5. Hint wording, indictment summaries and the four Simon tones: answers to SPEC open_questions, recorded only in DESIGN and PLAN.

Not built, but PLAN's gate report says the user answered it: the after-verdict controls. SPEC.md still lists the question as open.

## 4. Doc drift

Found by reading the code. Nothing was run in a browser. These are not trim findings.

1. **R-012.** The verdict is delayed 1.5 s after the switch is flipped back (vault.js:34-37), and "← Foyer" works during the delay. Pressing it cancels the timer (vault.js:52): six keyframes, no verdict. Flipping the switch off and on again in the vault recovers it.
2. **R-022.** The flight timer adds the whole frame gap, while ship movement is capped at 0.05 s (gallery.js:207-221). Hiding the tab during a flight for 30 s awards the win without 30 s of flying.
3. **R-019, criterion 2.** Audio unlocks only on `pointerdown` (main.js:31). A player who selects "Skip Intro" with the keyboard hears nothing until they use the pointer.
4. **R-007, criterion 2.** SPEC says the closed-popup count returns to zero when the crash occurs. It resets on "Restart browser" (server.js:153-161), as PLAN S-007 specifies. The crash screen covers the old count.
5. PLAN S-010 asks for a pixel-style system font. The seven invalid declarations (T-011) mean the gallery type sizes are not applied and its buttons do not take the monospace face.
6. AGENTS.md and D-007 say every interactive element is a `<button>` or `<input>`. The letter link is an `<a>` (memo.js:74-79), as PLAN S-006 requires. It is never on screen while the switch is flipped.
7. `Websites/README.md` lines 51 and 79 say the game is in development and not every room is playable. All slices are built.

## 5. Test findings

None. The repository has no tests.

## 6. Clarity findings

### TC-001 Scene background built nine times

Location: js/scenes/foyer.js:44-48, memo.js:186-189, gallery.js:344-347, booth.js:214-217, projection.js:271-274, server.js:224-227, board.js:28-32, vault.js:11-14, verdict.js:6-10
Rule: CL5
What: Each scene repeats the same `img.stage-bg` setup.
Serves: R-026
Action: deduplicate
Risk: Low: identical blocks.
Lines: 40

### TC-002 Region lookup written eight times

Location: `regionById` in js/scenes/memo.js:21, server.js:13, booth.js:25, projection.js:21, gallery.js:23; inline in board.js:27, vault.js:16, verdict.js:12
Rule: CL5
What: One lookup by scene and id exists in three forms.
Serves: R-026, R-031
Action: deduplicate
Risk: Low: pure lookup.
Lines: 25

### TC-003 Hotspot button built four times

Location: js/scenes/foyer.js:56-61, memo.js:174-182, projection.js:187-196, vault.js:17-23
Rule: CL5
What: The same button, class, label and placement sequence repeats.
Serves: R-001, R-005, R-009, R-026
Action: deduplicate
Risk: Low: identical steps. `vault-switch` (vault.js:19) has no CSS rule.
Lines: 30

### TC-004 Timing game factory is 54 lines

Location: js/scenes/projection.js:215-268
Rule: CL3
What: One function holds the frame loop, run control and win rules.
Serves: R-024, R-025
Action: split
Risk: Medium: shared mutable timing state, no tests.
Lines: 55

### TC-005 Gallery `enter` is 45 lines

Location: js/scenes/gallery.js:343-387
Rule: CL3
What: It builds the session, the panels and the trail canvas, then starts the loop.
Serves: R-004, R-033
Action: split
Risk: Low: setup code.
Lines: 20

### TC-006 One function draws two things

Location: js/scenes/projection.js:34-60
Rule: CL2
What: `drawSkylineAndRain` needs "and" to name it.
Serves: R-036
Action: split
Risk: Low: pure drawing.
Lines: 10

### TC-007 Month positions are unnamed numbers

Location: js/scenes/projection.js:6-7, 180, 207, 282, 284
Rule: CL1
What: `TARGET_INDEX`, `STAGE1_INDEX`, 95 and 96 do not say they mean January 2015, April 2010 and the month range.
Serves: R-005, R-024, R-035
Action: rename
Risk: Low: constants.
Lines: 8

### TC-008 Loop cue reached by array position

Location: js/scenes/booth.js:39, 59
Rule: CL1
What: `PADS[2].cue` does not say it is the loop's cue.
Serves: R-003, R-034
Action: rename
Risk: Low: one constant.
Lines: 3

## 7. Log entries that failed TR4, and SPECULATIVE decisions

**L-015 to L-028** cite `verify_s001.mjs` to `verify_s014.mjs` as evidence. None of these is in the working tree or git history, so the entries justify nothing. The `identity` search that L-026 and L-028 also cite was rerun and holds: only content.js and verdict.js match.

**Passing with a gap:** L-014 and L-029 cite missing files (`capture_regions.py`, `sp001_regions_review.md`, `s015_patches_review.md`) but also record a dated user approval.

**Code affected:** none changes class, because PLAN slices and commit messages trace it to R-IDs. The one guard that L-028 alone describes is in T-013.

**SPECULATIVE:** D-012 traces to a constraint and no R-ID. It produced relative URLs only; nothing to remove.

## 8. UNKNOWN items

**U-1: `?regions` viewer.** Should this development view ship in the public game? It is SP-001's output, and PLAN S-015 relies on it if a region is ever added. Removing it deletes js/regionsView.js, main.js:21-22, style.css:35-102 and `regions.vaultOn` (about 150 lines) and absorbs T-004.

**U-2: Test depth.** T1 requires tests of every Must item's acceptance criteria, the repository has none, and DESIGN states verification is manual. At close-out, do you accept that gap, or want tests built in a slice?

**U-3: Verify scripts.** Do `verify_s001.mjs` to `verify_s015.mjs` still exist anywhere? If you want them kept, L-015 to L-028 become checkable and T-003 must be checked against their selectors first.

**U-4: Crash count.** Should the closed-popup count reset when the crash occurs (SPEC R-007) or on "Restart browser" (PLAN S-007)?

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-08">
  <check n="1" result="pass">All T and TC findings carry every field and name a B, tier or CL rule.</check>
  <check n="2" result="pass">Each code finding cites the search or reading behind it.</check>
  <check n="3" result="pass">No tests exist; REQUIRED rests on PLAN slices and commit R-IDs.</check>
  <check n="4" result="na">No tests.</check>
  <check n="5" result="pass">Ratio 0%; nothing exceeds T1 test depth; no ACCEPTANCE finding.</check>
  <check n="6" result="pass">git status shows only docs/trim/.</check>
  <summary>14 code findings (about 209 lines, all small: unused handles, unreachable guards, unread attributes, one dead file), 8 clarity findings, no test findings. No code implements a non-goal or later item. Four SPEC criteria appear unmet (R-007, R-012, R-019, R-022), found by reading, not run. Unknown: whether the region viewer ships, whether the missing tests are accepted, where the verify scripts are, and the crash-count timing.</summary>
</gate_report>
