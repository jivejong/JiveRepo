<requirements_spec source="user_chat" version="1.0" project="jobber-ats-gauntlet">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS Frogger (1981) grid-hopping arcade game ("JOBBER: ATS GAUNTLET", Console of Cringe #11) where the player guides a raw Resume.pdf across a 5-lane automated ATS highway and a 5-lane Recruiter InMail river into all five Hiring Manager bays within 55 seconds.</idea>
<problem>Job seekers and recruiters need a fast, zero-install 55-second satirical arcade game capturing the absurdity of keyword regex filters, ghost jobs, diving "we'll keep you on file" turtles, and hiring freezes without external libraries or assets.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, supports discrete 4-way grid hopping, resolves when all 5 Hiring Manager bays are filled or within 55.0 seconds, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: hops Resume.pdf across 13 grid rows via keyboard, on-screen D-pad, or touch swipes, escorts the Referral badge, fills all 5 Hiring Manager bays, and copies the application funnel scorecard.</actor>
<actor>Maintainer: refines jobber-ats-gauntlet.html locally in an IDE using this specification and jobber-ats-gauntlet-ENGINEERING_LOG.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated build pipeline is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given jobber-ats-gauntlet.html opened with network access disabled, when a full run is played to completion, then zero network requests or errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Discrete 13-row grid hopping and forward-progress scoring</title>
<statement>Pressing directional inputs MUST hop Resume.pdf one row vertically or 48px horizontally across rows 0 through 12, awarding +20 points each time the player reaches a new highest row during a life.</statement>
<verification>
<criterion>Given state.player.row is 12 and highestRowThisLife is 12, when ArrowUp is pressed, then p.row becomes 11, highestRowThisLife becomes 11, and state.score increases by 20.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Five-lane ATS highway hazards and five-lane InMail river traversal</title>
<statement>Colliding with any vehicle on rows 7 through 11 MUST reject the resume, while rows 1 through 5 MUST carry Resume.pdf horizontally on drifting InMail logs or non-submerged turtles and reject the resume if entering open river water or drifting out of bounds.</statement>
<verification>
<criterion>Given p.row is 3 and Resume.pdf stands on a log moving at +124 px/s, then p.x advances by 124 * dt each frame.</criterion>
<criterion>Given p.row is 2 and the turtle beneath Resume.pdf reaches Math.sin(divePhase) &gt; 0.78, then rejectResume() triggers.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Five Hiring Manager goal bays, Hiring Freeze gators, and Referral escort bonus</title>
<statement>Hopping from Row 1 into an open, gator-free Hiring Manager bay in Row 0 MUST mark that bay filled (+500 points, or +1,000 points if carrying the Row 3 Referral badge) and reset Resume.pdf to Row 12.</statement>
<verification>
<criterion>Given p.carryingReferral is true and Resume.pdf hops into an open ENG MGR bay, then state.baysFilled increments by 1, state.referralsEscorted increments by 1, and state.score increases by 1000.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>55-second requisition clock and 5-bay victory condition</title>
<statement>Active play MUST enforce a 55.0-second countdown clock, ending in victory when state.baysFilled reaches 5 or ending in GAME_OVER when lives or the 55.0-second clock reach 0.</statement>
<verification>
<criterion>Given state.baysFilled reaches 5 with 10.0s remaining, then state.score receives +350 time bonus and endGame(true, 'HIRED') opens the victory scorecard.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The end-of-run scorecard overlay MUST prominently display "GET BACK TO WORK!" and copy a formatted LinkedIn Application Funnel report ending with "GET BACK TO WORK!" to the clipboard when clicked.</statement>
<verification>
<criterion>Given scorecardOverlay is active, when "COPY LINKEDIN SCORECARD" is clicked, then the clipboard receives applicant score, hiring bays filled, referrals escorted, gauntlet time, and "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">13-Row Gauntlet Grid: row height = 33px starting at y = 56 (x in [40, 760]), horizontal hop step = 48px; Row 0 = 5 Hiring Bays at x = {112, 256, 400, 544, 688}, Rows 1..5 = River, Row 6 = Safe Median, Rows 7..11 = ATS Highway, Row 12 = Launchpad.</contract>
<contract id="DC-02">Gauntlet State: matchTimeRemaining = 55.0s, lives = 4, total goal bays = 5, base bay score = 500 pts, referral escort bonus = +500 pts.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Multi-level looping difficulty resets (condensed into a punchy 55-second 5-bay sprint).</item>
<item>External fonts, sprite sheets, audio files, or JS libraries.</item>
<item>LocalStorage persistence or online leaderboards.</item>
</non_goals>

<later>
<item priority="could">Add "Cover Letter Bonus" power-up shield that absorbs one ATS Regex collision.</item>
<item priority="later">Add localStorage high-score persistence.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="given" area="environment">C3: Target play session length is 30 to 60 seconds per game (55.0s clock).</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas fixed at 800x500 with clamped dt &lt;= 0.05s.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Discrete one-row-per-keypress hopping reproduces authentic 1981 Frogger timing across moving traffic and drifting river logs.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Ready to build the 12th and final cabinet in the Console of Cringe lineup: #12 Tap Out: Deploy Friday (Tapper 4:55 PM hotfix bar)?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-006">Initial one-shot release of JOBBER: ATS GAUNTLET (Console of Cringe #11) implementing the 1981 Frogger Resume.pdf crossing engine with zero external dependencies.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-06 map cleanly to R-001 through R-006.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">Zero external dependencies verified (no external fonts, scripts, or asset URLs).</check>
<summary>JOBBER: ATS GAUNTLET v1.0 specification locks the 13-row Frogger ATS highway, InMail river logs/turtles, 5 Hiring Manager bays, 55s clock, and mandatory GET BACK TO WORK! scorecard.</summary>
</gate_report>
</requirements_spec>