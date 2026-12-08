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
