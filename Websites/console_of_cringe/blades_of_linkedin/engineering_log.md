# Engineering log: blades-of-linkedin

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation existing; style console-of-cringe-v1
Standard: engineering-log-standard 1.1

## L-001 Adopt zero-dependency HTML5 canvas and Web Audio architecture

Date: 2026-12-15
Stage: design
Type: DECISION
What: Built Blades of LinkedIn as a single-file HTML5 document using an 800x500 logical canvas, vanilla JavaScript, and procedural Web Audio synthesis.
Why: Guarantees instant browser execution with zero build steps or external runtime assets.
Basis: ACTUAL
Evidence: R-001, C1, C4; index.html single-file structure.
Traces: R-001, C1, C4
Status: active

## L-002 Implement initial Blades of Steel rink and Rock 'Em Sock 'Em brawl prototype

Date: 2026-12-15
Stage: build
Type: SLICE
What: Created top-down job market rink skating with 3-bump collision detection transitioning into a close-up button-mashing packet brawl with spring-loaded head KO.
Why: Establishes the core hybrid arcade loop combining hockey body-checking with rapid packet tug-of-war mashing.
Basis: ACTUAL
Evidence: index.html initRinkEntities, triggerFightIntro, and updateBrawl initial implementation.
Traces: R-005, R-006
Status: active

## L-003 Enforce 45-second match clock, 2-bump clash trigger, and first-to-3 mercy rule

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added a 45.0-second match countdown clock, reduced rink clash threshold from 3 bumps to 2 bumps, shortened brawls to 10.0s, and set first-to-3 points as an instant win condition.
Why: Matches previously ran indefinitely without a decisive winner within the 30-to-60-second target window.
Basis: ACTUAL
Evidence: R-003, C2; index.html state.matchTimeRemaining = 45.0, state.targetScore = 3, and state.clashCount >= 2; user instruction dated 2026-12-15.
Traces: R-003, R-005, C2
Status: active

## L-004 Fix puck passing self-recapture, add dedicated shooting, and add 3 playable roles

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Spawned passed pucks outside the passer's collision radius with a 0.28s pickupCooldown, bound Shift/X to direct slapshots, and added Candidate, Recruiter, and Hiring Manager roles.
Why: Passers previously re-caught their own passes immediately and players requested role variety plus dedicated shooting controls.
Basis: ACTUAL
Evidence: R-002, R-004; index.html launchPuck(), passOrShootPuck(), and ROLES dictionary; user request dated 2026-12-15.
Traces: R-002, R-004
Status: active

## L-005 Replace distorted voice synth with natural Web Speech FIGHT! callout and fix brawl HP bars

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Switched sfxFightVoice() to a natural-pitch Web Speech API announcer backed by an arcade chime, and lowered the beam HP drain threshold to 0.52 with immediate per-packet damage.
Why: Custom formant/DPCM pitch-shifting sounded unnatural and opponent HP bars barely moved until extreme beam deflection.
Basis: ACTUAL
Evidence: R-005, R-006; index.html sfxFightVoice() and updateBrawl() beamPos >= 0.52 damage logic; user feedback dated 2026-12-15.
Traces: R-005, R-006
Status: active

## L-006 Fix post-fight player control lock and calibrate AI difficulty to 4.6-6.8 CPS

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Removed the 5-second movement freeze on the human player after losing a brawl, reset directional keys on phase change and window blur, and tuned AI firing to 4.6-6.8 CPS and skating to 198 px/s.
Why: Losing a brawl previously locked player movement completely and AI mashing speed required exhausting click rates.
Basis: ACTUAL
Evidence: R-007, DC-02; index.html startRinkPhase() key reset, window blur handler, and updateBrawl() redRate; user reports dated 2026-12-15.
Traces: R-007, DC-02
Status: active

## L-007 Add mandatory GET BACK TO WORK! sign-off to scorecard and clipboard output

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added "GET BACK TO WORK!" prominently to the match-over overlay and appended it to the copied LinkedIn scorecard string.
Why: Standardizes the satirical corporate sign-off across all Console of Cringe cabinets.
Basis: ACTUAL
Evidence: R-008, C3; index.html scorecardOverlay and btnCopyShare click handler; user instruction dated 2026-12-15.
Traces: R-008, C3
Status: active

## L-008 Remove external Google Fonts stylesheet links from index.html

Date: 2026-12-15
Stage: build
Type: PROPOSAL
What: Delete the three Google Fonts link tags in index.html head so typography relies purely on the monospace fallback stack.
Why: Eliminates the final external network request for strict offline compliance under R-001.
Basis: SPECULATIVE
Evidence: R-001, C1; index.html lines 7-9.
Traces: R-001, C1
Status: open

## L-009 Remove the Google Fonts links (closes L-008)

Date: 2026-12-25
Stage: iterate
Type: CHANGE
What: Removed the three Google Fonts link tags from index.html and added a monospace fallback to the canvas text.
Why: Carries out proposal L-008, for offline use under R-001.
Basis: ACTUAL
Evidence: index.html head contains no external URLs; scripts pass a syntax check. Not opened in a browser.
Traces: R-001, C1
Status: active
