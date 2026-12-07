<requirements_spec source="user_chat" version="0.4" project="JOSHUA-83">
<goal>
<idea>A two-phase interactive fiction and Cold War terminal simulation combining a Zork-style natural-language adventure with a WOPR strategic defense simulator, built entirely with deterministic symbolic AI and zero runtime machine learning.</idea>
<problem>Modern web applications frequently conflate interactivity with runtime LLM inference and heavy client frameworks, obscuring how deterministic parsers, state machines, and game-tree search evoke human emotion with minimal code.</problem>
<success>A player familiar with the 1983 film WarGames can solve Phase 1 via verb-noun text commands, connect to Sunnyvale using the JOSHUA backdoor to enter Phase 2, observe real-time DEFCON escalation on a minimal vector theater map with synthesized retro audio, and trigger the zero-player Tic-Tac-Toe exhaustion climax to avert nuclear launch—all within a self-contained client payload under 130 KB.</success>
<actors>
<actor>Player (Operator)</actor>
<actor>Symbolic Command Parser &amp; World Engine</actor>
<actor>WOPR Strategic Simulation &amp; Theater Renderer</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>Real-time escalation ticks, vector theater rendering, and procedural Web Audio synthesis are included as Must requirements (R-007, R-006, R-009); an inspectable symbolic AI trace panel is included as Should (R-011).</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="user" status="active">

<title>Deterministic Verb-Noun Command Parsing</title>
<statement>The system MUST tokenize player text input and map recognized verbs, prepositions, and nouns onto deterministic world actions without external language models.</statement>
<verification>
<criterion>Given a valid command referencing an accessible object or direction (such as "EXAMINE MANUAL" or "GO NORTH"), when the player submits the input, then the system resolves the action and outputs the corresponding world response.</criterion>
<criterion>Given unrecognized syntax, unknown vocabulary, or an inaccessible target, when the player submits the input, then the system outputs a clear in-world parser rejection without mutating game state.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>Canonical Movie-Plot Progression and Solvability</title>
<statement>The system MUST structure Phase 1 clues, puzzles, and Phase 2 escalation beats along the plot of the 1983 film WarGames so a player familiar with the film can solve the progression without arbitrary guesswork.</statement>
<verification>
<criterion>Given a player following canonical film milestones (inspecting the IMSAI 8080, war-dialing Sunnyvale exchanges, researching Stephen Falken, and uncovering his son Joshua's name), when the player executes those corresponding actions, then each milestone unlocks the next required state flag.</criterion>
<criterion>Given a player attempts to bypass canonical prerequisites (such as entering "JOSHUA" before researching Falken or dialing Sunnyvale), when the command is submitted, then the system blocks progression with an in-world prompt indicating the missing prerequisite.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Phase 1 Room Navigation and Inventory State</title>
<statement>The system MUST maintain a connected graph of Phase 1 locations, inspectable items, and player inventory flags across turns.</statement>
<verification>
<criterion>Given a portable item in the current room, when the player executes a take command, then the item moves from the room into player inventory and appears in subsequent inventory listings.</criterion>
<criterion>Given a locked or conditional exit, when the player attempts to traverse it without satisfying the prerequisite state flag, then the system blocks movement and describes the obstacle.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>War-Dialing and Backdoor Authentication Gate</title>
<statement>The system MUST transition from Phase 1 exploration to Phase 2 terminal mode only when the player configures the acoustic modem, dials the Sunnyvale carrier, and supplies the JOSHUA backdoor password.</statement>
<verification>
<criterion>Given an active modem connection to the Sunnyvale host and the Falken clue unlocked, when the player enters "JOSHUA", then the system transitions the display and command grammar into Phase 2 WOPR session mode.</criterion>
<criterion>Given an incorrect logon identifier or disconnected modem state, when the player attempts authentication, then the system displays "IDENTIFICATION NOT RECOGNIZED BY SYSTEM" and remains in Phase 1.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>WOPR Game Catalog and Scenario Selection</title>
<statement>The system MUST present the WOPR game catalog in Phase 2 and initiate the Global Thermonuclear War scenario upon player selection.</statement>
<verification>
<criterion>Given an active Phase 2 WOPR session, when the player selects "GLOBAL THERMONUCLEAR WAR", then the system prompts for side selection (United States or Soviet Union) and initializes the strategic theater state.</criterion>
<criterion>Given a selection of a secondary catalog game (such as Chess, Fighter Combat, or Falken's Maze), when the player enters that title, then the system responds in character and steers the operator toward Global Thermonuclear War.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Strategic Strike Target Assignment and Vector Theater Map</title>
<statement>The system MUST accept primary and secondary target inputs during Phase 2, calculate strike outcomes deterministically, and render incoming trajectories on a minimal vector theater map.</statement>
<verification>
<criterion>Given an active Global Thermonuclear War session awaiting targets, when the player submits valid targets (including canonical targets such as Las Vegas or Seattle), then the system updates theater telemetry and renders animated vector missile/bomber arcs across the map.</criterion>
<criterion>Given an unrecognized target name during target selection, when the player submits the input, then the system rejects the target and prompts again without advancing the strike wave.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>Real-Time DEFCON Escalation Loop</title>
<statement>The system MUST advance simulation clock ticks and step DEFCON readiness levels downward from DEFCON 5 toward DEFCON 1 as strategic threats escalate.</statement>
<verification>
<criterion>Given an active Phase 2 strike simulation, when incoming tracks cross early-warning thresholds, then the system steps down the DEFCON indicator and outputs urgent NORAD teletype alerts.</criterion>
<criterion>Given DEFCON 1 is reached without intervention, when the 10-second launch countdown expires, then the system executes the terminal launch sequence and concludes the run.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Deterministic Self-Play Tic-Tac-Toe Climax</title>
<statement>The system MUST execute an exhaustive zero-player Tic-Tac-Toe game-tree evaluation when triggered during Phase 2 escalation, terminating in a forced draw that halts nuclear launch authority.</statement>
<verification>
<criterion>Given Phase 2 escalation is active at DEFCON 2 or DEFCON 1, when the player initiates the zero-player Tic-Tac-Toe sequence, then the system rapidly evaluates terminal board states until every branch resolves to a draw.</criterion>
<criterion>Given all Tic-Tac-Toe branches resolve to a draw, when the evaluation completes, then the system applies the futility heuristic across all nuclear scenarios, outputs "WINNER: NONE", and stands down DEFCON to 5.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Procedural Retro Sound Synthesis</title>
<statement>The system MUST synthesize all terminal keyclicks, teletype bursts, acoustic-coupler dial/handshake tones, and DEFCON alarm chimes procedurally without external audio files.</statement>
<verification>
<criterion>Given user audio interaction has unlocked browser playback, when modem dialing or teletype output occurs, then the system generates matching multi-frequency or pulse audio signals in real time.</criterion>
<criterion>Given the player toggles audio mute on or off, when subsequent terminal events occur, then the system silences or restores synthesized audio output immediately without interrupting gameplay.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="user" status="active">
<title>Paced Teletype Output and Session Reset</title>
<statement>The system MUST render terminal responses with baud-rate character pacing that the player can change during play, and allow immediate full-state restart at any point.</statement>
<verification>
<criterion>Given multi-line system output is emitted, when the terminal renders the text, then characters appear sequentially at simulated baud cadence with an option to flush the current buffer immediately.</criterion>
<criterion>Given any active or completed game state, when the player triggers a system reboot, then all world flags, inventory, timers, and DEFCON levels reset cleanly to initial boot state.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="should" source="user" status="active">
<title>Inspectable Symbolic AI Telemetry Panel</title>
<statement>The system SHOULD provide a toggleable diagnostics drawer displaying live lexical tokens, resolved verb-noun slots, active world flags, and minimax branch counts.</statement>
<verification>
<criterion>Given the diagnostics drawer is toggled open, when the player submits a Phase 1 command, then the drawer displays the tokenized words, matched verb/noun identifiers, and state transitions.</criterion>
<criterion>Given the diagnostics drawer is toggled open during Phase 2 self-play, when the Tic-Tac-Toe exhaustion loop runs, then the drawer displays evaluated board counts and terminal draw heuristics.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">World Graph Schema: Map of room identifiers to title, description, directional exits (with optional required_flag), and contained item identifiers; coupled with a mutable player state holding current_room, inventory list, and canonical plot milestone flags (imsai_booted, sunnyvale_found, falken_researched, joshua_unlocked).</contract>
<contract id="DC-02">Command Parse Frame: Structured object containing raw_input, normalized_tokens, verb_id, direct_object_id, preposition_id, indirect_object_id, and resolution_status (VALID, UNKNOWN_VERB, UNKNOWN_NOUN, UNREACHABLE, PREREQUISITE_MISSING).</contract>
<contract id="DC-03">WOPR Theater State: Structured state holding phase (1 or 2), defcon_level (5 down to 1), player_side (US or USSR), active_targets, vector_tracks (origin, destination, progress, arc_type), countdown_seconds, and climax_status (IDLE, TIC_TAC_TOE_SEARCH, RESOLVED_NONE).</contract>
<contract id="DC-04">Symbolic Telemetry Snapshot: Read-only projection of the latest Command Parse Frame, active world flags, and WOPR search metrics (boards_evaluated, draws_found, scenarios_aborted) consumed by the optional diagnostics drawer.</contract>
</data_contracts>
<non_goals>
<item>Runtime LLM or external AI API integration: Excluded to demonstrate deterministic symbolic AI ("no AI inside, except to build it").</item>
<item>Node.js runtime or frontend frameworks/bundlers in shipped application code: Excluded so the entire browser app runs directly from static files under 130 KB.</item>
<item>Pre-recorded audio files (.mp3, .wav, .ogg): Excluded in favor of zero-asset procedural Web Audio synthesis.</item>
<item>Server-side persistence or user accounts: Excluded because visibility is public client-side at Tier T1.</item>
</non_goals>
<later><item priority="could">Additional playable WOPR catalog simulations (Fighter Combat, Theaterwide Tactical Warfare) beyond the primary Global Thermonuclear War arc.</item></later>
<constraints>
<constraint basis="given" area="technical">Implement the shipped application strictly in zero-dependency vanilla HTML, CSS, and ES2022+ browser JavaScript runnable directly without a build step or Node.js runtime.</constraint>
<constraint basis="given" area="technical">Enforce a total uncompressed source payload ceiling of 130 KB across all shipped HTML, CSS, and JS files (smaller than a baseline React + ReactDOM runtime).</constraint>
<constraint basis="given" area="technical">Render the Phase 2 strategic map using lightweight native SVG or 2D Canvas vector primitives with zero external map tiles or image assets.</constraint>
<constraint basis="given" area="technical">Synthesize all sound effects via the native browser Web Audio API (OscillatorNode, GainNode, BiquadFilterNode) with zero external media assets.</constraint>
<constraint basis="given" area="technical">Prohibit all runtime network calls to LLM APIs, third-party CDNs, analytics scripts, or external fonts.</constraint>
<constraint basis="given" area="environment">Use Node.js built-in test runner (`node --test`) strictly for automated verification tests of Must requirements (R-001 through R-010) at Tier T1, keeping Node completely separate from application code.</constraint>
<constraint basis="given" area="working">Follow the gated clean-code specification workflow (SPEC.md -&gt; DESIGN.md -&gt; PLAN.md -&gt; BUILD -&gt; TRIM) with strict adherence to anti-bloat rules B1–B13 and readability rules CL1–CL6.</constraint>
<constraint basis="chosen" area="working">Execute implementation slices sequentially using a single coding agent (Claude Code), committing after each verified slice gate.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="confirmed">Phase 1 covers a compact, self-contained location graph (4–6 rooms spanning David's bedroom, the IMSAI 8080 desk, phone line/acoustic coupler setup, and Falken research materials) following the canonical WarGames plot sequence.</assumption>
<assumption status="confirmed">Uncompressed total source size (HTML + CSS + JS, excluding tests and docs) is capped at 130 KB to concretely prove the "smaller than a React module" thesis.</assumption>
<assumption status="confirmed">Phase 2 switches the viewport to include a minimal phosphor-green vector theater map, with incoming missiles in amber, alongside the WOPR teletype console.</assumption>
<assumption status="confirmed">The R-008 Tic-Tac-Toe climax is initiated by following the film's plot: the operator directs WOPR to play Tic-Tac-Toe against itself with zero human players.</assumption>
<assumption status="confirmed">Browser audio synthesis initializes lazily on the player's first keypress or click to comply with browser autoplay policies.</assumption>
</assumptions_and_debt>
<open_questions></open_questions>
<change_log>
<entry version="0.1" date="2026-12-07" r_ids="R-001,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010">Initial requirements baseline drafted at Tier T1 with public visibility.</entry>
<entry version="0.2" date="2026-12-07" r_ids="R-002,R-006">Added canonical WarGames movie-plot solvability requirement (R-002), resolved viewport layout to minimal vector theater map in Phase 2 (R-006), and clarified Node.js is used only for tests.</entry>
<entry version="0.3" date="2026-12-07" r_ids="R-007,R-008,R-010">User-authorized override at design intake: corrected tier deviation R-IDs to R-007, R-006, R-009; removed R-002 from the v0.1 entry; set the R-007 launch countdown to 10 seconds; made R-010 baud rate player-changeable during play; confirmed the R-008 climax trigger follows the film plot.</entry>
<entry version="0.4" date="2026-12-07" r_ids="R-006">User-approved change after build: the theater map is no longer monochrome; incoming missiles are drawn in amber.</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-07">
<check n="1" result="pass">All user scope items, including movie-plot solvability and minimal vector theater map, map to R-001 through R-011.</check>
<check n="2" result="pass">Every requirement carries a source, MUST or SHOULD keyword, and two observable verification criteria.</check>
<check n="3" result="pass">All 22 verification criteria specify concrete Given/When/Then outcomes with no vague adjectives.</check>
<check n="4" result="pass">All 11 requirement statements are solution-neutral; implementation technologies appear exclusively in constraints.</check>
<check n="5" result="pass">non_goals explicitly excludes runtime LLMs, Node.js runtime/frameworks/bundlers, external audio files, and server persistence.</check>
<check n="6" result="pass">Every discussed item is placed in requirements, data_contracts, non_goals, later, or constraints.</check>
<check n="7" result="pass">All 8 constraints specify an explicit given or chosen basis.</check>
<check n="8" result="pass">Zero open questions remain; all design inputs are resolved.</check>
<check n="9" result="pass">All 4 confirmed defaults are recorded in assumptions_and_debt with status confirmed.</check>
<summary>Locked SPEC.md v0.2 for JOSHUA-83 at Tier T1 with public visibility. Defined 10 Must requirements (R-001–R-010) covering deterministic verb-noun parsing, canonical WarGames movie-plot solvability, Phase 1 room/inventory state, war-dialing and JOSHUA backdoor authentication, WOPR game catalog selection, strategic target assignment with a minimal vector theater map, real-time DEFCON escalation, exhaustive Tic-Tac-Toe self-play resolution, procedural Web Audio synthesis, and baud-paced teletype output with reboot reset, plus 1 Should requirement (R-011) for an inspectable symbolic AI diagnostics drawer. Captured four data contracts (DC-01–DC-04), four non-goals, and eight constraints enforcing zero-dependency browser JS/HTML/CSS under a 130 KB payload ceiling with Node.js restricted strictly to `node --test` verification.</summary>
</gate_report>
</requirements_spec>
