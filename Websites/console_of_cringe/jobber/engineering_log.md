# Engineering log: jobber-ats-gauntlet

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation greenfield; style console-of-cringe-v1
Standard: engineering-log-standard 1.1

## L-001 Adopt strict offline zero-dependency HTML5 Frogger grid architecture

Date: 2026-12-15
Stage: design
Type: DECISION
What: Built JOBBER: ATS GAUNTLET as a single HTML file using an 800x500 logical canvas, vanilla JavaScript, system monospace typography, and procedural Web Audio synthesis with zero external links.
Why: Guarantees instant offline portability while delivering crisp discrete grid-hopping across keyboard, D-pad, and touch swipes.
Basis: ACTUAL
Evidence: R-001, R-002, C1, C4; jobber-ats-gauntlet.html head, hopPlayer(), and FroggerAudio class contain zero external URLs.
Traces: R-001, R-002, C1, C4
Status: active

## L-002 Deliver JOBBER: ATS GAUNTLET Frogger Resume.pdf crossing slice and standalone docs (#11)

Date: 2026-12-15
Stage: build
Type: SLICE
What: Implemented the 13-row hiring gauntlet with 5 ATS highway lanes, 5 Recruiter InMail river lanes with diving turtles, a Row 3 Referral escort badge, 5 Hiring Manager goal bays with Hiring Freeze gators, a 55.0s clock, and standalone README/SPEC/LOG docs.
Why: Translates 1981 Frogger lane timing and goal-bay docking into a satirical Resume.pdf job application game.
Basis: ACTUAL
Evidence: jobber-ats-gauntlet.html initGauntlet(), hopPlayer(), updatePlaying(), and endGame(); companion jobber-ats-gauntlet-README.md and jobber-ats-gauntlet-SPEC.md; satisfies R-003 through R-006.
Traces: R-003, R-004, R-005, R-006, DC-01, DC-02
Status: active