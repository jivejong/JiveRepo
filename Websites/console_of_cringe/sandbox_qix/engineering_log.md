# Engineering log: sandbox-qix-26

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation existing; style console-of-cringe-v1
Standard: engineering-log-standard 1.1

## L-001 Adopt zero-dependency HTML5 canvas and Web Audio architecture

Date: 2026-12-15
Stage: design
Type: DECISION
What: Built SANDBOX: QIX-26 as a single-file HTML5 document using an 800x500 logical canvas, vanilla JavaScript, and procedural Web Audio synthesis.
Why: Guarantees instant browser execution with zero build steps or external runtime assets.
Basis: ACTUAL
Evidence: R-001, C1, C3; index.html single-file structure.
Traces: R-001, C1, C3
Status: active

## L-002 Implement 140x80 grid territory capture and Qix/Sparx AI hazards

Date: 2026-12-15
Stage: build
Type: SLICE
What: Built orthogonal grid drawing with BFS void flood-fill, 2x SOC2 slow-draw gold territory, Stale PR Fuse idle timer, geometric Qix agents, and perimeter Slack Ping Sparx.
Why: Translates 1981 Qix territory containment into an AI guardrail sandbox game with a 75% capture goal.
Basis: ACTUAL
Evidence: index.html completeGuardrailLoop(), updatePlaying(), and initLevel(); satisfies R-002, R-003, R-005, R-006, DC-01.
Traces: R-002, R-003, R-005, R-006, DC-01
Status: active

## L-003 Fix cursor stranding inside claimed territory upon loop closure

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added automatic snapCoordsToBorder() after border normalization in completeGuardrailLoop() and permitted non-drawing traversal over CELL_FAST and CELL_SLOW cells in stepPlayer().
Why: Closing a corner loop previously converted the player's standing cell into interior claimed fill and locked directional movement.
Basis: ACTUAL
Evidence: R-004; index.html completeGuardrailLoop() border snap check and stepPlayer() claimed-cell branch; user screenshot bug report dated 2026-12-15.
Traces: R-004
Status: active

## L-004 Add mandatory GET BACK TO WORK! sign-off to scorecard and clipboard output

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added "GET BACK TO WORK!" prominently to the game-over overlay and appended it to the copied LinkedIn compliance scorecard text.
Why: Standardizes the corporate satire sign-off across all Console of Cringe cabinets.
Basis: ACTUAL
Evidence: R-007, C2; index.html scorecardOverlay and btnCopyShare click handler; user instruction dated 2026-12-15.
Traces: R-007, C2
Status: active

## L-005 Remove external Google Fonts stylesheet links from index.html

Date: 2026-12-15
Stage: build
Type: PROPOSAL
What: Delete the three Google Fonts link tags in index.html head so typography relies purely on the monospace fallback stack.
Why: Eliminates the final external network request for strict offline compliance under R-001.
Basis: SPECULATIVE
Evidence: R-001, C1; index.html lines 7-9.
Traces: R-001, C1
Status: open

## L-006 Remove the Google Fonts links (closes L-005)

Date: 2026-12-25
Stage: iterate
Type: CHANGE
What: Removed the three Google Fonts link tags from index.html and added a monospace fallback to the canvas text.
Why: Carries out proposal L-005, for offline use under R-001.
Basis: ACTUAL
Evidence: index.html head contains no external URLs; scripts pass a syntax check. Not opened in a browser.
Traces: R-001, C1
Status: active
