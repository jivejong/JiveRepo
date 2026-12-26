# 🍺 Cheers & 🍵 The Jasmine Dragon

**A persistent cross-session memory showcase for agentic AI.** Most memory demos are generic note-taking assistants. These hosts know your drink order.

This single-page Streamlit app has two venues, **Cheers** (a 21+ honor-system pub) and **The Jasmine Dragon** (an all-ages tea shop), and six hosts: Sam, Woody, Coach, Uncle Iroh, Zuko, and Aang.

What it shows: separating durable user facts from episodic stories, keeping both across sessions, and adapting recall to whichever persona is talking.

## Design and architecture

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

| Tier | Storage | Contents | Retrieval |
| :--- | :--- | :--- | :--- |
| **Working memory** | `st.session_state.messages` | Active visit transcript; the last 12 messages go to the model | Cleared on **New Visit** |
| **Semantic profile** | SQLite (`patrons`) | Name, venue, host, age check, favorite drink, preferences, visit count | Always in the system prompt |
| **Episodic memory** | SQLite (`memories`) with embeddings | Atomic life updates tagged with `witnessed_by` and `venue` | Top 4 by cosine similarity, minimum 0.45 |

- **Staff handoff:** when you switch hosts, the new one recalls your history as a coworker's note ("Iroh mentioned you had a big interview this week") instead of pretending to have been there.
- **Memory curator:** the host's reply streams first, then a separate pass with Pydantic structured output extracts profile updates and life facts.
- **Memory inspector:** the "Bartender's Notebook" sidebar shows the profile, the stored memories, and what was retrieved on the last turn, with similarity scores.
- **Onboarding:** a single-page state machine handles venue choice, a generational trivia 21+ check (remembered once passed), and host choice.

Built with Streamlit, `google-genai` (`thinking_level="minimal"`), Pydantic v2, and SQLite behind a `MemoryStore` class.

## Quick start

From this folder:

```powershell
pip install -r requirement.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Add your API key to the copy.
streamlit run app.py
```

## Requirements

- A Gemini API key.

## Configuration

Set these in `.streamlit/secrets.toml` or the environment. Never commit the secrets file.

| Name | Default | Effect |
| --- | --- | --- |
| `GEMINI_API_KEY` | required | Used for chat and embeddings. |
| `CHAT_MODEL` | `gemini-3.1-flash-lite` | Chat, age check, and memory curation. |
| `EMBED_MODEL` | `gemini-embedding-001` | Memory embeddings. |

There is no access gate, so anyone who can reach the app can spend the key.

## Usage

A walkthrough of about a minute:

1. Check in with any handle, such as `alex_dev`.
2. Choose **Cheers** and answer a trivia question, or go straight to **The Jasmine Dragon**.
3. Pick a host and share something: "I'm Alex, pour me a Guinness. I just adopted a greyhound named Biscuit and I have a big interview Friday."
4. Watch the **Bartender's Notebook** record your profile and a memory witnessed by that host.
5. Press **New Visit** to wipe the chat, then use **Shift Change** to switch hosts. The new one greets you with what the first one heard.

## Layout

```text
app.py              Streamlit app, prompts, Gemini helpers, and MemoryStore
requirement.txt     Python dependencies
.streamlit/         local secrets and the tracked safe template
SPEC.md             requirements, schemas, and memory contracts
ENGINEERING_LOG.md  architecture decisions, trade-offs, and roadmap
```

## Skills and technologies demonstrated

- Two-tier persistent memory: an injected profile plus vector retrieval
- Asymmetric embeddings for storing and searching
- Structured output to turn conversation into stored facts
- One memory shared across several personas, with attribution
- A deterministic onboarding state machine around model calls

## Notes

- A repeated life event can be stored twice; there is no deduplication yet.
- Memory search scans every row for the patron, which suits a portfolio demo rather than a large multi-user store.
- On Streamlit Community Cloud, add the key under **App Settings -> Secrets**. Local storage there is temporary, so memories do not survive restarts without a hosted database.

## Attribution

Released under the MIT License; see [license](license).
