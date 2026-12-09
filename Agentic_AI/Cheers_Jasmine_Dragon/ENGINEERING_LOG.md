# Engineering Log — Cheers & The Jasmine Dragon

A record of key architectural decisions, trade-offs, and planned iterations made while building this Persistent Cross-Session Memory showcase.

---

## 2026-12-08 — Initial Architecture & v1 Implementation

### ADR-001: Split Memory (Semantic Profile + Vector Episodic) over Pure RAG

- **Context:** Storing all user information as unstructured vector chunks causes unreliable recall for core facts (e.g., the bartender forgetting your drink order if your current message doesn't mention drinks) and creates conflicting records when preferences change.
- **Decision:** Split persistent memory into a structured **Semantic Profile** (`patrons` table, always injected into the system prompt) and **Episodic Memory** (`memories` table, retrieved on demand via cosine similarity).
- **Trade-off:** Requires a schema for fixed profile fields, but guarantees reliable drink/name recall and clean overwrite semantics when a patron switches drinks.

### ADR-002: Post-Turn Memory Curator vs. In-Turn Tool Calling

- **Context:** Two standard patterns exist for agentic memory writes: (a) giving the conversational agent tool-calling functions (`update_profile`, `save_memory`), or (b) running a decoupled Memory Curator after the reply.
- **Decision:** Use a decoupled post-turn Memory Curator powered by `gemini-3.1-flash-lite` with Pydantic `response_schema`.
- **Rationale:**
  - Streaming starts immediately without waiting for a tool-call round trip.
  - Smaller/faster models occasionally skip tool calls on subtle personal disclosures or break character after tool responses.
  - Strict Pydantic schemas eliminate JSON parsing failures during extraction.
- **Trade-off:** Adds one lightweight API call after streaming completes, which is masked visually behind the finished reply and a subtle `st.toast` notification.

### ADR-003: Single-Page State Machine in Streamlit

- **Context:** The onboarding flow (Check-in -> Doorway -> Age Gate -> Host Picker -> Chat) looks multi-page at first glance.
- **Decision:** Implemented as a single-page `app.py` routed by `st.session_state.stage`.
- **Rationale:** Keeps the **Bartender's Notebook** sidebar anchored across all stages and avoids Streamlit multi-page state reset edge cases. Also allows dynamic venue accent styling (`#C87D28` pub amber vs. `#2E7D5B` tea-shop jade) without duplicating layout code.

### ADR-004: Model & Embedding Calibration (`gemini-3.1-flash-lite` + `gemini-embedding-001`)

- **Context:** Conversational demos feel sluggish if reasoning overhead delays first-token latency, and default similarity thresholds vary widely across embedding models.
- **Decision:**
  - Configured `thinking_config=types.ThinkingConfig(thinking_level="minimal")` on chat, age-gate judging, and memory curation to prioritize streaming responsiveness.
  - Used asymmetric task types (`RETRIEVAL_DOCUMENT` on write, `RETRIEVAL_QUERY` on search) with `min_score = 0.45` to filter out low-relevance matches, as Gemini embeddings typically exhibit a higher baseline cosine floor than OpenAI embeddings.
  - Cached `genai.Client` and `MemoryStore` with `@st.cache_resource` so Streamlit reruns do not re-initialize connections.

### ADR-005: Protecting Memory Credibility on the "Coach" Persona

- **Context:** Coach (Ernie Pantusso) is lovable because he is scatterbrained, but if he forgets a user's drink order in a _Persistent Memory_ portfolio demo, reviewers may assume the RAG pipeline failed.
- **Decision:** Added an explicit **Memory Rule** to Coach's Character Card requiring 100% fidelity on retrieved facts while channeling his quirk into playful framing/non-sequiturs. Combined with the live Memory Inspector sidebar, reviewers can verify retrieval accuracy independently of persona styling.

---

## Known Limitations (v1)

1. **Ephemeral Cloud Storage:** Local SQLite (`bartender_memory.db`) works seamlessly locally, but Streamlit Community Cloud containers reset local disk on sleep/redeploy.
2. **No Memory Deduplication:** If a patron repeats the same life event across two visits, the Memory Curator may store a near-duplicate episodic entry.
3. **Linear Vector Scan:** Cosine similarity is computed in Python over all rows for the active patron. This is instant for portfolio scale (tens to hundreds of memories per user) but not designed for large multi-tenant corpora.

---

## v2 Roadmap

- [ ] **Cloud Persistence:** Swap `MemoryStore` implementation to Supabase Postgres + `pgvector` using `st.secrets` credentials.
- [ ] **Deduplication Guard:** Check cosine similarity (`>= 0.88`) against existing patron memories before inserting new episodic rows, or run a consolidation pass.
- [ ] **Notebook Controls:** Add edit/delete buttons inside the Bartender's Notebook expander so users can manually correct or prune memories.
- [ ] **1-Click Demo Regular:** Add a pre-seeded patron button on the check-in screen so portfolio reviewers can experience multi-visit Staff Handoff in under 15 seconds.

---

## 2026-12-08 — SPEC.md Reformatted to the Code_Matrix Requirements Format

- Rewrote `SPEC.md` from the markdown technical specification into the `<requirements_spec>` format used by `Code_Matrix/SPEC.md` (version 0.1).
- Behaviour became 14 testable requirements (R-001 to R-014); SQLite tables, Pydantic schemas, retrieval parameters, prompt layering, and configuration moved to data contracts DC-01 to DC-08; model, SDK, and storage choices moved to constraints; the v2 roadmap above is mirrored in `<later>`.
- Recorded two new gaps in `assumptions_and_debt`: no access gate or per-session quota (unlike sibling apps), and the dependency file is named `requirement.txt` (singular) with no license file in the folder.
- SPEC.md 0.2: the user accepted on 2026-12-08 that the SQLite store resets when Streamlit Community Cloud spins down; the assumption is marked confirmed.
