<requirements_spec source="user_chat" version="1.0" project="context-crawler">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Gauntlet-style dungeon crawler ("CONTEXT CRAWLER", Console of Cringe #03) where an AI Orchestrator fights through an enterprise stack maze, smashes agent spawners, preserves a constantly draining 128K Context Window, and reaches the PROD exit within 60 seconds.</idea>
<problem>Engineers orchestrating multi-agent workflows need a fast, zero-install 60-second satirical arcade game capturing the chaos of runaway sub-agent spawners, context window exhaustion, and accidentally destroying the API budget.</problem>
<success>Opens directly in any modern browser with zero external network requests, completes a 2-stage dungeon run within 60.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: selects an Orchestrator class (Prompt Wizard, Staff Valkyrie, or DevOps Warrior), navigates the server stack maze, blasts rogue bots and spawners, triggers Smart Purge potions, and copies the end-of-run scorecard.</actor>
<actor>Maintainer: refines context-crawler.html locally in an IDE using this specification and context-crawler-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given context-crawler.html opened with network access completely disabled, when a full run is played to completion, then zero network requests or errors occur and all visuals and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Playable Orchestrator class selection</title>
<statement>The title screen MUST allow the player to select among three Orchestrator classes—Prompt Wizard ([1]), Staff Valkyrie ([2]), and DevOps Warrior ([3])—each with distinct movement speed, fire rate, projectile damage, and starting Purge Potions.</statement>
<verification>
<criterion>Given state.phase is TITLE, when the player presses 1, 2, or 3 (or clicks a class card), then state.selectedClass updates and starting a run initializes player stats and potions from CLASSES[state.selectedClass].</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>60-second deploy clock and continuous Context Window drain</title>
<statement>Active play MUST enforce a 60.0-second deploy countdown clock and continuously drain state.contextTokens at 2.1K/sec (plus collision penalties), terminating the run in GAME_OVER if either reaches 0.</statement>
<verification>
<criterion>Given an active run, when state.contextTokens reaches 0 or state.matchTimeRemaining reaches 0.0, then finishRun(false) executes and displays the scorecard overlay.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Destructible agent spawners, rogue swarm bots, and Smart Purge potions</title>
<statement>Shooting spawners (AUTOGPT NEST, SLACK THREAD, HALLUCINATOR) MUST reduce their hit points and destroy them at 0 HP for +500 points, while pressing Shift or X with potions held MUST purge all active bots on screen and damage all spawners.</statement>
<verification>
<criterion>Given a spawner with hp &lt;= shotDamage, when hit by a player projectile, then state.spawnersDestroyed increments by 1 and the spawner is removed.</criterion>
<criterion>Given state.potionsHeld &gt;= 1 during PLAYING, when Shift or X is pressed, then state.potionsHeld decrements by 1 and state.agents becomes empty.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>Dungeon resources, destructible API Budget hazard, and PROD exit progression</title>
<statement>Collecting RAG Snacks MUST restore +28K context tokens, API Keys MUST unlock Firewall Doors ('D'), shooting an API Budget item MUST destroy it with a warning popup, and reaching the PROD exit ('E') on Stage 2 MUST complete the run in victory.</statement>
<verification>
<criterion>Given the player collides with a RAG_SNACK item, then state.contextTokens increases by 28 (capped at 160).</criterion>
<criterion>Given a player projectile collides with an API_BUDGET item, then the item is removed and "YOU SHOT THE API BUDGET!" is displayed.</criterion>
<criterion>Given state.stage is 2 and the player reaches tile 'E', then finishRun(true, 'DEPLOYED') opens the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn summary ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives class, score, spawners smashed, bots purged, run time, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Dungeon Grid: 20 columns x 12 rows (36x36 logical px per tile = 720x432 playfield at offset x=40, y=58) with tile codes '#' (wall), '.' (floor), 'D' (locked door), 'E' (PROD exit).</contract>
<contract id="DC-02">Resource &amp; Clock State: contextTokens initialized to 128.0 (max 160.0), continuous drain = 2.1/sec, matchTimeRemaining = 60.0s, max active agents = 28.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Procedural random dungeon generation (uses curated multi-room enterprise stack layouts).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add a third stack stage ("Multi-Region Failover") with a boss Orchestrator Deadlock entity.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (60.0s deploy clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">System monospace font stack ('Courier New', Courier, monospace) renders crisply offline with zero external font requests.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Which cabinet in the Console of Cringe lineup should be generated next: Guardrail 2026 (Robotron), SMASH KPI (Smash TV), or Jira Command (Missile Command)?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of CONTEXT CRAWLER (Console of Cringe #03) implementing the Gauntlet agentic swarm dungeon crawler with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>CONTEXT CRAWLER v1.0 specification locks the 20x12 Gauntlet dungeon crawler, 128K context drain, destructible spawners, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>