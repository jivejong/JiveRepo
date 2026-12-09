<requirements_spec source="existing_code" version="0.2" project="South_Park_Debate">
<goal>
<idea>A South Park-themed multi-agent debate web app (Town Hall Debate) where the visitor picks two characters and a round count, Mayor McDaniels generates an absurd family-friendly topic, a coin flip assigns stances and speaking order, the contenders argue in character, three judges evaluate independently, and Terrance and Phillip announce the winner, with live per-call OpenTelemetry stats.</idea>
<problem>The author's portfolio needs a demonstration of multi-agent role separation with transcript handoffs, deterministic call budgeting for a variable-length workflow, session-safe rendering that avoids duplicate inference, and in-app OpenTelemetry visibility for agent calls.</problem>
<success>A deployed URL where a visitor configures and runs a complete debate whose total call count is known and quota-checked before it starts, watches each call's latency and tokens appear live, and can re-view the finished debate without new model calls.</success>
<actors>
<actor>Visitor (configures and starts the debate)</actor>
<actor>Moderator agent (Mayor McDaniels, topic generator)</actor>
<actor>Two combatant agents (selected characters)</actor>
<actor>Three judge agents (Chef, Mr. Mackey, Wendy Testaburger)</actor>
<actor>Announcer agent (Terrance and Phillip)</actor>
<actor>External LLM service</actor>
<actor>Owner (unlimited access identity)</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="code" status="active">
<title>Match Configuration</title>
<statement>The system MUST let the visitor set agent temperature (0.0 to 1.0, default 0.7), rounds (1 to 5, default 2), and a Children roster of 12 or Adults roster of 15 characters, pick two different contenders, and start the debate only with an explicit button.</statement>
<verification>
<criterion>Given the visitor selects the same character for both contenders, when the sidebar renders, then the error "Opponents must be different!" appears and no debate can start.</criterion>
<criterion>Given the Adults roster is selected, when the contender lists open, then each list contains exactly the 15 adult characters.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="code" status="active">
<title>Topic Generation</title>
<statement>The Moderator MUST generate one family-friendly, silly town-hall topic per debate that differs from the previous debate's topic in the same session.</statement>
<verification>
<criterion>Given a debate has completed with topic T, when a new debate starts, then the topic request instructs the Moderator to avoid T and the Mayor's portrait appears with "TODAY'S TOPIC".</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="code" status="active">
<title>Coin Flip, Stances, and Speaking Order</title>
<statement>The system MUST have a randomly chosen contender call heads or tails, give the flip winner a randomly chosen FOR or AGAINST stance, assign the opposite stance to the loser, and make the loser open every round.</statement>
<verification>
<criterion>Given the coin flip result is shown, when the Speaking Order panel renders, then the contender named as taking the opposite stance is the one shown opening each round.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="code" status="active">
<title>In-Character Debate Rounds</title>
<statement>Each round MUST contain an opening statement from the opener that does not claim to rebut the opponent, followed by a response from the second speaker that directly answers that round's opening, each in the character's scoped persona and under two sentences.</statement>
<verification>
<criterion>Given rounds is 2, when the debate section completes, then exactly four argument cards appear, labelled "Opening statement" and "Response" alternately, each beside the speaker's portrait.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="code" status="active">
<title>Independent Judging and Final Announcement</title>
<statement>After the last round the system MUST have Chef, Mr. Mackey, and Wendy Testaburger each evaluate the full transcript and name a winner, then MUST have Terrance and Phillip announce the final winner from the judges' verdicts.</statement>
<verification>
<criterion>Given the debate rounds are finished, when judging completes, then three judge evaluations and one Terrance and Phillip announcement appear in that order.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="code" status="active">
<title>Deterministic Call Budget</title>
<statement>Each debate MUST use exactly 5 + 2 × rounds model calls (one topic, two arguments per round, three judges, one announcer), and when security is enabled the system MUST block the debate before it starts if the remaining quota cannot cover that whole budget.</statement>
<verification>
<criterion>Given a non-owner session with 6 calls remaining and rounds set to 1, when the visitor starts a debate, then "Demo usage limit reached for this session." appears and no model call is made.</criterion>
<criterion>Given rounds set to 3, when the debate completes, then the telemetry panel shows 11 calls.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="code" status="active">
<title>Live Per-Call Telemetry</title>
<statement>The sidebar MUST update after every model call with the call count, total tokens, and a table of agent, role, status, latency, and prompt, completion, and total tokens per call.</statement>
<verification>
<criterion>Given a debate is running, when the topic call completes, then the telemetry panel shows Calls 1 and a row for the Moderator with role "moderator".</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="code" status="active">
<title>Graceful Call Failure</title>
<statement>When a model call fails or returns empty text the system MUST insert a visible placeholder message in place of that speaker's text, mark the call status as error where it failed, and let the debate continue.</statement>
<verification>
<criterion>Given a judge call raises a provider error, when judging continues, then that judge's card shows "(API Error) The model request failed. Please try again." and the telemetry row's status is "error".</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="code" status="active">
<title>Saved Debate Replay</title>
<statement>The system MUST save each completed debate and re-render it on later reruns, with judge verdicts in tabs and the saved telemetry in the sidebar, without initialising the model client or making new calls.</statement>
<verification>
<criterion>Given a debate has completed, when the visitor moves the temperature slider, then the saved debate re-renders and the call counter does not change.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="code" status="active">
<title>Switchable LLM Provider</title>
<statement>The system MUST support running every agent role against either of two configured providers selected by deployment configuration, and MUST halt with a visible error when the selected provider's credential is missing.</statement>
<verification>
<criterion>Given the provider switch selects the second provider, when a debate completes, then the closing message names that provider's model.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="should" source="code" status="active">
<title>Access Gate, Quota, and Overlap Guard</title>
<statement>When security is enabled the system SHOULD require a configured access code before client and telemetry initialisation, fail closed when access configuration is missing, malformed, or has duplicate codes, allow the owner identity unlimited calls while still counting them, cap other identities at a configured per-session limit (default 20), and offer a Lock app control that clears access and the saved debate and resets the session's call count to 0; overlapping calls and overlapping debates SHOULD be blocked whether or not security is enabled.</statement>
<verification>
<criterion>Given security is enabled and no access users are configured, when the app loads, then "Access control is unavailable. Please contact the app owner." appears and the app stops.</criterion>
<criterion>Given the owner identity, when the sidebar renders, then the caption reads "API calls this session: N / Unlimited".</criterion>
<criterion>Given a secured session that has used 7 calls, when the visitor presses Lock app, then the access-code screen returns, the saved debate is gone, and the call count is 0.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Character Roster: Children (12) Stan Marsh, Kyle Broflovski, Eric Cartman, Kenny McCormick, Butters Stotch, Jimmy Valmer, Timmy Burch, Clyde Donovan, Tolkien Black, Craig Tucker, Tweek Tweak, Towelie; Adults (15) Randy Marsh, Sheila Broflovski, Liane Cartman, Stuart McCormick, Mr. Garrison, PC Principal, Sharon Marsh, Gerald Broflovski, Stephen Stotch, Jimbo Kern, Ned Gerblansky, Carol McCormick, Principal Victoria, Officer Barbrady, Big Gay Al; Judges Chef, Mr. Mackey, Wendy Testaburger; Moderator Mayor McDaniels; Announcer Terrance and Phillip. Each has a distinct system prompt and a portrait under images/.</contract>
<contract id="DC-02">Saved Debate (session only): {topic, opp1, opp2, stances {name: "FOR (Affirmative)" | "AGAINST (Negative)"}, coin_caller, coin_call, coin_result, coin_winner, winner_stance, first_agent, rounds, round_results {round, character, message_type, turn_role, argument}[], judge_results {judge, evaluation}[], announcer_text, telemetry_data, total_session_tokens}.</contract>
<contract id="DC-03">Telemetry Row: {Agent, Role: "combatant" | "moderator" | "judge" | "announcer", Status: "ok" | "error", Latency (s), Prompt Tokens, Completion Tokens, Total Tokens}; from span attributes agent.name, agent.role, call.status, metrics.*.</contract>
<contract id="DC-04">Secrets Configuration: secured (boolean, default true), gemini (boolean, default true), GEMINI_API_KEY, GROQ_API_KEY, access.users {identity: unique code}, limits.max_billable_operations_per_session (non-negative integer, default 20).</contract>
</data_contracts>
<non_goals>
<item>User accounts, persistent auditing, revocation, or rate limiting: the quota is session-scoped and a new browser session receives a new allowance.</item>
<item>Exporting telemetry to an external backend: spans go to an in-memory exporter for the sidebar only.</item>
<item>Offensive or adult content: persona prompts focus on vocal mannerisms and safe debate styles.</item>
</non_goals>
<later/>
<constraints>
<constraint basis="chosen" area="technical">Python with Streamlit as the single-page host (app.py, security.py); pinned streamlit 1.32.0, google-genai 2.24.0, opentelemetry-api and opentelemetry-sdk 1.23.0.</constraint>
<constraint basis="chosen" area="technical">Gemini mode uses gemini-3.1-flash-lite with a per-role system instruction; Groq mode uses openai/gpt-oss-120b with 512 max completion tokens, reasoning_effort low, include_reasoning false, and a 30-second timeout.</constraint>
<constraint basis="chosen" area="technical">Telemetry uses an OpenTelemetry TracerProvider with SimpleSpanProcessor and InMemorySpanExporter, cached as a Streamlit resource and cleared at the start of each debate.</constraint>
<constraint basis="chosen" area="technical">Access codes are compared with hmac.compare_digest against every configured code; unit tests live in tests/test_security.py.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Environment: tests/test_security.py could not be run locally because the installed OpenTelemetry SDK fails to import under Python 3.10.</assumption>
<assumption status="open">Technical: README says "more than 25" personas; the code has 27 combatants plus 3 judges, a moderator, and an announcer.</assumption>
<assumption status="open">Working: Spec reverse-engineered from code on 2026-12-08; no original requirements conversation is on record.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011">Baseline spec reverse-engineered from the existing app.py, security.py, tests/test_security.py, and README.md in the Code_Matrix requirements format.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-011">User decision on 2026-12-08: Lock app resets the session's billable-operation count to 0. Open question closed.</entry>
</change_log>
<gate_report stage="code_baseline" date="2026-12-08">
<check n="1" result="pass">Every user-visible behaviour in app.py and security.py maps to R-001 through R-011.</check>
<check n="2" result="pass">All 11 requirements have a source, a statement keyword matching priority (10 Musts, 1 Should), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty.</check>
<check n="6" result="pass">No deferred enhancements are recorded in code or README, so later is empty.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No open questions remain; the Lock app question was answered by the user on 2026-12-08.</check>
<check n="9" result="pass">Unconfirmed behaviours and the reverse-engineered origin are recorded in assumptions_and_debt with status open.</check>
<summary>Baselined 11 requirements (10 Musts, 1 Should) for the South Park Town Hall Debate: match configuration over 12 child and 15 adult personas, non-repeating topic generation, coin-flip stance and speaking order, in-character opening and response rounds, three independent judges plus a final announcer, a 5 + 2 × rounds call budget checked before start, live per-call telemetry, graceful call failure, saved replay, switchable provider, and a fail-closed access gate with quota and overlap guards.</summary>
</gate_report>
</requirements_spec>
