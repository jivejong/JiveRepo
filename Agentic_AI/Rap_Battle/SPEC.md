<requirements_spec source="user_chat" version="0.2" project="Rap_Battle">
<goal>
<idea>A turn-based East Coast vs. West Coast AI rap battle web app with live voice synthesis, agent-controlled stage/beat changes, mid-verse moderation interrupts, and session telemetry.</idea>
<problem>The author's portfolio lacks a demonstrable project combining multi-agent orchestration, tool calling, multimodal audio streaming, and observability.</problem>
<success>A publicly deployed URL where rap battles run to completion, with working heat checks and mid-verse security stops.</success>
<actors>
<actor>User (viewer who submits the battle subject and toggles Mock TTS)</actor>
<actor>East Coast MC agent</actor>
<actor>West Coast MC agent</actor>
<actor>Heat Index Evaluator agent</actor>
<actor>Security agent</actor>
<actor>Judges agent</actor>
<actor>Moderator agent (Should)</actor>
<actor>External LLM service</actor>
<actor>External Voice Synthesis service</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Battle Subject Input</title>
<statement>The system MUST start a battle only when the user submits a free-text subject with a trimmed length from 1 to 100 characters.</statement>
<verification>
<criterion>Given the app is idle on the start screen, when the user submits "East vs West pizza" to start a battle, then a battle session starts with that subject displayed.</criterion>
<criterion>Given the app is idle on the start screen, when the user submits "", "   ", or a 101-character string, then the system displays a validation error message without starting a battle.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Turn-Based Battle Rounds</title>
<statement>The system MUST alternate verse turns between the East Coast MC and the West Coast MC for up to 3 rounds per battle.</statement>
<verification>
<criterion>Given a battle starts with no Security interrupt, when the battle runs to completion, then 6 verses are delivered in alternating MC order (3 per MC).</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="F-02" status="active">
<title>Verse Structure</title>
<statement>Each completed MC verse MUST contain 8 bars addressing the submitted battle subject.</statement>
<verification>
<criterion>Given an MC finishes a turn without interruption, when the verse appears in the transcript, then it contains 8 lines referencing the submitted battle subject.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="F-03" status="active">
<title>Parallel Heat Index Evaluation</title>
<statement>The system MUST evaluate every verse in parallel with its delivery to produce an integer Heat Index score from 1 to 10 displayed in the UI.</statement>
<verification>
<criterion>Given an MC is delivering a verse, when the parallel evaluation completes, then an integer Heat Index score from 1 to 10 is displayed in the UI for that verse.</criterion>
<criterion>Given a Heat Index evaluation returns a non-integer or out-of-range value, when the system validates the response, then it displays an error message instead of an invalid score.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="F-04" status="active">
<title>Security Mid-Verse Interrupt</title>
<statement>When a verse receives a Heat Index score of 8 or higher, Security MUST halt the active MC's delivery mid-verse with a record-scratch sound effect.</statement>
<verification>
<criterion>Given an MC is mid-verse and the Heat Index reaches 8, 9, or 10, when the threshold is triggered, then MC vocal delivery stops immediately, the record-scratch sound effect plays, and Security's intervention is displayed.</criterion>
<criterion>Given a verse receives a Heat Index score from 1 to 7, when the verse completes, then no Security interrupt or record-scratch sound effect occurs.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="F-04" status="active">
<title>Disqualification Outcome on Security Stop</title>
<statement>Upon a Security mic-cut, the system MUST end remaining rounds immediately so the Judges award the win by disqualification to the opposing MC.</statement>
<verification>
<criterion>Given Security cuts the East Coast MC's mic in any round, when the interrupt concludes, then no further MC verses occur and the Judges declare the West Coast MC the winner by disqualification.</criterion>
<criterion>Given Security cuts the West Coast MC's mic in any round, when the interrupt concludes, then no further MC verses occur and the Judges declare the East Coast MC the winner by disqualification.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="F-05" status="active">
<title>Live Voice Synthesis</title>
<statement>When Mock TTS is disabled, the system MUST play live synthesized voice audio for every speaking agent's utterance.</statement>
<verification>
<criterion>Given Mock TTS is disabled, when any agent delivers a line, then synthesized voice audio plays alongside the displayed text.</criterion>
<criterion>Given Mock TTS is disabled and voice synthesis fails or is rejected by upstream safety filters, when the utterance is processed, then the UI displays a visible error message and renders the utterance text without audio.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="F-09" status="active">
<title>Mock TTS Mode</title>
<statement>The system MUST provide a pre-battle Mock TTS toggle that, when enabled, renders timed text playback with zero external voice synthesis calls.</statement>
<verification>
<criterion>Given Mock TTS is enabled before starting a battle, when the battle runs, then utterances appear on timed pacing and reported TTS credits remain 0.</criterion>
<criterion>Given a battle is in progress, when the user views or interacts with the Mock TTS control, then the toggle cannot be changed until the battle ends.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="F-06" status="active">
<title>Dynamic Beat Switching</title>
<statement>The system MUST switch the active background beat among 10 pre-generated tracks when requested by an MC.</statement>
<verification>
<criterion>Given a battle is active, when an MC requests a valid track from the 10-track catalog, then background audio switches to that track and the UI displays the active track name.</criterion>
<criterion>Given a battle is active, when an MC requests an unknown track identifier, then the system rejects the request with an error message and keeps the current beat playing.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="F-07" status="active">
<title>Dynamic Stage Lighting</title>
<statement>The system MUST update the stage lighting theme or strobe effect when requested by an MC or Security.</statement>
<verification>
<criterion>Given a battle is active, when an MC or Security requests a valid lighting theme or strobe state, then the stage UI visibly changes to match that state.</criterion>
<criterion>Given a battle is active, when an agent requests an unknown lighting theme or strobe state, then the system rejects the request with an error message and preserves the current lighting state.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="F-08" status="active">
<title>Session Telemetry Panel</title>
<statement>The system MUST display an in-app telemetry panel showing cumulative LLM tokens, tool call counts, and TTS credits for the current session.</statement>
<verification>
<criterion>Given a battle runs with Mock TTS disabled, when verses and stage actions complete, then the telemetry panel updates with cumulative non-zero totals for LLM tokens, tool calls, and TTS credits.</criterion>
<criterion>Given a battle runs with Mock TTS enabled, when the battle completes, then the telemetry panel reports cumulative LLM tokens and tool calls while TTS credits remain 0.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="F-10" status="active">
<title>Judge Evaluation on Safe Completion</title>
<statement>When all 3 rounds finish without a Security interrupt, the Judges MUST evaluate the full transcript to produce a winner (East Coast or West Coast), a numeric score per MC, and a text rationale.</statement>
<verification>
<criterion>Given all 3 rounds complete with every verse scoring Heat Index 1 to 7, when the Judges deliver their verdict, then the UI displays the winner (East Coast or West Coast), a numeric score for each MC, and a text rationale.</criterion>
<criterion>Given a Judge response omits a required field (winner, score, or rationale), when the system validates the verdict, then it displays an error message instead of rendering an incomplete verdict.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="should" source="F-11" status="active">
<title>Moderator Battle Introduction</title>
<statement>Before round 1 starts, the Moderator SHOULD deliver an opening introduction naming the submitted battle subject.</statement>
<verification>
<criterion>Given a user starts a battle with subject "late night diners", when the battle begins, then the Moderator's intro references "late night diners" before the first MC verse.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="should" source="F-11" status="active">
<title>Moderator Coin Toss</title>
<statement>Before round 1 starts, the Moderator SHOULD run a coin toss to choose whether East Coast or West Coast performs first, defaulting to East Coast if omitted.</statement>
<verification>
<criterion>Given a battle starts with the Moderator active, when the coin toss result is announced, then the winning MC delivers the first verse of round 1.</criterion>
</verification>
</requirement>
<requirement id="R-015" priority="should" source="F-12" status="active">
<title>Beat-to-Vocal Auto-Ducking</title>
<statement>While synthesized vocal audio is playing, the system SHOULD reduce background beat volume to 40% of its baseline level, restoring baseline volume once vocal playback finishes.</statement>
<verification>
<criterion>Given a background beat is playing at baseline volume with Mock TTS disabled, when an agent vocal audio clip plays, then background beat volume drops to 40% of baseline for the duration of the clip and returns to baseline afterward.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Battle Input: {subject: string (trimmed length 1..100), mock_tts: boolean}; ephemeral per session with no persistence across sessions.</contract>
<contract id="DC-02">Verse Record: {round: integer (1..3), mc: "East Coast" | "West Coast", bars: string[8], heat_index: integer (1..10), interrupted: boolean}; in-session transcript only.</contract>
<contract id="DC-03">Stage Control Catalog: 10 predefined beat track identifiers and predefined stage lighting themes and strobe states; unknown identifiers are rejected at the boundary.</contract>
<contract id="DC-04">Judge Verdict: {winner: "East Coast" | "West Coast", outcome: "decision" | "disqualification", scores?: {east_coast: number, west_coast: number}, rationale: string}; in-session display only.</contract>
<contract id="DC-05">Session Telemetry: {llm_tokens: integer >= 0, tool_calls: integer >= 0, tts_credits: integer >= 0}; accumulated in memory for the current session only.</contract>
</data_contracts>
<non_goals>
<item>User accounts, authentication, and persistent database storage (F-14): explicitly out of scope for this stateless portfolio app.</item>
<item>Manual user overrides for background beats or stage lighting: beat and lighting changes are agent-triggered only.</item>
</non_goals>
<later>
<item priority="could">Text animations synced to vocal delivery timestamps (F-13).</item>
</later>
<constraints>
<constraint basis="chosen" area="technical">Exclusively use gemini-3.1-flash-lite via the google-genai SDK.</constraint>
<constraint basis="chosen" area="technical">Use ElevenLabs Free Tier (10,000 credits/month, non-commercial, attribution required).</constraint>
<constraint basis="chosen" area="technical">No database setup and no authentication.</constraint>
<constraint basis="chosen" area="technical">Enforce strict rhyme schemes and reject standard AI filler words.</constraint>
<constraint basis="chosen" area="technical">Do not use Streamlit; select the web frontend framework in Design.</constraint>
<constraint basis="chosen" area="technical">Use FastAPI + Server-Sent Events (SSE) + Vanilla HTML/CSS/JS (Web Audio API) as the web stack (D-001).</constraint>
<constraint basis="chosen" area="technical">Run locally via uvicorn first; target Google Cloud Run (Free Tier, containerized) for public deployment (D-004).</constraint>
<constraint basis="given" area="environment">Appetite: 8-12 hours target (24 hours max).</constraint>
<constraint basis="given" area="environment">Default to Gemini free-tier compatibility, with user's paid Gemini API credits available if latency or usage limits are reached.</constraint>
<constraint basis="given" area="working">User runs all git commits manually; agent only drafts the git add command and commit message.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: Python backend; modern desktop browser online-only; low single-user volume with no hard latency SLA.</assumption>
<assumption status="open">Technical: API keys stored server-side via environment variables; no PII stored; permissive OSS dependencies only.</assumption>
<assumption status="open">Environment: Free-tier public web host; standard Git and local CLI tooling.</assumption>
<assumption status="open">Working: Single coding agent; current IDE models; user reviews at Design gate and pre-deploy.</assumption>
</assumptions_and_debt>
<open_questions>
<question blocks="design">What are the exact names and metadata of the 10 pre-generated beat tracks and the stage lighting themes/strobe presets?</question>
<question blocks="design">What numeric scoring scale do the Judges use (e.g., 1-10 or 1-100)?</question>
</open_questions>
<change_log>
<entry version="0.1" date="2026-11-29" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014,R-015">Initial requirements spec created from kickoff handoff packet.</entry>
<entry version="0.2" date="2026-11-29" r_ids="R-001,R-004,R-005,R-007,R-008,R-009,R-010,R-011,R-015">Appended chosen web stack (D-001) and deployment target (D-004) constraints during Design (D5).</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-11-29">
<check n="1" result="pass">Every packet Must (F-01 through F-10) maps to at least one R-ID (R-001 through R-012).</check>
<check n="2" result="pass">All 15 requirements have a source, statement keyword matching priority, and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty (F-14 and manual beat/lighting overrides).</check>
<check n="6" result="pass">All packet items (F-01 through F-14) are placed in requirements, non_goals, or later.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">All requirement-blocking open questions are resolved; remaining open questions block design only.</check>
<check n="9" result="pass">All unconfirmed Phase 2 defaults are recorded in assumptions_and_debt with status open.</check>
<summary>Finalized 15 requirements (12 Musts, 3 Shoulds) for the T1 public Rap_Battle web app: 1-100 char free-text subject, 3 rounds of 8-bar verses, parallel Heat Index (1-10) with Security mid-verse mic-cut and record-scratch SFX at >=8 awarding a disqualification win to the opponent via Judges, Judge verdict after 3 safe rounds, live TTS with error/text-only fallback, pre-battle Mock TTS toggle, agent-controlled 10-track beats and stage lighting, in-app telemetry, Moderator intro/coin toss, and 40% beat auto-ducking. Deferred timestamped text sync (F-13) to later; excluded auth/DB (F-14), Streamlit, and agent-executed commits. Unconfirmed environment/working defaults stay open assumptions; beat/lighting catalog names and judge scoring scale remain design-only open questions.</summary>
</gate_report>
</requirements_spec>
