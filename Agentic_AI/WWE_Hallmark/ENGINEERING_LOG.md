# Engineering Log — WWE Superstar to Hallmark Pitch Generator

A chronological record of architectural decisions, model evaluations, known limitations, and planned iterations for `Agentic_AI/WWE_Hallmark`.

---

## 2026-12-02 — Initial Architecture & v1 Implementation (`a8675486`)

### ADR-001: Manual Multi-Hop Tool Loop over SDK Automatic Function Calling

- **Context:** `google-genai` supports automatic function calling (`AutomaticFunctionCallingConfig`), which hides intermediate turns behind a single `generate_content` call and surfaces only aggregate/final metadata.
- **Decision:** Disabled automatic function calling (`AutomaticFunctionCallingConfig(disable=True)`) and implemented an explicit `MAX_TOOL_HOPS = 6` loop in `run_agent_with_telemetry()`, appending the full `response.candidates[0].content` on each turn.
- **Rationale:**
  - Captures `usage_metadata` (prompt, cached, candidates, and `thoughts_token_count`) and wall-clock latency (`LLM (s)` vs. `Tools (s)`) on every individual hop.
  - Preserves raw model `Content` parts and thought signatures required by Gemini 3.x thinking models during multi-turn tool execution.
  - Streams live tool invocations into `st.status` as each hop executes.
- **Trade-off:** ~100 lines of explicit loop and `TOOL_REGISTRY` dispatch code instead of a one-line SDK call, and if all 6 hops emit function calls without a final text turn, `final_text` remains empty (`""`).

### ADR-002: Two-Step Roster Index + Fuzzy Match before Domain-Validated Scraping

- **Context:** Wrestling names frequently include prefixes, titles, or spelling variations (e.g., `"The Undertaker"`, `"Stone Cold"`), making naive URL slug construction brittle. Allowing arbitrary URL fetches from an LLM tool also creates SSRF risk.
- **Decision:** Split WWE.com retrieval into `search_wwe_roster` (cached `/superstar/talent` JSON index with substring + `difflib.get_close_matches(..., cutoff=0.45)`) and `fetch_wwe_profile` (strict `urlparse` check restricting `netloc` to `www.wwe.com` or `wwe.com`).
- **Rationale:** Gives the agent exact canonical WWE.com paths in one cached lookup (`ttl=3600`) while preventing off-domain fetches and handling multi-wrestler mashups in the same loop.
- **Trade-off:** Coupled to WWE.com's `/superstar/talent` JSON structure and page DOM selectors (`div.wwe-talent__bio`, `div.field--name-body`, `article`, `main`), mitigated by `og:description` / `meta[name="description"]` fallbacks and a non-fabrication system prompt instruction.

### ADR-003: Side-Channel Media Handoff & Bottom-of-Script Sidebar Telemetry

- **Context:** Feeding large portrait URLs or raw bio text back through the model's final Markdown risks URL hallucination or omission, and rendering Streamlit sidebar totals near the top of the script lags behind the current run by one interaction.
- **Decision:** Have `fetch_wwe_profile()` append scraped dicts (`title`, `source_url`, `photo_url`, `bio`) directly to `st.session_state.fetched_profiles` for UI rendering, initialize `session_telemetry` with `.setdefault()` for hot-reload safety, and render the **Session Telemetry** sidebar section at the bottom of `app.py`.
- **Trade-off:** `fetch_wwe_profile()` directly accesses `st.session_state`, coupling the tool function to a live Streamlit script context.

### ADR-004: Multimodal Text-to-Poster Chaining with Interim Thought Filtering

- **Context:** Generating a matching Hallmark movie poster requires the pitch's generated title, tagline, and fetched cast names, and Gemini image-capable models may emit interim `thought` image parts before the final image.
- **Decision:** Parse title and tagline from the generated Markdown via `parse_metadata_from_script()`, ground `generate_movie_poster()` on `gemini-nano-banana-2.1` (`16:9`, `1K`, `response_modalities=["IMAGE"]`), and skip any response part where `getattr(part, "thought", False)` is truthy.
- **Trade-off:** Regex parsing (`## ...` and `Tagline: ...`) relies on `SYSTEM_INSTRUCTION` formatting compliance, falling back to generic defaults (`"Christmas in Oakhaven"` / `"A story of heart"`) if formatting drifts.

---

## 2026-12-03 — Model Evaluation & Migration: Flash-Lite 3.5 → 3.1 (`3d78ee94`)

### ADR-005: Reject Unavailable `gemini-2.5-flash-lite` and Migrate to `gemini-3.1-flash-lite`

- **Context:** Investigated downgrading `MODEL_NAME` from `gemini-3.5-flash-lite` (`$0.30` input / `$2.50` output+thinking per 1M) to `gemini-2.5-flash-lite` to reduce per-run demo cost.
- **Verification Findings:**
  - `gemini-2.5-flash-lite` still appeared in `client.models.list()`, but invoking `generate_content` failed with `404 NOT_FOUND`: *"This model models/gemini-2.5-flash-lite is no longer available to new users."*
  - Verified `gemini-3.1-flash-lite` directly against the project key with `thinking_config=types.ThinkingConfig(thinking_level="MEDIUM")`, confirming valid responses and `thoughts_token_count` reporting.
- **Decision:** Migrated `MODEL_NAME` in `app.py` and `README.md` from `gemini-3.5-flash-lite` to `gemini-3.1-flash-lite`, and updated list pricing constants from `$0.30 / $0.03 / $2.50` to `$0.25 / $0.025 / $1.50` per 1M tokens. Also added `__pycache__/` to `.gitignore`.
- **Evidence:** Live `generate_content` verification on `gemini-3.1-flash-lite` and `python -m py_compile Agentic_AI/WWE_Hallmark/app.py` (exit code 0).

---

## 2026-12-06 — Repository Licensing (`a0799bfb`)

- Added `Agentic_AI/WWE_Hallmark/license` alongside sibling apps under `Agentic_AI/`.

---

## 2026-12-08 — Technical Specification & Engineering Log Baseline

- Authored `SPEC.md` and `ENGINEERING_LOG.md` at `Agentic_AI/WWE_Hallmark/` to document the existing v1 contracts, telemetry math, model migration history, and known gaps in the same format as sibling single-page showcases.

---

## Known Limitations (v1)

1. **Transitive `pillow` Dependency:** `app.py` imports `from PIL import Image`, and `README.md` mentions `pillow`, but `pillow` is not explicitly pinned in `requirements.txt` (resolved transitively via `streamlit`).
2. **Regex Metadata Extraction:** `parse_metadata_from_script()` uses regex over Markdown headings and `Tagline:` lines rather than structured JSON output; unexpected model formatting silently triggers default title/tagline fallbacks.
3. **Max-Hop Exhaustion Edge Case:** If the agent consumes all `MAX_TOOL_HOPS = 6` turns on tool calls without emitting a final text response, `story_text` is `""`, skipping poster generation and rendering an empty pitch column without an explicit warning.
4. **External Scraping Fragility:** Changes to WWE.com's `/superstar/talent` JSON endpoint, HTML DOM classes, or anti-bot protections can cause empty bios or failed profile fetches.
5. **Streamlit Session Coupling in Tool Function:** `fetch_wwe_profile()` mutates `st.session_state.fetched_profiles` directly, preventing standalone unit execution outside Streamlit without mocking `st.session_state`.
6. **Hardcoded Flat Cost Constants & Ephemeral State:** Token and image rates are static constants for `gemini-3.1-flash-lite` and `gemini-nano-banana-2.1`, and `session_telemetry` resets whenever the browser session restarts.

---

## v2 Roadmap

- [ ] **Pin `pillow` in `requirements.txt`:** Add `pillow` explicitly so runtime dependencies match `app.py` imports and `README.md`.
- [ ] **Structured Pitch Metadata:** Replace or supplement regex parsing in `parse_metadata_from_script()` with a structured output schema or explicit fallback notice.
- [ ] **Explicit Hop-Limit Handling:** Surface a clear warning or force a final text-only synthesis turn (with `tools=[]`) if `MAX_TOOL_HOPS` is reached before a final pitch is written.
- [ ] **Decouple Tools from `st.session_state`:** Return profile payloads through a passed collector or agent-loop hook so `fetch_wwe_profile()` can be unit-tested independently of Streamlit.
- [ ] **Sidebar Model Selector & Rate Table:** Allow toggling text (`gemini-3.1-flash-lite` / `gemini-3.5-flash-lite`) and image (`gemini-nano-banana-2.1` / `gemini-3.1-flash-lite-image`) models in the UI with automatic per-model pricing lookup.
- [ ] **Portrait-Grounded Poster Generation & Export:** Optionally download and pass scraped wrestler portraits as image references into poster generation, and add a download button for the pitch Markdown and 16:9 poster PNG.

---

## 2026-12-08 — SPEC.md Reformatted to the Code_Matrix Requirements Format

- Rewrote `SPEC.md` from the markdown technical specification into the `<requirements_spec>` format used by `Code_Matrix/SPEC.md` (version 0.1).
- Behaviour became 9 testable requirements (R-001 to R-009); tool contracts, telemetry schemas, metadata regexes, the cost formula, and constants moved to data contracts DC-01 to DC-07; model and SDK choices moved to constraints; the v2 roadmap above is mirrored in `<later>`.
- Recorded two new gaps in `assumptions_and_debt`: results are not saved in session state, so any rerun clears the pitch and poster, and there is no access gate or per-session quota (unlike sibling apps).
- SPEC.md 0.2: the user accepted on 2026-12-08 that reruns clear the pitch and poster and that there is no access gate; both assumptions are marked confirmed.
