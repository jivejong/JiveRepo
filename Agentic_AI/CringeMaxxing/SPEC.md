<requirements_spec source="user_chat" version="0.2" project="CringeMaxxing">
<goal>
<idea>A humorous single-page multi-agent AI web app ("CringeMaxxing") where a parent enters a normal everyday phrase and watches two clashing Gen-Z slang consultant personas argue live in a writers' room before a synthesizer merges their worst instincts into one maximally embarrassing Dad Script, complete with optional 2-speaker consultant audio and a zero-cost client-side dad voice reader.</idea>
<problem>Most AI portfolio projects are generic single-turn chat wrappers; the author wants a funny, shareable portfolio demo that showcases multi-agent orchestration, live streaming UX, strict structured outputs, hybrid audio synthesis, and per-step latency/token observability in a lean single-page app.</problem>
<success>A publicly deployable single-page app where visitors enter a dad phrase, watch two antagonistic Gen-Z personas stream a bounded debate, optionally listen to a synthesized 2-speaker audio clip of the writers' room argument, receive a structured final script with an Aura Loss score, delivery notes, and slang glossary, play the final script through a zero-cost browser voice, and inspect per-step telemetry.</success>
<actors>
<actor>Parent / Visitor (user entering everyday phrases, configuring intensity, listening to audio, and reviewing telemetry)</actor>
<actor>Kyle — Brainrot Maximalist (Gen-Z consultant persona favoring chaotic TikTok/Twitch meme slang)</actor>
<actor>Chloe — Aesthetic Snob (Gen-Z consultant persona favoring Stan-Twitter/pop-culture irony and roasting Kyle)</actor>
<actor>CringeMaxxing Synthesizer (final judge merging both consultants' clashing suggestions into a structured Dad Script)</actor>
<actor>External LLM and Multi-Speaker TTS Service</actor>
<actor>Client Browser Speech Engine</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="user" status="active">

<title>Dad Phrase Input and Validation Guardrails</title>
<statement>The system MUST provide a single-line text input capped at 160 characters for the user's everyday dad phrase and MUST block pipeline execution with a clear inline message if the phrase is empty or if no server-side API credential is configured.</statement>
<verification>
<criterion>Given the user leaves the phrase input blank and clicks Initiate Aura Loss, when validation runs, then the pipeline does not invoke any external model and displays an inline warning prompting for a phrase.</criterion>
<criterion>Given no API key is configured in environment variables or deployment secrets, when the user clicks Initiate Aura Loss, then execution halts with an error message stating that the server-side API key is missing.</criterion>
<criterion>Given the user attempts to enter more than 160 characters into the phrase field, when typing or pasting, then the input restricts the text to a maximum of 160 characters.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>Configurable Maxxing Intensity and Bounded Debate Depth</title>
<statement>The system MUST expose controls allowing the user to select a Maxxing Intensity level from 1 through 5 (dynamically scaling both persona prompt directives and sampling temperature) and a bounded Argument Rounds count of 1 or 2.</statement>
<verification>
<criterion>Given the user adjusts the Maxxing Intensity slider between 1 and 5, when each level is selected, then the UI displays the corresponding intensity description and passes that level's directive and scaled temperature (0.7 to 1.1) to the consultant turns.</criterion>
<criterion>Given the user sets Argument Rounds to 1 or 2 and starts a run, when the writers' room executes, then exactly 1 or 2 rebuttal exchanges occur after the initial takes before synthesis begins.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Antagonistic Dual Gen-Z Consultant Personas</title>
<statement>The system MUST maintain two deliberately clashing Gen-Z personas—Kyle (Brainrot Maximalist) and Chloe (Aesthetic Snob)—each constrained to 2–3 punchy sentences per turn, instructed to roast the other's slang choices during rebuttals, and prohibited from emitting speaker prefixes or written stage directions so text passes cleanly into speech synthesis.</statement>
<verification>
<criterion>Given a debate run executes, when Kyle and Chloe produce their initial takes and rebuttals, then each persona stays in its assigned subculture voice, critiques the other's slang during rebuttal turns, and outputs plain spoken dialogue without speaker prefixes or bracketed stage directions.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>Bounded Multi-Stage Debate Pipeline with Live Streaming</title>
<statement>The system MUST execute a deterministic writers' room sequence—Stage 1 independent initial takes from Kyle and Chloe followed by Stage 2 sequential rebuttal rounds—streaming each turn's tokens incrementally into distinct speaker message containers as they arrive.</statement>
<verification>
<criterion>Given a valid phrase is submitted, when Stage 1 and Stage 2 execute, then Kyle's and Chloe's responses stream incrementally into separate labeled chat containers with distinct avatars rather than blocking behind a single full-pipeline spinner.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>Structured Final Dad Script Synthesis</title>
<statement>Following the debate, the system MUST invoke a synthesis step enforcing a strict typed output schema containing the final combined phrase, an integer Aura Loss / cringe score from 1 to 10, delivery stage directions, and a slang glossary mapping each slang term to a plain-English dad translation, and MUST render all four fields on the final script card.</statement>
<verification>
<criterion>Given the writers' room debate completes, when the synthesis step finishes, then the UI displays the final phrase, an Aura Loss metric formatted out of 10, the delivery notes, and an expandable glossary listing each term and its plain-English translation.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Toggleable Multi-Speaker Writers' Room Audio</title>
<statement>The system MUST provide a sidebar toggle enabling optional 2-speaker audio synthesis of the writers' room debate that batches all recorded Kyle and Chloe turns into a single multi-speaker TTS request with distinct voices and per-turn vocal style metadata, renders an inline audio player on success, and degrades gracefully to a warning without blocking the final Dad Script if audio generation fails.</statement>
<verification>
<criterion>Given the Writers' Room Audio toggle is enabled, when the debate completes, then the system sends all recorded dialogue turns in one multi-speaker TTS call using distinct voices and style cues for Kyle and Chloe and renders a playable audio clip.</criterion>
<criterion>Given the Writers' Room Audio toggle is disabled, when a run executes, then zero TTS API calls are made and the pipeline proceeds directly to final synthesis.</criterion>
<criterion>Given the TTS service returns an error or times out while the toggle is enabled, when the failure is caught, then the UI displays a non-blocking warning and still completes and renders the final Dad Script.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>Zero-Cost Client-Side "Hear Dad Say It" Playback</title>
<statement>The system MUST render a client-side "Hear Dad Say It" playback control directly beneath the final Dad Script using the browser's native speech engine at zero API cost, featuring Play and Stop controls, a slightly slowed and lowered pitch cadence, safe serialization of generated text to prevent script injection, no server rerun on playback, and a disabled fallback notice if the browser lacks speech synthesis support.</statement>
<verification>
<criterion>Given a final Dad Script is rendered in a supported browser, when the user clicks Hear Dad Say It, then the browser speaks the exact final phrase aloud without triggering a page reload or server request, and clicking Stop cancels playback immediately.</criterion>
<criterion>Given the final phrase contains single quotes, double quotes, or special characters, when the playback control renders and is clicked, then the phrase plays without JavaScript syntax errors or script injection.</criterion>
<criterion>Given the app is opened in a browser without native speech synthesis support, when the control renders, then the play button is disabled and an inline unsupported-browser message is displayed.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Under-the-Hood Latency and Token Telemetry</title>
<statement>The system MUST provide a toggleable observability drawer recording step name, model identifier, wall-clock latency in seconds, input token count, and output token count for every text and audio model call in the run, along with cumulative pipeline duration and total token count.</statement>
<verification>
<criterion>Given the Under-the-Hood Metrics toggle is enabled and a run completes, when the user expands the telemetry drawer, then a table lists one row per executed text, TTS (if enabled), and synthesis step with non-negative latency and token counts plus a summary line showing total pipeline time and total tokens.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Server-Side Credential Resolution</title>
<statement>The system MUST resolve the external API key strictly server-side—checking environment variables first and falling back to deployment secrets—without exposing an API key input field in the user interface.</statement>
<verification>
<criterion>Given the app loads in the browser, when the sidebar and main viewport are inspected, then no API key input field is rendered anywhere in the UI.</criterion>
<criterion>Given an API key is configured in deployment secrets and no environment variable is set, when a run executes, then the system authenticates using the deployment secret without exposing the key to the client.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="should" source="user" status="active">
<title>Per-Session Rate Limiting for Public Hosting</title>
<statement>When deployed publicly with a shared host API key, the system SHOULD support an optional per-session run limit (such as 5 runs per browser session) to protect API quota.</statement>
<verification>
<criterion>Given a per-session cap of 5 runs is active on a hosted deployment, when a visitor completes 5 runs and attempts a 6th, then execution is blocked with a friendly notice explaining the session limit.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Run Configuration: {dad_phrase: string (1..160 chars), cringe_level: integer (1..5), debate_rounds: integer (1..2), enable_debate_audio: boolean, show_telemetry: boolean}; ephemeral per browser session with no persistence.</contract>
<contract id="DC-02">Dialogue Turn Record: {speaker: "Kyle" | "Chloe", style: string, text: string}; accumulated in memory during Stage 1 and Stage 2 and passed as ordered multi-speaker input to the optional TTS step.</contract>
<contract id="DC-03">Final Dad Script Schema (strict JSON): {final_phrase: string, cringe_score: integer (1..10), delivery_notes: string, glossary: {term: string, dad_translation: string}[]}; validated at the model boundary before rendering.</contract>
<contract id="DC-04">Telemetry Step Record: {Step: string, Model: string, "Latency (s)": number >= 0, "Input Tokens": integer >= 0, "Output Tokens": integer >= 0}; accumulated per run in memory only.</contract>
<contract id="DC-05">Maxxing Intensity Mapping: Level 1 (0.7 temp, mildly awkward), Level 2 (0.8 temp, noticeably forced), Level 3 (0.9 temp, solidly painful), Level 4 (1.0 temp, severe secondhand embarrassment), Level 5 (1.1 temp, full disownment speedrun).</contract>
</data_contracts>
<non_goals>
<item>Client-side or sidebar API key entry: explicitly excluded so visitors never see a key input field and credentials remain strictly server-side.</item>
<item>Open-ended autonomous multi-agent loops without a fixed turn ceiling: excluded to prevent runaway token spend, high latency, and repetitive comedy.</item>
<item>User accounts, authentication databases, or persistent cross-session phrase history
