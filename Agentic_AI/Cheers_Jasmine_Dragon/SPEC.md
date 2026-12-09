<requirements_spec source="existing_spec" version="0.2" project="Cheers_Jasmine_Dragon">
<goal>
<idea>A single-page conversational web app (Cheers &amp; The Jasmine Dragon) demonstrating persistent cross-session memory across six AI host personas in two venues, using a structured patron profile plus vector-searched episodic memories with staff-handoff attribution and a live memory inspector.</idea>
<problem>The author's portfolio needs a demonstration that an agent can reliably remember a returning user's name, drink, preferences, and life events across visits and across hosts, and that reviewers can verify retrieval independently of persona styling.</problem>
<success>A deployed URL where a patron checks in by handle, chats with any host, returns later or switches hosts, and is greeted with accurate recalled facts attributed to the host who witnessed them, while the sidebar shows the profile, the memories retrieved last turn with scores, and all stored memories.</success>
<actors>
<actor>Patron (visitor identified by a lightweight handle)</actor>
<actor>Host personas: Sam Malone, Woody Boyd, Coach (Ernie Pantusso) at Cheers; Uncle Iroh, Zuko, Aang at The Jasmine Dragon</actor>
<actor>Age-gate judge (LLM bouncer)</actor>
<actor>Memory Curator (post-turn LLM extractor)</actor>
<actor>External LLM and embedding service</actor>
<actor>Persistent memory store</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="existing_spec" status="active">
<title>Patron Check-In</title>
<statement>The system MUST identify a patron by a handle normalised to lowercase, send a returning patron with a complete profile straight to chat with their last host while incrementing their visit count and clearing the chat, and send a new patron to the venue doorway.</statement>
<verification>
<criterion>Given handle "Alex_Dev" has a complete profile with visit count 2, when the patron checks in as "alex_dev", then chat opens with the last active host, the sidebar shows Visit #3, and no prior chat messages are shown.</criterion>
<criterion>Given handle "newbie" has no profile, when the patron checks in, then the venue doorway appears.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="existing_spec" status="active">
<title>Venue Selection</title>
<statement>The system MUST let the patron step into Cheers or The Jasmine Dragon, routing an unverified patron who picks Cheers to the age check and every other choice to the host picker.</statement>
<verification>
<criterion>Given a patron with age_verified false, when they step into Cheers, then the age check appears.</criterion>
<criterion>Given any patron, when they step into The Jasmine Dragon, then the host picker for that venue appears.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="existing_spec" status="active">
<title>Honor-System Age Check</title>
<statement>The system MUST ask one randomly chosen generational trivia question, pass the patron unless they explicitly say they are under 21 or ask for tea, remember a pass so the patron is never carded again, and route a patron who skips to tea to The Jasmine Dragon.</statement>
<verification>
<criterion>Given the trivia question is shown, when the patron answers with a joke, then a playful reply acknowledges the honor system, age_verified becomes true, and the Cheers host picker appears.</criterion>
<criterion>Given a verified patron returns and picks Cheers, when routing runs, then the age check is skipped.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="existing_spec" status="active">
<title>Host Selection and Opening Greeting</title>
<statement>The system MUST offer the three hosts of the chosen venue and, once one is picked, open chat with a greeting from that host that draws on the patron's stored profile and memories.</statement>
<verification>
<criterion>Given the Cheers host picker, when the patron picks Sam, then chat opens with a greeting from Sam Malone.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="existing_spec" status="active">
<title>Streamed In-Persona Chat</title>
<statement>The system MUST stream each host reply in that host's voice at 2 to 4 sentences, following the venue's tone and immersion guardrails.</statement>
<verification>
<criterion>Given chat with Uncle Iroh, when the patron sends a message, then the reply streams token by token in Iroh's voice.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="existing_spec" status="active">
<title>Always-On Patron Profile</title>
<statement>Every host reply MUST be informed by the patron's stored name, favourite drink, preferences, venue, and visit count, whether or not the current message mentions them.</statement>
<verification>
<criterion>Given the profile stores favourite drink "Irish coffee", when the patron says "the usual, please", then the host's reply names Irish coffee.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="existing_spec" status="active">
<title>Relevant Episodic Recall</title>
<statement>Before each reply the system MUST retrieve at most 4 of the patron's stored episodic memories whose similarity to the message is at least 0.45, ordered by similarity, and make them available to the host.</statement>
<verification>
<criterion>Given a stored memory "Adopted a greyhound named Biscuit", when the patron asks "Remember my dog?", then the sidebar's "Retrieved Last Turn" lists that memory with a score of at least 0.45.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="existing_spec" status="active">
<title>Staff Handoff Attribution</title>
<statement>The system MUST present each retrieved memory to the host as first-hand when that host witnessed it, as a staff handoff note from the named co-worker when another host in the same venue witnessed it, and as general background that must not mention the other venue when it came from the other venue.</statement>
<verification>
<criterion>Given Sam witnessed a memory and Woody is now on shift, when the memory is retrieved, then Woody's reply refers to it as something Sam passed along.</criterion>
<criterion>Given a memory was made at Cheers, when it is retrieved at The Jasmine Dragon, then the host's reply does not mention Cheers.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="existing_spec" status="active">
<title>Post-Turn Memory Curation</title>
<statement>After each streamed reply the system MUST extract any newly stated name or favourite drink (overwriting the stored value), any durable preferences (merged into the stored set), and any new atomic personal facts (appended as episodic memories tagged with the active host and venue), then notify the patron and refresh the inspector.</statement>
<verification>
<criterion>Given the stored drink is "beer", when the patron says "I've switched to cider", then the profile's favourite drink becomes "cider", a "Bartender's Notebook updated!" toast appears, and the sidebar shows the new value.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="existing_spec" status="active">
<title>Cross-Session Persistence</title>
<statement>The patron profile and episodic memories MUST persist across browser sessions and app restarts on the same deployment.</statement>
<verification>
<criterion>Given a patron told Sam a fact and closed the browser, when the same handle checks in from a new session, then the fact appears under "All Stored Episodic Memories".</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="existing_spec" status="active">
<title>Shift Change, New Visit, Switch Venue, Switch Patron</title>
<statement>During chat the system MUST let the patron switch to another host in the same venue (recording the previous host and adding the new host's greeting), start a new visit (clearing chat and incrementing the visit count), return to the venue doorway, or return to check-in as a different patron.</statement>
<verification>
<criterion>Given chat with Sam, when the patron selects Woody in Shift Change, then Woody's greeting is appended and the stored last_served_by is "sam".</criterion>
<criterion>Given chat at visit 3, when the patron presses New Visit, then the chat is cleared, a fresh greeting appears, and the sidebar shows Visit #4.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="existing_spec" status="active">
<title>Bartender's Notebook Inspector</title>
<statement>The sidebar MUST show the models in use, the patron handle and visit number, the always-injected profile, the memories retrieved on the last turn with their similarity scores and witnessing host, and an expandable list of all stored episodic memories.</statement>
<verification>
<criterion>Given a patron is checked in, when the sidebar renders, then it shows a "Semantic Profile (Always Injected)" block and a "Retrieved Last Turn (Vector Search)" block.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="must" source="existing_spec" status="active">
<title>Coach Recall Accuracy</title>
<statement>The Coach persona MUST state retrieved core facts (name, favourite drink, life events) accurately, confining his scatterbrained charm to harmless framing or brief second-guessing before landing on the right fact.</statement>
<verification>
<criterion>Given the profile's favourite drink is "Irish coffee", when Coach greets the patron, then he names Irish coffee correctly, even if he hesitates first.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="must" source="existing_spec" status="active">
<title>Missing Credential Halt</title>
<statement>The system MUST stop with a visible error when no model credential is configured.</statement>
<verification>
<criterion>Given no GEMINI_API_KEY in secrets or environment, when the app loads, then an error is shown and no stage renders.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Stage: "PATRON_CHECKIN" | "DOORWAY" | "AGE_CHECK" | "PICK_HOST" | "CHAT"; transitions: PATRON_CHECKIN to CHAT (returning complete patron) or DOORWAY (new); DOORWAY to AGE_CHECK (Cheers and not age_verified) or PICK_HOST; AGE_CHECK pass sets age_verified true and venue "cheers", skip sets venue "jasmine_dragon", both to PICK_HOST; PICK_HOST to CHAT after the greeting.</contract>
<contract id="DC-02">patrons table (Semantic Profile): handle TEXT PRIMARY KEY (lowercase), name TEXT, venue TEXT ("cheers" | "jasmine_dragon"), active_host TEXT ("sam" | "woody" | "coach" | "iroh" | "zuko" | "aang"), age_verified INTEGER (0 | 1), favorite_drink TEXT, preferences TEXT (JSON key-value map), visit_count INTEGER, last_served_by TEXT, updated_at TEXT (UTC ISO-8601).</contract>
<contract id="DC-03">memories table (Episodic Memory): id INTEGER PRIMARY KEY, handle TEXT NOT NULL (references patrons.handle), content TEXT NOT NULL (atomic fact), witnessed_by TEXT NOT NULL (host key), venue TEXT NOT NULL, embedding TEXT NOT NULL (JSON float array), created_at TEXT NOT NULL (UTC ISO-8601).</contract>
<contract id="DC-04">Structured outputs: AgeGateVerdict {passed: boolean, reply: string}; PreferenceItem {key: string, value: string}; MemoryDiff {name: string | null, favorite_drink: string | null, preferences: PreferenceItem[], new_episodic_memories: string[]}; a missing AgeGateVerdict parse defaults to passed.</contract>
<contract id="DC-05">Retrieval: query embedded with task type RETRIEVAL_QUERY, stored facts with RETRIEVAL_DOCUMENT; cosine similarity over the patron's rows; keep score &gt;= 0.45, sort descending, top_k 4; result kept in session as last_retrieved.</contract>
<contract id="DC-06">Prompt assembly per turn, in order: Venue layer (tone, 2 to 4 sentence length, immersion guardrails), Character card (voice, cadence, recall style), Patron semantic profile, Retrieved episodic memories with handoff tags ("You witnessed this directly" | "Staff handoff note from &lt;Coworker Name&gt;" | "General patron background (from another venue—do not mention the other venue)").</contract>
<contract id="DC-07">Age-gate question bank: 5 generational trivia questions (Gen X / Boomer, Millennial, Millennial / Gen X, Older Gen Z / Millennial, Older Gen Z), one chosen at random per check.</contract>
<contract id="DC-08">Configuration via get_secret(key, default), reading st.secrets then the environment: GEMINI_API_KEY (required), CHAT_MODEL (default gemini-3.1-flash-lite), EMBED_MODEL (default gemini-embedding-001).</contract>
</data_contracts>
<non_goals>
<item>Hard identity or age verification: the age check is a playful generational-trivia honor system.</item>
<item>Multi-user authentication or OAuth: patrons are lightweight handles for frictionless portfolio testing.</item>
<item>A hosted cloud database in v1: persistence is isolated behind MemoryStore on local SQLite.</item>
</non_goals>
<later>
<item priority="could">Cloud persistence: swap MemoryStore to Supabase Postgres with pgvector using st.secrets credentials.</item>
<item priority="could">Deduplication guard: skip new episodic rows with cosine similarity &gt;= 0.88 to an existing memory, or run a consolidation pass.</item>
<item priority="could">Notebook controls: edit and delete buttons for stored memories.</item>
<item priority="could">1-click demo regular: a pre-seeded patron so reviewers can see multi-visit staff handoff in under 15 seconds.</item>
</later>
<constraints>
<constraint basis="chosen" area="technical">Python with Streamlit as a single-page app routed by st.session_state.stage, keeping the Bartender's Notebook sidebar anchored and applying venue accents (#C87D28 Cheers amber, #2E7D5B Jasmine Dragon jade).</constraint>
<constraint basis="chosen" area="technical">Chat, age-gate judging, and memory curation use gemini-3.1-flash-lite via google-genai with thinking_level "minimal"; the age gate and curator use Pydantic v2 response schemas.</constraint>
<constraint basis="chosen" area="technical">Embeddings use gemini-embedding-001; similarity is computed in Python over the patron's rows.</constraint>
<constraint basis="chosen" area="technical">Persistence uses local SQLite at bartender_memory.db behind a MemoryStore class; the client and store are cached with @st.cache_resource.</constraint>
<constraint basis="chosen" area="technical">Memory writes run in a decoupled post-turn curator, not as in-turn tool calls, so streaming starts immediately.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="confirmed">Environment: Streamlit Community Cloud resets local disk on sleep or redeploy, so the SQLite store does not survive there (R-010 holds only on a persistent disk); accepted by the user as a known limitation on 2026-12-08.</assumption>
<assumption status="open">Technical: No memory deduplication; repeated facts can be stored twice.</assumption>
<assumption status="open">Technical: Linear similarity scan per patron suits tens to hundreds of memories, not large corpora.</assumption>
<assumption status="open">Technical: Unlike sibling Agentic_AI apps, there is no access gate or per-session quota, so a public deployment spends credits without a cap.</assumption>
<assumption status="open">Technical: The dependency file is named requirement.txt (singular), which deployment tooling that expects requirements.txt will not find; the folder also has no license file.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014">Reformatted the earlier markdown technical specification into the Code_Matrix requirements format; behaviour statements moved to requirements, schemas and prompt layout to data_contracts, technology choices to constraints, out-of-scope items to non_goals, and the engineering log's v2 roadmap to later.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-010">User accepted on 2026-12-08 that the SQLite store resets when Streamlit Community Cloud spins down; assumption marked confirmed. No requirement changes.</entry>
</change_log>
<gate_report stage="spec_reformat" date="2026-12-08">
<check n="1" result="pass">Every section of the earlier specification maps to R-001 through R-014, DC-01 through DC-08, constraints, or non_goals.</check>
<check n="2" result="pass">All 14 requirements have a source, a statement keyword matching priority (14 Musts), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty.</check>
<check n="6" result="pass">Deferred enhancements from the engineering log are kept separately in later.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No open questions remain.</check>
<check n="9" result="pass">Known limitations and newly found gaps are recorded in assumptions_and_debt with status open.</check>
<summary>Reformatted 14 requirements (14 Musts) for Cheers &amp; The Jasmine Dragon: handle check-in, venue selection, honor-system age check, host selection with greeting, streamed in-persona chat, always-on patron profile, top-4 episodic recall at 0.45 similarity, staff handoff attribution, post-turn memory curation, cross-session persistence, shift and visit controls, the Bartender's Notebook inspector, Coach recall accuracy, and a missing-credential halt.</summary>
</gate_report>
</requirements_spec>
