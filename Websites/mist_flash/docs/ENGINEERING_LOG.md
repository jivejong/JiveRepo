# Engineering log: Who Killed Flash

Opened: 2026-12-08
SPEC version: 0.1
Lock: tier T1; situation greenfield; style minimalist_surgeon
Standard: engineering-log-standard 2

## L-001 Single page with native ES modules

Date: 2026-12-08
Stage: design
Type: DECISION
What: One index.html loads native ES modules directly, with no bundler or build step.
Why: The visit state stays alive across scenes without storage, and nothing has to be built.
Basis: ACTUAL
Evidence: User accepted D-001 on 2026-12-08 (docs/KICKOFF/DESIGN.md D-001); traces to R-026, R-027, R-028, DC-01 and the no-build-step constraint.
Traces: R-026, R-027, R-028, D-001
Status: active

## L-002 Percent-positioned stage over the scene image

Date: 2026-12-08
Stage: design
Type: DECISION
What: Each scene is its image in a letterboxed 16:10 stage, with every hotspot, widget and patch placed in percent of it.
Why: The 2560x1600 art is 16:10, so the positions hold at every window size of 1280x800 or larger.
Basis: ACTUAL
Evidence: User accepted D-002 on 2026-12-08 (DESIGN.md D-002); constraints on the ten 2560x1600 images and the 1280x800 smallest window.
Traces: R-010, R-026, R-031, D-002
Status: active

## L-003 One in-memory visit state with mutators

Date: 2026-12-08
Stage: design
Type: DECISION
What: A single state object, changed only by mutators that emit 'change'. Nothing is written to storage.
Why: DC-01 allows no persistence between visits, and fail counts must survive leaving a room.
Basis: ACTUAL
Evidence: User accepted D-003 on 2026-12-08 (DESIGN.md D-003); DC-01, R-028.
Traces: DC-01, R-008, R-009, R-011, R-012, R-016, R-028, R-031, D-003
Status: active

## L-004 Scene lifecycle: enter() and leave()

Date: 2026-12-08
Stage: design
Type: DECISION
What: Every scene exports enter() and leave(). leave() cancels its timers, rAF loop and voices, and enter() starts from the initial state.
Why: One rule covers restart on return, stopping sound on leave, and timed interactions waiting for Start.
Basis: ACTUAL
Evidence: User accepted D-004 on 2026-12-08 (DESIGN.md D-004); R-029, R-032, R-034.
Traces: R-007, R-027, R-029, R-032, R-034, R-039, D-004
Status: active

## L-005 Web Audio unlocked on first click with a master gain

Date: 2026-12-08
Stage: design
Type: DECISION
What: One AudioContext is created on the first pointerdown, all voices route through a master GainNode used for mute, and every sound is synthesized.
Why: This meets silent start, global mute and generated sounds with one mechanism.
Basis: ACTUAL
Evidence: User accepted D-005 on 2026-12-08 (DESIGN.md D-005); R-019, R-020 and the generated-sounds constraint.
Traces: R-019, R-020, R-023, R-032, R-034, D-005
Status: active

## L-006 Reduced motion is a flag plus a stage class

Date: 2026-12-08
Stage: design
Type: DECISION
What: state.reducedMotion toggles `.reduced-motion`. Only decorative effects check it, gameplay movement ignores it, and the default is motion on.
Why: R-021 separates decorative motion from the movement games need.
Basis: ACTUAL
Evidence: User accepted D-006 on 2026-12-08 (DESIGN.md D-006); R-021 criteria 1–3.
Traces: R-021, R-033, D-006
Status: active

## L-007 Kill switch built from a CSS swap and a capture-phase guard

Date: 2026-12-08
Stage: design
Type: DECISION
What: All controls are native buttons or inputs. `.killed` swaps each control without `data-keep` for the dead-plugin icon, and a capture-phase listener cancels its events.
Why: One class and one listener cover every control, including Back, without re-rendering any scene.
Basis: ACTUAL
Evidence: User accepted D-007 on 2026-12-08 (DESIGN.md D-007); R-010 criteria 1–3, R-027.
Traces: R-010, R-011, R-027, D-007
Status: active

## L-008 Dead-plugin icon as one original inline SVG

Date: 2026-12-08
Stage: design
Type: DECISION
What: One SVG symbol, a grey tile with an unplugged two-prong plug and a crack. The kill switch uses it, and so do the vault "f" mark patches.
Why: One original asset satisfies the original-art constraint and the vault art fix.
Basis: ACTUAL
Evidence: User accepted D-008 on 2026-12-08 (DESIGN.md D-008); constraint "The dead-plugin icon is original art".
Traces: R-010, D-008
Status: active

## L-009 Art fixes as HTML patches driven by a region map

Date: 2026-12-08
Stage: design
Type: DECISION
What: Garbled text, the misplaced Audio Specialist card and the "f" marks are covered by HTML patches at percent rectangles listed in the SP-001 region map.
Why: The user chose overlays over editing the images.
Basis: ACTUAL
Evidence: User answer "1. b" to the art-fix question on 2026-12-08; DESIGN.md D-009.
Traces: R-013, R-026, R-031, D-009, SP-001
Status: active

## L-010 Timed values integrate real elapsed time

Date: 2026-12-08
Stage: design
Type: DECISION
What: Battery, stability, playhead and flight time advance each rAF frame by a dt measured with performance.now(), at the current rate.
Why: R-030, R-037 and R-038 state exact seconds, and the drain rate can change mid-run.
Basis: ACTUAL
Evidence: User accepted D-010 on 2026-12-08 (DESIGN.md D-010); R-030 criteria (90 s and 30 s), R-037, R-038.
Traces: R-001, R-006, R-022, R-024, R-030, R-037, R-038, D-010
Status: active

## L-011 Content in one module; identities read only by the verdict

Date: 2026-12-08
Stage: design
Type: DECISION
What: content.js holds the suspects, indictments, hints, verdict text and letter URL, and only the verdict scene reads `identity`.
Why: One import boundary keeps every label an alias until the verdict.
Basis: ACTUAL
Evidence: User accepted D-011 on 2026-12-08 (DESIGN.md D-011); DC-02, R-013, R-014.
Traces: DC-02, R-001, R-008, R-013, R-014, R-015, D-011
Status: active

## L-012 Self-contained folder with relative URLs

Date: 2026-12-08
Stage: design
Type: DECISION
What: All URLs are relative, so the folder runs on any static host. The local check is `python -m http.server`, and the host is chosen later with no CI workflow.
Why: This meets static hosting at $0 with no build step.
Basis: ACTUAL
Evidence: User accepted D-012 on 2026-12-08 (DESIGN.md D-012); constraints on static hosting and the $0 cost ceiling with no build step.
Traces: D-012
Status: active

## L-013 Plan baseline

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: Baseline plan of SP-001 and S-001 to S-015 (8 M, 8 S, about 12 sessions) against SPEC v0.1.
Why: This is the initial cut for the build stage. After-verdict controls are deferred until a SPEC change.
Basis: ACTUAL
Evidence: docs/KICKOFF/PLAN.md and its Gate report dated 2026-12-08, with all nine checks passing, fixed, or n/a.
Traces: R-001 to R-039, SP-001, S-001 to S-015
Status: active


## L-014 Region map spike completed

Date: 2026-12-08
Stage: build
Type: SPIKE
What: Mapped hotspots, widgets, and art-fix patches for all ten 2560x1600 scenes in js/regions.js with the /?regions viewer.
Why: All scenes need verified percent coordinates before room interactions and patches are built.
Basis: ACTUAL
Evidence: User approved SP-001 screenshots on 2026-12-08 ("next"); headless Chrome 1280x800 check (capture_regions.py) verified all 10 scenes and required IDs with 0 errors.
Traces: R-026, R-031, R-033, R-035, R-037, D-002, D-009, SP-001
Status: active

## L-015 Walking skeleton completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Built foyer navigation, generic room views, HUD back button and six-frame timeline, in-memory state, content suspects list, and Projection Room scrubber confirmation.
Why: Establishes the stage, router, state, HUD, and first end-to-end keyframe award path.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s001.mjs) passed all 7 S-001 done checks and the SP-001 /?regions regression check with 0 errors.
Traces: R-005, R-016, R-026, R-027, D-001, D-002, D-003, D-004, D-007, D-011, D-012, S-001
Status: active

## L-016 Intro, audio core, mute, and reduced motion completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Built the 8 s intro scene with Skip Intro and Enter, Web Audio core unlocked on first pointerdown with master gain, and persistent HUD Sound and Motion toggles.
Why: Satisfies silent start, global mute, decorative reduced motion, and animated intro with skip on every visit.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s002.mjs) passed all 5 S-002 checks plus S-001 and SP-001 /?regions regressions with 0 errors.
Traces: R-017, R-018, R-019, R-020, R-021, D-003, D-004, D-005, D-006, D-007, S-002
Status: active

## L-017 Fail counts, hints, and restart completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added addFail(room) with third-fail hint activation, persistent room hints in the HUD, approved room hint text in content.js, and Projection Room scrubber reset on wrong confirm.
Why: Satisfies room restart on fail, persistent visit fail counts, and hints after the third fail in a room.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification passed all 3 S-003 checks (verify_s003.mjs) and S-002/S-001/SP-001 regressions (verify_s002.mjs) with 0 errors.
Traces: R-007, R-008, R-028, R-029, D-003, D-004, D-011, S-003
Status: active

## L-018 Projection Room player eras and picture completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added plug-in and native HTML/CSS video player eras and pure drawFrame(ctx, i) rainy-street canvas animation synced to the Projection Room scrubber.
Why: Shows the visual shift from plug-in playback to native playback at January 2015 and deterministic frame scrubbing.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification passed all 3 S-004 checks (verify_s004.mjs) plus S-003, S-002, S-001, and SP-001 regressions (verify_s003.mjs, verify_s002.mjs) with 0 errors.
Traces: R-035, R-036, D-002, D-006, S-004
Status: active

## L-019 Projection Room timing game completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added PLAY/STOP timing game in Projection Room with 120 ms month stepping, 1.2 s stalls after every 3.0 s of movement, two-stage targets (Apr 2010 then Jan 2015), and no fail-count impact.
Why: Delivers the optional Projection Room timing game without penalizing room fail counts.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification passed all S-005 checks (verify_s005.mjs) plus S-004, S-003, S-002, S-001, and SP-001 regressions with 0 errors.
Traces: R-024, R-025, R-021, D-003, D-004, D-006, D-007, D-010, S-005
Status: active

## L-020 Memo Study completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Built Memo Study with Start-gated real-time battery drain (90 s off, 30 s with Legacy Plugin on), synthesized 800 Hz lowpass fan noise ramping over 5 s, four indictment hotspots awarding keyframe 1, fail resets/hints, and verified 2010 Wayback letter link.
Why: Delivers Suspect 1's room interaction, timed drain mechanic, and audio-coupled legacy plugin requirement.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s006.mjs) passed all S-006 checks and S-001 to S-005 and SP-001 regressions with 0 errors; Wayback snapshot returned HTTP 200.
Traces: R-001, R-007, R-008, R-028, R-029, R-030, R-032, R-039, D-002, D-003, D-004, D-005, D-007, D-010, D-011, S-006
Status: active

## L-021 Server Ward completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Built Server Ward with Start-gated 0.8 s popup stream, Install now (+1 net) and Remind me later (3 s respawn) decoys, 15 ✕ closes awarding keyframe 5, 30 s linear stability gauge with crash/restart and fail tracking, reduced-motion popup entry, and 4 popup lines in content.js.
Why: Delivers Suspect 5's room interaction, timed stability meter, and crash-restart loop.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s007.mjs) passed all S-007 checks and S-001/S-004/S-006/SP-001 regressions with 0 errors.
Traces: R-006, R-007, R-021, R-037, R-038, R-039, D-002, D-003, D-004, D-006, D-007, D-010, D-011, S-007
Status: active

## L-022 Audio Booth soundboard completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added synthesized click, whoosh, and lookahead 120 BPM 2-bar techno loop voices in audio.js and built the Audio Booth soundboard with three pads, on-screen cues visible while muted, and keyframe 3 awarded once all three pads trigger.
Why: Delivers Suspect 3's synthesized soundboard, mute-safe visual cues, and keyframe award.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s008.mjs) passed all S-008 checks and S-001/S-004/S-006/S-007/SP-001 regressions with 0 errors.
Traces: R-002, R-003, R-034, D-002, D-003, D-004, D-005, D-007, S-008
Status: active

## L-023 Simon says completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added 400 ms sine tone voice in audio.js and the four-pad Simon says panel in Audio Booth with visual flash and large text cues, 1-to-5 round progression, wrong-pad reset to length 1 without incrementing fail count, and timer cleanup on leave.
Why: Delivers the optional Audio Booth sequence game playable muted or unmuted.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s009.mjs) passed all S-009 checks and S-001/S-004/S-006/S-007/S-008/SP-001 regressions with 0 errors.
Traces: R-023, R-025, D-002, D-004, D-005, D-007, S-009
Status: active

## L-024 Vector Gallery microsite completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Built the 2004-style Vector Gallery microsite running on enter with spring-animated Home/Lab/Options tabs, hover button morphing, 600 ms fading canvas particle trail, reduced-motion guards, and "Show frame time" readout (Frame: 16.7 ms) awarding keyframe 2.
Why: Delivers Suspect 2's microsite, frame-time display keyframe award, and decorative motion separation.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s010.mjs) passed all S-010 checks (Frame: 16.7 ms) and S-001/S-004/S-006/S-007/S-008/S-009/SP-001 regressions with 0 errors.
Traces: R-004, R-021, R-033, D-002, D-003, D-004, D-006, D-007, D-010, S-010
Status: active

## L-025 Flyer completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added the one-button canvas tunnel Flyer game inside Vector Gallery's Lab tab running on the gallery's single rAF loop, with Space/mouse thrust, wall-touch reset to 0.0 s, 30 s win message, reduced-motion gameplay continuity, and window listener cleanup in leave().
Why: Delivers the optional Vector Gallery flyer game without affecting room fail counts or decorative reduced motion.
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (verify_s011.mjs) passed all S-011 checks and S-001/S-004/S-006/S-007/S-008/S-009/S-010/SP-001 regressions with 0 errors.
Traces: R-022, R-021, D-004, D-006, D-007, D-010, S-011
Status: active

## L-026 Evidence board completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Built the Evidence Board scene (`js/scenes/board.js`) showing the six alias-only folder overlays with red "CLUE ✓" stamps for earned keyframes and a "Close board" button back to the foyer, wired from `desk.board` in `js/scenes/foyer.js` and registered in `js/main.js`.
Why: Delivers Suspect board review (R-031) while keeping suspect identities confined to `content.js` before the verdict (R-013, D-011).
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (`verify_s012.mjs`) passed all S-012 checks and S-001/S-002/SP-001 regressions with 0 errors; `Select-String -Pattern "identity"` in `js/` matched only `js/content.js`.
Traces: R-031, R-013, D-002, D-003, D-004, D-007, D-011, S-012
Status: active

## L-027 Vault and kill switch completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added the vault lock in `js/scenes/foyer.js`, the original `#dead-plugin` SVG symbol in `index.html`, the `.killed` CSS swap and capture-phase event guard in `js/killswitch.js`, `setSwitch(bool)` in `js/state.js`, and the vault scene in `js/scenes/vault.js` awarding keyframe 6 on flip-back.
Why: Enforces the 5-keyframe vault lock (R-009), disables all non-exempt controls including Back while flipped (R-010, R-027), and awards the sixth keyframe on flip-back (R-011).
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (`verify_s013.mjs`) passed all S-013 checks (including real mouse/keyboard dispatch while killed and full 6-room completion) and S-001..S-012/SP-001 regressions with 0 errors.
Traces: R-009, R-010, R-011, R-027, D-002, D-003, D-004, D-007, D-008, S-013
Status: active

## L-028 Verdict completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added `verdict` copy to `js/content.js`, built `js/scenes/verdict.js` rendering the six DC-02 alias/identity pairs and R-015 victim line over `widget.paper`, guarded `show('verdict')` on keyframe 6 in `js/router.js`, hid the back button on `verdict` in `js/hud.js`, and registered `verdict` in `js/main.js`.
Why: Delivers the final verdict unmasking all six suspects once keyframe 6 is earned (R-012, R-014, R-015) while confining `identity` access strictly to `content.js` and `verdict.js` (R-013, D-011).
Basis: ACTUAL
Evidence: Headless Chrome 1280x800 verification (`verify_s014.mjs`) passed a full 6-keyframe run through verdict and `/?regions` regression with 0 errors; `Select-String -Pattern "identity"` in `js/` matched only `content.js` and `verdict.js`.
Traces: R-012, R-013, R-014, R-015, DC-02, D-002, D-004, D-011, S-014
Status: active

## L-029 Art-fix patches completed

Date: 2026-12-08
Stage: build
Type: SLICE
What: Added sampled surface `bg`/`fg` colors to all 48 `patch` entries in `js/regions.js`, implemented `renderPatches(sceneLayer, sceneId)` in `js/stage.js` (including `#dead-plugin` discs over `patch.fmark` and `"c. 2011"` on the board), wired `renderPatches` in `js/router.js`, and added `.patch-layer`/`.art-patch` styles in `style.css`.
Why: Covers garbled image lettering, replaces the vault `"f"` mark in both states, and corrects the board's Audio Specialist year placement non-destructively (D-008, D-009, R-013, R-031).
Basis: ACTUAL
Evidence: Headless Chrome verification (`verify_s015.mjs`) passed at 1280x800 and 2560x1600 with 0 errors, `Select-String -Pattern "identity"` matched only `content.js` and `verdict.js`, and the user approved the 8 patched-scene screenshots (`s015_patches_review.md`) on 2026-12-08 ("approve").
Traces: R-013, R-031, D-008, D-009, S-015
Status: active

## L-030 No automated tests accepted

Date: 2026-12-08
Stage: trim
Type: DECISION
What: The project closes the gap between T1 test depth and the repository by accepting that there are no automated tests.
Why: The user judged tests unnecessary for the nature of the game.
Basis: ACTUAL
Evidence: User instruction 2026-12-08; SPEC.md tier deviation.
Traces: R-001 to R-039
Status: active

## L-031 Verdict skip and hidden-tab flight kept

Date: 2026-12-08
Stage: trim
Type: DECISION
What: Pressing "← Foyer" within 1.5 s of the flip-back still cancels the verdict, and a tab hidden for 30 s during a flight still counts as a win.
Why: The user judged both acceptable.
Basis: ACTUAL
Evidence: User instruction 2026-12-08 ("Verdict is OK, free flyer win is OK"); docs/trim/TRIM-REPORT.md section 4, items 1 and 2.
Traces: R-012, R-022
Status: active

## L-032 SPEC 0.2: when the popup count resets

Date: 2026-12-08
Stage: trim
Type: PLAN_CHANGE
What: SPEC.md moved to 0.2: R-007 criterion 2 now allows the closed-popup count to reset at the crash or at "Restart browser".
Why: The user accepts either moment, and the built game resets at the restart.
Basis: ACTUAL
Evidence: User instruction 2026-12-08; SPEC.md change_log 0.2.
Traces: R-007, S-007
Status: active

## L-033 Keyboard activation now unlocks audio

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Audio unlocks on the first click event instead of the first pointerdown.
Why: Selecting "Skip Intro" with the keyboard left the game silent.
Basis: ACTUAL
Evidence: User instruction 2026-12-08; js/main.js registers `unlock` on `click`. A headless Chrome check failed before the change and passed after it.
Traces: R-019, R-020, D-005, L-016
Status: active

## L-034 Region viewer removed

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted js/regionsView.js, its CSS, `mountStage` and `regions.vaultOn`, which also covers finding T-004.
Why: The game does not need the viewer to run.
Basis: ACTUAL
Evidence: User instruction 2026-12-08 ("If it is not needed to run the game, remove it"); a search of js/ for `regionsView` returns nothing.
Traces: SP-001, D-002, L-014
Status: active

## L-035 T-001: one-shot voice handles

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Click, whoosh and tone voices no longer return stop handles.
Why: No caller kept them (B7).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/audio.js returns handles only for fan and loop.
Traces: R-023, R-034, L-022
Status: active

## L-036 T-002: unobservable teardown code

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed handle resets that were never read and `leave()` guards for a state the router rules out.
Why: Dead writes and unreachable guards (B4, B7).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/router.js calls `leave()` only on an entered scene.
Traces: R-029, R-032, R-034, L-004
Status: active

## L-037 T-003: unread data attributes

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed `data-*` attributes that no CSS or script read.
Why: Unused code (B7). The out-of-repo verify scripts cited by L-015 to L-029 select on them and no longer run.
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; a search for `dataset.` in js/ finds only `color` and `era`.
Traces: L-015
Status: active

## L-038 T-005: redundant hidden rules

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed five `[hidden]` CSS rules that repeated the browser default.
Why: Dead declarations (B7).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; those five classes set no `display` in style.css.
Traces: R-008, R-009, R-031
Status: active

## L-039 T-006: duplicate Home buttons

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed "Enter Lab" and "Open Options" from the gallery Home tab.
Why: They duplicated the menu and no document asked for them (B1).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/scenes/gallery.js `buildHomePanel` has no buttons.
Traces: R-033, L-024
Status: active

## L-040 T-007: unused placeholder room

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted js/scenes/room.js and its import.
Why: Nothing called it (B7).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; a search for `createRoom` returns nothing.
Traces: S-001, L-015
Status: active

## L-041 T-008: fallbacks for fixed data

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed guards for regions, colours, labels, the icon symbol and the background that are always present.
Why: The repository data rules the cases out (B4).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/regions.js and index.html define every value used.
Traces: D-009, L-029
Status: active

## L-042 T-009: audio fallbacks

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed the `webkitAudioContext` fallback, the default pitch and the double-stop flags.
Why: The cases cannot occur on the target browsers (B1, B4).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/audio.js constructs `AudioContext` directly.
Traces: R-019, R-032, R-034
Status: active

## L-043 T-010: state mutator guards

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed argument checks from the mutators and renamed `on('change', fn)` to `onChange(fn)`.
Why: Only internal callers exist and the event name had one value (B4, B5).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/state.js exports `onChange` with six call sites.
Traces: R-016, D-003, L-015
Status: active

## L-044 T-011: invalid font declarations

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Deleted seven `font` shorthands containing `inherit`.
Why: The browser was discarding them (B7).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; a search of style.css for `px/1.2 inherit` returns nothing.
Traces: R-033, L-024
Status: active

## L-045 T-013: router and bootstrap guards

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Removed the second verdict check, the scene-id check, the static element check and a forwarding arrow function.
Why: The single caller and static markup rule the cases out (B3, B4).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; the only `show('verdict')` is in js/scenes/vault.js after `awardKeyframe(6)`.
Traces: R-012, L-028
Status: active

## L-046 T-014: unused exports

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: `master` and `drawFrame` are no longer exported.
Why: Nothing imported them (B7).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; a search of js/ for either import returns nothing.
Traces: R-036, D-005
Status: active

## L-047 TC-001: one scene background builder

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Nine copies of the background setup now call `createBackground`.
Why: The same logic appeared more than twice (CL5).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/stage.js `createBackground`.
Traces: R-026
Status: active

## L-048 TC-002: one region lookup

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Eight region lookups now call `findRegion`.
Why: The same logic appeared more than twice (CL5).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/regions.js `findRegion`.
Traces: R-026, R-031
Status: active

## L-049 TC-003: one hotspot builder

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Four hotspot button builders now call `createHotspot`.
Why: The same logic appeared more than twice (CL5).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/stage.js `createHotspot`.
Traces: R-001, R-005, R-009, R-026
Status: active

## L-050 TC-005: shorter gallery setup

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Split the trail canvas out of the gallery `enter` function.
Why: The function exceeded about 40 lines (CL3).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/scenes/gallery.js `buildTrailCanvas`.
Traces: R-004, R-033
Status: active

## L-051 TC-006: separate skyline and rain

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Split `drawSkylineAndRain` into `drawSkyline` and `drawRain`.
Why: The function did two jobs (CL2).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/scenes/projection.js.
Traces: R-036
Status: active

## L-052 TC-007: named month positions

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Replaced month index literals with `MONTH_COUNT`, `JAN_2015` and `APR_2010`.
Why: The names now say which months are meant (CL1).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/scenes/projection.js constants.
Traces: R-005, R-024, R-035
Status: active

## L-053 TC-008: named loop cue

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: Replaced `PADS[2].cue` with `LOOP_CUE`.
Why: An array position did not name the cue (CL1).
Basis: ACTUAL
Evidence: User approved all Low-risk findings on 2026-12-08; js/scenes/booth.js `LOOP_CUE`.
Traces: R-003, R-034
Status: active

## L-054 Documents reconciled with the code

Date: 2026-12-08
Stage: trim
Type: PLAN_CHANGE
What: AGENTS.md, DESIGN.md, PLAN.md and Websites/README.md now match the built game: click unlock, the narrower audio interface, `onChange`, the removed viewer, the letter link and the finished status.
Why: The user asked for the documents to be reconciled.
Basis: ACTUAL
Evidence: User instruction 2026-12-08 ("You may reconcile the documents"); docs/trim/TRIM-REPORT.md section 4.
Traces: D-005, D-007, SP-001, S-001, S-002, S-010
Status: active

## L-055 Keyboard focus sticks while the switch is flipped

Date: 2026-12-08
Stage: trim
Type: PROPOSAL
What: With the switch flipped, Tab moves focus to "← Foyer" and cannot leave it; letting Tab through the kill-switch guard would fix this.
Why: A keyboard-only player cannot get back to the switch.
Basis: ACTUAL
Evidence: Reproduced in headless Chrome on 2026-12-08: Tab and Shift+Tab leave focus on "← Foyer"; js/killswitch.js `guardEvent` cancels every keydown.
Traces: R-010, R-011, D-007
Status: accepted

## L-056 Tab passes the kill-switch guard

Date: 2026-12-08
Stage: trim
Type: CHANGE
What: The kill-switch guard now lets the Tab key through, as proposed in L-055. Enter, Space and clicks on dead controls are still cancelled.
Why: Keyboard focus stuck on "← Foyer" while the switch was flipped.
Basis: ACTUAL
Evidence: User instruction 2026-12-08 ("You can make that fix"); js/killswitch.js `guardEvent`. In headless Chrome, Tab and Shift+Tab reached the switch again and Enter on "← Foyer" did nothing.
Traces: R-010, R-011, D-007, L-055
Status: active

## L-057 Unreachable audio guard

Date: 2026-12-08
Stage: trim
Type: PROPOSAL
What: The `!ctx` check in `voice()` can now be removed, because audio unlocks on the first click before any voice is requested.
Why: It no longer covers a reachable case.
Basis: SPECULATIVE
Evidence: js/audio.js `voice`; js/main.js registers `unlock` on `click` in the capture phase.
Traces: R-019, L-033, L-042
Status: open

## L-058 Close-out of SPEC 0.2

Date: 2026-12-08
Stage: close
Type: CLOSE
What: Closed out SPEC 0.2 with 20 of 22 trim findings applied.
Why: The user asked to close out after the approved findings and fixes.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; a headless Chrome behaviour check run outside the repository passed 94 of 94 on 2026-12-08.
Traces: L-057
Status: active
