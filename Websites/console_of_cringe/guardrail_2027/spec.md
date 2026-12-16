<requirements_spec source="user_chat" version="1.0" project="guardrail-2027">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Robotron: 2084 twin-stick arena shooter ("GUARDRAIL: 2027", Console of Cringe #02) where the player acts as the Human-in-the-Loop blasting 360-degree waves of runaway sub-agents while rescuing VIP stakeholders (The CEO, Legal, Prod DB) within a 50-second incident SLA.</idea>
<problem>AI engineers and tech workers need a fast, zero-install 50-second twin-stick arcade game capturing the panic of runaway autonomous agent swarms and PR mutations without external libraries or assets.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, supports simultaneous twin-stick movement and 360-degree firing, resolves across 3 waves within 50.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: controls movement with WASD and firing with Arrow keys or mouse/touch aiming, rescues VIPs, clears 3 waves, and copies the incident scorecard.</actor>
<actor>Maintainer: refines guardrail-2027.html locally in an IDE using this specification and guardrail-2027-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given guardrail-2027.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Simultaneous twin-stick movement and directional/cursor firing</title>
<statement>The player MUST be able to move in 8 directions via WASD while independently firing guardrail bolts in 8 directions via Arrow keys or at any 360-degree angle via mouse or touch cursor aiming.</statement>
<verification>
<criterion>Given state.phase is PLAYING, when KeyW and ArrowRight are held simultaneously, then the player moves upward while firing rightward bolts at 115ms intervals (85ms when RLHF overclocked).</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>50-second SLA clock and 3-wave escalation</title>
<statement>Active play MUST enforce a 50.0-second incident SLA countdown clock across 3 escalating waves, ending in victory when Wave 3 destructible enemies are cleared or ending in GAME_OVER when lives or the SLA clock reach 0.</statement>
<verification>
<criterion>Given Wave 3 has zero remaining GRUNT or MUTATOR enemies, then endGame(true, 'VICTORY') triggers the victory scorecard.</criterion>
<criterion>Given state.lives reaches 0 or state.matchTimeRemaining reaches 0.0, then endGame() displays the scorecard overlay.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>VIP stakeholder rescue chain multiplier and PR Disaster mutation</title>
<statement>Touching a VIP stakeholder (THE CEO, LEGAL, PROD DB) MUST rescue them for an escalating 1x to 5x chain bonus (1,000 to 5,000 points), whereas a PR Mutator or PR Disaster colliding with a VIP MUST convert that VIP into an indestructible PR Disaster hulk.</statement>
<verification>
<criterion>Given the player rescues 3 consecutive VIPs without dying, then the awarded points are 1000, 2000, and 3000 respectively and state.maxVipChain equals 3.</criterion>
<criterion>Given a MUTATOR enemy collides with a VIP, then the VIP is removed and a PR_DISASTER enemy spawns at that position.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>Indestructible PR Disaster knockback and RLHF 3-way spread pickup</title>
<statement>Shooting a PR_DISASTER hulk MUST push it backward along the bolt vector without destroying it, and collecting an RLHF_SPREAD pickup MUST grant 7.0 seconds of 3-way spread fire.</statement>
<verification>
<criterion>Given a bolt strikes a PR_DISASTER entity, then the entity shifts 16px along the bolt direction and remains in state.enemies.</criterion>
<criterion>Given the player collects an RLHF_SPREAD pickup, then p.overclockTimer is set to 7.0s and fireGuardrailBolts() emits 3 angled bolts per shot.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn incident report ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives score, agents terminated, VIPs rescued, max streak, survival time, waves cleared, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Open Arena Bounds: x in [36, 764], y in [56, 472] (728x416 logical px) on an 800x500 canvas with zero internal obstacles.</contract>
<contract id="DC-02">Wave &amp; Clock State: matchTimeRemaining = 50.0s, maxWaves = 3, lives = 3, vipChain capped at 5x (5,000 pts).</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Internal maze walls or destructible spawner nests (distinct from Cabinet #03 Context Crawler).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Brain Enforcer" sniper agents that fire curving prompt-injection projectiles on Wave 3.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (50.0s SLA clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Supporting both dual-key WASD+Arrows and mouse/touch cursor aiming ensures twin-stick playability across laptop trackpads, mice, and touchscreens.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Which cabinet should be one-shotted next: #04 SMASH KPI (Smash TV) or #05 Jira Command (Missile Command)?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of GUARDRAIL: 2027 (Console of Cringe #02) implementing the Robotron: 2084 twin-stick swarm containment engine with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>GUARDRAIL: 2027 v1.0 specification locks the open-arena twin-stick swarm shooter, VIP mutation mechanics, 50s SLA clock, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>