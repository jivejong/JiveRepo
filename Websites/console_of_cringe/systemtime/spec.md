<requirements_spec source="user_chat" version="1.0" project="systemtime-stack-builder">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS BurgerTime (1982) platform-ladder arcade game ("SYSTEMTIME: STACK BUILDER", Console of Cringe #08) where Chef Architect walks across 4-segment architecture layers (FRONTEND, GATEWAY, VECTOR DB, POSTGRES) to drop and stack them onto three Prod Cluster trays while evading or crushing Tech Debt Hotdogs, Scope Creep Pickles, and 0-Day CVE Eggs within 60 seconds.</idea>
<problem>System architects and backend engineers need a fast, zero-install 60-second satirical arcade game capturing the chaos of assembling a production stack while dodging legacy tech debt and unpatched CVEs without external libraries or assets.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, supports multi-tier platform and ladder traversal, drops 4-section architecture layers onto 3 Prod Trays within 60.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: controls Chef Architect across horizontal walkways and vertical ladders, steps across 4-section stack layers, throws Hotfix Pepper stuns, and copies the architecture scorecard.</actor>
<actor>Maintainer: refines systemtime-stack-builder.html locally in an IDE using this specification and systemtime-stack-builder-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given systemtime-stack-builder.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Multi-tier walkway and vertical ladder traversal</title>
<statement>Chef Architect MUST walk horizontally along defined walkway segments on 5 architecture floors and climb vertically along 7 connecting ladders via Arrow or WASD keys.</statement>
<verification>
<criterion>Given Chef Architect is within 13px of a ladder's x-coordinate and presses ArrowUp or KeyW, then p.onLadder becomes true and p.y moves smoothly toward topFloor.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Four-segment layer stepping, gravity drops, and chain cascades</title>
<statement>Walking across all 4 horizontal segments of an architecture layer MUST trigger a downward drop, carrying or squashing enemies in its path, triggering chain drops when landing on stationary layers below, and settling onto the column's Prod Cluster tray.</statement>
<verification>
<criterion>Given a layer where all 4 elements of layer.steps become true, then triggerLayerDrop() sets layer.falling = true and moves the layer downward until reaching layer.targetY or cascading into another layer.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Pursuing enemy AI, Hotfix Pepper stun charges, and Uptime Coffee bonus</title>
<statement>Tech Debt Hotdogs, Scope Creep Pickles, and 0-Day CVE Eggs MUST navigate walkways and ladders toward Chef Architect, while pressing Space with peppers held MUST deploy a 0.65-second stun cloud that freezes overlapping enemies for 3.5 seconds.</statement>
<verification>
<criterion>Given state.peppers >= 1 during PLAYING, when Space is pressed, then state.peppers decrements by 1 and enemies within 44px of state.pepperCloud have stunTimer set to 3.5s.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>60-second deploy clock and 3-stack victory condition</title>
<statement>Active play MUST enforce a 60.0-second deploy countdown clock, ending in victory when all 12 layers across the 3 Prod Cluster trays have settledOnTray === true or ending in GAME_OVER when lives or the 60.0-second clock reach 0.</statement>
<verification>
<criterion>Given all 12 layers in state.layers have settledOnTray === true, then endGame(true, 'STACKED') triggers the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn Architecture Report ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives architect score, prod stacks assembled, layers dropped, tech debt crushed, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">System Diagram Geometry: 5 floors at Y = {108, 184, 260, 336, 412}, tray baseline at Y = 456, 7 ladders at X = {96, 244, 312, 400, 488, 556, 704}, and 3 stack columns at X = {170, 400, 630}.</contract>
<contract id="DC-02">Stack &amp; Resource State: 12 total layers (3 columns x 4 layers), matchTimeRemaining = 60.0s, lives = 3, starting peppers = 3, pepper stun duration = 3.5s.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Multiple selectable blueprint maps (condensed into a balanced 3-tray 60-second full-stack diagram).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Microservices Split" second stage with 4 Prod Cluster trays and 5 architecture layers per stack.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (60.0s deploy clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">4-segment layer depress steps plus cascade drops faithfully reproduce 1982 BurgerTime risk-reward routing.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Which cabinet from the second wave should be one-shotted next: #09 Tempest of Bugs, #10 Mappy: Bug Finder, #11 Frogger: ATS Gauntlet, or #12 Tap Out: Deploy Friday?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of SYSTEMTIME: STACK BUILDER (Console of Cringe #08) implementing the 1982 BurgerTime architecture stack builder with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>SYSTEMTIME: STACK BUILDER v1.0 specification locks the 5-tier BurgerTime system diagram, 4-segment layer cascade physics, Hotfix Pepper stuns, 60s clock, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>