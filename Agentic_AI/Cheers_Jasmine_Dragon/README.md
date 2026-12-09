# 🍺 Cheers & 🍵 The Jasmine Dragon

**A Persistent Cross-Session Memory Showcase for Agentic AI**

Most memory demos are generic note-taking assistants. This single-page Streamlit app uses two iconic venues—**Cheers** (21+ honor-system pub) and **The Jasmine Dragon** (all-ages tea shop)—and six distinct hosts (**Sam, Woody, Coach, Uncle Iroh, Zuko, Aang**) to demonstrate how an AI agent separates durable user facts from episodic stories, persists them across sessions, and adapts recall across personas.

---

## What This Demonstrates

- **Two-Tier Persistent Memory:** Separates a structured **Semantic Profile** (always injected into the system prompt) from vector-indexed **Episodic Memories** (retrieved per turn via cosine similarity).
- **Multi-Persona Staff Handoff:** Every episodic memory is tagged with `witnessed_by` and `venue`. When you switch hosts via **Shift Change**, the new bartender recalls your history as a coworker handoff note (_"Iroh mentioned you had a big interview this week"_) rather than pretending they were there.
- **Post-Turn Memory Curator:** Streams the host's reply first for low perceived latency, then runs a decoupled `gemini-3.1-flash-lite` pass with Pydantic Structured Outputs to extract profile updates and atomic life facts.
- **Live Memory Inspector ("Bartender's Notebook"):** A persistent sidebar displays the raw Semantic Profile JSON, every stored episodic memory, and the exact memories retrieved on the last turn with similarity scores.
- **Stateful Onboarding & Honor-System Age Gate:** A deterministic single-page state machine routes patrons through venue selection, a generational trivia 21+ check (remembered permanently once passed), and host selection.

---

## 60-Second Portfolio Walkthrough

1. **Check in** with any handle (e.g., `alex_dev`).
2. **Choose Cheers** and answer a generational trivia question (or jump straight into **The Jasmine Dragon**).
3. **Pick a host** (e.g., **Sam Malone**) and share your name, drink order, and a personal detail:
   > _"I'm Alex—pour me a Guinness. I just adopted a greyhound named Biscuit and I have a big interview Friday."_
4. Watch the **Bartender's Notebook** sidebar update in real time with your Semantic Profile and `witnessed_by: Sam Malone` memory.
5. Click **🌙 New Visit** (wipes working chat history and increments the visit counter), then use **🔄 Shift Change** to switch to **Woody** or **Coach**. They will greet you with your Guinness and reference Sam's handoff note.

---

## Architecture

```mermaid
flowchart LR
    U[User Message] --> E[gemini-embedding-001\nRETRIEVAL_QUERY]
    E --> VS[(Episodic Memory\nCosine Search)]
    SP[(Semantic Profile\nSQLite)] --> PB[Composable Prompt Builder]
    VS --> PB
    CC[Venue + Character Card] --> PB
    PB --> LLM[gemini-3.1-flash-lite\nStreamed Reply]
    LLM --> UI[Streamlit Chat UI]
    LLM --> MC[Memory Curator\nPydantic Structured Output]
    MC -->|Overwrite Facts| SP
    MC -->|Embed & Append\nRETRIEVAL_DOCUMENT| VS
```

| Tier                 | Storage                          | Contents                                                                                       | Retrieval Strategy                            |
| :------------------- | :------------------------------- | :--------------------------------------------------------------------------------------------- | :-------------------------------------------- |
| **Working Memory**   | `st.session_state.messages`      | Active visit transcript (last 12 messages)                                                     | Cleared on **New Visit**                      |
| **Semantic Profile** | SQLite (`patrons`)               | `name`, `venue`, `active_host`, `age_verified`, `favorite_drink`, `preferences`, `visit_count` | Always injected into system prompt            |
| **Episodic Memory**  | SQLite (`memories`) + Embeddings | Atomic life updates tagged with `witnessed_by` and `venue`                                     | Top-4 cosine similarity (`min_score >= 0.45`) |

---

## Tech Stack

- **UI & State Router:** Streamlit (single-page state machine)
- **LLM:** `gemini-3.1-flash-lite` via `google-genai` SDK (`thinking_level="minimal"`)
- **Embeddings:** `gemini-embedding-001` (asymmetric `RETRIEVAL_DOCUMENT` / `RETRIEVAL_QUERY`)
- **Structured Outputs:** Pydantic v2 (`AgeGateVerdict`, `MemoryDiff`)
- **Storage:** SQLite (`MemoryStore` abstraction, swappable for Supabase + `pgvector`)

---

## Quick Start

### Local Setup

```bash
git clone <your-repo-url>
cd <your-repo-folder>
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
# Optional overrides:
# CHAT_MODEL = "gemini-3.1-flash-lite"
# EMBED_MODEL = "gemini-embedding-001"
```

Run the app:

```bash
streamlit run app.py
```

### Streamlit Community Cloud Deployment

1. Push `app.py` and `requirements.txt` to GitHub (ensure `.streamlit/secrets.toml` and `*.db` are in `.gitignore`).
2. Deploy via [share.streamlit.io](https://share.streamlit.io) and paste `GEMINI_API_KEY = "..."` into **App Settings -> Secrets**.
3. _Note on persistence:_ Streamlit Community Cloud uses ephemeral local storage; swap `MemoryStore` to a hosted Postgres + `pgvector` backend (see `ENGINEERING_LOG.md`) for multi-day cloud persistence across container restarts.

---

## Repository Files

- `app.py` — Single-page Streamlit application, composable prompts, Gemini helpers, and `MemoryStore`.
- `requirements.txt` — Python dependencies.
- `SPEC.md` — Technical specification, schemas, and memory contracts.
- `ENGINEERING_LOG.md` — Architecture Decision Records (ADRs), trade-offs, and roadmap.
