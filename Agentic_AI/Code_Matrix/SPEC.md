<requirements_spec source="user_chat" version="0.2" project="Code_Matrix">
<goal>
<idea>A retro 1980s typing-tutor arcade web app inverted for the AI era where players triage descending horizontal code snippets into REJECT/BUG or LGTM/PROD buckets across five escalating language tiers before the code crosses the Production Baseline, earning shareable 16:9 skill badges.</idea>
<problem>Modern engineering workflows and hiring conversations focus heavily on AI code-generation velocity while overlooking human-in-the-loop review speed across unfamiliar stacks; the author's portfolio needs a lean, mobile-friendly arcade benchmark that complements The Code Dojo's reading-over-writing pedagogy.</problem>
<success>A publicly deployed URL where players can finish 1-to-4 minute mobile or desktop triage runs in Polyglot Master or Single Language mode, inspect post-mortem explanations for mistakes, view session token telemetry, and export or share IP-safe 1200×675 skill badges on LinkedIn.</success>
<actors>
<actor>Player (desktop or mobile user triaging code snippets and sharing badges)</actor>
<actor>Snippet Batch Generator (LLM producer generating validated code snippets and review roasts)</actor>
<actor>External LLM service</actor>
<actor>Fallback Snippet Bank</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="user" status="active">

<title>Game Mode Selection</title>
<statement>The system MUST allow the player to start a session in either Polyglot Master Mode (sequential five-tier climb) or Single Language Mode (endless escalating practice in one selected language).</statement>
<verification>
<criterion>Given the app is on the start screen, when the player selects Polyglot Master Mode, then a new run begins at Tier 1 with the Tier 1 language selector displayed.</criterion>
<criterion>Given the app is on the start screen, when the player selects Single Language Mode and picks any language from Tiers 1 through 5, then a new run begins in that single language at Slow speed.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>Five-Tier 32-Language Roster</title>
<statement>The system MUST organize 32 selectable programming languages across five themed difficulty tiers (Modern Contemporary, Legacy Workhorses, Historic and Rarely Used, Specialized and Domain, and Dante's Code Review Inferno) while excluding Whitespace.</statement>
<verification>
<criterion>Given the player views the language roster across Tiers 1 through 5, when all selectable options are counted, then exactly the 32 specified languages appear in their assigned tiers and Whitespace is absent.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Horizontal Descending Code Display and Production Baseline</title>
<statement>During active gameplay, the system MUST render each 3-to-5-line code snippet as a horizontally oriented block preserving standard indentation that descends continuously toward a visible Production Baseline at the bottom of the playfield.</statement>
<verification>
<criterion>Given a round is active, when a snippet spawns, then its 3 to 5 lines render horizontally with preserved indentation and move downward toward the Production Baseline without vertical character stacking.</criterion>
<criterion>Given an unresolved snippet crosses the Production Baseline, when the boundary collision occurs, then the system resolves the card as an uncaught production incident and records a strike if the snippet was defective or an expired miss per strike rules.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>Multi-Modal Triage Controls and Concurrency Safety</title>
<statement>The system MUST allow players to sort the active descending snippet into REJECT/BUG (left) or LGTM/PROD (right) using desktop click-and-drag, keyboard controls (Left/Right arrows or A/D, plus Down/S to fast-drop), or one-handed mobile horizontal touch flicks exceeding 40 pixels without triggering browser back/forward navigation, while locking each card on first resolution to prevent double-scoring.</statement>
<verification>
<criterion>Given a card is descending on desktop, when the player drags it into the left or right target zone or presses Left/A or Right/D, then the card resolves once into the chosen bucket and scores immediately.</criterion>
<criterion>Given a card is descending on a mobile touchscreen, when the player swipes horizontally beyond 40 pixels left or right, then the card resolves into REJECT/BUG or LGTM/PROD without triggering browser back or forward page navigation.</criterion>
<criterion>Given a player triggers a keyboard sort at the exact moment a card crosses the Production Baseline, when both events fire, then the card resolves exactly once and updates score or strikes only once.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>Polyglot Master Mode Progression</title>
<statement>In Polyglot Master Mode, the system MUST pause at the start of each tier for language selection, require the player to clear 3 Slow, 3 Medium, and 3 Fast snippets (9 total) to advance to the next tier, and conclude with a Victory outcome upon clearing Tier 5 Fast.</statement>
<verification>
<criterion>Given a Polyglot Master Mode run is active at Tier 1, when the player completes 3 Slow, 3 Medium, and 3 Fast cards with fewer than 3 strikes, then gameplay pauses and presents the Tier 2 briefing and language selector.</criterion>
<criterion>Given the player clears the 9th card (3rd Fast card) of Tier 5 with fewer than 3 strikes, when that card resolves, then the run ends with outcome "victory" and transitions to the award and post-mortem screen.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Single Language Mode Endless Escalation</title>
<statement>In Single Language Mode, the system MUST continuously deal snippets in the single selected language, escalating descent speed every 5 cleared snippets through Slow, Medium, Fast, and Overdrive until the player accumulates 3 strikes.</statement>
<verification>
<criterion>Given a Single Language Mode run is active, when the player clears snippets 5, 10, and 15 without reaching 3 strikes, then the descent speed transitions sequentially from Slow to Medium, Fast, and Overdrive.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>Three-Strike Failure Threshold</title>
<statement>The system MUST record a strike whenever the player approves a defective snippet, rejects a valid snippet, or allows a snippet to cross the Production Baseline unresolved, and MUST end the run immediately upon reaching 3 strikes.</statement>
<verification>
<criterion>Given a player has 2 strikes in either game mode, when the player makes a third triage error or lets a card cross the Production Baseline, then active gameplay stops immediately and the run transitions to the post-run summary and badge screen with outcome "game_over".</criterion>
<criterion>Given a player makes a triage mistake while holding 0 or 1 strike, when the strike is recorded, then the mistake is logged for the post-mortem and gameplay continues with the remaining lives displayed.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Pre-Fetched Batch Snippet Generation and Fairness Guardrails</title>
<statement>The system MUST pre-fetch validated batches of 10 self-contained 3-to-5-line snippets (approximately 50% valid and 50% containing one unambiguous runtime, security, syntax, or logic defect—never style, formatting, comment, or missing-import nitpicks) during tier language selection in Polyglot Master Mode or asynchronously when 3 snippets remain in Single Language Mode, rejecting malformed batches before gameplay begins.</statement>
<verification>
<criterion>Given a player selects a language at a tier transition, when the generator returns a valid 10-snippet batch, then gameplay starts with all 10 snippets buffered locally so no mid-round network pause occurs.</criterion>
<criterion>Given the generator returns a batch missing required fields (language, code, validity flag, bug line, defect category, explanation, or presenter roast), when the system validates the response, then it rejects the invalid payload and either retries or falls back cleanly without starting a broken round.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Offline and Quota Fallback Bank</title>
<statement>When no external LLM API key is configured or the session generation budget is exhausted, the system MUST automatically serve curated snippets from an offline fallback bank containing at least 3 snippets per tier so gameplay remains playable.</statement>
<verification>
<criterion>Given no LLM API key is configured or the session quota is reached, when the player starts a run, then the system displays a fallback/demo indicator and deals playable snippets from the static bank with 0 external LLM tokens consumed.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="user" status="active">
<title>Mode-Separated Skill Badges and IP-Safe Branding</title>
<statement>Upon run completion, the system MUST generate a 1200×675 downloadable badge image using IP-safe retro terminal iconography that lists all audited languages, accuracy percentage, Reviews Per Minute, token spend, a review quote, and the footer "100% Jive Certified" above "github.com/jivejong/jiverepo", granting a Polyglot Tier title and in-app presenter award (by presenter name only) exclusively for Polyglot Master Mode runs while issuing a non-tier Single-Stack Audit badge for Single Language Mode runs.</statement>
<verification>
<criterion>Given a player finishes Polyglot Master Mode after clearing Tier 1 through Tier 3, when the award screen renders, then the in-app modal announces the Tier 3 presenter by name with a custom roast and the exported 1200×675 image displays the Tier 3 title, all audited languages, accuracy, RPM, token spend, quote, and the "100% Jive Certified" / "github.com/jivejong/jiverepo" footer without any copyrighted character likeness.</criterion>
<criterion>Given a player finishes Single Language Mode in Rust at Fast speed, when the award screen renders, then the exported 1200×675 image displays "SINGLE-STACK AUDIT: RUST" and peak speed without awarding a Polyglot Tier title.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="user" status="active">
<title>Client-Side Badge Export and Social Share</title>
<statement>The system MUST allow players to share or export their generated 1200×675 badge directly from the browser, invoking the native device share sheet with the image file and pre-written social post copy when supported, and falling back on desktop to triggering an automatic image download while copying the pre-written LinkedIn post text to the clipboard with a visible confirmation message.</statement>
<verification>
<criterion>Given a player taps Share Badge on a mobile browser supporting file sharing, when the action runs, then the OS share sheet opens with the 1200×675 PNG badge attached alongside pre-formatted challenge text.</criterion>
<criterion>Given a player clicks Share Badge on a desktop browser without file-share support, when the action runs, then the PNG downloads automatically, the LinkedIn post copy is written to the clipboard, and a confirmation banner displays.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="user" status="active">
<title>Post-Run Telemetry and Incident Post-Mortem</title>
<statement>After every completed run, the system MUST display run metrics (mode, highest tier or peak speed, accuracy percentage, Reviews Per Minute, cumulative LLM tokens, and estimated credit cost) alongside an Incident Post-Mortem table listing every strike's code snippet, player decision versus ground truth, defect category, and one-sentence explanation.</statement>
<verification>
<criterion>Given a run ends with 2 strikes in Polyglot Master Mode, when the post-run screen renders, then the metrics panel displays accuracy, RPM, and non-zero LLM token/cost totals (or 0 in fallback mode), and the Incident Post-Mortem table lists exactly 2 rows with each snippet's code, player decision, ground truth, and explanation.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="should" source="user" status="active">
<title>Access Gate and Session Quota Protection</title>
<statement>The system SHOULD support a configurable pre-game access gate and per-session LLM batch cap so public deployments protect external API credits while allowing demo fallback play when unauthenticated or capped.</statement>
<verification>
<criterion>Given an access gate is enabled in deployment configuration, when an unauthenticated visitor opens the app without a valid code, then live LLM generation is blocked and the user is prompted for an access code or offered offline fallback play.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="should" source="user" status="active">
<title>Retro CRT Terminal Ambience</title>
<statement>The gameplay and badge UI SHOULD present a pure black background (#000000), phosphor neon-green monospace typography (#33ff33), subtle CRT scanline styling, and a retro terminal compilation status indicator during batch pre-fetches.</statement>
<verification>
<criterion>Given a player starts a run and enters active gameplay, when the viewport renders, then the playfield uses #000000 background and #33ff33 monospace text with scanline styling and displays a retro loading status during batch fetch.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Run Configuration: {mode: "polyglot" | "single", selected_language: string, access_code: string | null}; ephemeral per browser session with no persistence.</contract>
<contract id="DC-02">Snippet Batch Payload (strict JSON schema): {snippets: {language: string, code: string (3..5 lines), is_valid: boolean, bug_line: integer (0 if valid else 1..5), defect_category: string, explanation: string}[10], presenter_roast: string}; validated at boundary before entering the gameplay queue.</contract>
<contract id="DC-03">Five-Tier Language Roster &amp; Presenter Catalog (32 languages, Whitespace excluded): Tier 1 Modern Contemporary (Python, TypeScript/JS, Node, React, Go, Rust, Java, C#, C++, SQL | Presenter: Gavin Belson | Title: LGTM Intern); Tier 2 Legacy Workhorses (Perl, PHP, Ruby, BASIC, Pascal, COBOL, Fortran, C | Presenter: Bill Lumbergh | Title: Y2K Survivor); Tier 3 Historic &amp; Rarely Used (PL/I, Ada, LISP, Logo, Smalltalk, Forth | Presenter: Lewis Skolnick | Title: Mainframe Archaeologist); Tier 4 Specialized &amp; Domain (APL, Tcl, Lingo, x86/6502 Assembly, Verilog, R | Presenter: Jeff Albertson | Title: Bare-Metal Whisperer); Tier 5 Dante's Code Review Inferno (Brainfuck, Chef, ArnoldC, Malbolge | Presenter: Dilbert | Title: Tenured Resident of Malebolge).</contract>
<contract id="DC-04">Card Resolution Event: {card_index: integer, language: string, decision: "reject" | "approve" | "timeout", is_valid: boolean, is_correct: boolean, resolved: boolean, reaction_ms: integer >= 0}; in-session scoring record only.</contract>
<contract id="DC-05">IP-Safe Badge Base Assets (same-origin under assets/badges/, 1200×675 px PNG): tier_1.png (wireframe hockey-stick chart + LGTM stamp), tier_2.png (1990s CRT monitor, red-accented stapler outline, coffee mug), tier_3.png (reel-to-reel tape drives, 80-column punch card, thick-rimmed glasses), tier_4.png (oscilloscope sine wave, 40-pin DIP microchip, hex addresses), tier_5.png (wireframe cubicle walls framing terminal skull over ASCII flames), tier_single.png (CRT targeting reticle and single-pipeline code stream); left art zone x: 0..460, right terminal card safe zone x: 490..1150, y: 60..615, footer primary "100% Jive Certified" (#33ff33) above fine print "github.com/jivejong/jiverepo" (#1f991f).</contract>
<contract id="DC-06">Run Outcome &amp; Post-Mortem Payload: {mode: "polyglot" | "single", outcome: "victory" | "game_over", highest_tier_cleared: integer (0..5), peak_speed: "Slow" | "Medium" | "Fast" | "Overdrive", audited_languages: string[], accuracy_pct: number (0..100), rpm: number >= 0, presenter_name: string | null, presenter_roast: string, strikes: {language: string, code: string, player_decision: string, is_valid: boolean, defect_category: string, explanation: string}[]}; in-session display only.</contract>
<contract id="DC-07">Session Telemetry: {llm_tokens: integer >= 0, estimated_cost_usd: number >= 0, batches_generated: integer >= 0, fallback_mode: boolean}; accumulated in session memory only.</contract>
</data_contracts>
<non_goals>
<item>Live execution, compilation, or sandboxing of snippets across 32 languages: Code Matrix operates strictly at the static-inspection boundary.</item>
<item>User accounts, authentication profiles, persistent leaderboards, or server-side image storage: explicitly out of scope for this stateless portfolio app.</item>
<item>Copyrighted character likenesses or portraits on exported PNG badges: presenters are referenced by name in-app only.</item>
<item>Whitespace esoteric language support: excluded so all 32 languages share one visible-token generator pipeline.</item>
</non_goals>
<later>
<item priority="could">Runtime provider toggle supporting Claude Haiku 5.5 and Groq (gpt-oss-120b) alongside Gemini Flash Lite.</item>
<item priority="could">Shareable challenge seeds allowing two players or an interviewer and candidate to play the exact same snippet sequence.</item>
<item priority="could">Optional "Powered by The Code Dojo" cross-link and reflective drill handoff from the Incident Post-Mortem screen.</item>
</later>
<constraints>
<constraint basis="chosen" area="technical">Use Python 3.11+ with Streamlit as the host shell for access gating, session state, LLM batch orchestration, telemetry, and post-run audit views.</constraint>
<constraint basis="chosen" area="technical">Embed a self-contained vanilla HTML5/JS &lt;canvas&gt; component (via st.components.v1.html) for the 60 FPS falling-card arcade loop, touch-action: none mobile flick handling, and client-side 1200×675 PNG badge compositing (navigator.share with desktop download and clipboard fallback).</constraint>
<constraint basis="chosen" area="technical">Prototype LLM batch generation with gemini-3.1-flash-lite via the google-genai SDK using native JSON Schema structured outputs, isolated behind llm_client.py for single-file model swapping.</constraint>
<constraint basis="chosen" area="technical">No database setup; manage API keys and optional access-gate rules via .streamlit/secrets.toml and store offline fallback snippets in fallback_snippets.json.</constraint>
<constraint basis="chosen" area="technical">Pre-generate the six 1200×675 base badge PNGs ahead of time and serve them same-origin from assets/badges/ to avoid runtime image-generation costs and browser canvas tainting.</constraint>
<constraint basis="given" area="environment">Deploy free on Streamlit Community Cloud and prototype LLM calls against the user's Gemini cloud promotional credits.</constraint>
<constraint basis="chosen" area="technical">Use zero-build st.components.v1.declare_component (vanilla HTML5/JS postMessage bridge) for bidirectional Python-to-canvas communication (superseding one-way st.components.v1.html where return events or mid-run batch refills are required) and Pydantic v2 for strict DC-02 snippet batch validation.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: Modern desktop and mobile browsers (Chrome, Safari, Firefox, Edge) online-only; low-to-moderate portfolio traffic with no hard latency SLA.</assumption>
<assumption status="open">Technical: API keys remain server-side in Streamlit secrets; no PII is collected or stored; permissive OSS dependencies only.</assumption>
<assumption status="open">Environment: Streamlit Community Cloud free tier; standard Git and local IDE tooling.</assumption>
<assumption status="open">Working: Single coding agent in IDE; user reviews at Design gate and pre-deploy; user runs git commits manually.</assumption>
<assumption status="open">Defaults: 3 cards per speed sub-level (9 per tier); 3 strikes end a run; 10-snippet batch pre-fetch size; 40 px horizontal mobile flick threshold; 1200×675 px 16:9 badge export dimensions.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-07" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014">Locked initial T1 public requirements spec for Code_Matrix covering Polyglot Master and Single Language modes, 32 languages across 5 tiers (Whitespace excluded), horizontal falling code triage with desktop/keyboard/mobile-flick controls, 3-strike limit, pre-fetched 10-snippet batches with fairness guardrails, offline fallback bank, mode-separated IP-safe 1200×675 CRT badges with "100% Jive Certified" footer, client-side LinkedIn share flow, and post-run HITL telemetry and Incident Post-Mortem.</entry>
<entry version="0.2" date="2026-12-07" r_ids="R-003,R-004,R-005,R-006,R-008,R-011,R-012">Appended chosen technical constraint (D5) specifying zero-build st.components.v1.declare_component for bidirectional Python-to-canvas messaging and Pydantic v2 for DC-02 batch validation; no requirement changes.</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-07">
<check n="1" result="pass">All user requirements (horizontal neon-green falling code triage, 5 tiers of 32 languages excluding Whitespace, Slow/Medium/Fast sub-levels, Polyglot vs. Single Language modes, 1-to-4 minute mobile waiting-room play, 3-strike threshold, pre-fetched batch generation, offline fallback, mode-separated IP-safe badges with "100% Jive Certified" and repo footer, LinkedIn share flow, telemetry, and post-mortem) map to R-001 through R-014.</check>
<check n="2" result="pass">All 14 requirements have a source, statement keyword matching priority (12 Musts, 2 Shoulds), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty (live execution/sandboxing, auth/DB/leaderboards, copyrighted badge portraits, Whitespace).</check>
<check n="6" result="pass">All scope boundaries and deferred enhancements are cleanly separated into requirements, non_goals, and later.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">Zero open questions remain; language roster, presenter mapping, JSON contract, and badge asset safe zones are locked in DC-01 through DC-07.</check>
<check n="9" result="pass">All unconfirmed environment, working, and gameplay threshold defaults are recorded in assumptions_and_debt with status open.</check>
<summary>Locked 14 requirements (12 Musts, 2 Shoulds) for the T1 public Code_Matrix web app: Polyglot Master Mode (5 tiers × 9 cards across 3 speeds) and Single Language Mode (endless escalating waves) over 32 languages (Whitespace excluded), horizontal descending 3-to-5 line code slabs on a #000000/#33ff33 CRT playfield, desktop drag / keyboard / 40px mobile thumb-flick controls with single-resolution locking, 3-strike failure threshold, pre-fetched 10-snippet batches with fairness validation and offline fallback, mode-separated IP-safe 1200×675 skill badges stamped "100% Jive Certified" and "github.com/jivejong/jiverepo" (in-app presenter awards for Polyglot only), native mobile share with desktop download/clipboard fallback, and post-run token telemetry with an Incident Post-Mortem table.</summary>
</gate_report>
</requirements_spec>
