<requirements_spec source="user_chat" version="1.0" project="buggy-bug-finder">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Mappy (1983) multi-story platformer ("BUGGY: BUG FINDER", Console of Cringe #10) where Buggy the Observability Mouse bounces between 5 microservice floors on color-degrading Load-Balancer Trampolines to collect paired incident evidence while slamming Circuit Breaker and Microwave Pulse doors against Production Bugs and Chief Incident Goro within 60 seconds.</idea>
<problem>SREs and observability engineers need a fast, zero-install 60-second satirical arcade game capturing the frantic floor-hopping of 1983 Mappy reimagined as hunting down telemetry logs and root-cause evidence across a microservice tower.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, enforces 4-bounce trampoline degradation and mid-air shaft immunity, awards 2x paired evidence bonuses, resolves across 2 towers within 60.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: steers Buggy along 5 microservice floors and across 3 vertical trampoline shafts, slams Circuit Breaker doors, collects all 8 evidence items per tower, and copies the postmortem scorecard.</actor>
<actor>Maintainer: refines buggy-bug-finder.html locally in an IDE using this specification and buggy-bug-finder-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given buggy-bug-finder.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Five-floor traversal and 4-bounce Load-Balancer Trampolines with mid-air immunity</title>
<statement>Buggy MUST bounce vertically inside the 3 trampoline shafts, degrading trampoline color on each consecutive bounce (Green, Cyan, Yellow, Red) and snapping on the 4th consecutive bounce unless reset by landing on a solid floor, while granting mid-air enemy collision immunity inside shafts.</statement>
<verification>
<criterion>Given a shaft with bounces === 3, when Buggy lands at y >= 456, then shaft.broken becomes true and p.vy launches upward at -660 px/s.</criterion>
<criterion>Given p.inShaft is true, when Buggy passes an enemy in the same shaft, then damageBuggy() is not triggered.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Paired incident evidence collection with 2x back-to-back multiplier</title>
<statement>Collecting any of the 8 evidence items (4 matching pairs of UNIT_TEST, TELEMETRY, TRACE_LOG, ROOT_CAUSE) MUST award base points, and collecting the matching pair item immediately afterward MUST award 2x points and increment state.pairedSets.</statement>
<verification>
<criterion>Given state.lastCollectedKind equals 'UNIT_TEST', when Buggy collects the second 'UNIT_TEST' item, then state.score increases by 400 (2x 200) and state.pairedSets increments by 1.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Circuit Breaker stun doors and Microwave Trace Pulse waves</title>
<statement>Pressing Space near a floor door MUST swing it open, stunning adjacent bugs on standard Circuit Breaker doors and launching a floor-wide sweeping Trace Pulse wave on unused Microwave doors that sweeps away Production Bugs and Chief Incident Goro.</statement>
<verification>
<criterion>Given Buggy stands within 42px of an unused Microwave door on floor F, when Space is pressed, then state.pulses spawns a horizontal wave at FLOOR_Y[F] that sweeps intersecting enemies for +250 to +500 points.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>60-second audit clock and 2-tower progression</title>
<statement>Active play MUST enforce a 60.0-second audit countdown clock across 2 microservice towers, advancing to Tower 2 when all 8 evidence items are collected and ending in victory upon clearing Tower 2 or in GAME_OVER when lives or the 60.0-second clock reach 0.</statement>
<verification>
<criterion>Given state.tower is 2 and all 8 items in state.evidence have collected === true, then endGame(true, 'AUDITED') opens the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn Postmortem Report ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives observability score, evidence collected, paired sets, bugs blasted, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Microservice Tower Geometry: 5 floors at Y = {116, 194, 272, 350, 428}, tower walls at X = {54, 746}, and 3 trampoline shafts centered at X = {180, 400, 620} with half-width 28px and trampoline base at Y = 456.</contract>
<contract id="DC-02">Audit &amp; Trampoline State: max consecutive shaft bounces = 4, matchTimeRemaining = 60.0s, maxTowers = 2, lives = 3, 8 evidence items (4 pairs) per tower.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Side-scrolling wide mansion layouts (condensed into a full-tower 800x500 single-screen view for immediate spatial readability).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Goro Hiding Behind Evidence" bonus (+1,000 pts when collecting an item Chief Incident Goro is standing over).</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (60.0s audit clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Preserving 1983 Mappy's mid-air shaft immunity and 4-bounce trampoline limit creates authentic vertical escape tactics without complex controls.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Which of the final two cabinets should be one-shotted next: #11 Frogger: ATS Gauntlet or #12 Tap Out: Deploy Friday?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of BUGGY: BUG FINDER (Console of Cringe #10) implementing the 1983 Mappy microservice observability tower with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>BUGGY: BUG FINDER v1.0 specification locks the 5-floor Mappy observability tower, 4-bounce Load-Balancer trampolines, paired 2x evidence, Circuit Breaker doors, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>