<requirements_spec source="existing_code" version="0.2" project="Agentic_Collaborative">
<goal>
<idea>A TMNT-themed compound multimodal web app (TMNT Agentic Poet) that turns an uploaded or camera-captured image into a narrated performance: Donatello extracts scene data, Michelangelo writes a four-line poem, Leonardo verifies its relevance with up to two rewrites, Raphael picks a mood, and Master Splinter narrates the poem over mood-matched local music.</idea>
<problem>The author's portfolio needs a demonstration of collaborative multi-agent handoffs, image-to-text-to-audio orchestration, closed-loop quality control, and cost-aware local verification before a semantic model call.</problem>
<success>A deployed URL where a visitor supplies a photo, presses one deliberate action, watches each agent's step stream live, and receives a scene report, a verified poem, a mood, male-voice narration, and matching background music that can be played together.</success>
<actors>
<actor>Visitor (supplies the image and starts the performance)</actor>
<actor>Donatello, Visionary agent (image to scene data)</actor>
<actor>Michelangelo, Bard agent (scene to poem)</actor>
<actor>Leonardo, Moderator agent (poem relevance check)</actor>
<actor>Raphael, Sentiment agent (poem to mood)</actor>
<actor>Master Splinter, Narrator and Maestro (voice and music)</actor>
<actor>External LLM service (vision and text)</actor>
<actor>Online neural text-to-speech service</actor>
<actor>Owner (unlimited access identity)</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="code" status="active">
<title>Image Input and Deliberate Start</title>
<statement>The system MUST accept a JPG, JPEG, PNG, or WEBP upload or a camera capture, and MUST start inference only when the visitor presses the Create Lair Performance action, which stays disabled until an image is present or while a result is displayed.</statement>
<verification>
<criterion>Given no image has been supplied, when the page renders, then the Create Lair Performance button is disabled.</criterion>
<criterion>Given an image is uploaded, when the visitor changes the input source radio, then no model call is made.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="code" status="active">
<title>Scene Extraction</title>
<statement>The Visionary step MUST downscale the image to at most 1024 by 1024 pixels and return a two-sentence factual description, a list of key entities, and a short setting, without inventing characters or details not visible in the image.</statement>
<verification>
<criterion>Given a photo of a dog on a beach, when the Visionary step completes, then the live status lists the extracted entities and the final scene report shows description, setting, and entities.</criterion>
<criterion>Given the Visionary step raises an error, when the pipeline runs, then an error names Donatello's failure and no later step runs.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="code" status="active">
<title>Poem Composition</title>
<statement>The Bard step MUST write a four-line rhythmic poem inspired by the scene that references at least one key entity and ends each line with a natural pause.</statement>
<verification>
<criterion>Given a scene with entities ["dog", "beach"], when the Bard step completes, then the poem has four lines and the status shows "Poem drafted".</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="code" status="active">
<title>Two-Stage Relevance Moderation with Rewrites</title>
<statement>The Moderator step MUST first approve the poem without a model call when any entity appears in it as a whole word or phrase, otherwise run a strict semantic relevance check, and on rejection MUST send the Bard back for up to two rewrites before proceeding with the last poem as best effort.</statement>
<verification>
<criterion>Given the poem contains the word "dog" and "dog" is an entity, when moderation runs, then the poem is approved with reason "Python keyword check passed" and no semantic call is counted.</criterion>
<criterion>Given "cat" is an entity and the poem contains "category" but not "cat", when moderation runs, then the keyword check does not approve it and the semantic check runs.</criterion>
<criterion>Given the semantic check rejects three consecutive poems, when the third rejection occurs, then the status reads "Rejected after 3 attempts — proceeding with best effort" and the pipeline continues.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="code" status="active">
<title>Mood Classification</title>
<statement>The Sentiment step MUST classify the approved poem and scene into exactly one of MELANCHOLY, WHIMSICAL, EPIC, or EERIE with a one-sentence reason, defaulting to WHIMSICAL when classification fails.</statement>
<verification>
<criterion>Given the Sentiment step raises an error, when the pipeline continues, then a warning appears and the mood shown is WHIMSICAL with reason "Default fallback."</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="code" status="active">
<title>Narration and Mood Music</title>
<statement>The system MUST narrate the poem in a deeper, slowed male voice with a pause after every line and MUST pair it with the local music track named for the mood, playing voice only with a warning when no matching track exists; when narration fails the system MUST still save and show the scene, poem, and mood, with a warning that narration is unavailable.</statement>
<verification>
<criterion>Given the mood is EPIC and an epic track exists, when results render, then separate Narrator and Maestro audio players appear with a Play Combined Performance button.</criterion>
<criterion>Given no track exists for the mood, when results render, then a warning says no music file was found and only the voice player appears.</criterion>
<criterion>Given the voice service fails, when the pipeline finishes, then the scene report, poem, and mood render with a warning that narration is unavailable, and the mood music player still appears when a track exists.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="code" status="active">
<title>Live Agent Status and Saved Results</title>
<statement>The system MUST stream each agent's progress beside its portrait during the run, MUST save the final results so reruns redisplay them without new model calls, and MUST offer a Start Over action that clears the results and the image input.</statement>
<verification>
<criterion>Given a completed performance, when the visitor interacts with an audio player, then the results re-render and the call counter does not change.</criterion>
<criterion>Given a completed performance, when the visitor presses Start Over, then the results disappear and the image input is empty.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="code" status="active">
<title>Switchable LLM Provider</title>
<statement>The system MUST support running the pipeline against either of two configured providers selected by deployment configuration, using a vision-capable model for scene extraction and a text model for every later step, and MUST halt with a visible error when the selected provider's credential is missing.</statement>
<verification>
<criterion>Given the provider switch selects the second provider, when a run completes, then the sidebar Turtle Team table names that provider's vision model for Donatello and its text model for the other agents.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="should" source="code" status="active">
<title>Access Gate and Session Quota</title>
<statement>When security is enabled the system SHOULD require a configured access code before the provider client is initialised, allow the owner identity unlimited calls, cap every other identity at a configured per-session limit (default 20) that counts vision, poem, semantic moderation, and mood calls but not music lookup or voice synthesis, block a second run while one is in flight, and offer an End session control.</statement>
<verification>
<criterion>Given a non-owner session has 0 calls remaining, when a model step is attempted, then "Demo usage limit reached for this session." is raised and the step does not call the provider.</criterion>
<criterion>Given a secured session, when the visitor presses End session, then results, image input, access, and quota state are cleared and the access-code screen returns.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Scene: {description: string (2 sentences), entities: string[], setting: string}.</contract>
<contract id="DC-02">Agent JSON Outputs: Bard {poem: string (4 lines, newline separated)}; Moderator {verified: boolean, reason: string}; Sentiment {mood: "MELANCHOLY" | "WHIMSICAL" | "EPIC" | "EERIE", reason: string}.</contract>
<contract id="DC-03">Performance Result (session only): {scene: DC-01, poem: string, moderator: {verified, reason}, mood: string, mood_reason: string, voice: bytes (mp3) | null, music: bytes | null}.</contract>
<contract id="DC-04">Mood Music Assets: audio_library/{melancholy,whimsical,epic,eerie}.mp3, looked up by lower-cased mood name.</contract>
<contract id="DC-05">Secrets Configuration: secured (boolean, default true), gemini (boolean, default true), GENAI_API_KEY or GEMINI_API_KEY, GROQ_API_KEY, access.users {identity: code}, limits.max_llm_calls_per_session (default 20).</contract>
</data_contracts>
<non_goals>
<item>Adding TMNT characters or references to the poem or scene unless they are visible in the image.</item>
<item>User authentication or provider-side spending limits: the gate and quota are session demo safeguards.</item>
<item>Generated music: music comes only from the four local mood tracks.</item>
</non_goals>
<later/>
<constraints>
<constraint basis="chosen" area="technical">Python with Streamlit as the single-page UI and orchestration host (app.py, security.py).</constraint>
<constraint basis="chosen" area="technical">Gemini mode uses gemini-3.1-flash-lite via google-genai for vision and text, with JSON response MIME type and temperature 0.6 for text steps.</constraint>
<constraint basis="chosen" area="technical">Groq mode uses qwen/qwen3.8-27b for vision (JPEG quality 85, base64 data URI) and openai/gpt-oss-120b for text, both in json_object mode with a 45-second timeout.</constraint>
<constraint basis="chosen" area="technical">Narration uses edge-tts voice en-US-GuyNeural at rate -24% and pitch -8Hz; images are resized with Pillow.</constraint>
<constraint basis="chosen" area="technical">MAX_BARD_RETRIES = 2; access codes are compared with hmac.compare_digest.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: Play Combined Performance restarts every audio element on the parent page through an injected script, which relies on the component iframe reaching the parent document.</assumption>
<assumption status="open">Working: Spec reverse-engineered from code on 2026-12-08; no original requirements conversation is on record.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009">Baseline spec reverse-engineered from the existing app.py, security.py, and README.md in the Code_Matrix requirements format.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-004,R-006">User-approved fixes on 2026-12-08: the keyword pre-check matches whole words or phrases only, and a failed narration keeps the scene, poem, and mood with a warning; DC-03 voice may be null; the two matching assumptions are closed.</entry>
</change_log>
<gate_report stage="code_baseline" date="2026-12-08">
<check n="1" result="pass">Every user-visible behaviour in app.py and security.py maps to R-001 through R-009.</check>
<check n="2" result="pass">All 9 requirements have a source, a statement keyword matching priority (8 Musts, 1 Should), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty.</check>
<check n="6" result="pass">No deferred enhancements are recorded in code or README, so later is empty.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No open questions remain.</check>
<check n="9" result="pass">Unconfirmed behaviours and the reverse-engineered origin are recorded in assumptions_and_debt with status open.</check>
<summary>Baselined 9 requirements (8 Musts, 1 Should) for the TMNT Agentic Poet: deliberate image-to-performance start, factual scene extraction, four-line poem composition, keyword-then-semantic moderation with up to two rewrites, four-way mood classification, slowed male narration with mood-matched local music, live agent status with saved results, switchable provider, and a session access gate with quota.</summary>
</gate_report>
</requirements_spec>
