<requirements_spec source="user_chat" version="1.0" project="tap-out-deploy-friday">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Tapper (1983) four-lane saloon arcade game ("TAP OUT: DEPLOY FRIDAY", Console of Cringe #12) where the player tends four microservice bars (AUTH-SVC, API-GW, BILLING, PROD-DB) at 4:55 PM on Friday, sliding Hotfix Pitchers to thirsty SREs, catching returning empty 404 Mugs, collecting LGTM Tips, and surviving the Shift 2 Incident Outage Bus within 55 seconds.</idea>
<problem>On-call engineers and release managers need a fast, zero-install 55-second satirical arcade game capturing the frantic multitasking of 1983 Tapper reimagined as surviving a Friday 4:55 PM production deploy without external libraries or assets.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, enforces classic Tapper pitcher-waste and empty-mug shatter penalties, resolves across 2 shifts within 55.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: switches across 4 microservice bars, pours and slides Hotfix Pitchers, dashes along bars to catch returning 404 Mugs and LGTM Tips, and copies the Friday Deploy scorecard.</actor>
<actor>Maintainer: refines tap-out-deploy-friday.html locally in an IDE using this specification and tap-out-deploy-friday-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given tap-out-deploy-friday.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Four-bar tap warping, counter dashing, and Hotfix Pitcher pouring</title>
<statement>Pressing Up/Down (or W/S) MUST warp the bartender to the adjacent bar's tap (modulo 4), Left/Right (or A/D) MUST move the bartender horizontally along the active bar, and Space MUST snap back to the tap and slide a Hotfix Pitcher leftward at -430 px/s.</statement>
<verification>
<criterion>Given state.player.lane is 1 during PLAYING, when ArrowDown is pressed, then p.lane becomes 2 and p.x equals BARS[2].tapX (715).</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>SRE pushback, returning 404 Mug catching, and Tapper shatter penalties</title>
<statement>Intercepting a thirsty customer with a Hotfix Pitcher MUST push them leftward while slurping, either pacifying them out the door or spawning a returning empty 404 Mug that MUST be caught by the player before passing tapX, while full pitchers reaching doorX uncaught MUST fail the shift.</statement>
<verification>
<criterion>Given a returning 404 Mug reaches x &gt;= BARS[lane].tapX + 16 uncaught, then failBarShift() decrements state.lives by 1.</criterion>
<criterion>Given a full Hotfix Pitcher reaches x &lt;= BARS[lane].doorX - 12 without hitting a customer, then failBarShift() decrements state.lives by 1.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>LGTM Tips and Shift 2 Incident Outage Bus</title>
<statement>Served customers MAY leave LGTM Tip items on the counter worth +500 points when collected, and Shift 2 MUST trigger the Incident Outage Bus dumping 3 customers simultaneously onto each of the 4 bars.</statement>
<verification>
<criterion>Given Shift 1 completes with zero remaining customers and mugs, then startShift(2) spawns 12 customers (3 per bar across lanes 0..3) and activates busBannerTimer.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>55-second Friday deploy clock and 2-shift victory condition</title>
<statement>Active play MUST enforce a 55.0-second countdown clock across 2 shifts, ending in victory when Shift 2 clears or ending in GAME_OVER when lives or the 55.0-second clock reach 0.</statement>
<verification>
<criterion>Given state.shift is 2 and all customers and mugs clear within 55.0s, then endGame(true, 'SAVED') opens the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn Friday Deploy Log ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives on-call score, SREs pacified, 404 mugs caught, LGTM tips collected, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">4-Bar Perspective Layout: Y = {122, 214, 306, 398}, doorway X = {145, 125, 105, 85}, tap X = {675, 695, 715, 735} for AUTH-SVC, API-GW, BILLING, and PROD-DB.</contract>
<contract id="DC-02">Shift &amp; Physics State: matchTimeRemaining = 55.0s, maxShifts = 2, lives = 3, pitcher velocity = -430 px/s, returning 404 mug velocity = 215 + shift * 25 px/s.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Mid-shift Root Beer Tapper dance-break mini-game (condensed into a punchy 2-shift 55-second Friday deploy sprint).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "PagerDuty Distraction Dancer" that temporarily lures SREs backward when LGTM tips are collected.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (55.0s Friday deploy clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">All 12 cabinets (#00 through #12) in the expanded Console of Cringe arcade library are now built with standalone HTML, README, XML SPEC, and Engineering Log artifacts.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Would you like to build a unified Console of Cringe Arcade Cabinet Launcher (index.html) to browse and launch all 12 games, or refine any individual cabinet in your IDE?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of TAP OUT: DEPLOY FRIDAY (Console of Cringe #12) implementing the 1983 Tapper 4-lane microservice bar engine with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>TAP OUT: DEPLOY FRIDAY v1.0 specification locks the 4-bar Tapper microservice saloon, returning 404 Mug catches, Shift 2 Incident Outage Bus, 55s clock, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>