<requirements_spec source="existing_code" version="0.2" project="Agentic_Approval">
<goal>
<idea>A voice-driven state-machine web app (The Bundy Approval Desk) styled as a late-1980s sitcom household where a user records an idea, picks Peg or Al Bundy as the responder, and follows an escalating route of friend warnings, spouse warnings, rage, and exile based on an LLM risk score, with neural voice playback and OpenTelemetry instrumentation.</idea>
<problem>The author's portfolio needs a demonstration of explicit state transitions and escalation routing, audio transcription with human transcript review, persona-aware output and voice assignment, and GenAI observability across agentic operations.</problem>
<success>A deployed URL where a visitor records an idea, reviews and edits the transcript, receives a 1-to-10 score, hears voiced character warnings that escalate until they abort or are exiled, and can inspect token usage and an orchestration trace in the sidebar.</success>
<actors>
<actor>Visitor (records and submits the idea, chooses to abort or escalate)</actor>
<actor>Ear Agent (speech-to-text)</actor>
<actor>Logic Engine (idea scorer and router)</actor>
<actor>Spouse agent (Peg Bundy or Al Bundy)</actor>
<actor>Friend agent (Jefferson for Peg's route, Marcy for Al's route)</actor>
<actor>Voice Synthesizer (online neural text-to-speech service)</actor>
<actor>External LLM service</actor>
<actor>Telemetry backend (console or OTLP collector)</actor>
<actor>Owner (unlimited access identity)</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="code" status="active">
<title>Responder Selection</title>
<statement>The system MUST start each session by letting the visitor choose Peg Bundy or Al Bundy as the household responder, which fixes the scoring rubric, the assigned friend, and the voice mapping for the rest of the run.</statement>
<verification>
<criterion>Given the start screen, when the visitor presses "Talk to Peg", then the record screen shows Peg's intro and the orchestration trace logs "Persona: Peg Bundy".</criterion>
<criterion>Given the start screen, when the visitor presses "Talk to Al", then the record screen shows Al's intro and Marcy becomes the assigned friend.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="code" status="active">
<title>Voice Capture and Transcription</title>
<statement>The system MUST let the visitor record an idea with the microphone and, on an explicit Transcribe action, convert the recording to text.</statement>
<verification>
<criterion>Given a recording exists, when the visitor presses Transcribe, then the transcript review screen opens with the transcribed text and the trace logs "Transcription Complete".</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="code" status="active">
<title>Transcript Review Before Scoring</title>
<statement>The system MUST show the transcript in an editable field and score only the visitor-confirmed text after they press Submit for Evaluation.</statement>
<verification>
<criterion>Given the transcript reads "paint the house pink", when the visitor edits it to "paint the den pink" and submits, then the scorer receives "paint the den pink".</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="code" status="active">
<title>Persona-Specific Risk Scoring and Routing</title>
<statement>The system MUST score the idea from 1 to 10 with a one-sentence reason, using a marital-risk rubric for Peg and a household-compatibility rubric for Al, and MUST route scores 1 to 2 to the safe outcome and scores 3 to 10 to the friend intervention.</statement>
<verification>
<criterion>Given the score is 2, when evaluation completes, then a success message shows "2/10" and a Start Over button.</criterion>
<criterion>Given the score is 5, when evaluation completes, then the friend intervention screen appears.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="code" status="active">
<title>Escalation Ladder</title>
<statement>At each intervention stage the system MUST offer an abort choice and an escalate choice; escalating from the friend MUST lead to the spouse warning for scores 3 to 7 and straight to spouse rage for scores 8 to 10, escalating from the spouse warning MUST lead to spouse rage, and escalating from spouse rage MUST lead to exile.</statement>
<verification>
<criterion>Given the score is 6 and the friend has spoken, when the visitor presses "Doing it anyway", then the spouse warning screen appears.</criterion>
<criterion>Given the score is 9 and the friend has spoken, when the visitor presses "Doing it anyway", then the spouse rage screen appears with a CRITICAL RAGE label.</criterion>
<criterion>Given the spouse rage screen, when the visitor presses "Double Down", then the exile screen appears.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="code" status="active">
<title>Character Speech with Voice Playback</title>
<statement>The system MUST generate a two-sentence, profanity-free character response for each friend, spouse-warning, and rage stage, show it beside the character portrait, and autoplay it in a role-specific neural voice, substituting a fixed fallback line when the model returns empty text.</statement>
<verification>
<criterion>Given Peg is the responder and the spouse warning stage opens, when the speech is ready, then Peg's portrait and text appear and audio autoplays in the Peg voice.</criterion>
<criterion>Given the model returns an empty friend speech, when the stage renders, then a fallback warning line appears and the trace logs "Empty response fallback".</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="code" status="active">
<title>Abort and Exile Outcomes</title>
<statement>Aborting at any stage MUST show a "Crisis Averted" card with a voiced friend confirmation and a Return to Safety control that returns to responder selection; reaching exile MUST play the spouse's departure line, run a 10-second countdown, and reset the whole session.</statement>
<verification>
<criterion>Given any intervention stage, when the visitor presses an abort button, then the Crisis Averted card appears with a voiced confirmation.</criterion>
<criterion>Given the exile stage starts, when 10 seconds elapse, then all session state is cleared and the app reruns.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="code" status="active">
<title>No Duplicate Generation on Rerun</title>
<statement>The system MUST store each generated speech and synthesized audio clip for the session and reuse it on reruns instead of calling the model or voice service again.</statement>
<verification>
<criterion>Given the spouse warning has been generated and voiced, when the page reruns without a stage change, then no new model call or voice synthesis is recorded.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="code" status="active">
<title>Token Meter and Orchestration Trace</title>
<statement>The sidebar MUST show the provider and model, cumulative input, output, and total tokens with a per-call breakdown, and a newest-first orchestration trace of agent actions, with a control that clears both.</statement>
<verification>
<criterion>Given transcription and scoring have run, when the sidebar renders, then the per-call breakdown lists "transcribe" and "score_idea" rows with input and output token counts.</criterion>
<criterion>Given the trace has entries, when the visitor presses Clear Logs, then the trace and token events are emptied.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="code" status="active">
<title>Switchable LLM Provider</title>
<statement>The system MUST support running transcription, scoring, and character generation against either of two configured LLM providers selected by deployment configuration.</statement>
<verification>
<criterion>Given the provider switch selects the second provider, when a full run executes, then transcription and every text step complete and the sidebar names that provider's models.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="should" source="code" status="active">
<title>Access Gate and Session Quota</title>
<statement>When security is enabled the system SHOULD require a configured access code before any provider or voice request, allow the owner identity unlimited calls, cap every other identity at a configured per-session limit (default 20) that counts transcription, scoring, and character generation but not voice synthesis, block overlapping model requests, and offer a Lock app control that clears all session data.</statement>
<verification>
<criterion>Given a non-owner session has used 20 calls, when another model request is attempted, then "Demo usage limit reached for this session." is shown and no request is sent.</criterion>
<criterion>Given a secured session, when the visitor presses Lock app, then all session state is cleared and the access-code screen returns.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="should" source="code" status="active">
<title>GenAI Observability</title>
<statement>The system SHOULD emit a trace span and duration and token metrics for every transcription, chat, and text-to-speech operation, exporting to the console by default or to an OTLP collector when one is configured, and SHOULD keep working when the telemetry packages are not installed.</statement>
<verification>
<criterion>Given no OTLP endpoint is configured, when a scoring call runs, then a "chat" span carrying the model name and token usage prints to the console.</criterion>
<criterion>Given the telemetry packages are absent, when the app runs a full flow, then no telemetry error is raised.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Score Result: {score: integer (1..10), reasoning: string}; parsed defensively from model text after stripping think tags and code fences.</contract>
<contract id="DC-02">Session Stage: "choose_spouse" | "record_idea" | "review_transcript" | "evaluating" | "safe" | "friend_intervention" | "spouse_warning" | "spouse_rage" | "abort_success" | "exile".</contract>
<contract id="DC-03">Persona Map: wife = {name: "Peg Bundy", proposer: "Al Bundy", friend: "Jefferson", voices: spouse en-US-JennyNeural, friend en-US-ChristopherNeural}; husband = {name: "Al Bundy", proposer: "Peg Bundy", friend: "Marcy", voices: spouse en-US-GuyNeural, friend en-US-EmmaNeural}.</contract>
<contract id="DC-04">Token Event (session only): {time: "HH:MM:SS", task: "transcribe" | "score_idea" | "spouse_speech" | "friend_speech", input: integer, output: integer, total: integer}; Log Event: {time, agent, action, detail}.</contract>
<contract id="DC-05">Telemetry: service name "spousal-approval-system"; spans named "{operation} {model}" with gen_ai.* attributes; histograms gen_ai.client.token.usage, gen_ai.client.operation.duration, tts.audio.bytes; 15-second metric export interval.</contract>
<contract id="DC-06">Secrets Configuration: secured (boolean, default true), gemini (boolean, default true), GEMINI_API_KEY (also read from environment), GROQ_API_KEY, access.users {identity: code}, limits.max_llm_calls_per_session (default 20).</contract>
</data_contracts>
<non_goals>
<item>Account management or persistent rate limiting: the gate and quota are demo safeguards only.</item>
<item>Quoting or closely imitating dialogue from any TV show: prompts forbid it.</item>
<item>Persisting ideas, scores, or audio beyond the browser session.</item>
</non_goals>
<later/>
<constraints>
<constraint basis="chosen" area="technical">Python with Streamlit as the single-page state-machine host (app.py, security.py, telemetry.py).</constraint>
<constraint basis="chosen" area="technical">Gemini mode uses gemini-3.1-flash-lite for both audio transcription and text generation via google-genai.</constraint>
<constraint basis="chosen" area="technical">Groq mode uses whisper-large-v3-turbo for transcription and openai/gpt-oss-120b for text, with reasoning_effort low and a 512-token completion floor so reasoning does not consume all visible output.</constraint>
<constraint basis="chosen" area="technical">Voice synthesis uses edge-tts Microsoft Neural voices, retried once, cached per session by a SHA-256 key of voice and text.</constraint>
<constraint basis="chosen" area="technical">Observability uses the OpenTelemetry SDK following GenAI semantic conventions, with the OTLP HTTP exporter only when OTEL_EXPORTER_OTLP_ENDPOINT is set.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: The edge-tts voice service is online and reachable; synthesis fails the stage when it is not.</assumption>
<assumption status="open">Working: Spec reverse-engineered from code on 2026-12-08; no original requirements conversation is on record.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012">Baseline spec reverse-engineered from the existing app.py, security.py, telemetry.py, and README.md in the Code_Matrix requirements format.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-004,R-007">Closed two assumptions after the user-approved fixes on 2026-12-08: Peg's scoring prompt now has a banded rubric with calibration examples, and the unused exile_until key was removed. No requirement changes.</entry>
</change_log>
<gate_report stage="code_baseline" date="2026-12-08">
<check n="1" result="pass">Every user-visible behaviour in app.py, security.py, and telemetry.py maps to R-001 through R-012.</check>
<check n="2" result="pass">All 12 requirements have a source, a statement keyword matching priority (10 Musts, 2 Shoulds), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty.</check>
<check n="6" result="pass">No deferred enhancements are recorded in code or README, so later is empty.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No open questions remain.</check>
<check n="9" result="pass">Unconfirmed behaviours and the reverse-engineered origin are recorded in assumptions_and_debt with status open.</check>
<summary>Baselined 12 requirements (10 Musts, 2 Shoulds) for The Bundy Approval Desk: Peg or Al responder selection, voice capture with editable transcript, persona-specific 1-to-10 scoring and routing, a friend, spouse-warning, rage, and exile escalation ladder with abort at every step, voiced profanity-free character speech, session caching against duplicate generation, token meter and orchestration trace, switchable provider, session access gate with quota, and OpenTelemetry GenAI instrumentation.</summary>
</gate_report>
</requirements_spec>
