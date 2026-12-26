# Agentic AI Projects

Fourteen independent applications that demonstrate distinct agentic-AI patterns. The themes are playful; the implementations focus on explicit orchestration, controlled model calls, structured outputs, retrieval, multimodal interaction, and visible runtime behavior.

Reviewing the portfolio? The table shows the pattern behind each project, and [Skills and technologies demonstrated](#skills-and-technologies-demonstrated) collects the techniques in one place.

## Projects

| Project | Interface | Pattern | Summary |
| --- | --- | --- | --- |
| [Agentic Adversarial](Agentic_Adversarial/) | Streamlit | Adversarial multi-agent RAG | Bart, Marge, and a rogue Homer negotiate snack choices against configurable household nutrition rules. Marge looks up the nutrition facts before approving or denying. |
| [Agentic Approval](Agentic_Approval/) | Streamlit | State-machine orchestration | A spoken idea is transcribed, scored, and routed through an escalating Bundy-household response flow. At each intervention stage you can abort or escalate. |
| [Agentic MIDI Band](Agentic_MIDI_Band/) | FastAPI and vanilla JavaScript | Blackboard multi-agent generation with real-time playback | Drums, Bass, Keys, and Guitar agents share a 4-bar blackboard: Keys and Drums play in parallel, then Bass and Guitar. A Web Audio tracker swaps in each new phrase on Bar 1 and can route notes to external gear over Web MIDI. |
| [Agentic Collaborative](Agentic_Collaborative/) | Streamlit | Compound multimodal pipeline | A TMNT team turns an uploaded or camera image into a verified poem, narration, and mood-matched music. The reviewing turtle can send the poem back for up to two rewrites. |
| [Cheers & The Jasmine Dragon](Cheers_Jasmine_Dragon/) | Streamlit | Persistent two-tier memory across sessions and personas | Six bar and tea-shop hosts remember you through an always-injected semantic profile plus vector-retrieved episodic memories. A post-turn curator files what you said, and a live inspector shows what got filed. |
| [Canonical Data Maker](Data_Maker/) | Command line and local web page | Generate, judge, and repair pipeline | Stan Lee writes synthetic dataset rows, Comic Book Guy judges and retcons them, and Mr. Burns reports the tokens spent. Each rejected row gets one repair attempt. |
| [Code Matrix](Code_Matrix/) | Streamlit | Validated structured generation with offline fallback | A code review arcade game: sort falling snippets into REJECT/BUG or LGTM/PROD before they land. Snippets are generated live or drawn from an offline bank. |
| [CringeMaxxing](CringeMaxxing/) | Streamlit | Bounded two-persona debate with multi-speaker TTS and structured consensus | Kyle and Chloe argue Gen-Z translations of a parent's everyday phrase, optionally voiced in one two-speaker Gemini TTS call. They are then forced into a schema-validated "Dad Script" with an Aura Loss score. |
| [GI Joe Poker](GI_Joe_Poker/) | FastAPI and vanilla JavaScript | LLM personas behind a deterministic game engine, with heuristic fallback | Four-seat Texas Hold'em or 5-Card Draw where isolated G.I. Joe AI personas act within a dealer engine, in Play or Spectate mode. It adds an unlockable Custom Table Forge and cross-hand opponent reads. |
| [No Cap](No_Cap/) | Streamlit | Structured single-agent classification | A cultural-linguist prompt evaluates slang and returns a constrained `bussin` / `mid` / `unc` verdict. The result includes a score, origin, and example. |
| [Rap Battle](Rap_Battle/) | FastAPI and vanilla JavaScript | Turn-based multi-agent show with moderation | East Coast and West Coast MCs trade AI-written verses with voices and beats. Security can cut a mic mid-verse, and judges pick a winner. |
| [South Park Debate](South_Park_Debate/) | Streamlit | Multi-agent simulation | Two characters you choose argue a generated town-hall topic. Three judges assess the transcript independently before a final announcement. |
| [Sunday Service](Sunday_Service/) | FastAPI and vanilla JavaScript | Closed-loop affective multi-agent orchestration | A Preacher adapts a live voice-synthesized sermon with organ cues to a Congregation's body language. The Congregation's mood stays hidden until the post-service backstory reveal. |
| [WWE Hallmark](WWE_Hallmark/) | Streamlit | Tool-calling agent loop chained into image generation | An agent looks up WWE Superstar biographies on WWE.com, turns them into a Hallmark movie pitch, and generates a matching poster. Token, latency, and cost figures are shown for each hop. |

## Design and architecture

Each project is self-contained: its own folder, dependencies, and settings. Nine are Streamlit apps, four are FastAPI backends with a vanilla JavaScript front end, and Canonical Data Maker is a command line tool with a local web page. All default to Gemini `gemini-3.1-flash-lite`.

## Quick start

Run each block from the repository root. Install dependencies from the project's own folder, ideally in a separate virtual environment per project, because some pin older library versions than others need.

### Streamlit apps

```powershell
cd Agentic_AI\Agentic_Adversarial
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Add your API keys, and strong access codes where the file asks for them.
streamlit run app.py
```

For the other Streamlit projects, change the folder name. The differences:

- `Cheers_Jasmine_Dragon`: the dependency file is `requirement.txt`.
- `No_Cap`: the app is `nocap.py`.
- `Code_Matrix` and `CringeMaxxing`: the secrets file is optional. `GEMINI_API_KEY` can come from the environment instead.
- `WWE_Hallmark`: there is no example file, so create it:

```powershell
cd Agentic_AI\WWE_Hallmark
pip install -r requirements.txt
New-Item -ItemType Directory -Force .streamlit
# Create .streamlit\secrets.toml containing GEMINI_API_KEY = "your-key"
streamlit run app.py
```

### Rap Battle and Sunday Service

```powershell
cd Agentic_AI\Rap_Battle   # or Agentic_AI\Sunday_Service
pip install -r requirements.txt
# Create a .env file containing GEMINI_API_KEY=your-key
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>.

### Agentic MIDI Band

```powershell
cd Agentic_AI\Agentic_MIDI_Band
pip install fastapi uvicorn google-genai python-dotenv
# Optional, for AI cycles: create a .env file containing GEMINI_API_KEY=your-key
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000> and press PLAY for the starter groove, which makes no model calls.

### GI Joe Poker

```powershell
cd Agentic_AI\GI_Joe_Poker
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --env-file .env
```

Open <http://127.0.0.1:8000>. The `.env` file is optional: drop `--env-file .env` to play against the heuristic seats with no API key.

### Canonical Data Maker

```powershell
cd Agentic_AI\Data_Maker
# Create a .env file containing GEMINI_API_KEY=your-key
uv run --env-file .env python -m data_maker.web
```

Open <http://127.0.0.1:8765>. The [project README](Data_Maker/README.md) covers the command line.

## Requirements

- Your own Gemini API key. Code Matrix (offline snippet bank), Agentic MIDI Band (built-in starter groove), and GI Joe Poker (deterministic heuristic seats) also run without one.
- Python 3.11 or later for Code Matrix, Canonical Data Maker, and GI Joe Poker; Python 3.10 or later for Agentic MIDI Band, Rap Battle, and Sunday Service.
- [uv](https://docs.astral.sh/uv/) for Canonical Data Maker.
- A Chromium-based browser for Agentic MIDI Band's Web MIDI output.

## Configuration

| Projects | Settings | Access |
| --- | --- | --- |
| Agentic Adversarial, Agentic Approval, Agentic Collaborative, No Cap, South Park Debate | Streamlit Secrets. `gemini = false` switches to models served by Groq. | Private-demo access gate, on by default. The `owner` code is unlimited; other codes have a per-session quota. |
| Cheers & The Jasmine Dragon | `GEMINI_API_KEY` in Streamlit Secrets; optional `CHAT_MODEL` and `EMBED_MODEL`. Patron data stays in a local SQLite file. | No access gate. |
| CringeMaxxing | `GEMINI_API_KEY` in the environment, Streamlit Secrets, or the sidebar. Gemini TTS needs `google-genai>=2.33.0`. | No access gate. |
| Code Matrix | Optional `GEMINI_API_KEY` in Streamlit Secrets or the environment. | Gate off unless `ACCESS_CODE` is set. Live generation has a per-session batch limit. |
| WWE Hallmark | `GEMINI_API_KEY` in Streamlit Secrets or the environment. Posters use `gemini-nano-banana-2.1`. | No access gate. |
| Agentic MIDI Band | Optional `GEMINI_API_KEY`, `GEMINI_MODEL`, and `AUTO_JAM_CAP` (default 8) in `.env`. | No authentication. |
| GI Joe Poker | Optional `GEMINI_API_KEY` in `.env`. | No authentication. Each table is capped at 150 LLM calls, and the Custom Table Forge is rate-limited. |
| Rap Battle, Sunday Service | `GEMINI_API_KEY` in `.env`. Voices use `gemini-3.8-flash-lite-tts`, with a mock mode that spends no TTS tokens. | No authentication. |
| Canonical Data Maker | `GEMINI_API_KEY` in the environment, for example from `.env`. | The web page accepts connections from the same machine only. |

The access gate protects a portfolio demo from casual model spending. It is not a replacement for authentication, provider-side rate limits, or spending controls. Anyone who can reach an app without a gate can spend its API key. Never commit a secrets file or `.env` file.

## Skills and technologies demonstrated

**Orchestration**

- Agent handoffs and competing goals: snack negotiation, character debate, rap battle, and CringeMaxxing's persona argument, capped at two rounds
- Shared-state collaboration: the MIDI band's 4-bar blackboard, where parallel Keys and Drums agents feed the Bass and Guitar agents
- Explicit state and branching: the approval workflow, the rap battle's `asyncio` state machine, and Sunday Service's two-way Heat Index breakers (`quenched` and `shout`)
- LLM agents behind a deterministic engine: GI Joe Poker's dealer engine owns the rules, and a heuristic agent takes over when the model is unavailable

**Checking and judging model output**

- Validation before acceptance: the data maker's schema check, sampled judging, and single repair; the poem reviewer and rewrites; Code Matrix's batch validation, single retry, and offline fallback
- Independent model judges: the debate, the rap battle, and Sunday Service's Congregation, which scores substance and resonance against its hidden mood
- Parallel moderation with a circuit breaker: the rap battle's Heat Index and mic cut

**Tools, structure, and memory**

- Tool calls with constrained arguments: the rap battle's beat and lighting controls, Sunday Service's organ cues and closed body-language set, and WWE Hallmark's multi-hop roster search and profile fetch
- Structured JSON outputs: No Cap, CringeMaxxing's `DadScript`, Cheers' `MemoryDiff`, the MIDI band's phrases, the data maker, Code Matrix's snippet batches, and Sunday Service's contracts
- Persistent memory: Cheers' always-injected semantic profile, embedding-retrieved episodic memories, and `witnessed_by` handoff notes between hosts
- Retrieval with local embeddings and fallbacks: the snack negotiation app

**Media, delivery, and cost**

- Multimodal composition: image to narrated poem, generated verses to speech over beats, wrestler biographies to a movie pitch and poster, two-speaker TTS in CringeMaxxing and Sunday Service, and Web Audio and Web MIDI playback in the MIDI band
- Live progress in the browser: server-sent events in the rap battle, Sunday Service, the MIDI band, and GI Joe Poker, and a streamed page in the data maker
- Spend control: session quotas in the five access-gated Streamlit apps, Code Matrix's per-session batch limit, deliberate user-triggered calls, and saved results that avoid accidental repeat inference
- Observability: OpenTelemetry in the approval workflow and debate app, and in-app token reporting in the debate app, rap battle, Sunday Service, data maker, WWE Hallmark, Code Matrix, and CringeMaxxing
