<requirements_spec source="user_chat" version="1.0" project="jira-command">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Missile Command defense game ("JIRA COMMAND", Console of Cringe #05) where the player operates three Sprint Defense Batteries to intercept falling P0 Bug missiles, splitting Scope Creep MIRVs, evasive Smart Bombs, and Agile Coach UFOs protecting six corporate sanctuaries within 50 seconds.</idea>
<problem>Developers and product teams need a fast, zero-install 50-second satirical arcade game capturing the panic of defending weekend plans, PTO requests, and production servers against Friday 4:55 PM Jira ticket barrages.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, supports mouse/touch sky targeting and dedicated 1/2/3 battery keys, resolves across 3 Sprints within 50.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: aims counter-flak interceptors via mouse/touch or keyboard battery shortcuts (1/2/3 or Q/W/E) to defend six sanctuaries across 3 Sprints and copies the Sprint Velocity scorecard.</actor>
<actor>Maintainer: refines jira-command.html locally in an IDE using this specification and jira-command-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given jira-command.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Three Sprint Defense Batteries with nearest-battery and manual turret firing</title>
<statement>The player MUST control three ground batteries (BACKLOG, high-speed STAGING, and HOTFIX, each initialized with 12 flak rounds per Sprint), firing the nearest available battery on canvas click/tap or firing a specific battery via keys 1/Q, 2/W, or 3/E.</statement>
<verification>
<criterion>Given state.phase is PLAYING and all batteries have ammo, when the user clicks at x=410, y=200, then STAGING (index 1) decrements ammo by 1 and launches an 840 px/s interceptor toward (410, 200).</criterion>
<criterion>Given key 1 or Q is pressed during PLAYING, then BACKLOG (index 0) fires toward (state.aimX, state.aimY).</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Chain-reaction flak explosions and incoming ticket archetypes</title>
<statement>Detonating counter-flak MUST expand a blast cloud that intercepts incoming P0_BUG streaks, mid-air splitting SCOPE_MIRV warheads, blast-evading SMART_BOMB ("PER MY LAST EMAIL") tickets, and orbital UFOs ("AGILE COACH" / "CEO'S NEPHEW").</statement>
<verification>
<criterion>Given an incoming ticket enters an active flak explosion radius, then the ticket is removed, state.ticketsClosed increments by 1, and a chain-reaction secondary explosion spawns.</criterion>
<criterion>Given a SCOPE_MIRV ticket reaches its splitY altitude without interception, then it spawns 2 additional follow-up warheads.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Six corporate sanctuaries and burnout game-over condition</title>
<statement>Ground impacts within 34px of a sanctuary (PROD SERVER, WEEKEND, BALANCE, PTO REQ, SANITY, DEEP WORK) or 32px of a battery MUST destroy that target, and losing all 6 sanctuaries MUST immediately end the game in burnout.</statement>
<verification>
<criterion>Given all 6 sanctuaries have alive === false, when updatePlaying() runs, then endGame(false, 'BURNOUT') triggers and opens the scorecard overlay.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>50-second defense clock and 3-Sprint tally bonuses</title>
<statement>Active play MUST enforce a 50.0-second countdown clock across 3 Sprints, awarding +25 points per unused flak round and +200 points per surviving sanctuary between Sprints and ending in victory upon clearing Sprint 3.</statement>
<verification>
<criterion>Given Sprint 1 or Sprint 2 finishes with zero remaining tickets and UFOs, then SPRINT_TALLY awards unused flak and sanctuary bonuses before launching the next Sprint.</criterion>
<criterion>Given Sprint 3 clears within 50.0s, then endGame(true, 'VICTORY') opens the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn Sprint Velocity report ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives velocity score, sanctuaries saved, tickets closed, flak launched, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Playfield &amp; Ground Line: 800x500 logical canvas with ground horizon at y = 448; 6 sanctuaries at x = {145, 235, 325, 475, 565, 655} and 3 batteries at x = {65, 400, 735}.</contract>
<contract id="DC-02">Battery &amp; Sprint State: maxAmmo = 12 per battery per Sprint, center battery speed = 840 px/s, flank battery speed = 620 px/s, matchTimeRemaining = 50.0s, maxSprints = 3.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Trackball hardware acceleration curves (uses direct mouse/touch sky targeting plus 1/2/3 battery shortcuts).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Re-Org Bonus Sanctuary" restoration at every 10,000 Sprint Velocity points.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (50.0s defense clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Direct click/tap sky targeting combined with dedicated 1/2/3 (or Q/W/E) turret selection provides fast Missile Command precision on both desktop mice and touchscreens.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Ready to build the final cabinet in the 6-game Console of Cringe lineup: #04 SMASH KPI (Smash TV startup game show arena)?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of JIRA COMMAND (Console of Cringe #05) implementing the Missile Command sprint defense engine with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>JIRA COMMAND v1.0 specification locks the 3-battery Missile Command sprint defense loop, MIRV/Smart Bomb/UFO threats, 50s defense clock, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>