<requirements_spec source="user_chat" version="1.0" project="sandbox-qix-26">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS territory-claiming arcade game inspired by 1981 Qix, where the player draws Guardrail firewalls across a server cluster grid to trap rogue autonomous AI agents ("The Qix") to 75% containment.</idea>
<problem>Tech workers need a fast, zero-install browser game satirizing AI agent containment, SOC2 compliance audits, stale PR fuses, and relentless Slack ping interruptions.</problem>
<success>Opens directly in any modern browser with zero external dependencies, flood-fills enclosed regions without stranding the player cursor, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn compliance scorecard to the clipboard.</success>
<actors>
<actor>Player: navigates the server cluster grid via Arrow/WASD keys or on-screen D-pad, toggles Shift for 2x SOC2 gold drawing, avoids rogue AI agents and Slack Sparx, and copies the compliance scorecard.</actor>
<actor>Maintainer: refines index.html locally in an IDE using this specification and engineering_log.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No build pipeline or automated test runner is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, and procedural Web Audio API synthesis with zero external runtime dependencies.</statement>
<verification>
<criterion>Given index.html opened with network access disabled, when a game run is played, then zero script or audio loading errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>140x80 grid territory capture via BFS void flood-fill</title>
<statement>When the player ventures from a walkable border into the void and reconnects to a safe border, the system MUST flood-fill all void cells not reachable from any active Qix agent and convert them into claimed territory.</statement>
<verification>
<criterion>Given a closed trail loop separating a void pocket from AUTOGPT-9, when completeGuardrailLoop() executes, then the pocket cells change from CELL_VOID (0) to CELL_FAST (2) or CELL_SLOW (3) and state.claimedPct increases proportionally.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Fast Draw (1x) vs. SOC2 Gold Slow Draw (2x) and Stale PR Fuse</title>
<statement>Drawing without Shift MUST claim cyan territory at 42 cells/sec for 1x points, holding Shift MUST claim gold SOC2 territory at 23 cells/sec for 2x points, and hesitating mid-draw for over 0.65 seconds MUST ignite a burning Stale PR Fuse along the open trail.</statement>
<verification>
<criterion>Given the player completes a loop with drawSlow = true, then awarded points equal 2x basePts and state.slowZonesCount increments by 1.</criterion>
<criterion>Given the player stops moving while drawing for more than 0.65s until fuseIndex reaches the player, then killPlayer() triggers with "STALE PR FUSE BURNED YOU!".</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Cursor border-snap and traversal safety</title>
<statement>After closing any guardrail loop and normalizing interior borders, the system MUST snap the player marker onto the nearest active CELL_BORDER if its cell became interior fill, and MUST allow non-drawing traversal across claimed cells so the cursor never strands.</statement>
<verification>
<criterion>Given the player closes a corner loop that turns their standing cell into CELL_FAST or CELL_SLOW, when completeGuardrailLoop() finishes, then state.grid[idx(p.gx, p.gy)] equals CELL_BORDER and directional inputs move the cursor immediately.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>Rogue AI agent (Qix) and Slack Ping (Sparx) hazards</title>
<statement>Touching an active unfinished trail with any Qix agent or colliding with a perimeter Slack Ping Sparx while vulnerable MUST sever the connection, clear the unfinished trail, decrement lives, and trigger GAME_OVER at 0 lives.</statement>
<verification>
<criterion>Given p.drawing is true and p.invulnTimer &lt;= 0, when an agent comes within radius + 3 px of any trail cell, then state.lives decreases by 1 and trail cells revert to CELL_VOID.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>75% containment cluster clear and multi-agent escalation</title>
<statement>Reaching 75.0% claimed grid area MUST award a cluster clear bonus and advance to the next server cluster level, spawning a second rogue AI agent (SCRAPER-X) on Level 2+ and a third Slack Sparx on Level 3+.</statement>
<verification>
<criterion>Given state.claimedPct reaches >= 75.0 on Level 1, when LEVEL_CLEAR finishes, then initLevel(2) spawns 2 Qix agents in state.qixAgents.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="F-07" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The game-over scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn compliance report ending with "GET BACK TO WORK!" to the clipboard.</statement>
<verification>
<criterion>Given state.phase transitions to GAME_OVER, when the user clicks "COPY LINKEDIN SCORECARD", then the clipboard receives the compliance score, max containment %, level, SOC2 gold zones, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Playfield Grid: 140 columns x 80 rows (5x5 logical px per cell = 700x400 board at offset x=50, y=66) stored in a 11,200-byte Uint8Array with states 0=VOID, 1=BORDER, 2=FAST, 3=SLOW, 4=TRAIL.</contract>
<contract id="DC-02">Level Progression: TARGET_PCT = 75.0; agentCount = level >= 2 ? 2 : 1; sparxCount = level >= 3 ? 3 : 2.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Diagonal line drawing or curved Bézier guardrails (orthogonal 4-way grid movement only).</item>
<item>External JS libraries, sprite sheets, or backend scoreboards.</item>
</non_goals>

<later>
<item priority="could">Remove the residual Google Fonts link tags in index head for 100% offline CSS compliance.</item>
<item priority="later">Add localStorage high-score persistence across browser reloads.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="chosen" area="technical">C3: Logical canvas fixed at 800x500 with clamped dt <= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">BFS flood-fill runs in under 2ms on an 11,200-cell Uint8Array, maintaining 60 FPS during large territory captures.</assumption>
<debt status="open">Lines 7-9 of index.html reference fonts.googleapis.com; remove in IDE polish pass for strict offline cleanliness.</debt>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Should Qix split-mode (splitting 2 agents into 4 for a score multiplier) be added in a v1.1 IDE pass?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-007">Standalone cabinet specification extracted for index.html covering 140x80 BFS territory capture, 2x SOC2 slow draw, Stale PR Fuse, cursor border-snap fix, and GET BACK TO WORK! sign-off.</entry>
<entry version="note" date="2026-12-25" r_ids="none">The Google Fonts link tags are removed from index.html, closing the debt and later items about them (engineering log L-006).</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-07 map cleanly to R-001 through R-007.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">All constraints carry basis and area attributes.</check>
<summary>SANDBOX: QIX-26 v1.0 specification locks the 140x80 grid territory engine, cursor snap safety, and LinkedIn compliance scorecard contracts for IDE refinement.</summary>
</gate_report>
</requirements_spec>