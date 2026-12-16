<requirements_spec source="user_chat" version="1.0" project="contextipede">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Centipede (1981) arcade shooter ("CONTEXTIPEDE", Console of Cringe #07) where the player pilots a Prompt Bar at the bottom of a 30x18 token grid, shooting winding Contextipede chains into Summarized Token Mushrooms while dodging Hallucination Spiders, Latency Fleas, and Prompt Injection Scorpions within 55 seconds.</idea>
<problem>AI engineers and prompt builders need a fast, zero-install 55-second satirical arcade game capturing the chaos of overflowing context windows, recursive tool-call splits, and prompt injections without external libraries or assets.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, splits Contextipede chains into independent heads upon mid-body hits, resolves across 3 waves within 55.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: steers the Prompt Bar via keyboard or mouse/touch in the lower maneuvering zone, fires Prune Beams, clears 3 context waves, and copies the pruning scorecard.</actor>
<actor>Maintainer: refines contextipede.html locally in an IDE using this specification and contextipede-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given contextipede.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Prompt Bar movement and Prune Beam firing in the lower maneuvering zone</title>
<statement>The player MUST control the Prompt Bar within the bottom 5 rows (rows 13 through 17) via Arrow/WASD keys or mouse/touch tracking, blocked by Summarized Token Mushrooms, and fire upward Prune Beams via Space or click.</statement>
<verification>
<criterion>Given state.phase is PLAYING, when the player moves upward, then p.y is clamped at GRID_Y + 13 * CELL + p.radius and blocked by adjacent mushrooms.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Contextipede chain movement, mid-body splitting, and mushroom conversion</title>
<statement>Shooting any segment of a Contextipede chain MUST destroy that segment, spawn a 4-HP Summarized Token Mushroom at that cell, and promote the trailing segment (if any) into an independent reversing SYS head.</statement>
<verification>
<criterion>Given a 12-segment chain in state.chains, when segment index 5 is struck by a bolt, then state.chains contains a 5-segment front chain and a 6-segment rear chain whose index 0 label is 'SYS'.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Hallucination Spider, Latency Flea, and Prompt Injection Scorpion enemies</title>
<statement>The simulation MUST spawn diagonal mushroom-eating Hallucination Spiders (awarding 300 to 900 proximity points), 2-hit vertical Latency Fleas that drop new mushrooms, and Wave 2+ Prompt Injection Scorpions that poison mushrooms into vertical dives.</statement>
<verification>
<criterion>Given a Contextipede head collides with a mushroom where poison === true, then seg.poisonDive becomes true and the segment descends vertically to PLAYER_MIN_ROW.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>55-second pruning clock and 3-wave progression</title>
<statement>Active play MUST enforce a 55.0-second countdown clock across 3 waves, ending in victory when Wave 3 chains reach 0 or ending in GAME_OVER when lives or the 55.0-second clock reach 0.</statement>
<verification>
<criterion>Given state.wave is 3 and state.chains.length reaches 0, then endGame(true, 'PRUNED') triggers the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn Context Report ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives pruning score, tokens summarized, threads split, hallucinations zapped, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Playfield Grid: 30 columns x 18 rows (24x24 logical px per cell = 720x432 board at offset x=40, y=56); player zone spans rows 13..17.</contract>
<contract id="DC-02">Wave &amp; Clock State: matchTimeRemaining = 55.0s, maxWaves = 3, lives = 3, initial mushrooms = 36 (4 HP each), max simultaneous bolts = 3.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Trackball hardware acceleration curves (uses direct keyboard and mouse/touch positioning).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Context Compaction Bomb" pickup that converts all poisoned mushrooms back into healthy blue mushrooms.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (55.0s pruning clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Restoring damaged mushrooms on player life loss matches 1981 Centipede rules and awards +10 points per restored mushroom.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Which cabinet from the second wave should be one-shotted next: #08 BurgerTime: Stack Builder, #09 Tempest of Bugs, #10 Mappy: Bug Finder, #11 Frogger: ATS Gauntlet, or #12 Tap Out: Deploy Friday?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of CONTEXTIPEDE (Console of Cringe #07) implementing the 1981 Centipede token-pruning engine with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>CONTEXTIPEDE v1.0 specification locks the 30x18 Centipede token grid, mid-chain thread splitting, Spider/Flea/Scorpion hazards, 55s clock, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>