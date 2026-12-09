<requirements_spec source="existing_spec" version="0.2" project="WWE_Hallmark">
<goal>
<idea>A single-page web app (WWE Superstar to Hallmark Pitch Generator) where an agent looks up one or more WWE superstars on WWE.com, scrapes their kayfabe bios, maps them onto chosen Hallmark movie tropes to write a structured film pitch, generates a matching 16:9 movie poster, and reports per-hop token, latency, and cost telemetry.</idea>
<problem>The author's portfolio needs a demonstration of explicit multi-hop tool calling, live web scraping grounded into creative generation, multimodal text-to-image chaining, and per-hop LLM, tool, and image telemetry.</problem>
<success>A deployed URL where a visitor names a superstar or a two-wrestler mashup, picks season, crisis, and tone, and receives a Markdown pitch, a poster, the scraped cast portraits and bios with source links, and run and session telemetry including estimated USD cost.</success>
<actors>
<actor>Visitor (enters superstar names and trope settings)</actor>
<actor>Pitch agent (multi-hop tool-calling LLM)</actor>
<actor>WWE.com (roster index and superstar profile pages)</actor>
<actor>External LLM service</actor>
<actor>External image generation service</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="existing_spec" status="active">
<title>Prompt and Trope Inputs</title>
<statement>The system MUST let the visitor enter one superstar or a two-wrestler mashup and choose a Season / Holiday (5 options plus "Surprise me"), a Small-Town Crisis (5 options plus "Surprise me"), and a Tone (Earnest Classic Hallmark, Extra Melodramatic, or Winking Satire), and MUST start generation only on the Generate Hallmark Pitch button.</statement>
<verification>
<criterion>Given the superstar field is empty, when the visitor presses Generate Hallmark Pitch, then the warning "Enter at least one wrestler name to get started." appears and no model call is made.</criterion>
<criterion>Given the visitor enters "The Undertaker" with default tropes, when they press Generate, then a status panel opens reading "Agent is scouting WWE.com and writing the pitch...".</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="existing_spec" status="active">
<title>Roster Lookup Before Profile Fetch</title>
<statement>The agent MUST look up each named superstar in the WWE.com roster index, using substring matching and then fuzzy matching to return at most 5 candidate names with canonical profile paths, before fetching any profile.</statement>
<verification>
<criterion>Given the prompt "Stone Cold", when the agent runs, then the live status shows a roster search call before any profile fetch, and the search result contains a "Stone Cold Steve Austin" entry.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="existing_spec" status="active">
<title>Domain-Restricted Profile Fetch</title>
<statement>The system MUST fetch superstar profiles only from wwe.com hosts, rejecting any other host, and MUST extract a title, portrait URL, and up to 8 bio paragraphs, falling back to the page description when no paragraphs are found.</statement>
<verification>
<criterion>Given the agent requests a profile at "https://example.com/x", when the fetch runs, then it returns the error "Invalid URL. Must be a wwe.com superstar path." and no request is sent to example.com.</criterion>
<criterion>Given a valid profile path, when the fetch succeeds, then the cast column shows the portrait, a "View WWE.com Profile" link, and an "Original Kayfabe Bio" expander.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="existing_spec" status="active">
<title>Bounded Multi-Hop Agent Loop</title>
<statement>The agent MUST run at most 6 model turns per pitch, executing requested tool calls between turns, streaming each tool call into the live status, and returning a tool error to the model rather than failing when a tool is unknown or raises an error.</statement>
<verification>
<criterion>Given a two-wrestler prompt, when the run completes, then the Per-Hop Breakdown lists no more than 6 hops, the last labelled "Final Hallmark Pitch".</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="existing_spec" status="active">
<title>Grounded, Structured Pitch</title>
<statement>The pitch MUST map fetched bio facts (ring persona, championships, rivals, finisher or catchphrase) onto Hallmark tropes, MUST be laid out as a Movie Title with Tagline, Logline, The Cast, a Three-Act Synopsis, and The Signature Hallmark Moment, and MUST report fetch errors or empty bios instead of inventing biographical claims.</statement>
<verification>
<criterion>Given a successful run, when the pitch renders, then it contains an H2 title, a Tagline line, and Logline, The Cast, Three-Act Synopsis (Acts I to III), and The Signature Hallmark Moment sections.</criterion>
<criterion>Given every profile fetch fails, when the pitch renders, then it states the fetch failure and the cast column shows "No WWE.com profile photo was fetched for this prompt."</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="existing_spec" status="active">
<title>Matching Movie Poster</title>
<statement>When a pitch is produced the system MUST generate one 16:9 poster grounded on the pitch's title and tagline, up to 2 fetched cast names, and the chosen season and crisis, ignoring interim thought images, and MUST continue without a poster when none is returned.</statement>
<verification>
<criterion>Given a successful pitch, when the poster is generated, then the media column shows the image captioned "Official Hallmark Poster Concept" and Images Created reads 1.</criterion>
<criterion>Given the image service returns no final image, when results render, then no poster is shown, Images Created reads 0, and the pitch still renders.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="existing_spec" status="active">
<title>Run Telemetry and Cost</title>
<statement>After each run the system MUST show total latency, input, output, and thinking tokens, images created, and estimated USD cost, plus a per-hop table of action, model time, tool time, and token counts with a caption separating model, image, and tool time and cached input tokens.</statement>
<verification>
<criterion>Given a completed run, when the Run Telemetry section renders, then six metrics appear and the Per-Hop Breakdown expander lists one row per hop with columns Hop, Action, LLM (s), Tools (s), Input Tokens, Output Tokens, Thinking Tokens, Total Tokens.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="existing_spec" status="active">
<title>Session Telemetry</title>
<statement>The sidebar MUST show cumulative runs, tokens, posters, and estimated session cost that already include the run just completed, on the same page render.</statement>
<verification>
<criterion>Given the session has completed one run, when a second run completes, then the sidebar shows Runs 2 without a further rerun.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="existing_spec" status="active">
<title>Failure Handling</title>
<statement>The system MUST halt with a visible error when no model credential is configured, and MUST mark the status as failed and show the error when the agent or poster step raises an exception.</statement>
<verification>
<criterion>Given no GEMINI_API_KEY in secrets or environment, when the visitor presses Generate, then "Missing `GEMINI_API_KEY`" is shown and the run stops.</criterion>
<criterion>Given the model service raises an exception mid-run, when the error is caught, then the status reads "Generation failed" and the error text is shown.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">search_wwe_roster(query) returns {"matches": {name: string, url: string}[] (at most 5)} or {"error": string}; backed by GET https://www.wwe.com/superstar/talent (timeout 15 s, entries with non-empty value mapped to name and url), cached 3600 s; case-insensitive substring match first, then difflib.get_close_matches(query.upper(), names, n=5, cutoff=0.45) appending unseen entries deduplicated by url.</contract>
<contract id="DC-02">fetch_wwe_profile(superstar_url) returns {title: string, source_url: string, photo_url: string | null, bio: string} or {"error": "Could not fetch profile (...)", "source_url": string}; the URL is urljoin-ed to https://www.wwe.com and must have netloc www.wwe.com or wwe.com; title from og:title, then &lt;title&gt;, then the URL; photo from og:image; bio from the first of div.wwe-talent__bio, div.field--name-body, article, main, joining up to 8 &lt;p&gt; over 40 characters, falling back to og:description or meta description, else "No bio paragraphs found on page."; every successful profile is also appended to st.session_state.fetched_profiles.</contract>
<contract id="DC-03">Session Telemetry (st.session_state.session_telemetry, initialised with setdefault): {runs: int, total_tokens: int, images_generated: int, estimated_cost_usd: float}.</contract>
<contract id="DC-04">Run Telemetry: totals {model, llm_calls, tool_calls, prompt_tokens, output_tokens, thinking_tokens, cached_tokens, total_tokens, llm_latency_s, tool_latency_s, total_latency_s, images_generated, estimated_cost_usd, hops}; hop row {Hop, Action (semicolon-joined fn(arg=...) or "Final Hallmark Pitch"), LLM (s), Tools (s), Input Tokens, Output Tokens, Thinking Tokens, Total Tokens}.</contract>
<contract id="DC-05">Pitch metadata parsing: title = first match of ##\s*[\*\_]*([^\n\*\_]+)[\*\_]* (default "Christmas in Oakhaven"); tagline = first match of (?i)\**tagline\**:\s*[\*\_]*([^\n\*\_]+)[\*\_]* (default "A story of heart"); cast names for the poster = p["title"].split(" | ")[0].strip() for the first 2 profiles.</contract>
<contract id="DC-06">Cost formula: cost = max(0, prompt - cached) / 1e6 × 0.25 + cached / 1e6 × 0.025 + (output + thinking) / 1e6 × 1.50 + images × 0.067 USD; thinking tokens come from usage_metadata.thoughts_token_count; total_latency_s covers the agent loop plus poster latency.</contract>
<contract id="DC-07">Constants: BASE_URL "https://www.wwe.com"; TALENT_API_URL ".../superstar/talent"; MODEL_NAME "gemini-3.1-flash-lite"; IMAGE_MODEL_NAME "gemini-nano-banana-2.1" (swappable to "gemini-3.1-flash-lite-image"); MAX_TOOL_HOPS 6; PRICE_INPUT_PER_1M 0.25; PRICE_CACHED_INPUT_PER_1M 0.025; PRICE_OUTPUT_PER_1M 1.50; PRICE_IMAGE_PER_GEN 0.067.</contract>
</data_contracts>
<non_goals>
<item>Multi-turn conversational editing, or persisting pitches, telemetry, or profiles across browser sessions.</item>
<item>Image-to-image reference passing of scraped portraits into the poster: v1 grounds the poster on cast names as text only.</item>
<item>Headless browser rendering or anti-bot bypass for WWE.com: plain HTTP GET with browser-like headers only.</item>
<item>User authentication or hosted database persistence.</item>
</non_goals>
<later>
<item priority="could">Pin pillow in requirements.txt so dependencies match app.py imports.</item>
<item priority="could">Replace or supplement regex pitch-metadata parsing with a structured output schema or an explicit fallback notice.</item>
<item priority="could">Explicit hop-limit handling: warn, or force a final tool-free synthesis turn, when 6 hops are used without a final pitch.</item>
<item priority="could">Decouple fetch_wwe_profile from st.session_state so it can be unit-tested outside Streamlit.</item>
<item priority="could">Sidebar text and image model selector with automatic per-model pricing.</item>
<item priority="could">Portrait-grounded poster generation and download buttons for the pitch Markdown and poster PNG.</item>
</later>
<constraints>
<constraint basis="chosen" area="technical">Python with Streamlit as the single-page host; all logic in app.py; dependencies streamlit, google-genai, requests, beautifulsoup4, with pillow currently satisfied transitively.</constraint>
<constraint basis="chosen" area="technical">The agent loop uses gemini-3.1-flash-lite via google-genai with tools [search_wwe_roster, fetch_wwe_profile], AutomaticFunctionCallingConfig(disable=True), thinking_level "MEDIUM", temperature 0.85, appending the full candidate content each turn to keep thought signatures, and dispatching through a TOOL_REGISTRY.</constraint>
<constraint basis="chosen" area="technical">Posters use gemini-nano-banana-2.1 with response_modalities ["IMAGE"], aspect ratio 16:9, image size 1K, skipping parts where part.thought is true and decoding the first inline image with PIL.</constraint>
<constraint basis="chosen" area="technical">The API key is read from st.secrets["GEMINI_API_KEY"], then the GEMINI_API_KEY environment variable.</constraint>
<constraint basis="chosen" area="technical">The Session Telemetry sidebar block renders at the bottom of app.py so it reflects the current run without a second rerun.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: If all 6 hops are tool calls, the pitch is empty, poster generation is skipped, and no warning is shown.</assumption>
<assumption status="open">Technical: Regex metadata parsing silently falls back to default title and tagline when the model's formatting drifts.</assumption>
<assumption status="open">Technical: Scraping depends on WWE.com's talent JSON and page DOM; changes or anti-bot measures yield empty bios or failed fetches.</assumption>
<assumption status="open">Technical: Prices are static constants and session telemetry resets with the browser session.</assumption>
<assumption status="confirmed">Technical: Results are not saved in session state, so any rerun after a run (for example changing a trope) clears the pitch and poster; accepted by the user on 2026-12-08.</assumption>
<assumption status="confirmed">Technical: Unlike sibling Agentic_AI apps, there is no access gate or per-session quota, so a public deployment spends credits without a cap; accepted by the user on 2026-12-08.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009">Reformatted the earlier markdown technical specification into the Code_Matrix requirements format; behaviour statements moved to requirements, tool contracts, schemas, regexes, cost formula, and constants to data_contracts, model and SDK choices to constraints, out-of-scope items to non_goals, and the engineering log's v2 roadmap to later.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-009">User accepted on 2026-12-08 the rerun-clears-results behaviour and the lack of an access gate; both assumptions marked confirmed. No requirement changes.</entry>
</change_log>
<gate_report stage="spec_reformat" date="2026-12-08">
<check n="1" result="pass">Every section of the earlier specification maps to R-001 through R-009, DC-01 through DC-07, constraints, or non_goals.</check>
<check n="2" result="pass">All 9 requirements have a source, a statement keyword matching priority (9 Musts), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty.</check>
<check n="6" result="pass">Deferred enhancements from the engineering log are kept separately in later.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No open questions remain.</check>
<check n="9" result="pass">Known limitations and newly found gaps are recorded in assumptions_and_debt with status open.</check>
<summary>Reformatted 9 requirements (9 Musts) for the WWE Superstar to Hallmark Pitch Generator: superstar and trope inputs, roster lookup before profile fetch, wwe.com-restricted scraping, a 6-hop bounded tool loop, a grounded and structured non-fabricating pitch, a matching 16:9 poster, run and per-hop telemetry with cost, same-render session telemetry, and failure handling.</summary>
</gate_report>
</requirements_spec>
