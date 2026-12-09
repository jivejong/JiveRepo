<requirements_spec source="existing_code" version="0.3" project="No_Cap">
<goal>
<idea>A single-purpose LLM-as-classifier web app (No Cap Slang Check) where a visitor enters a slang term and receives a structured cultural-relevance verdict of bussin, mid, or unc with a 0-to-100 score, summary, origin, example, and optional cringe warning on a themed result card.</idea>
<problem>The author's portfolio needs a small, focused demonstration of using an LLM as a classifier rather than open-ended chat, with a prompt-constrained structured output, a small explicit taxonomy, defensive JSON handling, and session-aware controls around paid inference.</problem>
<success>A deployed URL where a visitor checks any slang term or a sample chip with one request, sees a colour-coded verdict card, and gets a clear message for every provider, timeout, quota, or malformed-response failure.</success>
<actors>
<actor>Visitor (enters slang terms)</actor>
<actor>Cultural-linguist classifier (LLM prompt)</actor>
<actor>External LLM service</actor>
<actor>Owner (unlimited access identity)</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="code" status="active">
<title>Slang Term Entry</title>
<statement>The system MUST accept a slang term of up to 60 characters and submit it with the Check the Vibe button or the Enter key, and MUST show an error without calling the provider when the term is blank.</statement>
<verification>
<criterion>Given the field is blank, when the visitor presses Check the Vibe, then the message "Type a slang term first" appears and no call is counted.</criterion>
<criterion>Given the visitor types "rizz" and presses Enter, when the form submits, then exactly one provider request is made.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="code" status="active">
<title>Sample Term Chips</title>
<statement>The system MUST offer eight sample terms (rizz, no cap, bussin, GOAT, lowkey, yeet, slay, on fleek) that fill the input and run a check in one click.</statement>
<verification>
<criterion>Given the page is idle, when the visitor clicks the "yeet" chip, then the input shows "yeet" and a verdict card for "yeet" renders.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="code" status="active">
<title>Three-Way Verdict Classification</title>
<statement>For each submitted term the system MUST return a verdict of bussin (score 70 to 100, current and safe), mid (35 to 69, fading or context-dependent), or unc (0 to 34, dead or out of touch), together with a 2-to-3 sentence summary, origin or peak era, an example sentence, and a warning that is present only for mid or unc verdicts. The displayed score MUST lie inside the verdict's band (a missing or out-of-band score is pulled into the band), an unknown verdict MUST display as mid, and all model text and the submitted term MUST display as plain text, never as markup.</statement>
<verification>
<criterion>Given a check of "on fleek" returns verdict unc, when the result renders, then the card shows an UNC badge, a red score bar, the summary, origin, example, and a warning line.</criterion>
<criterion>Given a check returns verdict bussin with no warning, when the result renders, then the card shows a BUSSIN badge, a green score bar, and no warning line.</criterion>
<criterion>Given a check returns verdict bussin with score 150, when the result renders, then the score shows 100.</criterion>
<criterion>Given the submitted term is "&lt;b&gt;rizz&lt;/b&gt;", when the result renders, then the card shows the literal text "&lt;b&gt;rizz&lt;/b&gt;" and not bold text.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="code" status="active">
<title>Error Messaging</title>
<statement>The system MUST show a distinct message for an invalid credential (400 or 401), a rejected request (403), a rate limit (429), other provider errors with their detail, a timeout, an unparseable response, and an exhausted session quota.</statement>
<verification>
<criterion>Given the provider returns 429, when the check fails, then the message "Rate limit hit. Chill for a sec and try again." appears.</criterion>
<criterion>Given the provider returns text that is not valid JSON, when parsing fails, then the message "Couldn't parse the response" appears.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="code" status="active">
<title>Result Persistence and Reset</title>
<statement>The system MUST keep the latest result on screen across reruns without a new provider call, and MUST clear the result and input when the visitor presses Reset.</statement>
<verification>
<criterion>Given a verdict card is shown, when the visitor presses Reset, then the card and the input text are cleared.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="code" status="active">
<title>Switchable LLM Provider</title>
<statement>The system MUST support running the classifier against either of two configured LLM providers selected by deployment configuration, and MUST name the active provider in the footer.</statement>
<verification>
<criterion>Given the provider switch selects the second provider, when a check runs, then the verdict renders and the footer reads "POWERED BY GROQ".</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="should" source="code" status="active">
<title>Access Gate and Session Quota</title>
<statement>When security is enabled the system SHOULD require a configured access code before the interface loads, allow the owner identity unlimited checks, cap every other identity at a configured per-session limit (default 20) with one call per check, block overlapping checks, and offer an End session control that clears access and session data.</statement>
<verification>
<criterion>Given a non-owner session has used 20 checks, when another check is submitted, then "Demo usage limit reached for this session." appears and no request is sent.</criterion>
<criterion>Given a secured non-owner session, when the page renders, then a caption shows "LLM calls remaining: N / 20".</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Verdict Payload: {verdict: "bussin" | "mid" | "unc", score: integer (0..100), summary: string, origin: string, example: string, warning: string | null}; the app adds _term (the submitted term) before display.</contract>
<contract id="DC-02">Secrets Configuration: secured (boolean, default true), gemini (boolean, default true), GEMINI_API_KEY, GROQ_API_KEY, access.users {identity: code}, limits.max_llm_calls_per_session (default 20).</contract>
</data_contracts>
<non_goals>
<item>Open-ended chat or follow-up questions about a term.</item>
<item>Full authentication or billing control: the gate and quota are portfolio-demo protection only.</item>
<item>History of past checks beyond the latest result.</item>
</non_goals>
<later/>
<constraints>
<constraint basis="chosen" area="technical">Python with Streamlit as the single-page host (nocap.py, security.py, requirements.txt listing streamlit and requests); providers are called over plain REST with requests, no provider SDK.</constraint>
<constraint basis="chosen" area="technical">Gemini mode calls gemini-3.1-flash-lite generateContent with a system instruction, temperature 0.7, 4096 max output tokens, JSON response MIME type, and a 30-second timeout.</constraint>
<constraint basis="chosen" area="technical">Groq mode calls openai/gpt-oss-120b chat completions with json_object format, temperature 0.7, 4096 max completion tokens, include_reasoning false, and a 30-second timeout.</constraint>
<constraint basis="chosen" area="technical">Access codes are compared with hmac.compare_digest; secrets live only in .streamlit/secrets.toml.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="open">Technical: The prompt anchors relevance "as of 2024–2025", which will age.</assumption>
<assumption status="open">Working: Spec reverse-engineered from code on 2026-12-08; no original requirements conversation is on record.</assumption>
</assumptions_and_debt>
<open_questions/>
<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007">Baseline spec reverse-engineered from the existing nocap.py, security.py, and README.md in the Code_Matrix requirements format.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-006">Added requirements.txt on the user's instruction of 2026-12-08; recorded it in the host constraint and closed the missing-file assumption. No requirement changes.</entry>
<entry version="0.3" date="2026-12-08" r_ids="R-003">User-approved fixes on 2026-12-08: R-003 now requires the displayed score to sit inside the verdict's band, unknown verdicts to display as mid, and all model text and the term to display as plain text; the two matching assumptions are closed.</entry>
</change_log>
<gate_report stage="code_baseline" date="2026-12-08">
<check n="1" result="pass">Every user-visible behaviour in nocap.py and security.py maps to R-001 through R-007.</check>
<check n="2" result="pass">All 7 requirements have a source, a statement keyword matching priority (6 Musts, 1 Should), and at least one verification criterion.</check>
<check n="3" result="pass">All verification criteria are observable and contain no vague words.</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals is non-empty.</check>
<check n="6" result="pass">No deferred enhancements are recorded in code or README, so later is empty.</check>
<check n="7" result="pass">Every constraint has a given or chosen basis.</check>
<check n="8" result="pass">No open questions remain.</check>
<check n="9" result="pass">Unconfirmed behaviours and the reverse-engineered origin are recorded in assumptions_and_debt with status open.</check>
<summary>Baselined 7 requirements (6 Musts, 1 Should) for No Cap Slang Check: 60-character term entry, eight one-click sample chips, a bussin, mid, or unc verdict with 0-to-100 score and supporting fields, distinct error messages per failure class, result persistence with reset, switchable provider, and a session access gate with quota.</summary>
</gate_report>
</requirements_spec>
