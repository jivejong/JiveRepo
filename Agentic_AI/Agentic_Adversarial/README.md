# Simpson Snack Negotiation

A Streamlit demonstration of adversarial agents and retrieval-augmented decision making. Bart asks for a snack, Homer may redirect the request toward junk food, and Marge applies configurable household nutrition rules before approving or denying it. One of the three agents is there specifically to make things worse.

What it shows: agents with competing goals, local semantic search with two fallbacks, and a per-session cap on model spending.

## Design and architecture

### Workflow

1. Bart makes a structured case for the requested snack.
2. Homer has a 35% chance to interfere with a high-sugar, high-fat alternative, often a donut. Bart switches to it, and the interruption does not use up a round.
3. Marge pre-screens the item and denies anything that is not food, toxic, or for adults only. Otherwise she retrieves nutrition information and applies the sugar and fat limits.
4. When denied, Bart picks an alternative until the round limit is reached.

A "snack check" rewrites Homer's pick and Bart's alternatives into plain, everyday snacks, so raw pantry entries and odd suggestions do not reach the table. Your own request is not rewritten.

The transcript shows each agent's response and optional inner monologue. Completed negotiations are kept in Streamlit session state, so normal reruns do not repeat model calls.

### Retrieval design

Nutrition lookup follows a tiered fallback path:

1. A persistent Chroma collection, built from `nutritional_data.csv` with local ONNX `all-MiniLM-L6-v2` embeddings.
2. Provider-backed browser search when the semantic match is not confident enough (Google Search grounding for Gemini or Groq browser search for GPT-OSS 120B).
3. Model-knowledge fallback if the grounded lookup does not produce usable nutrition data.

All values are per 100 g, and the transcript labels which tier supplied them. The local data supplies `Category`, `Description`, `Cholesterol`, and `Sugar`. This demonstration treats `Cholesterol` as its fat proxy; it is a project-specific simplification, not nutritional guidance.

## Quick start

From this folder:

```powershell
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Add your API key and strong access codes to the copy.
streamlit run app.py
```

## Requirements

- A Gemini API key, or a Groq API key when `gemini = false`.

## Configuration

Set these in `.streamlit/secrets.toml`. Never commit that file.

```toml
secured = true # false bypasses the password gate and session usage limit
gemini = true  # false selects GPT-OSS 120B through Groq
```

Both default to `true` when omitted. Use TOML booleans, not quoted strings. Both providers support the full agent workflow and the browser-search fallback. `GEMINI_MODEL` is optional and defaults to `gemini-3.1-flash-lite`.

When `secured = true`, the access-code screen runs before any model work. The `owner` code is unlimited; other codes use `limits.max_llm_calls_per_session` (default: 20). Provider generations (including snack checks), browser searches, and post-search extraction consume quota. Local embeddings do not. When `secured = false`, the password gate, usage counter, quota, and End session control are disabled.

This is a per-session portfolio-demo safeguard, not user authentication or durable rate limiting. Configure provider-side budgets and limits separately.

## Usage

1. In the sidebar, set the sugar and fat limits (1 to 40 g per 100 g; defaults 10 and 15), the semantic-match threshold, and the maximum rounds (1 to 5; default 3).
2. Type the snack Bart wants and press **Start Negotiation**.

The first run creates `chroma_db/`; later runs reuse it.

## Layout

```text
app.py                  Streamlit app, RAG pipeline, and agent orchestration
security.py             access gate, quota accounting, and session controls
nutritional_data.csv    local pantry source data
images/                 character portraits
chroma_db/              generated persistent vector index
.streamlit/             local secrets and the tracked safe template
SPEC.md                 requirements
ENGINEERING_LOG.md      decisions and changes
```

## Skills and technologies demonstrated

- Competing goals and agent handoffs
- Local semantic retrieval (Chroma, ONNX embeddings) with quality-based fallbacks
- LLM pre-screening before richer agent work
- Explicit cost control and session-safe inference
- One workflow running on either Gemini or Groq

## Attribution

Released under the MIT License; see [license](license).
