<requirements_spec source="existing_code" version="0.4" project="Agentic_Adversarial">
<goal>
<idea>A Simpsons-themed adversarial multi-agent web app (Simpson Snack Negotiation) where Bart pleads for a snack, rogue Homer may redirect him toward junk food, and Marge pre-screens the item, retrieves nutrition data through a tiered retrieval-augmented pipeline, and approves or denies it against configurable household sugar and fat limits.</idea>
<problem>The author's portfolio needs a compact demonstration of competing agent goals, agent handoffs, local semantic retrieval with quality-based fallbacks, LLM pre-screening before richer agent work, and explicit per-session cost control.</problem>
<success>A deployed URL where a visitor enters a snack, watches a multi-round negotiation with visible agent pleas, inner monologues, retrieval-tier provenance, and a final approve, hard-deny, or exhausted outcome, without repeated model calls on ordinary reruns.</success>
<actors>
<actor>Visitor (enters the snack request and adjusts house rules)</actor>
<actor>Bart agent (requester and alternative picker)</actor>
<actor>Homer agent (rogue interferer)</actor>
<actor>Marge agent (pre-screener and final decision maker)</actor>
<actor>Local pantry vector index</actor>
<actor>External LLM service with grounded web search</actor>
<actor>Owner (unlimited access identity)</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="code" status="active">
<title>Snack Request and Round Limit Entry</title>
<statement>The system MUST let the visitor submit a requested snack and a maximum negotiation round count from 1 to 5 (default 3), and MUST refuse to start a negotiation when the snack field is blank or the pantry data failed to load.</statement>
<verification>
<criterion>Given the main form is shown, when the visitor submits with a blank snack field, then a warning asks for a snack idea and no agent call is made.</criterion>
<criterion>Given the visitor enters "apple" with max rounds 3, when they press Start Negotiation, then a Live Negotiation section opens with a "Round 1" heading naming the requested snack.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="code" status="active">
<title>Bart Plea Per Round</title>
<statement>At the start of every round the system MUST have the Bart agent return the exact snack name, a one-sentence persuasive plea, and a 1-to-2 sentence inner monologue, and MUST record each distinct requested item in the round's attempted-items list.</statement>
<verification>
<criterion>Given a round begins for "donut", when the Bart agent responds, then the transcript shows Bart's plea, a "Requesting:" caption with the snack name, and an expandable inner-thoughts panel.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="code" status="active">
<title>Rogue Homer Interference</title>
<statement>After Bart's plea in each round, the system MUST give the Homer agent a 35% chance to interfere by pushing a high-sugar, high-fat alternative, drawn half the time from the pantry's donuts and otherwise from the 20 pantry items with the highest combined sugar and fat-proxy percentile ranks, and passed through the sensible-snack check (R-012), after which Bart MUST switch to Homer's item and Marge MUST rule on that item in the same round, told that Homer pushed it, so interference never consumes a negotiation round.</statement>
<verification>
<criterion>Given Homer's interference roll succeeds in round 1 of 1, when Homer responds, then the transcript shows Homer's argument and monologue, an info notice that Bart is swayed to Homer's item, and Marge's pre-screen or ruling on that item still appears in round 1.</criterion>
<criterion>Given Homer's interference roll fails, when the round continues, then no Homer message appears and the item proceeds to pre-screening.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="code" status="active">
<title>Pre-Screening Hard Deny</title>
<statement>Before any nutrition lookup the system MUST classify the requested item as non_food, toxic, adult_only, or food, and MUST end the whole negotiation with a hard deny when the item is not food.</statement>
<verification>
<criterion>Given Bart requests "beer", when pre-screening classifies it adult_only, then Marge shows an automatic denial with the category, a HARD DENY error appears, and no further rounds run.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="code" status="active">
<title>Tiered Nutrition Retrieval</title>
<statement>For a food item the system MUST first look up nutrition in the local pantry index and accept the best match only when its similarity meets the visitor-set threshold (0.0 to 1.0, default 0.45); otherwise it MUST fetch nutrition through grounded web search, and when that fails it MUST fall back to the model's own estimate, expressing every tier's values per 100 g and labelling the source used in every case.</statement>
<verification>
<criterion>Given the threshold is 0.45 and "apple" matches a pantry row at 0.80 similarity, when retrieval runs, then a "RAG Tier 1" panel shows the matched description, the similarity percentage, and source "Vector DB (Chroma)".</criterion>
<criterion>Given no pantry row meets the threshold, when retrieval runs, then a "RAG Tier 2" panel shows nutrition values with source "Web Search", or "Model Knowledge (fallback)" if the web lookup raised an error.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="code" status="active">
<title>Marge Rules-Based Decision</title>
<statement>The system MUST have the Marge agent APPROVE or DENY the item using the retrieved sugar, fat, cholesterol, and serving values against the visitor-set sugar limit (1 to 40 g per 100 g, default 10) and fat limit (1 to 40 g per 100 g, default 15), citing the actual numbers in her reasoning.</statement>
<verification>
<criterion>Given retrieved sugar exceeds the sugar limit, when Marge decides, then the transcript shows a DENY verdict whose reasoning cites the numbers and a caption naming the data source and both limits.</criterion>
<criterion>Given Marge returns APPROVE, when the round resolves, then a success banner names the approved item and its data source and the negotiation stops.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="code" status="active">
<title>Alternative Selection After Denial</title>
<statement>When Marge denies an item and rounds remain, the system MUST have the Bart agent pick a different snack that has not been attempted this negotiation, and MUST fall back to the visitor's original request when Bart returns a blank or repeated item.</statement>
<verification>
<criterion>Given round 1 ends in DENY for "candy bar", when Bart picks "pretzels", then an info notice announces "pretzels" for the next round with Bart's reasoning.</criterion>
<criterion>Given Bart returns an item already in the attempted list, when the alternative is checked, then an info notice says Bart falls back to the original request.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="code" status="active">
<title>Negotiation Outcome and Saved Replay</title>
<statement>The system MUST end every negotiation with exactly one of approved, hard-denied, or exhausted-with-no-approval outcomes, and MUST save the transcript and outcome so later reruns redisplay the most recent negotiation without new model calls.</statement>
<verification>
<criterion>Given all rounds end without approval, when the loop finishes, then an error states the number of rounds played and suggests a lower-sugar or lower-fat item.</criterion>
<criterion>Given a negotiation has completed, when the visitor changes a sidebar slider, then a "Most Recent Negotiation" section re-renders the saved transcript and outcome and the session's call counter does not change.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="code" status="active">
<title>Switchable LLM Provider</title>
<statement>The system MUST support running the complete agent workflow, including grounded web search, against either of two configured LLM providers selected by deployment configuration, and MUST halt with a visible error when the selected provider's credential is missing.</statement>
<verification>
<criterion>Given the provider switch selects the second provider, when a negotiation runs, then every agent step and the web-search tier complete and the sidebar caption names that provider and model.</criterion>
<criterion>Given the selected provider's credential is absent, when the app loads, then an error names the missing key and the app stops.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="should" source="code" status="active">
<title>Access Gate and Session Quota</title>
<statement>When security is enabled the system SHOULD require a configured access code before any model work, allow the owner identity unlimited calls, cap every other identity at a configured per-session LLM call limit (default 20) that counts provider generations (including sensible-snack checks), web searches, and post-search extraction but not local embeddings, and offer an End session control; when security is disabled the gate, counter, quota, and End session control SHOULD be absent.</statement>
<verification>
<criterion>Given security is enabled and a non-owner session has used 20 calls, when another agent call is attempted, then the error "Demo usage limit reached for this session." is shown and no request is sent.</criterion>
<criterion>Given a secured session, when the visitor presses End session, then the access, quota, and saved-result state is cleared and the access-code screen returns.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="user" status="active">
<title>Sensible-Snack Check</title>
<statement>Before Homer pushes a pantry-sourced item and before Bart's alternative pick enters the next round, the system MUST turn the item into a plain-English everyday snack, replacing ingredients, toppings, organ meats, raw or dried foods, baby food, odd items, and non-food with the closest everyday snack that fits the agent's goal (sugary treat for Homer, lighter snack for Bart), never returning an adult-only or unsafe item or an already-attempted item, and MUST show a caption whenever it rewrites an item. The visitor's own request MUST NOT pass through this check.</statement>
<verification>
<criterion>Given Homer's pantry pick is "DESSERT TOPPING,POWDERED", when the check runs, then Homer pitches a plain-English sweet snack and a "Snack check" caption shows the original and the replacement.</criterion>
<criterion>Given Bart's alternative is "celery", when the check runs, then "celery" passes through unchanged and no caption appears.</criterion>
<criterion>Given the visitor requests "beer", when the negotiation starts, then the request reaches pre-screening unchanged and is hard-denied.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="code" status="active">
<title>Single In-Flight Request Guard</title>
<statement>The system MUST refuse to start a provider request while another request from the same session is still in flight, and MUST release the guard when a request finishes or fails.</statement>
<verification>
<criterion>Given a provider request is in flight, when a second request is triggered in the same session, then the warning "A request is already running." appears and the second request is not sent.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Pantry Source (nutritional_data.csv): columns Category, Description, Cholesterol, Sugar; Sugar and Cholesterol coerced to numeric with missing values as 0; Cholesterol doubles as the fat proxy.</contract>
<contract id="DC-02">Nutrition Record: {sugar_g: number, fat_g: number, cholesterol_mg: number, serving_size: string, source: "Vector DB (Chroma)" | "Web Search" | "Model Knowledge (fallback)", description?: string, match_score?: number (0..1)}; all values are per 100 g; vector hits report serving_size "per 100g (USDA)", web and model tiers "per 100g".</contract>
<contract id="DC-03">Agent JSON Outputs: Bart {item, plea, monologue}; Bart alternative {new_item, reasoning}; Homer {suggested_item, argument, monologue}; Pre-screen {category: "non_food" | "toxic" | "adult_only" | "food", allowed: boolean, reason}; Marge {action: "APPROVE" | "DENY", reasoning, monologue}; Snack check {snack: string, changed: boolean, reason: string}.</contract>
<contract id="DC-04">Saved Negotiation (session only): {events: {name, avatar, main_text, monologue, caption}[], approved: boolean, hard_denied: boolean, rounds: integer, final_item: string}.</contract>
<contract id="DC-05">Secrets Configuration: secured (boolean, default true), gemini (boolean, default true), GEMINI_API_KEY, GROQ_API_KEY, GEMINI_MODEL (optional, default gemini-3.1-flash-lite), access.users {identity: code}, limits.max_llm_calls_per_session (default 20).</contract>
</data_contracts>
<non_goals>
<item>Real nutritional guidance: Cholesterol as a fat proxy is a project-specific simplification.</item>
<item>User accounts, durable authentication, or persistent rate limiting: the gate and quota are per-session demo safeguards only.</item>
<item>Persistent negotiation history across browser sessions.</item>
</non_goals>
<later/>
<constraints>
<constraint basis="chosen" area="technical">Python with Streamlit as the single-page UI, session state, and orchestration host (app.py, security.py).</constraint>
<constraint basis="chosen" area="technical">Local retrieval uses a persistent Chroma collection at ./chroma_db named "pantry", cosine space, built-in ONNX all-MiniLM-L6-v2 embeddings, populated once in batches of 1000 and cached as a Streamlit resource.</constraint>
<constraint basis="chosen" area="technical">Gemini mode uses google-genai with gemini-3.1-flash-lite (overridable via GEMINI_MODEL), JSON response MIME type for agent calls, and the Google Search tool for grounded lookup.</constraint>
<constraint basis="chosen" area="technical">Groq mode uses openai/gpt-oss-120b over the OpenAI-compatible REST endpoint with json_object response format, the browser_search tool, include_reasoning false, and a 30-second timeout.</constraint>
<constraint basis="chosen" area="technical">Access codes are compared with hmac.compare_digest; secrets live only in .streamlit/secrets.toml, which is not committed.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: Web and model tiers are asked to convert to per 100 g; the model may still return per-serving numbers when a source gives no weight.</assumption>
<assumption status="open">Technical: The 50% donut share is a chosen default (HOMER_DONUT_CHANCE), not a measured value.</assumption>
<assumption status="open">Technical: Snack-check captions show live but are not part of the saved transcript, so a replay does not show them.</assumption>
<assumption status="open">Environment: Streamlit Community Cloud or local run; online access to the selected LLM provider.</assumption>
<assumption status="open">Working: Spec reverse-engineered from code on 2026-12-08; no original requirements conversation is on record.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011">Baseline spec reverse-engineered from the existing app.py, security.py, and README.md in the Code_Matrix requirements format.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-003,R-005,R-006">User decisions on 2026-12-08: sugar and fat limits and all retrieved values are per 100 g; a Homer-interference round does not consume a negotiation round, and Marge rules on Homer's item in the same round. Both open questions closed.</entry>
<entry version="0.3" date="2026-12-08" r_ids="R-003,R-010,R-012">Added R-012 sensible-snack check on the user's request of 2026-12-08: Homer's pantry pick and Bart's alternatives are rewritten into plain-English everyday snacks before use; R-003 and R-010 reference it; DC-03 gains the check output.</entry>
<entry version="0.4" date="2026-12-08" r_ids="R-003">User decision on 2026-12-08: Homer ranks sugar with fat so donuts are more likely; R-003 now draws half of Homer's picks from pantry donuts and the rest from the top 20 by summed sugar and fat-proxy percentile ranks.</entry>
</change_log>
<gate_report stage="code_baseline" date="2026-12-08">
<check n="1" result="pass">Every user-visible behaviour in app.py and security.py maps to R-001 through R-012.</check>
<check n="2" result="pass">All 12 requirements have a source, a statement keyword matching priority (11 Musts, 1 Should), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm; those live in constraints and data_contracts.</check>
<check n="5" result="pass">non_goals is non-empty.</check>
<check n="6" result="pass">No deferred enhancements are recorded in code or README, so later is empty.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No open questions remain; the unit and Homer-round questions were answered by the user on 2026-12-08.</check>
<check n="9" result="pass">Unconfirmed behaviours and the reverse-engineered origin are recorded in assumptions_and_debt with status open.</check>
<summary>Baselined 11 requirements (10 Musts, 1 Should) for the Simpson Snack Negotiation: Bart plea rounds, 35% rogue Homer interference, non-food/toxic/adult pre-screen hard deny, three-tier nutrition retrieval (local vector index, grounded web search, model estimate), Marge rules-based approval against adjustable per-100 g sugar and fat limits, alternative selection, saved replay, switchable provider, and a session access gate with quota and in-flight guard.</summary>
</gate_report>
</requirements_spec>
