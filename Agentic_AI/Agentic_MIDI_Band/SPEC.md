<requirements_spec source="user_chat" version="0.2" project="Agentic_MIDI_Band">
<goal>
<idea>A single-page collaborative AI MIDI band web app where Drums, Bass, Keys, and Guitar agents read a shared musical state, react to each other and live user requests, and generate 4-bar phrases ahead of real-time synthesized and external MIDI playback.</idea>
<problem>The author's portfolio lacks a demonstrable project showcasing decentralized shared-blackboard multi-agent collaboration with real-time audio lookahead.</problem>
<success>A running web app where a 4-piece AI band plays glitch-free 4-bar loops, adapts coherently to live user prompts with visible agent chatter, and optionally outputs synchronized MIDI to external devices.</success>
<actors>
<actor>User (bandleader who controls playback, edits tempo, key, and chords, picks instrument sounds and volumes, submits live musical requests, and toggles Auto-Jam or external MIDI output)</actor>
<actor>Drums agent (rhythmic pocket and fills)</actor>
<actor>Bass agent (rhythmic and harmonic glue)</actor>
<actor>Keys agent (chord progression, tempo, key, and voicing style)</actor>
<actor>Guitar agent (melody and lead lines over the chords)</actor>
<actor>External LLM service</actor>
<actor>External MIDI device or DAW (optional)</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="user" status="active">

<title>Starter Groove Playback</title>
<statement>The system MUST play a continuous 4-bar, 16-steps-per-bar musical loop with synthesized Drums, Bass, Keys, and Guitar immediately upon playback start using a built-in starter groove with zero LLM calls.</statement>
<verification>
<criterion>Given the app loads fresh and the user clicks Play without submitting a request, when playback runs for 4 bars, then synthesized Drums, Bass, Keys, and Guitar audio plays continuously through Bar 1 to Bar 4 and loops back to Bar 1 with 0 LLM requests sent.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>4-Bar Lookahead Generation</title>
<statement>When a generation cycle is triggered during playback, the system MUST compose the next 4-bar phrase in the background while the active 4-bar phrase continues playing.</statement>
<verification>
<criterion>Given playback is active and a generation cycle is triggered on Bar 1, when the agents compose the next phrase, then the active 4-bar audio continues playing uninterrupted while generation is in progress.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Seamless Downbeat Phrase Swap</title>
<statement>When a newly generated 4-bar phrase is ready before Bar 4 ends, the system MUST switch to the new phrase and any updated tempo on Beat 1 of the next Bar 1 without audible stutter or silence.</statement>
<verification>
<criterion>Given a newly generated phrase arrives before Step 15 of Bar 4, when playback advances past Step 15 of Bar 4, then Bar 1 Step 0 plays the new phrase and updated BPM immediately.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>Zero-Glitch Fallback on Delay or Failure</title>
<statement>When a generation cycle fails, times out, or finishes after Bar 4 ends, the system MUST repeat the currently playing 4-bar phrase seamlessly without stopping audio.</statement>
<verification>
<criterion>Given the external LLM service times out or returns an error during a cycle, when playback reaches the end of Bar 4, then the current 4-bar phrase repeats cleanly and the UI displays a non-blocking status notice.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>Per-Instrument Fault Isolation</title>
<statement>When a single musician agent fails or produces an invalid track during a cycle, the system MUST retain that instrument's previous 4-bar track while still applying valid tracks from the remaining agents.</statement>
<verification>
<criterion>Given the Keys agent fails during a cycle while Drums and Bass succeed, when the next phrase swaps in, then Drums and Bass play their new patterns and Keys repeats its previous 4-bar pattern.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Coordinated Multi-Agent Adaptation</title>
<statement>During each generation cycle, the Drums, Bass, Keys, and Guitar agents MUST read the shared musical state and produce coordinated 4-bar tracks that reflect the active key, 4-bar chord progression, and rhythmic pocket.</statement>
<verification>
<criterion>Given the user requests a key change and a bar-4 dropout (e.g., "switch to C minor, drop keys on bar 4"), when the next 4-bar phrase swaps in, then the chord progression reflects C minor, Bass and Guitar notes align with the new chords (Bass also with the kick hits), and Keys emits no notes during Bar 4.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>Bandleader Live Text Request</title>
<statement>The system MUST accept a live user text request with a trimmed length from 1 to 200 characters to steer the next 4-bar phrase, rejecting invalid input with a visible error message.</statement>
<verification>
<criterion>Given playback is active, when the user submits "go half-time and add a drum fill on bar 4", then the request is attached to the next generation cycle.</criterion>
<criterion>Given the user submits "", "   ", or a 201-character string, when submitted, then the system displays a validation error message without triggering an LLM call.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Request-Driven Default Mode</title>
<statement>The system MUST default to request-driven mode where no LLM generation occurs unless the user submits a text request or activates a manual evolve control.</statement>
<verification>
<criterion>Given Auto-Jam is off and playback loops for 3 consecutive phrases without user input, when no request or evolve click occurs, then 0 LLM calls are made.</criterion>
<criterion>Given Auto-Jam is off and playback is active, when the user clicks the manual evolve control, then exactly 1 generation cycle is triggered for the next 4-bar phrase.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Capped Auto-Jam Mode</title>
<statement>The system MUST provide an Auto-Jam toggle that automatically triggers consecutive 4-bar generation cycles up to a configurable session cap (default 8 cycles), displaying remaining cycles and disabling Auto-Jam when the cap reaches 0.</statement>
<verification>
<criterion>Given Auto-Jam is enabled with a cap of 8, when 8 consecutive phrases finish generating, then the remaining counter decrements to 0, Auto-Jam switches off automatically, and no 9th automatic generation cycle is triggered.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="user" status="active">
<title>Musical Boundary Validation</title>
<statement>Before playback, the system MUST enforce musical bounds on generated phrases: tempo from 70 to 160 BPM, exactly 4 bars per track, step indices from 0 to 15, velocities from 0.1 to 1.0, and valid musical pitch names.</statement>
<verification>
<criterion>Given an agent returns an out-of-range BPM (e.g., 240), a step index of 16, a velocity of 1.5, or an invalid pitch string, when the response is validated at the boundary, then out-of-range numeric values are clamped or dropped safely and playback proceeds without error.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="user" status="active">
<title>Live 16-Step Sequencer Display</title>
<statement>The UI MUST display a 16-step playhead indicator, active bar number (1 to 4), active BPM, key, and 4-bar chord progression synchronized with playback.</statement>
<verification>
<criterion>Given playback is active, when steps advance from 0 to 15 across Bars 1 to 4, then the illuminated step indicator, bar counter, BPM, key, and active chord update in sync with the audio.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="user" status="active">
<title>Live Stage Chatter Feed</title>
<statement>As each musician agent completes its part for a cycle, the UI MUST append that agent's one-line musical explanation to a visible Stage Chatter feed.</statement>
<verification>
<criterion>Given a generation cycle runs, when Drums, Keys, and Bass each finish their part, then the Stage Chatter feed displays an attributed note for each agent as it arrives, including a fallback notice if an agent held its previous groove.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="should" source="user" status="active">
<title>Per-Instrument Mute Controls</title>
<statement>The UI SHOULD provide independent mute toggles for Drums, Bass, Keys, and Guitar (and Cowbell once added, R-021) that silence or restore each instrument immediately without stopping the loop.</statement>
<verification>
<criterion>Given playback is active, when the user mutes Keys, then Keys audio stops immediately while Drums and Bass continue playing in time.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="should" source="user" status="active">
<title>Master Volume Control</title>
<statement>The UI SHOULD provide a master volume control that adjusts synthesized output gain without interrupting playback.</statement>
<verification>
<criterion>Given playback is active, when the user moves the master volume control to minimum or maximum, then synthesized audio loudness changes accordingly without restarting the loop.</criterion>
</verification>
</requirement>
<requirement id="R-015" priority="should" source="user" status="active">
<title>External MIDI Output Routing</title>
<statement>On supported browsers, the system SHOULD provide an external MIDI output toggle and port selector that routes Drums, Bass, Keys, and Guitar notes on distinct MIDI channels in sync with playback and sends All Notes Off when stopped or disabled.</statement>
<verification>
<criterion>Given a MIDI output port is selected and MIDI output is enabled, when playback runs, then Drums, Bass, Keys, and Guitar note-on and note-off messages transmit on separate MIDI channels in sync with the step clock.</criterion>
<criterion>Given MIDI output is active during playback, when the user clicks Stop or disables MIDI output, then All Notes Off is sent on the active channels so no external notes hang.</criterion>
<criterion>Given the browser does not support external MIDI access, when the app loads, then the MIDI output control is disabled with an explanatory label and synthesized audio still works.</criterion>
</verification>
</requirement>
<requirement id="R-016" priority="should" source="user" status="active">
<title>Mid-Cycle Request Queuing</title>
<statement>When the user submits a request after the midpoint of the current 4-bar phrase, the system SHOULD display a queued status indicator and execute the request at the start of the next phrase.</statement>
<verification>
<criterion>Given playback is in Bar 3 or Bar 4, when the user submits a valid request, then a queued status indicator appears and the request triggers automatically on the next Bar 1 Step 0.</criterion>
</verification>
</requirement>
<requirement id="R-017" priority="should" source="user" status="active">
<title>Per-Instrument Volume</title>
<statement>The UI SHOULD provide an independent volume control for each instrument (Drums, Bass, Keys, Guitar, and Cowbell once added) that adjusts that instrument's synthesized output gain without interrupting playback.</statement>
<verification>
<criterion>Given playback is active, when the user moves the Guitar volume to its minimum, then Guitar becomes inaudible while Drums, Bass, and Keys continue unchanged and in time.</criterion>
</verification>
</requirement>
<requirement id="R-018" priority="should" source="user" status="active">
<title>Editable Tempo, Key, and Chords</title>
<statement>The UI SHOULD let the user edit the active BPM (70 to 160), the key (any of the 12 major and 12 minor keys), and the chord of each of the 4 bars, offering for each bar only chords that belong to the current key; changing the key SHOULD load that key's default 4-chord progression, and changing a bar's chord SHOULD move that bar's Bass, Keys, and Guitar notes onto the new chord.</statement>
<verification>
<criterion>Given the user selects G major, when the key changes, then the chord progression becomes that key's default progression and each chord choice list contains only chords of G major (for example G, G7, Am, Am7, Bm, and Bm7).</criterion>
<criterion>Given playback is active, when the user changes the BPM, the key, or a bar's chord, then the change is audible without stopping the loop and the Bass, Keys, and Guitar notes of each changed bar follow the new chord.</criterion>
<criterion>Given a generation cycle is in progress, when the user edits BPM, key, or a chord, then that cycle is discarded, the current phrase keeps playing with the edit applied, and the next cycle starts from the edited state.</criterion>
<criterion>Given playback is stopped, when the user edits BPM, key, or chords, then the next Play starts from the edited state.</criterion>
</verification>
</requirement>
<requirement id="R-019" priority="should" source="user" status="active">
<title>Instrument Sound Choices</title>
<statement>The UI SHOULD let the user choose each instrument's sound without stopping playback: Drums as an electronic (808-style) or acoustic kit, Bass as synth or electric bass, Keys as synth, piano, or organ, and Guitar as clean or distorted electric guitar; with external MIDI output enabled, the choice SHOULD also be sent as a General MIDI Program Change on that instrument's channel.</statement>
<verification>
<criterion>Given playback is active, when the user switches Guitar from clean to distorted, then the next Guitar notes use the distorted sound and playback continues without a gap.</criterion>
<criterion>Given external MIDI output is enabled, when the user selects Piano for Keys, then Program Change 0 is sent on the Keys channel.</criterion>
</verification>
</requirement>
<requirement id="R-020" priority="should" source="user" status="active">
<title>Electric Guitar Melody Agent</title>
<statement>The system SHOULD include an electric Guitar agent that composes a 4-bar melody in every generation cycle after the chords and kick hits are known, follows the bandleader request (for example a solo, a style change, or a drop-out), and is fault-isolated like the other agents; a Guitar result with no notes when the request did not ask for silence SHOULD be treated as a failure, and a held (previous) line SHOULD be moved onto the new key and chords.</statement>
<verification>
<criterion>Given the user requests "play a guitar solo", when the next phrase swaps in, then the Guitar line has more notes per bar than the starter melody and Stage Chatter shows an attributed Guitar note.</criterion>
<criterion>Given the user requests "drop the guitar out for bar 3 and 4", when the next phrase swaps in, then Guitar emits no notes in Bars 3 and 4.</criterion>
<criterion>Given the Guitar agent fails or times out during a cycle that changes the key, when the next phrase swaps in, then the previous Guitar line plays transposed onto the new chords while the other agents' new tracks apply.</criterion>
</verification>
</requirement>
<requirement id="R-021" priority="could" source="user" status="active">
<title>Bandleader Prompt Easter Eggs</title>
<statement>The system COULD answer two exact bandleader prompts without any LLM call: "more cowbell" adds a synthesized Cowbell instrument with its own mute and volume control, and "rick roll", "rickroll", or "rick astley" stops the band and plays the bundled rickroll.mid score through the built-in synthesizer.</statement>
<verification>
<criterion>Given the user submits "more cowbell", when the prompt is sent, then a Cowbell plays with the groove, its mute and volume controls appear, and 0 LLM calls are made.</criterion>
<criterion>Given playback is active and the user submits "rickroll", when the prompt is sent, then the band stops, rickroll.mid plays through the built-in synthesizer, and 0 LLM calls are made.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Blackboard State (Cycle Request): {target_cycle: integer >= 1, bpm: integer (70..160), key: string, chords: string[4], user_request: string (0..200 chars), tracks: {drums, bass, keys, guitar}}; guitar is optional on input and defaults to 4 empty bars; ephemeral per browser session with no persistence across sessions.</contract>
<contract id="DC-02">Drums Track: 4 bars, each containing deduplicated step index arrays (0..15) for kick, snare, hat, and perc.</contract>
<contract id="DC-03">Bass Track and Guitar Track: 4 bars, each containing a list of note events {step: 0..15, note: pitch string, vel: 0.1..1.0, dur: 1..16}. An agent may return a note as compact text "step:pitch:dur[:vel]" (for example "4:C5:2:80", vel above 1 read as a percentage); the server expands it to the event form and drops malformed notes.</contract>
<contract id="DC-04">Keys Track: {style: "stabs" | "pad" | "arp", bars: 4 bars of chord events {step: 0..15, notes: pitch string[], vel: 0.1..1.0, dur: 1..16}}.</contract>
<contract id="DC-05">Agent Update Event: {target_cycle: integer, instrument: "drums" | "bass" | "keys" | "guitar", band_note: string (max 160 chars), fallback: boolean}; streamed in-session only.</contract>
<contract id="DC-06">Cycle Ready Event: {target_cycle: integer, bpm: integer (70..160), key: string, chords: string[4], tracks: {drums, bass, keys, guitar}}; streamed in-session only.</contract>
</data_contracts>
<non_goals>
<item>User accounts, authentication, and persistent database storage: explicitly out of scope for this stateless single-page portfolio app.</item>
<item>Audio-to-audio or audio-generation models: band communication is strictly symbolic MIDI/step-grid data.</item>
<item>Manual note-by-note piano roll or step-grid editing: musical changes are driven by live text prompts and agent collaboration. Editing tempo, key, and chords (R-018) is not note editing and is allowed.</item>
<item>Sample packs or external audio asset downloads: all built-in sound is synthesized directly in the browser. The one bundled file, static/rickroll.mid (R-021), is a MIDI score played through that synthesizer, not recorded audio.</item>
</non_goals>
<later>
<item priority="could">Downloadable standard MIDI (.mid) file export of the current or recorded jam session.</item>
<item priority="could">Additional musician agents beyond Drums, Bass, Keys, and Guitar (e.g., Percussionist).</item>
</later>
<constraints>
<constraint basis="chosen" area="technical">Use Python FastAPI + Server-Sent Events (SSE) + Vanilla HTML/CSS/JS (zero frontend build step).</constraint>
<constraint basis="chosen" area="technical">Do not use Streamlit.</constraint>
<constraint basis="chosen" area="technical">Synthesize all built-in instrument audio using the browser Web Audio API with zero external audio assets (the bundled rickroll.mid score of R-021 is played through that synthesizer).</constraint>
<constraint basis="chosen" area="technical">Use the browser Web MIDI API (navigator.requestMIDIAccess) for optional external MIDI output.</constraint>
<constraint basis="chosen" area="technical">Use gemini-3.1-flash-lite via the google-genai Python SDK with structured JSON outputs.</constraint>
<constraint basis="given" area="technical">Load GEMINI_API_KEY (and optional model/cap overrides) server-side from a local .env file; never expose API keys to the browser.</constraint>
<constraint basis="chosen" area="technical">No database setup and no authentication.</constraint>
<constraint basis="chosen" area="technical">Use an 80s hardware tracker visual aesthetic (e.g., Roland TR-808 / Amiga ProTracker style).</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: Modern desktop browser (Chromium-based for Web MIDI Out), online-only for AI generation, single-user session volume.</assumption>
<assumption status="open">Environment: Run locally via uvicorn first; public deployment target and hosting budget to be confirmed if deployed.</assumption>
<assumption status="open">Working: User runs all git commits manually; coding agent only proposes commit commands and messages.</assumption>
<assumption status="open">Working: Single coding agent inside IDE following the Clean-Code Prompt Pipeline (Stages 3 to 5).</assumption>
</assumptions_and_debt>
<open_questions>
<question blocks="design">What exact MIDI channel numbers and General MIDI drum note numbers should be used for Drums, Bass, and Keys when external MIDI output is enabled?</question>
<question blocks="design">Should Keys and Drums run in parallel (Stage 1) followed by Bass (Stage 2) so Bass locks to the new chords and kick hits, or should all three run in strict parallel?</question>
<question blocks="design">What exact per-agent timeout threshold (in seconds) should trigger per-instrument fallback?</question>
</open_questions>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014,R-015,R-016">Initial requirements spec created from user architecture notes and chat session.</entry>
<entry version="0.2" date="2026-12-10" r_ids="R-001,R-006,R-013,R-015,R-017,R-018,R-019,R-020,R-021">User-requested additions: Guitar melody agent (R-020), editable BPM, key and chords (R-018), per-instrument volume (R-017), instrument sound choices including an acoustic drum kit (R-019), and prompt easter eggs (R-021). R-001, R-006, R-013 and R-015 now name Guitar; DC-01, DC-03, DC-05 and DC-06 gain the guitar track and compact note text; the sample-asset non-goal and the zero-external-audio-assets constraint note the bundled rickroll.mid score; the Percussionist stays under later.</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-08">
<check n="1" result="na">No HANDOFF.md packet; requirements derived directly from user notes and chat.</check>
<check n="2" result="pass">All 16 requirements have a source, statement keyword matching priority, and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable Given/when/then checks with no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm; all stack choices live in constraints.</check>
<check n="5" result="pass">non_goals is non-empty (auth/DB, audio-to-audio models, manual step editing, sample assets).</check>
<check n="6" result="na">No packet; all discussed user items are placed in requirements, non_goals, or later.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No requirement-blocking open questions remain; the 3 open questions block design only.</check>
<check n="9" result="pass">Unconfirmed environment and working defaults are recorded in assumptions_and_debt with status open.</check>
<summary>Finalized 16 requirements (12 Musts, 4 Shoulds) for the T1 public Agentic_MIDI_Band single-page web app: zero-cost starter groove playback, 4-bar lookahead generation, seamless downbeat swap, zero-glitch fallback, per-instrument fault isolation, coordinated Drums/Bass/Keys adaptation, live bandleader requests (1-200 chars), request-driven default with manual evolve, capped Auto-Jam (default 8 cycles), musical boundary validation, live 16-step sequencer readout, Stage Chatter feed, per-instrument mute, master volume, external MIDI output routing, and mid-cycle request queuing. Stack choices (FastAPI, SSE, Vanilla JS, Web Audio, Web MIDI, gemini-3.1-flash-lite, .env key, no Streamlit) are captured as constraints. MIDI channel mapping, 2-stage vs. parallel agent execution, and per-agent timeout values remain design-only open questions for Stage 3.</summary>
</gate_report>
</requirements_spec>
