<requirements_spec source="user_chat" version="1.0" project="console-of-cringe-launcher">
<goal>
<idea>A zero-dependency HTML5, CSS, and Vanilla JS 12-in-1 arcade cabinet selector ("CONSOLE OF CRINGE", index.html) that lets players browse all 12 games with animated CRT attract-mode previews and launch directly into ./{game_name}/index.html.</idea>
<problem>With 12 standalone HTML5 cabinets built, the library needs a unified coin-op menu matching the console_of_cringe/{game_name}/index.html directory layout without requiring a backend router or external dependencies.</problem>
<success>Opens directly in any modern browser with zero external network dependencies, navigates all 12 cabinets via keyboard or mouse/touch, resolves every launch link to ./{game_name}/index.html, and reinforces the "GET BACK TO WORK!" theme.</success>
<actors>
<actor>Player: browses the 12-cabinet roster, previews each game's premise and controls, and launches into ./{game_name}/index.html fullscreen or via the inline Cabinet Theater.</actor>
<actor>Maintainer: organizes the 12 game files into console_of_cringe/{game_name}/index.html folders in an IDE.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No build pipeline or static bundler is used because the cabinet ships as pure static HTML files (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Strict zero-dependency single-file HTML5 cabinet launcher</title>
<statement>The launcher MUST be delivered as a single self-contained index.html file using inline CSS, vanilla JavaScript, system monospace typography, and procedural Web Audio API synthesis with zero external network dependencies.</statement>
<verification>
<criterion>Given console_of_cringe/index.html opened with network access disabled, when browsing all 12 cabinets, then zero network requests or errors occur and all attract-mode animations and sound effects function.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Directory route mapping to ./{game_name}/index.html for all 12 cabinets</title>
<statement>Selecting any of the 12 cabinets MUST update the route readout, primary launch anchor, and inline theater target to ./{game_name}/index.html matching the user's folder structure.</statement>
<verification>
<criterion>Given cabinet #08 ("systemtime_stack_builder") is selected, then btnLaunchLink.getAttribute('href') equals "./systemtime_stack_builder/index.html".</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Keyboard, randomizer, and mouse/touch cabinet selection</title>
<statement>Players MUST be able to navigate the 12-game roster via ArrowUp/ArrowDown (or W/S), select a random cabinet via R, launch fullscreen via Enter or clicking INSERT COIN, and preview inline via CABINET THEATER.</statement>
<verification>
<criterion>Given index.html is active with the theater modal closed, when ArrowDown is pressed, then selectedIndex increments modulo 12 and the CRT preview updates immediately.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Mandatory GET BACK TO WORK! branding</title>
<statement>The launcher MUST display the "GET BACK TO WORK!" sign-off in both the selected cabinet's spec readout and the cabinet footer.</statement>
<verification>
<criterion>Given index.html is rendered, then "GET BACK TO WORK!" is visible on screen.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Folder Layout: root index.html at console_of_cringe/index.html linking to relative paths ./{folder}/index.html across all 12 folders: sandbox_qix_26, blades_of_linkedin, guardrail_2027, context_crawler, smash_kpi, jira_command, contextipede, systemtime_stack_builder, tempest_of_bugs, buggy_bug_finder, jobber_ats_gauntlet, and tap_out_deploy_friday.</contract>
</data_contracts>

<non_goals>
<item>Server-side directory scanning or dynamic manifest fetching (uses a static in-memory 12-cabinet registry so file:// protocol works offline without CORS errors).</item>
<item>External fonts, CSS frameworks, or JS libraries.</item>
</non_goals>

<later>
<item priority="could">Aggregate cross-cabinet high scores via optional localStorage keys.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Folder structure must follow console_of_cringe/{game_name}/index.html.</constraint>
<constraint basis="given" area="technical">C2: Standalone HTML with vanilla JS and CSS and zero external dependencies.</constraint>
<constraint basis="given" area="technical">C3: Mandatory "GET BACK TO WORK!" sign-off.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Using relative links (./{game_name}/index.html) works identically whether opened directly via file:// in a browser or served over HTTP.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">All 12 games and the root cabinet launcher are ready for local IDE organization.</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-15" r_ids="R-001 to R-004">Initial one-shot release of the Console of Cringe 12-in-1 Arcade Cabinet Launcher (index.html) mapped to ./{game_name}/index.html.</entry>
<entry version="note" date="2026-12-25" r_ids="none">The cabinet folders are sandbox_qix, blades_of_linkedin, guardrail_2027, context_crawler, smash_kpi, jira_command, contextipede, systemtime, tempest_of_bugs, buggy, jobber and tap_out. The longer names in R-002 and DC-01 are out of date.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-15">
<check n="1" result="pass">F-01 through F-04 map cleanly to R-001 through R-004.</check>
<check n="2" result="pass">All 12 folder routes verified against user directory specification.</check>
<summary>Console of Cringe Cabinet Launcher v1.0 provides a zero-dependency coin-op selector for all 12 games.</summary>
</gate_report>
</requirements_spec>