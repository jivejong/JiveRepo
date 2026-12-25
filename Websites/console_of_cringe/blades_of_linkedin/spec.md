<requirements_spec source="user_chat" version="1.0" project="blades-of-linkedin">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS 8-bit arcade game inspired by Blades of Steel and Rock 'Em Sock 'Em Robots, pitting a Candidate, Recruiter, or Hiring Manager bot against an automated ATS/hiring filter in a 45-second rink and button-mashing packet brawl.</idea>
<problem>Job seekers, recruiters, and hiring managers need a fast, satirical 30-to-60-second LinkedIn mini-game that captures the absurdity of AI-generated resumes colliding with automated applicant tracking filters without requiring installs or external assets.</problem>
<success>Opens directly in any modern browser with zero external dependencies, resolves every match cleanly within 45.0 seconds or first to 3 points, preserves player movement control across phase transitions, displays "GET BACK TO WORK!" on game over, and copies a formatted LinkedIn scorecard to the clipboard.</success>
<actors>
<actor>Player: selects Candidate, Recruiter, or Hiring Manager, skates/passes/shoots on the rink, mashes packets during brawls, and copies the end-of-match LinkedIn scorecard.</actor>
<actor>Maintainer: refines index.html locally in an IDE using this specification and engineering_log.md.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No build pipeline or automated test runner is configured because the cabinet ships as a single standalone HTML file (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Zero-dependency single-file HTML5 cabinet</title>
<statement>The system MUST be delivered as a single self-contained HTML file using an 800x500 logical canvas, inline CSS, vanilla JavaScript, and procedural Web Audio API synthesis with zero external runtime dependencies.</statement>
<verification>
<criterion>Given index.html opened with network access disabled, when a full 45-second match is played, then zero script or audio loading errors occur and all rendering and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Playable role selection</title>
<statement>The title screen MUST allow the player to select among three playable roles—Candidate ([1]), Recruiter ([2]), and Hiring Manager ([3])—each with distinct visual colors, opponent labels, and buzzword packet pools.</statement>
<verification>
<criterion>Given the game is on the TITLE screen, when the player presses 1, 2, or 3 (or clicks a role card), then state.selectedRole updates immediately and subsequent rink and brawl entities use that role's label, colors, and buzzwords.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>45-second match clock and first-to-3 mercy rule</title>
<statement>Every match MUST run against a visible 45.0-second countdown clock and terminate immediately if either team reaches 3 total points (goals plus brawl KOs) or when the clock reaches 0.0 seconds.</statement>
<verification>
<criterion>Given an active match, when state.rinkScoreBlue or state.rinkScoreRed reaches 3, or state.matchTimeRemaining reaches 0.0, then the match transitions to MATCH_OVER and opens the scorecard overlay.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Rink passing and dedicated shooting without self-recapture</title>
<statement>On the job market rink, pressing Space MUST pass the Resume PDF puck to the player's teammate without the passer immediately re-catching it, and pressing Shift or X MUST fire a direct slapshot toward the opponent's Inbox net.</statement>
<verification>
<criterion>Given the player holds the Resume puck on the rink, when Space is pressed, then the puck spawns outside the passer's collision radius with pickupCooldown &gt; 0 and travels toward the teammate; when Shift or X is pressed, then the puck travels toward x=758.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>Two-bump fight trigger and loud clear FIGHT! callout</title>
<statement>Body-checking an opponent bot twice on the rink (or pressing C) MUST trigger a Blades of Steel screen flash, play a loud, clear, natural-pitch "FIGHT!" announcement, and transition into the close-up packet brawl.</statement>
<verification>
<criterion>Given state.clashCount is 1 on the rink, when the player collides with a Red bot after bumpCooldown expires, then state.phase transitions to FIGHT_INTRO, sfxFightVoice() triggers, and after 1.15s state.phase transitions to BRAWL.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Button-mashing packet brawl with responsive HP drain and 429 overheat</title>
<statement>During a brawl, non-repeating taps of Space (or clicks on the mash button) MUST fire buzzword packets that push the collision beam and visibly reduce the opponent's hit point bar, while triggering a 0.7-second 429 Rate Limit cooldown if mashing exceeds 12 CPS.</statement>
<verification>
<criterion>Given an active brawl, when the player taps Space repeatedly at ~5–8 CPS, then state.brawl.beamPos advances past 0.52, state.brawl.redHP decreases visibly on the HUD bar, and reaching 0 HP pops the opponent's head on a spring.</criterion>
<criterion>Given the player exceeds 12 CPS until overheat reaches 100, then overheatedTimer is set to 0.7s and "429 RATE LIMIT!" is displayed.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="F-07" status="active">
<title>Post-fight control preservation and Workday Penalty Box</title>
<statement>After any brawl concludes, the player MUST retain immediate directional skating control upon returning to the rink, while a losing AI team is locked in the Workday Penalty Box for 5.0 seconds.</statement>
<verification>
<criterion>Given a brawl ends in KO and transitions back to RINK, when the player presses Arrow or WASD keys, then the player bot moves immediately with zero freeze lock and any previously stuck keys are cleared.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="must" source="F-08" status="active">
<title>Mandatory GET BACK TO WORK! sign-off and LinkedIn scorecard copy</title>
<statement>The match-over overlay MUST prominently display "GET BACK TO WORK!" and copy a multi-line summary (role, result, match time, peak CPS, packets fired, career record, and "GET BACK TO WORK!") to the clipboard when clicked.</statement>
<verification>
<criterion>Given the scorecard overlay is active, when the user clicks "COPY LINKEDIN SCORECARD", then the clipboard receives the formatted match telemetry ending with "GET BACK TO WORK!".</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Match State: phase in {'TITLE','RINK','FIGHT_INTRO','BRAWL','KO','MATCH_OVER'}, selectedRole in {'CANDIDATE','RECRUITER','MANAGER'}, matchTimeRemaining initialized to 45.0s, targetScore = 3.</contract>
<contract id="DC-02">Brawl State: timer = 10.0s, blueHP = 100, redHP = 100, beamPos in [0.14, 0.86] (0.50 center; >=0.52 drains redHP, <=0.48 drains blueHP), AI cadence = 4.6 CPS steady / 6.8 CPS surge.</contract>
<contract id="DC-03">Clipboard Scorecard Payload: plain-text block copied via hidden textarea + document.execCommand('copy'), terminating with "GET BACK TO WORK!".</contract>
</data_contracts>

<non_goals>
<item>Online multiplayer matchmaking or backend leaderboards.</item>
<item>External JS frameworks, bundlers, or sprite sheet files.</item>
<item>Persistent cross-session database storage.</item>
</non_goals>

<later>
<item priority="could">Remove the residual Google Fonts link tags in index head for 100% offline CSS compliance.</item>
<item priority="later">Add localStorage persistence for career win-loss record.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C2: Match length must fit a 30-to-60-second LinkedIn break (45.0s clock).</constraint>
<constraint basis="given" area="technical">C3: End-of-game screen must display "GET BACK TO WORK!".</constraint>
<constraint basis="chosen" area="technical">C4: Logical canvas resolution fixed at 800x500 with clamped dt <= 0.05s and window blur key reset.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Web Speech API voice selection falls back cleanly to Web Audio arcade tones when speechSynthesis voices are unavailable.</assumption>
<debt status="open">Lines 7-9 of index.html reference fonts.googleapis.com; remove in IDE polish pass for strict offline cleanliness.</debt>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Should a dedicated goalie bot be added to each Inbox net or keep the current open-net power play dynamic?</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-008">Standalone cabinet specification extracted for index.html reflecting final 45s match pacing, role selector, fixed passing/shooting, natural FIGHT! voice, post-fight control fix, and GET BACK TO WORK! sign-off.</entry>
<entry version="note" date="2026-12-25" r_ids="none">The Google Fonts link tags are removed from index.html, closing the debt and later items about them (engineering log L-009).</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-08 map cleanly to R-001 through R-008.</check>
<check n="2" result="pass">All requirements include RFC-2119 keywords and observable verification criteria.</check>
<check n="3" result="pass">All constraints carry basis and area attributes.</check>

<summary>Blades of LinkedIn v1.0 specification captures the complete playable 45-second arcade state machine and telemetry contracts for IDE refinement.</summary>
</gate_report>
</requirements_spec>
