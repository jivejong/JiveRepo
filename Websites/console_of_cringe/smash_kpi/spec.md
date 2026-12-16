<requirements_spec source="user_chat" version="1.0" project="smash-kpi">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Smash TV (1990) twin-stick game-show arena shooter ("SMASH KPI", Console of Cringe #04) where a startup Founder/PM survives 4-door waves of Reply-Guys and Thought-Leader Clones, collects Series A Term Sheets and temporary weapons, and defeats the Mutoid Board Member boss within 55 seconds.</idea>
<problem>Founders, PMs, and tech workers need a fast, zero-install 55-second satirical arcade game capturing the manic game-show absurdity of startup fundraising, LinkedIn clout chasing, and board-level OKR pressure.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, supports simultaneous twin-stick movement and 360-degree firing, resolves across 2 wave rounds and a Round 3 boss fight within 55.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: controls movement with WASD and firing with Arrow keys or mouse/touch aiming, collects game-show loot, defeats the Round 3 Mutoid Board Member, and copies the exit scorecard.</actor>
<actor>Maintainer: refines smash-kpi.html locally in an IDE using this specification and smash-kpi-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given smash-kpi.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Simultaneous twin-stick movement and directional/cursor firing</title>
<statement>The player MUST be able to move in 8 directions via WASD while independently firing studio weapons in 8 directions via Arrow keys or at any 360-degree angle via mouse or touch cursor aiming.</statement>
<verification>
<criterion>Given state.phase is PLAYING, when KeyD and ArrowUp are held simultaneously, then the player moves rightward while firing upward bolts.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Four-door contestant wave spawning across Rounds 1 and 2</title>
<statement>Rounds 1 and 2 MUST spawn waves of REPLY_GUY, THOUGHT_LEADER, and MICROMANAGER enemies from the four studio arena doors (TOP, BOTTOM, LEFT, RIGHT) and advance to the next round once all wave enemies are eliminated.</statement>
<verification>
<criterion>Given state.stage is 1 and state.waveEnemiesRemaining plus state.enemies.length reaches 0, then startStage(2) initiates Round 2.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Game-show prize pickups and temporary weapon power-ups</title>
<statement>Collecting floor pickups MUST award valuation points and increment state.prizesGrabbed, and weapon pickups (SPREAD_10X for 5-way fan fire, OKR_LASER for 2-damage piercing bolts) MUST equip the player for 7.5 seconds.</statement>
<verification>
<criterion>Given the player collides with a SPREAD_10X pickup, then p.weapon becomes 'SPREAD_10X', p.weaponTimer is set to 7.5s, and fireStudioWeapon() emits 5 angled bolts.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>Round 3 Mutoid Board Member boss battle and 55-second broadcast clock</title>
<statement>Round 3 MUST spawn the Mutoid Board Member boss (95 HP) firing radial OKR rings and aimed spreads, ending the episode in victory when boss HP reaches 0 or ending in GAME_OVER when lives or the 55.0-second broadcast clock reach 0.</statement>
<verification>
<criterion>Given state.stage is 3 and state.boss.hp reaches 0, then endShow(true, 'IPO') opens the victory scorecard with "+$35M" exit bonus.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn exit announcement ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives valuation score, prizes grabbed, reply-guys blasted, live viewers, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Studio Arena Bounds: x in [56, 744], y in [62, 466] (688x404 logical px) with 4 entry doors at TOP (400,62), BOTTOM (400,466), LEFT (56,264), RIGHT (744,264).</contract>
<contract id="DC-02">Show &amp; Boss State: matchTimeRemaining = 55.0s, lives = 3, weaponTimer = 7.5s, Round 3 boss HP = 95, score displayed as Valuation $(score/100).toFixed(1)M.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Multi-room branching TV floor maps (condensed into a punchy 3-round single-studio 55-second episode).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Cash &amp; Prizes Room" bonus round when collecting 10+ Term Sheets in a single episode.</item>
<item priority="later">Add localStorage high-valuation persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (55.0s broadcast clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">All six cabinets in the Console of Cringe arcade suite (#00 through #05) are now complete with zero external dependencies.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Would you like to build a unified Console of Cringe Arcade Launcher / Cabinet Selector page, or refine any of the six individual cabinets next?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of SMASH KPI (Console of Cringe #04) implementing the Smash TV game-show arena shooter and Mutoid Board Member boss fight with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>SMASH KPI v1.0 specification locks the 4-door Smash TV studio arena, game-show loot/weapons, Round 3 Mutoid Board Member boss, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>