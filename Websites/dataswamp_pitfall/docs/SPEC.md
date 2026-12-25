<requirements_spec source="user_chat" version="0.1" project="The Data Swamps of Northwind">

<goal>
<idea>A retro Atari 2600-inspired Pitfall! clone themed around legacy databases, where Query Harry traverses a data swamp and underground server tunnels to recover 12 data treasures.</idea>
<problem>The owner wants a fast, playable Pitfall! clone delivered as a single-file web application using pure HTML, CSS, and Vanilla JavaScript with zero frameworks or external assets.</problem>
<success>Every active requirement is verified on desktop and mobile browsers; the application runs directly from a single self-contained HTML file with no third-party JavaScript, images, or audio files.</success>
<actors>
<actor>The owner, playing and demonstrating the zero-dependency web app.</actor>
<actor>Anyone who opens the HTML file or visits a hosted copy.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="user" status="active">
<title>Start expedition</title>
<statement>The game MUST present a start overlay on load and begin active play when the player starts the expedition.</statement>
<verification>
<criterion>Given a fresh load, when the page finishes loading, then the start overlay is visible with title, instructions, and a Start Expedition button, and the countdown timer is not running.</criterion>
<criterion>Given the start overlay, when I click Start Expedition, then the overlay hides, Query Harry spawns in Sector 01 on the surface, and the 10:00 timer begins counting down.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="user" status="active">
<title>Pause and resume</title>
<statement>The game MUST allow the player to pause and resume active play.</statement>
<verification>
<criterion>Given active play, when I press P, Esc, or click the Pause button, then movement, hazards, and the countdown timer freeze and the Pause overlay appears.</criterion>
<criterion>Given the Pause overlay, when I press P, Esc, or click Resume, then play continues from the exact state where it paused.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="user" status="active">
<title>Reset expedition</title>
<statement>The game MUST allow the player to reset the expedition to its initial state at any time.</statement>
<verification>
<criterion>Given active play, pause, game over, or victory, when I click Reset or Play Again, then score resets to 2000, lives reset to 3, timer resets to 10:00, all 12 treasures are restored, and Query Harry returns to Sector 01.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="user" status="active">
<title>Sixteen-sector looping world</title>
<statement>The game MUST provide 16 deterministic sectors that wrap horizontally in both directions.</statement>
<verification>
<criterion>Given Query Harry is in Sector 16, when I walk past the right edge of the screen, then Query Harry enters Sector 01 from the left edge.</criterion>
<criterion>Given Query Harry is in Sector 01, when I walk past the left edge of the screen, then Query Harry enters Sector 16 from the right edge.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="user" status="active">
<title>Surface and underground layers</title>
<statement>Each sector MUST render both a Surface Swamp layer and an Underground Server Tunnel layer simultaneously.</statement>
<verification>
<criterion>Given any sector, when I view the screen, then the surface swamp occupies the upper playfield and the underground server tunnel occupies the lower playfield.</criterion>
<criterion>Given Query Harry moves between layers, when I check the HUD, then the layer indicator updates between SURFACE SWAMP and SERVER TUNNEL.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="user" status="active">
<title>Run and jump movement</title>
<statement>Query Harry MUST be able to run left and right and jump on both layers.</statement>
<verification>
<criterion>Given Query Harry is on solid ground, when I hold Left or Right (or A/D), then Query Harry runs in that direction with a running animation.</criterion>
<criterion>Given Query Harry is on solid ground, when I press Space (or Up/W), then Query Harry jumps upward and lands under gravity.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="user" status="active">
<title>Ladder climbing</title>
<statement>Query Harry MUST be able to climb ladders up and down between the surface and underground layers.</statement>
<verification>
<criterion>Given a sector with a ladder and Query Harry aligned at the top, when I press Down (or S), then Query Harry climbs down into the underground tunnel.</criterion>
<criterion>Given Query Harry is aligned at the bottom of a ladder underground, when I press Up (or W), then Query Harry climbs up to the surface.</criterion>
<criterion>Given a sector with an open ladder hole, when Query Harry drops into the hole without climbing, then Query Harry lands safely in the underground tunnel.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="must" source="user" status="active">
<title>Swinging fiber vines</title>
<statement>In sectors with a fiber vine, Query Harry MUST be able to grab the swinging vine in mid-air and release it to cross wide swamps.</statement>
<verification>
<criterion>Given a sector with a fiber vine, when I jump into the glowing tip of the vine, then Query Harry latches on and swings with the vine's pendulum arc.</criterion>
<criterion>Given Query Harry is swinging on a vine, when I press Jump or Down, then Query Harry releases the vine with horizontal momentum and cannot immediately re-grab for a brief cooldown.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="user" status="active">
<title>Rolling legacy logs</title>
<statement>Rolling legacy logs MUST travel across the surface and penalize Query Harry on contact without costing a life.</statement>
<verification>
<criterion>Given a rolling legacy log, when Query Harry collides with it while not invulnerable, then 100 points are deducted (floor 0), a brief trip stun occurs, and a toast notification appears.</criterion>
<criterion>Given a rolling legacy log, when Query Harry jumps cleanly over it, then no points are lost.</criterion>
</verification>
</requirement>

<requirement id="R-010" priority="must" source="user" status="active">
<title>Null pointer pits and wide swamps</title>
<statement>Falling into an active Null Pointer Pit or Wide Swamp MUST cost Query Harry one life.</statement>
<verification>
<criterion>Given a Null Pointer Pit sector, when time passes, then the pit expands and shrinks on a continuous cycle.</criterion>
<criterion>Given Query Harry steps into an open Null Pointer Pit or Wide Swamp, when Harry falls below the surface line, then one life is lost and Harry respawns on the safe ledge of the current sector.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="user" status="active">
<title>Data gators</title>
<statement>Data Gators MUST alternate between closed jaws (safe to stand on) and open jaws (lethal on contact).</statement>
<verification>
<criterion>Given a Data Gator basin with jaws closed, when Query Harry lands on a gator's head, then Harry stands safely and can jump to the next gator or ledge.</criterion>
<criterion>Given Query Harry is on or lands on a gator when its jaws are open, when contact occurs, then one life is lost.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="must" source="user" status="active">
<title>Underground syntax scorpions and firewall walls</title>
<statement>Underground tunnels MUST enforce firewall brick walls as solid barriers and treat patrolling syntax scorpions as lethal hazards.</statement>
<verification>
<criterion>Given an underground firewall brick wall, when Query Harry walks into it, then movement is blocked and Harry cannot pass through.</criterion>
<criterion>Given a patrolling syntax scorpion, when Query Harry touches it while not invulnerable, then one life is lost.</criterion>
</verification>
</requirement>

<requirement id="R-013" priority="must" source="user" status="active">
<title>Twelve collectible treasures</title>
<statement>The world MUST contain 12 distinct treasures across surface and underground layers that award points and increment the treasure counter when collected.</statement>
<verification>
<criterion>Given an uncollected treasure, when Query Harry touches it, then it disappears, its point value (2000 to 5000) is added to the score, the HUD treasure counter increments, and a toast displays the item name.</criterion>
<criterion>Given a collected treasure, when I leave and re-enter that sector, then the treasure does not reappear.</criterion>
</verification>
</requirement>

<requirement id="R-014" priority="must" source="user" status="active">
<title>Lives, timer, and game over</title>
<statement>The game MUST end in Game Over when Query Harry loses all 3 lives or when the 10-minute timer reaches 00:00.</statement>
<verification>
<criterion>Given Query Harry has 1 life remaining, when Harry hits a lethal hazard, then lives reach 0 and the Fatal Exception (Game Over) overlay appears with final stats.</criterion>
<criterion>Given the countdown timer reaches 00:00 before all 12 treasures are collected, when the tick completes, then the Game Over overlay appears stating the batch window expired.</criterion>
</verification>
</requirement>

<requirement id="R-015" priority="must" source="user" status="active">
<title>Victory condition and time bonus</title>
<statement>Collecting all 12 treasures MUST trigger the Victory screen and award a time bonus.</statement>
<verification>
<criterion>Given 11 treasures collected, when Query Harry collects the 12th treasure, then play stops, the Migration Complete overlay appears, and a time bonus of 15 points per remaining second is added to the final score.</criterion>
</verification>
</requirement>

<requirement id="R-016" priority="must" source="user" status="active">
<title>Live HUD</title>
<statement>The interface MUST display a live retro HUD showing Score, Lives, Treasures collected, Time remaining, Sector name, and active Layer.</statement>
<verification>
<criterion>Given active play, when score, lives, treasures, time, sector, or layer change, then the corresponding HUD value updates immediately.</criterion>
</verification>
</requirement>

<requirement id="R-017" priority="must" source="user" status="active">
<title>On-screen touch controls</title>
<statement>All movement and jump actions MUST be playable via on-screen touch/mouse buttons without a physical keyboard.</statement>
<verification>
<criterion>Given a touch device or mouse, when I press and hold the on-screen D-pad directions and Jump button, then Query Harry moves, climbs, and jumps identically to keyboard input.</criterion>
</verification>
</requirement>

<requirement id="R-018" priority="must" source="user" status="active">
<title>Synthesized sound effects and mute</title>
<statement>The game MUST synthesize retro sound effects for jump, vine grab, treasure pickup, log hit, death, and victory, with a mute toggle.</statement>
<verification>
<criterion>Given SFX is ON, when Query Harry jumps, grabs a vine, collects a treasure, hits a log, dies, or wins, then a distinct retro sound plays.</criterion>
<criterion>Given I press M or click the SFX toggle button to OFF, when any game event occurs, then no audio plays.</criterion>
<criterion>Given a fresh page load before any user click or key press, when the page sits idle, then no audio plays.</criterion>
</verification>
</requirement>

<requirement id="R-019" priority="should" source="user" status="active">
<title>Responsive CRT cabinet presentation</title>
<statement>The game SHOULD render inside a retro CRT monitor bezel with subtle scanlines and crisp pixel scaling across desktop and mobile viewports.</statement>
<verification>
<criterion>Given a desktop or mobile viewport, when the page renders, then the 320x200 canvas scales proportionally with crisp pixelated edges and no horizontal page overflow.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">World definition: 16 deterministic sector objects specifying id, name, pitType, vine, ladder, logs, scorpion, wall, and treeSeed.</contract>
<contract id="DC-02">Treasure manifest: 12 treasure objects specifying id, screen, layer, x, name, points, type, and collected state.</contract>
<contract id="DC-03">Session state: in-memory state for score, lives, timeLeft, screenIndex, worldTime, and player physics/status; resets on page reload.</contract>
</data_contracts>

<non_goals>
<item>Multiplayer or online leaderboards: single-player local experience only.</item>
<item>External sprite sheets or audio files: all graphics and sounds are generated in code.</item>
<item>Backend or database integration: the Northwind theme is purely cosmetic/narrative.</item>
<item>Level editor: the 16 sectors are fixed in code.</item>
</non_goals>

<later>
<item priority="could">Persistent localStorage high-score table across browser sessions.</item>
<item priority="could">Toggleable sector minimap showing which sectors still hold uncollected treasures.</item>
<item priority="could">Additional hazards such as rolling log clusters or underground water pits.</item>
</later>

<constraints>
<constraint basis="given" area="technical">Pure HTML, CSS, and Vanilla JavaScript only. No frameworks, libraries, or build steps.</constraint>
<constraint basis="given" area="technical">Single self-contained HTML file (index.html) containing all markup, styles, and scripts.</constraint>
<constraint basis="chosen" area="technical">Virtual canvas resolution fixed at 320x200 with imageSmoothingEnabled = false and CSS image-rendering: pixelated.</constraint>
<constraint basis="chosen" area="technical">All sound effects synthesized via Web Audio API with lazy AudioContext initialization.</constraint>
<constraint basis="chosen" area="technical">Delta time clamped to 0.05s to prevent physics tunneling on tab switches or frame drops.</constraint>
<constraint basis="chosen" area="environment">Runs directly via file:// or any static HTTP server in modern desktop and mobile browsers.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">All 12 treasures are reachable using the deterministic 16-sector layout and underground ladders/walls.</assumption>
<assumption status="confirmed">Keyboard arrow keys and Spacebar call preventDefault() so the page does not scroll during play.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Should high scores persist in localStorage in a future version?</question>
<question blocks="nothing">Should multi-touch sliding across the on-screen D-pad be added for mobile ergonomics?</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001 to R-019">Initial specification authored from the completed v1 implementation of The Data Swamps of Northwind.</entry>
<entry version="0.2" date="2026-12-25" r_ids="none">Corrected the single-file constraint to name index.html, the file as shipped.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-08">
<check n="1" result="pass">All requirements derived directly from the built game and user prompt.</check>
<check n="2" result="pass">Every requirement includes observable Given/When/Then verification criteria.</check>
<check n="3" result="pass">No ambiguous timing or subjective terms without observable outcomes.</check>
<check n="4" result="pass">Implementation specifics (Canvas, Web Audio, single-file) are isolated in constraints.</check>
<check n="5" result="pass">Four explicit non-goals defined.</check>
<check n="6" result="pass">All gameplay mechanics, HUD elements, controls, and audio are covered.</check>
<check n="7" result="pass">Every constraint has an explicit basis (given or chosen).</check>
<check n="8" result="pass">No open question blocks any active requirement.</check>
<summary>19 requirements: 18 must, 1 should. T1, public. Musts cover game lifecycle, 16-sector wrapping world, dual layers, movement, ladders, vines, all hazards, 12 treasures, HUD, touch controls, and synthesized audio with mute. CRT bezel presentation is should. Multiplayer, external assets, backend integration, and level editing are excluded.</summary>
</gate_report>

</requirements_spec>