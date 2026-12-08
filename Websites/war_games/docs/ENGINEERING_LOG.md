# Engineering log: JOSHUA-83

Opened: 2026-12-07
SPEC version: 0.3
Lock: tier T1; situation greenfield; style minimalist_surgeon
Standard: engineering-log-standard 2

## L-001 SPEC bumped to v0.3 at design intake

Date: 2026-12-07
Stage: design
Type: PLAN_CHANGE
What: SPEC moved from v0.2 to v0.3: corrected tier deviation R-IDs, removed R-002 from the v0.1 change-log entry, set the R-007 countdown to 10 s, made R-010 baud player-changeable, and confirmed the R-008 trigger follows the film.
Why: Defects found at intake and user answers to intake questions.
Basis: ACTUAL
Evidence: SPEC.md change_log entry version 0.3; user instruction 2026-12-07 granting override.
Traces: R-007, R-008, R-010
Status: active

## L-002 D-001 Module delivery

Date: 2026-12-07
Stage: design
Type: DECISION
What: Native ES modules served from static HTTP, with lowercase file names and exact-case imports.
Why: Tests import the shipped code directly with no harness; lowercase avoids case-sensitive host breakage.
Basis: ACTUAL
Evidence: SPEC constraints on zero-dependency JS and `node --test`; DESIGN.md D-001; user choice A 2026-12-07.
Traces: D-001
Status: active

## L-003 D-002 Engine

Date: 2026-12-07
Stage: design
Type: DECISION
What: One state object and a pure `step(state, event)` returning new state and data out items; time enters only as ticks.
Why: Makes escalation, countdown, and reset testable without real time.
Basis: ACTUAL
Evidence: R-001, R-003, R-007, R-010; DC-01 to DC-03; DESIGN.md D-002.
Traces: D-002, R-001, R-003, R-007, R-010
Status: active

## L-004 D-003 Parser

Date: 2026-12-07
Stage: design
Type: DECISION
What: Table-driven verb-noun lexicon producing DC-02 frames in Phase 1, per-mode input tables in Phase 2, system commands checked first.
Why: Smallest structure giving structured frames and in-world rejections.
Basis: ACTUAL
Evidence: R-001, R-004, R-005, R-006, R-011; DC-02; DESIGN.md D-003.
Traces: D-003, R-001, R-004, R-005, R-006, R-011
Status: active

## L-005 D-004 Phase 1 world and plot chain

Date: 2026-12-07
Stage: design
Type: DECISION
What: Five rooms and a seven-step film chain from IMSAI boot through JOSHUA logon, with HALLWAY→STREET gated on sunnyvale_found.
Why: Smallest graph that follows the film and holds the R-003 gated exit.
Basis: ACTUAL
Evidence: R-002, R-003, R-004; DC-01; DESIGN.md D-004; user approval 2026-12-07.
Traces: D-004, R-002, R-003, R-004
Status: active

## L-006 D-005 Phase 2 mode machine and climax trigger

Date: 2026-12-07
Stage: design
Type: DECISION
What: WOPR mode machine from GREETING to LAUNCHED or RESOLVED; climax is `TIC-TAC-TOE` then `0` players at DEFCON 2 or 1.
Why: The film's Phase 2 is prompt-driven, and the trigger follows the film per SPEC v0.3.
Basis: ACTUAL
Evidence: R-002, R-005, R-007, R-008; SPEC v0.3 climax assumption; DESIGN.md D-005.
Traces: D-005, R-002, R-005, R-007, R-008
Status: active

## L-007 D-006 Escalation timing

Date: 2026-12-07
Stage: design
Type: DECISION
What: 1 s tick, 60 s flight, DEFCON steps at 25% progress intervals, 10 s countdown, launch at t=70 s.
Why: Gives a 25 s climax window while keeping tension.
Basis: ACTUAL
Evidence: R-007 10-second countdown in SPEC v0.3; DESIGN.md D-006; user approval 2026-12-07.
Traces: D-006, R-007, R-008
Status: active

## L-008 D-007 Targets and strike model

Date: 2026-12-07
Stage: design
Type: DECISION
What: Fixed 8-city tables per side, whole-line rejection of unknown names, fixed retaliation mapping, missile and bomber arc types.
Why: Deterministic outcomes with no extra component.
Basis: ACTUAL
Evidence: R-006; DC-03; DESIGN.md D-007.
Traces: D-007, R-006
Status: active

## L-009 D-008 Theater map

Date: 2026-12-07
Stage: design
Type: DECISION
What: SVG equirectangular map (lon −170..180, lat 20..80, viewBox 1000×400) with quadratic Bézier tracks computed in core.
Why: Static declarative outline; only arcs change; arc math testable in Node.
Basis: ACTUAL
Evidence: R-006; SPEC constraint on native SVG or Canvas; DESIGN.md D-008.
Traces: D-008, R-006
Status: active

## L-010 D-009 Teletype pacing and system commands

Date: 2026-12-07
Stage: design
Type: DECISION
What: Baud/10 characters per second, baud in {300, 1200, 2400, 9600} default 1200, `BAUD`, Esc flush, `REBOOT` preserving settings.
Why: Meets R-010 with commands and no extra UI.
Basis: ACTUAL
Evidence: R-010 in SPEC v0.3; DESIGN.md D-009; user approval 2026-12-07.
Traces: D-009, R-010
Status: active

## L-011 D-010 Audio

Date: 2026-12-07
Stage: design
Type: DECISION
What: Engine emits named sound cues; `shell/audio` synthesizes them with Web Audio behind one master gain; lazy init on first input.
Why: Keeps core testable and all audio in one component.
Basis: ACTUAL
Evidence: R-009; SPEC constraint on Web Audio API; DESIGN.md D-010.
Traces: D-010, R-009
Status: active

## L-012 D-011 Tic-Tac-Toe search

Date: 2026-12-07
Stage: design
Type: DECISION
What: Full unmemoized minimax from the empty board on trigger, recording boards_evaluated and draws_found, then WINNER: NONE for 12 scenarios and DEFCON 5.
Why: Honest exhaustive evaluation as R-008 requires, fast enough to run synchronously.
Basis: ACTUAL
Evidence: R-008, R-011; DC-03, DC-04; DESIGN.md D-011.
Traces: D-011, R-008, R-011
Status: active

## L-013 D-012 Diagnostics drawer

Date: 2026-12-07
Stage: design
Type: DECISION
What: `snapshot(state)` returns DC-04; the shell shows it as pretty JSON in a `<pre>` drawer toggled by `DEBUG`.
Why: Smallest way to expose tokens, slots, flags, and search metrics.
Basis: ACTUAL
Evidence: R-011; DC-04; DESIGN.md D-012.
Traces: D-012, R-011
Status: active

## L-014 D-013 Payload budget check

Date: 2026-12-07
Stage: design
Type: DECISION
What: A `node --test` test fails if shipped HTML, CSS, and JS exceed 133,120 bytes.
Why: Gates the 130 KB ceiling on every slice.
Basis: ACTUAL
Evidence: SPEC constraint on 130 KB payload ceiling; DESIGN.md D-013.
Traces: D-013
Status: active

## L-015 SP-001 Coastline fits the size budget

Date: 2026-12-07
Stage: build
Type: SPIKE
What: A 7,029-byte SVG in the D-008 projection holds the coastlines and the USSR land border, simplified offline from Natural Earth 1:110m. S-007 copies its two path strings into `shell/mapdata`.
Why: D-008 and D-013 needed proof that a recognizable map fits in 10,240 bytes.
Basis: ACTUAL
Evidence: `wc -c docs/spikes/sp-001-map.svg` -> 7029; user instruction 2026-12-07 "svg works".
Traces: SP-001, R-006, D-008, D-013
Status: active

## L-016 Boot text on page load

Date: 2026-12-07
Stage: build
Type: PROPOSAL
What: Print a short opening message on load and after REBOOT that sets the scene and tells the player to try LOOK. The page currently starts blank.
Why: No requirement or slice specifies what the player first sees.
Basis: SPECULATIVE
Evidence: PLAN.md S-001 to S-010 list no boot text; R-002 expects progress without arbitrary guesswork.
Traces: R-002, R-010, S-001
Status: accepted (user instruction 2026-12-07, built in L-045)

## L-017 S-001 Walking skeleton

Date: 2026-12-07
Stage: build
Type: SLICE
What: The served page prints the bedroom title and description on `LOOK`, and the payload size test gates the suite.
Why: First end-to-end path through shell, engine, parser, and world.
Basis: ACTUAL
Evidence: `node --test` -> 2 passed, 0 failed; user instruction 2026-12-07 "browser check works".
Traces: S-001, R-001, R-010, D-013
Status: active

## L-018 Rejected commands may update last_frame

Date: 2026-12-07
Stage: build
Type: DECISION
What: "State unchanged" on a rejected command means everything except `last_frame`. S-002 tests compare state on that basis.
Why: D-003 records the rejection in the frame, which is part of state and shown by the S-010 drawer.
Basis: ACTUAL
Evidence: User instruction 2026-12-07 "everything except last fram" in answer to this question; PLAN.md S-002 Interfaces; DESIGN.md D-003.
Traces: R-001, D-003, S-002, S-010
Status: active

## L-019 S-002 also changed core/engine

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: `step` now passes every parsed frame to `act` in `core/world`, a file S-002's Touches line does not list.
Why: S-001's engine answered only LOOK, so the new world rules could not run without this change.
Basis: ACTUAL
Evidence: `core/engine.js` `step`; PLAN.md S-002 Touches line.
Traces: S-002, R-001, R-003, D-002
Status: active

## L-020 S-002 Parser and room graph

Date: 2026-12-07
Stage: build
Type: SLICE
What: Five rooms with move, examine, take, drop, inventory, and a gated exit; unknown or unreachable commands are rejected without changing the world.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 8 passed, 0 failed.
Traces: S-002, R-001, R-003, D-003, D-004, L-018
Status: active

## L-021 LOOK AT as a synonym for EXAMINE

Date: 2026-12-07
Stage: build
Type: PROPOSAL
What: Accept `LOOK AT <noun>` as EXAMINE. It is currently rejected as an unknown noun.
Why: It is a common adventure-game phrasing, and PLAN.md's verb list does not include it.
Basis: SPECULATIVE
Evidence: PLAN.md S-002 Interfaces verb list; `core/world.js` lexicon.
Traces: R-001, S-002
Status: accepted (user instruction 2026-12-07, built in L-046)

## L-022 Walking away at LOGON disconnects

Date: 2026-12-07
Stage: build
Type: DECISION
What: At `LOGON:`, movement commands still work and drop the connection, and `HANG UP` works; all other input is a logon attempt.
Why: PLAN.md S-003 sent all input to the logon handler, which made the D-004 rule that leaving the desk clears modem_online unreachable.
Basis: ACTUAL
Evidence: User instruction 2026-12-07 choosing "Walk away"; test `R-004 a wrong or disconnected logon is not recognized`.
Traces: R-004, D-004, S-003
Status: active

## L-023 Handset stays in the coupler

Date: 2026-12-07
Stage: build
Type: DECISION
What: `PUT PHONE IN COUPLER` removes the handset from the inventory permanently.
Why: PLAN.md did not say where the handset goes, and this keeps modem_ready true.
Basis: ACTUAL
Evidence: User instruction 2026-12-07 choosing "Stays in coupler"; `core/world.js` `put`.
Traces: R-002, D-004, S-003
Status: active

## L-024 DIAL works only at the desk

Date: 2026-12-07
Stage: build
Type: DECISION
What: `DIAL` away from the desk is refused with a hint.
Why: PLAN.md required only a ready modem, which would allow dialing from the library.
Basis: ACTUAL
Evidence: User instruction 2026-12-07 choosing "Desk only"; `core/world.js` `dial`.
Traces: R-002, D-004, S-003
Status: active

## L-025 S-003 also changed shell/main and merged the LOOK test

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: `shell/main` now prints only text items, and `tests/engine.test.js` was folded into `tests/world.test.js`; S-003's Touches line lists neither.
Why: The new sound cues would have printed as "undefined", and the duplicate test pushed tests past the 35% cap.
Basis: ACTUAL
Evidence: `shell/main.js` submit handler; test lines 161 of 450 source lines before the merge.
Traces: S-003, S-001, R-001
Status: active

## L-026 S-003 Plot chain and logon gate

Date: 2026-12-07
Stage: build
Type: SLICE
What: The film chain sets its flags in order, blocks skipped steps with hints, and `JOSHUA` at `LOGON:` moves to Phase 2 with the WOPR greeting.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 10 passed, 0 failed.
Traces: S-003, R-002, R-004, D-004, L-022, L-023, L-024
Status: active

## L-027 Reboot shell cleanup is split across slices

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: S-004's `{t:'reboot'}` handling clears only the queue and screen. S-007 must also stop the tick interval and clear the map on reboot.
Why: No tick interval or map exists until S-007.
Basis: ACTUAL
Evidence: `shell/main.js` reboot branch; PLAN.md S-004 and S-007 Interfaces; DESIGN.md D-009.
Traces: S-004, S-007, R-010, D-009
Status: active

## L-028 S-004 moved the test player into tests/play.js

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: `tests/world.test.js` and `tests/plot.test.js` now share `play` and `walkthrough` from `tests/play.js`.
Why: The reboot test would have been the third copy of the same logic (CL5).
Basis: ACTUAL
Evidence: `tests/play.js`; `node --test` -> 12 passed, 0 failed.
Traces: S-004, R-010
Status: active

## L-029 S-004 Teletype pacing, BAUD, flush, REBOOT

Date: 2026-12-07
Stage: build
Type: SLICE
What: Output types at baud/10 characters per second, Esc flushes it, `BAUD` changes the rate, and `REBOOT` resets the game while keeping settings.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 12 passed, 0 failed; user instruction 2026-12-07 "all 4 steps work".
Traces: S-004, R-010, D-009, L-027
Status: active

## L-030 Teletype sound plays per frame, not per character

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: The `tty` cue plays once per 20 ms teletype frame that prints anything, and flushing is silent. PLAN.md S-005 says per printed character.
Why: Above about 500 baud several characters print in one frame, and stacking their clicks would smear into noise.
Basis: ACTUAL
Evidence: `shell/teletype.js` `typeFrame`; PLAN.md S-005 Interfaces.
Traces: S-005, R-009, D-010
Status: active

## L-031 S-005 Procedural audio and MUTE

Date: 2026-12-07
Stage: build
Type: SLICE
What: Key, teletype, dialing, and handshake sounds are synthesized in the browser, and `MUTE` silences and restores them during play. Alarm and launch are synthesized but not yet emitted.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 14 passed, 0 failed; user instruction 2026-12-07 "the sounds work".
Traces: S-005, R-009, D-010, L-030
Status: active

## L-032 S-006 WOPR modes through target entry

Date: 2026-12-07
Stage: build
Type: SLICE
What: WOPR greets, lists games, steers other titles to Global Thermonuclear War, takes a side, and accepts only enemy cities as targets. `active_targets` holds `{name, priority}` entries.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 18 passed, 0 failed.
Traces: S-006, R-002, R-005, R-006, D-005, D-007
Status: active

## L-033 S-007 also changed core/engine and shell/main

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: `step` now handles tick events and `shell/main` owns the 1 s interval, stopping it on reboot as L-027 requires. S-007's Touches line lists neither file.
Why: PLAN.md S-007 Interfaces require ticks to advance tracks, and only these two files receive events.
Basis: ACTUAL
Evidence: `core/engine.js` `step`; `shell/main.js` `dispatch` and `reboot`.
Traces: S-007, R-006, D-002, L-027
Status: active

## L-034 Make incoming missiles distinguishable

Date: 2026-12-07
Stage: build
Type: PROPOSAL
What: Draw retaliation missiles differently from the player's, for example bowing downward or in a second style. Both currently follow the same curve from opposite ends and merge into one line past halfway.
Why: PLAN.md S-007 gives both the same city pair and upward bow, so the player cannot tell which track is incoming.
Basis: SPECULATIVE
Evidence: PLAN.md S-007 Interfaces; `core/wopr.js` `plotTracks`; `core/geo.js` `arcPoint`.
Traces: R-006, D-007, D-008, S-007
Status: accepted (user instruction 2026-12-07, built in L-047)

## L-035 S-007 Theater map and moving tracks

Date: 2026-12-07
Stage: build
Type: SLICE
What: Phase 2 shows the SP-001 map with city markers and a DEFCON readout, and accepted targets draw missile, bomber, and retaliation arcs that advance once a second.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 21 passed, 0 failed; user instruction 2026-12-07 "simmulation works now".
Traces: S-007, R-006, D-008, SP-001, L-027, L-033
Status: active

## L-036 S-008 also changed core/engine and style.css

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: `step` now returns the tick's alert text and sound cue, and `style.css` holds the `launched` style; S-008's Touches line lists neither file. `LAUNCH IN 10` also prints when the countdown starts.
Why: Tick output has to pass through the engine, and a countdown starting at 9 would read as a missed second.
Basis: ACTUAL
Evidence: `core/engine.js` `step`; `style.css` `.launched #theater`; `core/wopr.js` `escalate`.
Traces: S-008, R-007, D-002, D-006
Status: active

## L-037 S-008 DEFCON escalation, countdown, launch

Date: 2026-12-07
Stage: build
Type: SLICE
What: DEFCON steps from 5 to 1 over the 60 s flight with NORAD alerts and an alarm, then a 10 s countdown ends in a launch that accepts only system commands.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 24 passed, 0 failed.
Traces: S-008, R-007, D-005, D-006
Status: active

## L-038 Clock and wrong answers at NUMBER OF PLAYERS

Date: 2026-12-07
Stage: build
Type: DECISION
What: The DEFCON clock and launch countdown keep running while `NUMBER OF PLAYERS:` waits for an answer. Any answer but `0` cancels the climax, and the player must type `TIC-TAC-TOE` again.
Why: SPEC, DESIGN, and PLAN do not say; the user chose.
Basis: ACTUAL
Evidence: user answers 2026-12-07 "Keeps running" and "Cancel the climax"; tests `R-007 an unanswered climax question does not hold the launch` and `R-008 any answer but 0 cancels the climax`.
Traces: S-009, R-007, R-008, D-005, D-006
Status: active

## L-039 S-009 departs from the CLIMAX mode and searchAll shape

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: There is no `CLIMAX` mode: the mode stays ESCALATION or COUNTDOWN and `climax_status` marks the open question, reset to IDLE on launch. `searchAll()` also returns `boards`, and the shared test strike moved from `tests/escalation.test.js` into `tests/play.js`.
Why: A separate mode would stop the clock (L-038), and the nine drawn games come from the same search instead of a second one.
Basis: ACTUAL
Evidence: `core/wopr.js` `gameInProgress`, `countDown`; `core/tictactoe.js` `searchAll`; `tests/play.js` `afterTicks`.
Traces: S-009, R-008, D-005, D-011, L-038
Status: active

## L-040 S-009 Tic-Tac-Toe climax

Date: 2026-12-07
Stage: build
Type: SLICE
What: `TIC-TAC-TOE` then `0` at DEFCON 2 or 1 runs the full game-tree search, prints nine drawn boards and 12 `WINNER: NONE` scenarios, and stands down to DEFCON 5.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 29 passed, 0 failed; `searchAll()` timed at 55 to 59 ms on this machine (D-011 limit 100 ms).
Traces: S-009, R-008, D-005, D-011
Status: active

## L-041 TIC TAC TOE is accepted with spaces

Date: 2026-12-07
Stage: build
Type: CHANGE
What: The climax trigger accepts `TIC TAC TOE` as well as `TIC-TAC-TOE`. Typed with spaces it had answered `GAME IN PROGRESS.`
Why: The user typed the name with spaces and expected the number-of-players question.
Basis: ACTUAL
Evidence: user instruction 2026-12-07 "After typing in Tic tac toe, it should ask for number of players"; test `R-008 the game can be named with hyphens or spaces` failed before the change; `node --test` -> 30 passed, 0 failed.
Traces: S-009, R-008, D-005, L-040
Status: active

## L-042 S-010 also changed shell/main and overlays the drawer

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: `shell/main` calls the drawer after every step, though S-010's Touches line does not list it. The drawer floats over the top right of the page, and `DEBUG` prints `DIAGNOSTICS ON.` or `DIAGNOSTICS OFF.` like the other system commands.
Why: The refresh has to be wired into the step loop, and an in-flow drawer of about 30 lines would squeeze out the terminal.
Basis: ACTUAL
Evidence: `shell/main.js` `dispatch`; `style.css` `#drawer`; `core/engine.js` `systemCommand`.
Traces: S-010, R-011, D-009, D-012
Status: active

## L-043 S-010 Diagnostics drawer

Date: 2026-12-07
Stage: build
Type: SLICE
What: `DEBUG` toggles a drawer showing the last parse frame, world flags, phase, DEFCON level, climax status and search metrics. This is the last slice in PLAN.
Why: Next slice in PLAN order.
Basis: ACTUAL
Evidence: `node --test` -> 32 passed, 0 failed; user instruction 2026-12-07 "debug works".
Traces: S-010, R-011, D-012, L-042
Status: active

## L-044 SPEC 0.4 allows amber incoming missiles

Date: 2026-12-07
Stage: build
Type: PLAN_CHANGE
What: SPEC moved from 0.3 to 0.4: the theater map is no longer monochrome and incoming missiles are amber. The DESIGN D-008 sentence and the DESIGN and PLAN version headers were updated to match.
Why: The user asked for a second colour, which the confirmed SPEC assumption ruled out.
Basis: ACTUAL
Evidence: user answer 2026-12-07 "Amber"; SPEC.md change_log entry 0.4.
Traces: R-006, D-008, L-034
Status: active

## L-045 Welcome message

Date: 2026-12-07
Stage: build
Type: CHANGE
What: A two-line welcome prints on page load and after REBOOT. `shell/audio` now ignores cues until sound is unlocked, and the text says "Zork-style" because the game does not use the Zork engine.
Why: The user accepted L-016, and text printing before the first keypress would otherwise have thrown in `play`.
Basis: ACTUAL
Evidence: user instruction 2026-12-07 "Should have a welcome message"; test `R-010 REBOOT restores the boot state and keeps player settings`; `node --test` -> 32 passed.
Traces: R-002, R-010, L-016
Status: active

## L-046 LOOK AT examines

Date: 2026-12-07
Stage: build
Type: CHANGE
What: `LOOK AT <noun>` is now EXAMINE.
Why: The user accepted L-021.
Basis: ACTUAL
Evidence: user instruction 2026-12-07 "accept look at"; test `R-001 commands parse into verb, noun, and preposition slots`.
Traces: R-001, L-021
Status: active

## L-047 Incoming missiles drawn in amber

Date: 2026-12-07
Stage: build
Type: CHANGE
What: Retaliation tracks have arc_type `incoming` instead of `missile` and are amber, darkened on the launched screen. This departs from the S-007 Interfaces line.
Why: The user accepted L-034 and chose a colour, and the track type is what the stylesheet keys on.
Basis: ACTUAL
Evidence: user instruction 2026-12-07 "make the incoming missiles a different color"; test `R-006 accepted targets launch missile, bomber, and retaliation tracks`.
Traces: R-006, S-007, L-034, L-044
Status: active

## L-048 Trim T-001: remove single-value lexicon parameter from parse

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the single-value lexicon parameter from parse, matchVerb, and resolveNoun in core/parser.js (T-001), importing lexicon directly from core/world.js.
Why: B5 forbids parameters for values that have only one value; core/world.js has zero imports, so direct import adds no cycle.
Basis: ACTUAL
Evidence: commit 193afe0 (+15/-14 lines across 3 files); node --test -> 32 passed, 0 failed.
Traces: R-001, L-020
Status: active

## L-049 Trim TT-001: drop R-011 Should-requirement tests at Tier T1

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Deleted tests/snapshot.test.js (20 lines, 2 tests for Should requirement R-011) under TT-001.
Why: Tier T1 tests Must acceptance criteria only, and SPEC.md constraint line 123 restricts node --test to R-001 through R-010.
Basis: ACTUAL
Evidence: commit 0724075 (-20 test lines); node --test -> 30 passed, 0 failed.
Traces: R-011, L-043
Status: active

## L-050 Trim TT-002: replace internal parse() unit test with observable step() check

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Deleted tests/parser.test.js (31 lines) and added an observable LOOK AT THE MANUAL check in tests/world.test.js (TT-002).
Why: B10 forbids tests asserting internal module structures; R-001 and L-046 are now verified solely through observable step() behavior.
Basis: ACTUAL
Evidence: commit de2f819 (-30 net test lines); node --test -> 29 passed, 0 failed.
Traces: R-001, L-020, L-046
Status: active

## L-051 Trim TT-003: drop climax failure-mode tests beyond Tier T1 depth

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed two climax failure-mode tests from tests/climax.test.js (11 lines) under TT-003.
Why: Tier T1 tests Must acceptance criteria only rather than failure modes.
Basis: ACTUAL
Evidence: commit a6bb1f0 (-11 test lines); node --test -> 27 passed, 0 failed.
Traces: R-007, R-008, L-038
Status: active

## L-052 Trim TT-004: drop fixed-item failure-mode test beyond Tier T1 depth

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the fixed-item refusal test from tests/world.test.js (6 lines) under TT-004.
Why: Tier T1 tests Must acceptance criteria only; R-003 criteria cover taking portable items and gated exits, not fixed-item failure modes.
Basis: ACTUAL
Evidence: commit a9bae43 (-6 test lines); node --test -> 26 passed, 0 failed.
Traces: R-003, L-020
Status: active

## L-053 Trim TT-005: fold hyphen/space climax variation into R-008 table-driven test

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Folded 'tic tac toe' into the existing R-008 table-driven test in tests/climax.test.js and removed the separate variation test (TT-005).
Why: B11 requires covering variations of one rule in a single table-driven test.
Basis: ACTUAL
Evidence: commit c4f3990 (-6 net test lines); node --test -> 25 passed, 0 failed.
Traces: R-008, L-041
Status: active

## L-054 Trim TC-001: stop interval directly in clearScreen

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Replaced the indirect flush() call in clearScreen (shell/teletype.js) with direct clearInterval(timer); timer = null; (TC-001).
Why: CL6 prefers plain constructs over relying on reveal(0)'s timer-clearing side effect.
Basis: ACTUAL
Evidence: commit 8a133f2 (+2/-1 lines in shell/teletype.js); node --test -> 25 passed, 0 failed.
Traces: R-010, L-029
Status: active

## L-055 Trim TC-002: rename runOver to rejectAfterEnd

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Renamed private handler runOver to rejectAfterEnd in core/wopr.js (TC-002).
Why: CL1 requires names that plainly state what the function does without ambiguity.
Basis: ACTUAL
Evidence: commit 7550ea8 (+3/-3 lines in core/wopr.js); node --test -> 25 passed, 0 failed.
Traces: R-007, R-008, L-037, L-040
Status: active

## L-056 Close-out: JOSHUA-83

Date: 2026-12-07
Stage: close
Type: CLOSE
What: Closed out JOSHUA-83 at SPEC v0.4 (Tier T1) with 8 of 8 findings from docs/trim/TRIM-REPORT.md applied and README.md generated.
Why: All Must requirements (R-001 to R-010) and the 130 KB payload constraint pass at Tier T1 depth, and all approved trim changes are committed and logged.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; README.md; node --test at af21c5a -> 25 passed, 0 failed, 0 skipped.
Traces: L-055
Status: active
