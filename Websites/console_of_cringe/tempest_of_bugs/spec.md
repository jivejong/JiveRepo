<requirements_spec source="user_chat" version="1.0" project="tempest-of-bugs">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Tempest (1981) 3D vector call-stack shooter ("TEMPEST OF BUGS", Console of Cringe #09) where the player spins an API Gateway Claw around the outer rim of three 16-lane neon vector tubes (REST API Circle, Microservice Star, GraphQL Infinity) to blast Race Condition Flippers, Memory Leak Tankers, and Regression Spikers emerging from the Core DB pit within 55 seconds.</idea>
<problem>Backend and systems engineers need a fast, zero-install 55-second satirical arcade game capturing the visual thrill of 1981 color vector tunnels and the panic of race conditions, memory leaks, and emergency git reverts without external libraries or assets.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, projects a 16-lane 3D perspective vector web, resolves across 3 tubes within 55.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: rotates the API Gateway Claw clockwise or counter-clockwise around the outer rim, fires Assertion Bolts down lanes, triggers the per-tube Git Revert Superzapper, and copies the vector trace scorecard.</actor>
<actor>Maintainer: refines index.html locally in an IDE using this specification and engineering_log.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given index.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>16-lane 3D perspective vector tube rendering and rim claw rotation</title>
<statement>The renderer MUST project 16 radial call-stack lanes from depth z=0.0 (CORE DB pit) to z=1.0 (outer API RIM) across three distinct tube geometries, allowing the player's Claw to rotate modulo 16 via Left/Right (or A/D) inputs and fire Assertion Bolts toward z=0.0.</statement>
<verification>
<criterion>Given state.player.lane is 0 during PLAYING, when ArrowLeft is pressed, then state.player.lane wraps cleanly to 15 and Assertion Bolts travel along lane 15 toward z=0.02.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Race Condition Flippers, splitting Memory Leak Tankers, and Regression Spikers</title>
<statement>Enemies emerging from z=0.02 MUST include lane-flipping Race Condition Flippers, Memory Leak Tankers that split into 2 Flippers in adjacent lanes when shot, and Tube 2+ Regression Spikers that leave destructible spike lines in their lane.</statement>
<verification>
<criterion>Given a TANKER enemy at lane L is struck by an Assertion Bolt, then the Tanker is removed and 2 FLIPPER enemies spawn at lanes (L-1+16)%16 and (L+1)%16.</criterion>
<criterion>Given a lane has state.laneSpikes[L] &gt; 0, when an Assertion Bolt reaches that depth, then state.laneSpikes[L] decreases by 0.16.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Per-tube Git Revert Superzapper board wipe</title>
<statement>Each tube MUST grant the player one Git Revert Superzapper charge (Shift, X, or Z) that immediately vaporizes all active enemies in state.enemies and awards +100 points per enemy cleared.</statement>
<verification>
<criterion>Given state.player.zapperAvailable is true with 4 active enemies on screen, when Shift or X is pressed, then state.enemies becomes empty, state.score increases by 400, and zapperAvailable becomes false.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>55-second vector clock and 3-tube victory progression</title>
<statement>Active play MUST enforce a 55.0-second countdown clock across 3 vector tubes, warping to the next tube when all enemies are cleared and ending in victory upon clearing Tube 3 or in GAME_OVER when lives or the 55.0-second clock reach 0.</statement>
<verification>
<criterion>Given state.tube is 3 and both state.enemiesToSpawn and state.enemies.length reach 0, then endGame(true, 'CLEAN') opens the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn Vector Trace report ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives vector score, bugs vaporized, spikes cleared, git reverts used, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">3D Perspective Tube Projection: 16 radial lanes projected via scale = 0.20 + Math.pow(z, 1.25) * 0.80 around center (400, 266) with outer radii rx=250, ry=192 across 3 closed web geometries.</contract>
<contract id="DC-02">Tube &amp; Clock State: matchTimeRemaining = 55.0s, maxTubes = 3, lives = 3, zapperAvailable = true at the start of each tube.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Open U-shaped / flat-bottom Tempest levels (all 3 tubes use closed 16-lane wrap-around webs).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Fuseball" enemies that travel along the outer rim rails between lanes.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (55.0s clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Non-linear depth exponent Math.pow(z, 1.25) provides classic 1981 Tempest foreshortening so enemies accelerate visually as they approach the outer API rim.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Which of the final three cabinets should be one-shotted next: #10 Mappy: Bug Finder, #11 Frogger: ATS Gauntlet, or #12 Tap Out: Deploy Friday?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of TEMPEST OF BUGS (Console of Cringe #09) implementing the 1981 Tempest 3D vector call-stack shooter with zero external dependencies.</entry>
<entry version="note" date="2026-12-25" r_ids="none">Per engineering log L-003, ArrowLeft now advances the lane (0 to 1), so the R-002 criterion that ArrowLeft wraps lane 0 to 15 is out of date. The on-screen buttons are labelled CW (left) and CCW (right).</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>TEMPEST OF BUGS v1.0 specification locks the 16-lane 3D perspective vector tube, Flipper/Tanker/Spiker enemies, Git Revert Superzapper, 55s clock, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>