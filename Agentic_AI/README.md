# Agentic AI Projects

Fourteen independent applications that demonstrate distinct agentic-AI patterns. The themes are playful; the implementations focus on explicit orchestration, controlled model calls, structured outputs, retrieval, multimodal interaction, and visible runtime behavior.

## Projects

| Project | Interface | Pattern | Summary |
| --- | --- | --- | --- |
| [Agentic Adversarial](Agentic_Adversarial/) | Streamlit | Adversarial multi-agent RAG | Bart, Marge, and a rogue Homer negotiate snack choices against configurable household nutrition rules. |
| [Agentic Approval](Agentic_Approval/) | Streamlit | State-machine orchestration | A spoken idea is transcribed, scored, and routed through an escalating Bundy-household response flow. |
| [Agentic MIDI Band](Agentic_MIDI_Band/) | FastAPI and vanilla JavaScript | Blackboard multi-agent generation with real-time playback | Drums, Bass, and Keys agents collaborate over a shared 4-bar blackboard (Keys and Drums in parallel, then Bass), streamed over SSE to a Web Audio tracker that swaps phrases on Bar 1 and can route notes to external gear over Web MIDI. |
| [Agentic Collaborative](Agentic_Collaborative/) | Streamlit | Compound multimodal pipeline | A TMNT team turns an uploaded or camera image into a verified poem, narration, and mood-matched music. |
| [Cheers & The Jasmine Dragon](Cheers_Jasmine_Dragon/) | Streamlit | Persistent two-tier memory across sessions and personas | Six bar and tea-shop hosts remember you through an always-injected semantic profile plus vector-retrieved episodic memories, with a post-turn memory curator and a live memory inspector. |
| [Canonical Data Maker](Data_Maker/) | Command line and local web page | Generate, judge, and repair pipeline | Stan Lee writes synthetic dataset rows, Comic Book Guy judges and retcons them, and Mr. Burns reports the tokens spent. |
| [Code Matrix](Code_Matrix/) | Streamlit | Validated structured generation with offline fallback | A code review arcade game: sort falling snippets into REJECT/BUG or LGTM/PROD before they land, with snippets generated live or drawn from an offline bank. |
| [CringeMaxxing](CringeMaxxing/) | Streamlit | Bounded two-persona debate with multi-speaker TTS and structured consensus | Kyle and Chloe argue Gen-Z translations of a parent's everyday phrase, optionally voiced in one two-speaker Gemini TTS call, then are forced into a schema-validated "Dad Script" with an Aura Loss score. |
| [GI Joe Poker](GI_Joe_Poker/) | FastAPI and vanilla JavaScript | LLM personas behind a deterministic game engine, with heuristic fallback | Four-seat Texas Hold'em or 5-Card Draw where isolated G.I. Joe AI personas act within a dealer engine, streamed over SSE, in Play or Spectate mode, with an unlockable Custom Table Forge and cross-hand opponent reads. |
| [No Cap](No_Cap/) | Streamlit | Structured single-agent classification | A cultural-linguist prompt evaluates slang and returns a constrained `bussin` / `mid` / `unc` verdict. |
| [Rap Battle](Rap_Battle/) | FastAPI and vanilla JavaScript | Turn-based multi-agent show with moderation | East Coast and West Coast MCs trade AI-written verses with voices and beats, while security can cut a mic mid-verse and judges pick a winner. |
| [South Park Debate](South_Park_Debate/) | Streamlit | Multi-agent simulation | Configurable character debates produce a generated topic, debate transcript, independent judging, and final announcement. |
| [Sunday Service](Sunday_Service/) | FastAPI and vanilla JavaScript | Closed-loop affective multi-agent orchestration | A Preacher adapts a live voice-synthesized sermon with organ cues to a Congregation whose hidden mood drives body-language feedback, substance-gated Heat thresholds, and a post-service backstory reveal. |
| [WWE Hallmark](WWE_Hallmark/) | Streamlit | Tool-calling agent loop chained into image generation | An agent looks up WWE Superstar biographies on WWE.com, turns them into a Hallmark movie pitch, and generates a matching poster, with per-hop token, latency, and cost telemetry. |

## What they share

Each application defaults to Gemini `gemini-3.1-flash-lite` and needs your own API key, except Code Matrix (offline snippet bank), Agentic MIDI Band (built-in starter groove), and GI Joe Poker (deterministic heuristic seats), which run without one. They are independent: install dependencies and run commands from the project's folder, ideally in a separate virtual environment per project because some pin older library versions than others need.

| Projects | Configuration | Access |
| --- | --- | --- |
| Agentic Adversarial, Agentic Approval, Agentic Collaborative, No Cap, and South Park Debate | Local Streamlit Secrets, copied from the tracked `.streamlit/secrets.toml.example`. The `gemini` setting can switch them to models served by Groq. | A private-demo access gate, on by default: the `owner` code is unlimited and other codes have a per-session quota. |
| Cheers & The Jasmine Dragon | `GEMINI_API_KEY` in a local `.streamlit/secrets.toml`, with optional `CHAT_MODEL` and `EMBED_MODEL` overrides. Patron data is kept in a local SQLite file. | No access gate. |
| CringeMaxxing | `GEMINI_API_KEY` in the environment or `.streamlit/secrets.toml`, or pasted into the sidebar at runtime. Gemini TTS needs `google-genai>=2.33.0`. | No access gate. |
| Agentic MIDI Band and GI Joe Poker | Optional `GEMINI_API_KEY` in a local `.env` file. Without it, the band plays its built-in groove and the poker seats use heuristic play. Agentic MIDI Band also reads `GEMINI_MODEL` and `AUTO_JAM_CAP` (default 8). | No authentication. GI Joe Poker caps each table at 150 LLM calls and rate-limits the Custom Table Forge. |
| Rap Battle and Sunday Service | `GEMINI_API_KEY` in a local `.env` file. Voices use Gemini TTS (`gemini-3.8-flash-lite-tts`), with a mock mode that spends no TTS tokens. | No authentication. |
| Canonical Data Maker | `GEMINI_API_KEY` in the environment, for example from a local `.env` file. | The web page accepts connections from the same machine only. |
| Code Matrix | Optional `GEMINI_API_KEY` in a local `.streamlit/secrets.toml`, copied from the tracked example, or in the environment. | The access gate is off unless `ACCESS_CODE` is set. Live generation has a per-session batch limit. |
| WWE Hallmark | `GEMINI_API_KEY` in a local `.streamlit/secrets.toml` (no tracked example file) or in the environment. Posters use the image model `gemini-nano-banana-2.1`. | No access gate. |

The access gate protects a portfolio demo from casual model spending. It is not a replacement for authentication, provider-side rate limits, or spending controls. Anyone who can reach an app without a gate can spend its API key. Never commit a secrets file or `.env` file.

## Quick start

### Streamlit apps

```powershell
cd Agentic_AI\Agentic_Adversarial
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Add your API keys and strong access codes to the local secrets file.
streamlit run app.py
```

Use the same steps for `Agentic_Approval`, `Agentic_Collaborative`, and `South_Park_Debate`. `No_Cap` has no requirements file: install `streamlit` and `requests`, then run `streamlit run nocap.py`.

### Code Matrix

Needs Python 3.11 or later.

```powershell
cd Agentic_AI\Code_Matrix
pip install -r requirements.txt
# Optional, for live snippets: copy the example, then add your key to the copy.
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
streamlit run app.py
```

Its [README](Code_Matrix/README.md) covers the game modes, controls, and settings.

### WWE Hallmark

```powershell
cd Agentic_AI\WWE_Hallmark
pip install -r requirements.txt
New-Item -ItemType Directory -Force .streamlit
# Create .streamlit\secrets.toml containing GEMINI_API_KEY = "your-key"
streamlit run app.py
```

Its [README](WWE_Hallmark/README.md) covers the agent loop and cost estimates.

### Rap Battle

```powershell
cd Agentic_AI\Rap_Battle
pip install -r requirements.txt
# Create a .env file containing GEMINI_API_KEY=your-key
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>.

### Sunday Service

```powershell
cd Agentic_AI\Sunday_Service
pip install -r requirements.txt
# Create a .env file containing GEMINI_API_KEY=your-key
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>.

### Cheers & The Jasmine Dragon

```powershell
cd Agentic_AI\Cheers_Jasmine_Dragon
pip install -r requirement.txt
New-Item -ItemType Directory -Force .streamlit
# Create .streamlit\secrets.toml containing GEMINI_API_KEY = "your-key"
streamlit run app.py
```

Its [README](Cheers_Jasmine_Dragon/README.md) covers the memory tiers and the host handoff.

### CringeMaxxing

```powershell
cd Agentic_AI\CringeMaxxing
pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-key"
streamlit run app.py
```

Its [README](CringeMaxxing/README.md) covers the debate pipeline and audio options.

### Agentic MIDI Band

```powershell
cd Agentic_AI\Agentic_MIDI_Band
pip install fastapi uvicorn google-genai python-dotenv
# Optional, for AI cycles: create a .env file containing GEMINI_API_KEY=your-key
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. Press PLAY for the starter groove with no model calls. Web MIDI output needs a Chromium-based browser. Its [README](Agentic_MIDI_Band/README.md) covers the controls and configuration.

### GI Joe Poker

Needs Python 3.11 or later.

```powershell
cd Agentic_AI\GI_Joe_Poker
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --env-file .env
```

Open <http://127.0.0.1:8000>. The `.env` file is optional: drop `--env-file .env` to play against the heuristic seats with no API key. Its [README](GI_Joe_Poker/README.md) covers the modes and the Custom Table Forge.

### Canonical Data Maker

Needs Python 3.11 or later and [uv](https://docs.astral.sh/uv/).

```powershell
cd Agentic_AI\Data_Maker
# Create a .env file containing GEMINI_API_KEY=your-key
uv run --env-file .env python -m data_maker.web
```

Open <http://127.0.0.1:8765>. Its [README](Data_Maker/README.md) covers the command line.

## Techniques represented

- Agent handoffs and competing goals: snack negotiation, character debate, rap battle, and CringeMaxxing's bounded two-round persona argument
- Shared-state collaboration: the MIDI band's 4-bar blackboard, with parallel Keys and Drums agents feeding a dependent Bass agent
- Persistent memory across sessions: Cheers & The Jasmine Dragon's always-injected semantic profile, embedding-retrieved episodic memories, and `witnessed_by` handoff notes between hosts
- LLM agents behind a deterministic engine: GI Joe Poker's dealer engine owns the rules, and a heuristic agent takes over when the model is unavailable
- Explicit state and branching: the approval workflow, the rap battle's `asyncio` state machine, and Sunday Service's dual-bound Heat Index breakers (`quenched` and `shout`)
- Model output checked before it is accepted: the data maker's schema check, sampled judging, and single repair; the poet's moderator and rewrites; Code Matrix's batch validation, single retry, and offline fallback
- Independent model judges: the debate, the rap battle, and Sunday Service's hidden-mood Congregation substance-and-resonance evaluation
- Parallel moderation with a circuit breaker: the rap battle's Heat Index and mic cut
- Tool calls with constrained arguments: the rap battle's beat and lighting controls, Sunday Service's organ cues and closed body-language/callout tools, and WWE Hallmark's multi-hop roster search and profile fetch
- Multimodal composition: CringeMaxxing's two-speaker TTS argument, the MIDI band's Web Audio and Web MIDI playback, image to narrated poem, generated verses to synthesized speech over beats, wrestler biographies to a movie pitch and poster, and Sunday Service's Preacher + dual-voice Congregation TTS with organ cues and auto-ducking
- Structured JSON outputs and prompt-constrained classification: No Cap, CringeMaxxing's `DadScript`, Cheers' `MemoryDiff`, the MIDI band's per-instrument phrases, the data maker, Code Matrix's snippet batches, and Sunday Service's seeder/movement contracts
- Retrieval with local embeddings and fallbacks: the snack negotiation app
- Live progress in the browser: server-sent events in the rap battle, Sunday Service, the MIDI band, and GI Joe Poker, and a streamed page in the data maker
- Session quotas, deliberate user-triggered calls, and saved results to avoid accidental repeat inference: the five access-gated Streamlit apps, plus Code Matrix's per-session batch limit
- Observability: OpenTelemetry in the approval workflow and debate app, and in-app token reporting in the debate app, rap battle, Sunday Service, data maker, WWE Hallmark, Code Matrix, and CringeMaxxing

See the individual READMEs for architecture, configuration, and operational details.
