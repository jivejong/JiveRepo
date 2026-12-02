<requirements_spec source="user_chat" version="0.2" project="Sunday_Service">
<goal>
<idea>A turn-based AI Pentecostal sermon web app where a Preacher agent delivers a live voice-synthesized sermon with agent-called organ sounds while adapting in real time to tool-based explicit and implicit feedback from an evaluative Congregation agent.</idea>
<problem>The author's portfolio lacks a demonstrable project combining closed-loop affective multi-agent orchestration, LLM-as-a-judge content-and-tone gating, multimodal voice streaming, and observability.</problem>
<success>A publicly deployed URL where sermons run to completion with real-time preacher tone adaptation, organ accompaniment tool calls, dual-voice congregation callouts, and working Holy Spirit Heat Index thresholds for normal completion, early closing, and Shout eruptions.</success>
<actors>
<actor>User (viewer who submits the sermon subject and toggles Mock TTS)</actor>
<actor>Preacher agent</actor>
<actor>Congregation agent</actor>
<actor>Pre-Service Seeder agent</actor>
<actor>External LLM service</actor>
<actor>External Voice Synthesis service</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="derived: carry-over from Rap_Battle" status="active">

<title>Sermon Subject Input</title>
<statement>The system MUST start a service only when the user submits a free-text sermon subject with a trimmed length from 1 to 100 characters.</statement>
<verification>
<criterion>Given the app is idle on the start screen, when the user submits "Walking by faith in hard seasons" to start a service, then a service session starts with that sermon subject displayed.</criterion>
<criterion>Given the app is idle on the start screen, when the user submits "", "   ", or a 101-character string, then the system displays a validation error message without starting a service.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>Hidden Pre-Service Congregation Mood</title>
<statement>Before movement 1 starts, the system MUST generate a hidden pre-service congregation mood, an unknown backstory reason, and a starting integer Holy Spirit Heat Index from 3 to 7, withholding the mood and backstory from the Preacher agent and the UI until the service concludes.</statement>
<verification>
<criterion>Given a user starts a new service, when movement 1 begins, then the Congregation agent holds an initialized mood, secret reason, and starting Heat Index from 3 to 7 while neither the Preacher's context nor the active stage UI displays the secret reason.</criterion>
<criterion>Given the seeder returns an out-of-range starting Heat Index or empty secret reason, when the system validates the initial state, then it displays an error message without starting movement 1.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Sermon Length Limit and Normal Completion</title>
<statement>The system MUST enforce a maximum sermon length of 7 alternating Preacher and Congregation turns, signaling the Preacher on movement 7 to bring the sermon to a natural close and concluding normally with outcome "completed" after movement 7's evaluation whenever the Heat Index remains between 3 and 8.</statement>
<verification>
<criterion>Given a service runs with every Congregation evaluation resulting in a Heat Index from 3 to 8, when movement 7 and its Congregation evaluation complete, then the service concludes normally with outcome "completed" without triggering a quenched benediction or Shout eruption.</criterion>
<criterion>Given the service reaches movement 7 without an early threshold trigger, when the Preacher generates movement 7, then the Preacher receives a final-movement signal so the 3 to 5 sentences bring the sermon to a natural close.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>Sermon Movement Structure and Real-Time Tone Adaptation</title>
<statement>Each Preacher movement MUST contain 3 to 5 sentences faithful to the submitted sermon subject while adapting its spoken tone direction and rhetorical delivery based on the observable Congregation tool feedback pushed into its turn context from prior turns.</statement>
<verification>
<criterion>Given the Congregation emitted negative implicit cues (such as eyes rolling) and no explicit callout on the prior turn, when the Preacher delivers the next movement, then its output contains 3 to 5 sentences on the submitted sermon subject with a shifted vocal tone direction addressing the room's resistance.</criterion>
<criterion>Given the Congregation emitted positive explicit and implicit cues (such as "Preach!" and raised hands) on the prior turn, when the Preacher delivers the next movement, then its output contains 3 to 5 sentences on the submitted sermon subject that build momentum without accessing the hidden congregation mood or backstory.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>Congregation Tool-Based Explicit and Implicit Evaluation</title>
<statement>After every Preacher movement, the Congregation MUST submit feedback via validated tool calls containing 1 to 3 observable implicit body-language cues from the closed catalog, an optional explicit vocal callout (max 5 words) designating a male or female congregation voice, and separate substance (1 to 5) and tonal-fit (1 to 5) scores used to update the integer Heat Index (1 to 10) while blocking low-substance movements (substance score 1 or 2) from increasing the Heat Index.</statement>
<verification>
<criterion>Given a Preacher movement completes, when the Congregation executes its feedback tool calls, then the UI displays the updated integer Heat Index (1 to 10), 1 to 3 implicit body-language cues, and any explicit vocal callout (or silence if the callout tool was omitted).</criterion>
<criterion>Given a Preacher movement receives a low substance score (1 or 2) despite high vocal or musical intensity, when the Heat Index update is computed, then the Heat Index does not increase and cannot reach the Shout threshold.</criterion>
<criterion>Given a Congregation tool call omits required body-language cues or passes out-of-range evaluation scores, when the system validates the tool call, then it displays an error message instead of rendering invalid feedback.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Low-Spirit Early Closing</title>
<statement>When the Holy Spirit Heat Index drops to 2 or lower, the system MUST halt remaining regular movements and direct the Preacher to deliver one 3-to-5-sentence closing benediction to conclude the service.</statement>
<verification>
<criterion>Given a Congregation evaluation updates the Heat Index to 1 or 2 before movement 7 completes, when the threshold is triggered, then no further regular sermon movements occur, the Preacher delivers one 3-to-5-sentence closing benediction, and the service concludes with outcome "quenched".</criterion>
<criterion>Given a Congregation evaluation updates the Heat Index to 3 through 8 before movement 7, when the evaluation completes, then the service continues to the next scheduled movement.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>High-Spirit Shout Eruption</title>
<statement>When the Holy Spirit Heat Index reaches 9 or higher, the system MUST immediately start the Shout audio track, trigger the church eruption visual state, direct the Preacher to deliver one final 3-to-5-sentence celebratory climax movement over the Shout track, and conclude the service.</statement>
<verification>
<criterion>Given a Congregation evaluation updates the Heat Index to 9 or 10, when the threshold is triggered, then the Shout audio track plays, the stage UI switches to the eruption visual state, the Preacher delivers one 3-to-5-sentence climax movement over the Shout music, remaining regular movements are skipped, and the service concludes with outcome "shout".</criterion>
<criterion>Given a Congregation evaluation updates the Heat Index to 8 or lower, when the evaluation completes, then the Shout audio track and eruption visual state do not trigger.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Agentic Organ Sound Selection</title>
<statement>The system MUST play one-shot organ accompaniment clips (*_stab and building) from the predefined catalog under static/audio during the Preacher's movement, completing organ playback before the Congregation response begins, when requested via tool call by the Preacher.</statement>
<verification>
<criterion>Given a service is active, when the Preacher requests a valid organ cue from the catalog, then the system plays that one-shot organ clip concurrently with the Preacher's movement (completing before the Congregation response starts) and displays the active organ sound name in the UI.</criterion>
<criterion>Given a service is active, when the Preacher requests an unknown organ cue identifier, then the system rejects the request with an error message and preserves the current organ audio state.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Live Voice Synthesis</title>
<statement>When Mock TTS is disabled, the system MUST play live synthesized voice audio sequentially without overlapping voices for every Preacher movement (stripping inline stage notes and omitting vocal_direction from spoken TTS audio while still passing vocal_direction to the Congregation agent) and every non-silent Congregation explicit callout (using distinct male and female congregation voices).</statement>
<verification>
<criterion>Given Mock TTS is disabled, when the Preacher delivers a movement or the Congregation emits a male or female explicit callout, then synthesized voice audio plays to completion with the corresponding role voice without speaking inline stage notes or vocal_direction aloud before the next turn advances.</criterion>
<criterion>Given Mock TTS is disabled and voice synthesis fails due to daily quota exhaustion or non-429 upstream errors (retrying only transient per-minute 429s), when the utterance is processed, then the system fails fast, displays a visible error message, and renders the utterance text without audio.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="derived: carry-over from Rap_Battle" status="active">
<title>Mock TTS Mode</title>
<statement>The system MUST provide a pre-service Mock TTS toggle that, when enabled, renders timed text playback with zero external voice synthesis calls.</statement>
<verification>
<criterion>Given Mock TTS is enabled before starting a service, when the service runs, then utterances appear on timed pacing and reported TTS audio tokens remain 0.</criterion>
<criterion>Given a service is in progress, when the user views or interacts with the Mock TTS control, then the toggle cannot be changed until the service ends.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="derived: carry-over from Rap_Battle" status="active">
<title>Session Telemetry Panel</title>
<statement>The system MUST display an in-app telemetry panel showing cumulative LLM tokens, tool call counts across both agents, and TTS audio tokens for the current session.</statement>
<verification>
<criterion>Given a service runs with Mock TTS disabled, when movements, organ calls, and congregation feedback tool calls complete, then the telemetry panel updates with cumulative non-zero totals for LLM tokens, tool calls, and TTS audio tokens.</criterion>
<criterion>Given a service runs with Mock TTS enabled, when the service completes, then the telemetry panel reports cumulative LLM tokens and tool calls while TTS audio tokens remain 0.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="user" status="active">
<title>Post-Service Backstory Reveal and Outcome Summary</title>
<statement>When a service ends via normal completion, low-spirit closing, or Shout eruption, the system MUST display the service outcome, reveal the Congregation's hidden pre-service mood and secret reason, and display the Heat Index and substance-versus-resonance progression alongside a brief Congregation closing summary.</statement>
<verification>
<criterion>Given a service reaches any terminal state ("completed", "quenched", or "shout"), when the closing summary renders, then the UI displays the outcome, the hidden mood and secret reason, the turn-by-turn Heat Index and substance/resonance progression, and the Congregation's closing summary.</criterion>
<criterion>Given the closing summary omits a required field (outcome, secret reason, or summary text), when the system validates the final payload, then it displays an error message instead of rendering an incomplete reveal.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="should" source="derived: carry-over from Rap_Battle" status="active">
<title>Organ-to-Vocal Auto-Ducking</title>
<statement>While synthesized vocal audio is playing over an organ accompaniment clip or the Shout track (baseline gain 1.0 for Shout, 0.55 for organ cues), the system SHOULD reduce background music volume to 40% of its baseline level, restoring baseline volume once vocal playback finishes.</statement>
<verification>
<criterion>Given an organ accompaniment clip or the Shout track is playing at baseline volume (0.55 for organ cues, 1.0 for Shout) with Mock TTS disabled, when a vocal audio clip plays, then background music volume drops to 40% of baseline for the duration of the clip and returns to baseline afterward.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="should" source="user" status="active">
<title>Dynamic Sanctuary Visual Mood</title>
<statement>The stage UI SHOULD visibly shift sanctuary ambience styling to reflect the current Holy Spirit Heat Index level (cold, warming, heightened, or Shout eruption).</statement>
<verification>
<criterion>Given a service is active, when the Heat Index crosses between visual bands or hits the Shout threshold, then the stage UI visibly updates its sanctuary visual theme to match the active band.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Service Input: {subject: string (trimmed length 1..100), mock_tts: boolean}; ephemeral per session with no persistence across sessions.</contract>
<contract id="DC-02">Hidden Congregation Seed: {mood: string, secret_reason: string, starting_heat: integer (3..7)}; held in server session memory and withheld from Preacher and UI until service completion.</contract>
<contract id="DC-03">Preacher Movement Record: {movement: integer (1..7), vocal_direction: string (passed to Congregation evaluation; withheld from TTS audio and UI transcript display), spoken_text: string (3..5 sentences; inline stage notes stripped before TTS), organ_cue: "none" | "solemn_stab" | "reflective_stab" | "urgent_stab" | "joyful_stab" | "building", closing_mode: "none" | "final_movement" | "benediction" | "shout_climax"}; in-session transcript only.</contract>
<contract id="DC-04">Congregation Tool Feedback: {movement: integer (1..7), implicit_cues: ("EYES_ROLLING" | "CHECKING_WATCH" | "ARMS_CROSSED" | "FANNING_VIGOROUSLY" | "NODDING_SLOWLY" | "LEANING_FORWARD" | "HANDS_RAISED" | "ON_THEIR_FEET")[1..3], explicit_call: string | null (max 5 words), callout_voice: "male" | "female" | null, substance_score: integer (1..5), resonance_score: integer (1..5), heat_index: integer (1..10), internal_thought: string}; only implicit_cues and explicit_call are pushed to the Preacher; scores and internal_thought are withheld until reveal.</contract>
<contract id="DC-05">Organ Audio Catalog (under static/audio/): one-shot organ accompaniment clips played during the Preacher's movement (solemn_stab.mp3, reflective_stab.mp3, urgent_stab.mp3, joyful_stab.mp3, building.mp3) and system-triggered Shout loop (shout.mp3); unknown identifiers are rejected at the boundary.</contract>
<contract id="DC-06">Service Reveal: {outcome: "completed" | "quenched" | "shout", mood: string, secret_reason: string, turn_scores: {movement: integer, substance: integer, resonance: integer, heat_index: integer}[], summary: string}; in-session display only.</contract>
<contract id="DC-07">Session Telemetry: {llm_tokens: integer >= 0, tool_calls: integer >= 0, tts_audio_tokens: integer >= 0}; accumulated in memory for the current session only.</contract>
</data_contracts>
<non_goals>
<item>User accounts, authentication, and persistent database storage: explicitly out of scope for this stateless portfolio app.</item>
<item>Manual user overrides for organ sounds or congregation mood: organ cues are Preacher-triggered and mood is agent-driven only.</item>
<item>Live user microphone input: the user configures the sermon subject and observes the agents rather than preaching live.</item>
</non_goals>
<later>
<item priority="could">Configurable movement count and Heat Index thresholds in the pre-service UI.</item>
<item priority="could">Selectable church/congregation archetypes (e.g., Sunday Morning Main Sanctuary, Midweek Revival).</item>
</later>
<constraints>
<constraint basis="chosen" area="technical">Exclusively use gemini-3.1-flash-lite via the google-genai SDK for agent LLM calls.</constraint>
<constraint basis="chosen" area="technical">Use Google Gemini TTS (gemini-3.8-flash-lite-tts, native WAV output) with distinct prebuilt voices: Preacher (Sadachbia), Male Congregation (Charon), and Female Congregation (Vindemiatrix).</constraint>
<constraint basis="chosen" area="technical">No database setup and no authentication.</constraint>
<constraint basis="chosen" area="technical">Do not use Streamlit.</constraint>
<constraint basis="chosen" area="technical">Use FastAPI + Server-Sent Events (SSE) + Vanilla HTML/CSS/JS (Web Audio API) as the web stack.</constraint>
<constraint basis="chosen" area="technical">Run locally via uvicorn first; target Google Cloud Run (Free Tier, containerized) for public deployment.</constraint>
<constraint basis="given" area="environment">Appetite: 8-12 hours target (24 hours max).</constraint>
<constraint basis="given" area="environment">Default to Gemini free-tier compatibility, with user's paid Gemini API credits available if latency or usage limits are reached.</constraint>
<constraint basis="given" area="working">User runs all git commits manually; agent only drafts the git add command and commit message.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: Python 3.10+ backend; modern desktop browser online-only; low single-user volume with no hard latency SLA.</assumption>
<assumption status="open">Technical: API keys stored server-side via environment variables; no PII stored; permissive OSS dependencies only.</assumption>
<assumption status="open">Environment: Free-tier public web host; standard Git and local CLI tooling.</assumption>
<assumption status="open">Working: Single coding agent; current IDE models; user reviews at Design gate and pre-deploy.</assumption>
<assumption status="open">Defaults: Max 7 movements per service; Heat Index scale 1-10 integer; low-spirit closing at &lt;= 2; high-spirit Shout at &gt;= 9; substance score &lt;= 2 blocks Heat Index increases.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-01" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014">Locked initial requirements spec for Sunday_Service with 7-turn sermon cap, orchestrator-pushed Congregation feedback tools, substance-and-tone Heat gating, dual-voice Congregation TTS, closed body-language cues, and 10-track organ catalog under static/audio/.</entry>
<entry version="0.2" date="2026-12-01" r_ids="R-008,R-009,R-013">Removed looping organ bed files and cues in favor of one-shot stabs and building clips played during the Preacher's movement; excluded speaker notes and vocal_direction from TTS audio and UI transcript while passing vocal_direction to Congregation evaluation; set Shout baseline gain to 1.0 (0.55 for organ cues); documented prebuilt voices (Sadachbia, Charon, Vindemiatrix); and added fail-fast daily TTS quota handling.</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-01">
<check n="1" result="pass">All user requirements (Pentecostal Preacher TTS, organ tool calls, tool-based explicit/implicit Congregation evaluation, orchestrator push, 3-5 sentence pacing, 7-turn limit, substance-plus-tone Heat gating, male/female Congregation TTS, dual-bound Heat Index breakers with Preacher climax over Shout) map to R-001 through R-014.</check>
<check n="2" result="pass">All 14 requirements have a source, statement keyword matching priority, and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty (auth/DB, manual audio/mood overrides, live mic input).</check>
<check n="6" result="pass">All scope boundaries and deferred enhancements are cleanly separated into requirements, non_goals, and later.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">Zero open questions remain; organ catalog filenames under static/audio/ and body-language cues are locked in DC-04 and DC-05.</check>
<check n="9" result="pass">All unconfirmed environment, working, and threshold defaults are recorded in assumptions_and_debt with status open.</check>
<summary>Locked 14 requirements (12 Musts, 2 Shoulds) for the T1 public Sunday_Service web app: 1-100 char sermon subject, hidden pre-service congregation mood and secret reason (starting Heat Index 3-7), up to 7 alternating 3-to-5-sentence Preacher movements and tool-driven Congregation evaluations concluding normally when Heat stays 3-8, orchestrator-pushed observable feedback without leaking hidden state, substance and resonance scoring blocking heat-without-light, dual-bound circuit breakers (3-to-5-sentence benediction at &lt;=2, Shout track and eruption visuals with a 3-to-5-sentence Preacher climax over the Shout at &gt;=9), validated organ bed and stab tool calls under static/audio/, live Gemini TTS with distinct Preacher plus male and female Congregation voices, locked pre-service Mock TTS toggle, in-app telemetry, post-service backstory reveal, 40% background music auto-ducking, and dynamic sanctuary visuals.</summary>
</gate_report>
</requirements_spec>
