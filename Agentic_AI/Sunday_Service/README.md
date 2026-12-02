# Sunday_Service — Closed-Loop Affective AI Sermon Stage

![Sunday Service Banner](static/images/sunday_service.jpg)

A stateless, turn-based multi-agent Pentecostal sermon web app where a Preacher agent delivers a live voice-synthesized sermon with agent-called organ cues while adapting in real time to tool-based explicit and implicit feedback from an evaluative Congregation agent holding a hidden pre-service mood.

## Features

- **Hidden Pre-Service Seeder:** Before movement 1 starts, generates a hidden congregation mood, secret backstory reason, and starting integer Holy Spirit Heat Index (`3–7`), withholding the mood and backstory from both the Preacher and the UI until the service concludes.
- **Closed-Loop 7-Turn Sermon & Real-Time Tone Adaptation:**
  - **Preacher:** Delivers up to `7` alternating 3–5 sentence movements on the submitted sermon subject (`1–100` chars), adapting vocal direction and rhetorical delivery based solely on observable Congregation feedback pushed from prior turns, with a final-movement close signal on movement 7.
  - **Congregation:** Evaluates each movement via validated Gemini function calls (`submit_feedback` and optional `emit_callout` of 1–5 words in a male or female voice), returning 1–3 implicit body-language cues from a closed 8-cue catalog (`EYES_ROLLING` through `ON_THEIR_FEET`) alongside independent `substance_score` (`1–5`) and `resonance_score` (`1–5`).
- **Deterministic Heat Index & Substance Gating:** Computes integer Heat Index (`1–10`) deterministically in the orchestrator from substance and resonance scores, blocking Heat increases whenever `substance_score <= 2` so vocal or musical intensity without substance cannot trigger a Shout.
- **Dual-Bound Circuit Breakers:**
  - **Low-Spirit Closing (`<= 2`):** Halts remaining regular movements and directs one closing benediction (`outcome: "quenched"`).
  - **High-Spirit Shout Eruption (`>= 9`):** Immediately starts `shout.mp3`, triggers the eruption visual state, directs one celebratory climax movement over the Shout track, and concludes (`outcome: "shout"`).
  - **Normal Completion (`3–8` through movement 7):** Concludes naturally (`outcome: "completed"`).
- **Agentic Organ Accompaniment & Auto-Ducking:** Preacher calls `select_organ_cue` validated against the one-shot organ catalog (`solemn_stab`, `reflective_stab`, `urgent_stab`, `joyful_stab`, `building`) played during the Preacher's movement via the browser Web Audio API, plus `shout.mp3` on Shout eruption with 40% background music auto-ducking during vocals.
- **Live Gemini TTS & Mock TTS Modes:** Synthesizes sequential non-overlapping WAV speech via Google Gemini TTS (`gemini-3.8-flash-lite-tts`) with distinct prebuilt voices (Preacher: `Sadachbia`, Male Congregation: `Charon`, Female Congregation: `Vindemiatrix`). Inline stage notes are stripped and delivery cues are kept silent in TTS while remaining visible to the Congregation LLM. Upstream TTS errors fail fast on daily quota/non-429 errors (with up to 2 short retries on transient per-minute 429s) and fall back to text. A pre-service **Mock TTS** toggle (locked while running) enables timed text playback with `0` TTS audio tokens.
- **Dynamic Sanctuary Visuals, Telemetry & Backstory Reveal:** Stage ambience shifts across 4 Heat bands (`cold`, `warming`, `heightened`, `shout`), a live telemetry panel tracks cumulative LLM tokens, tool calls, and TTS audio tokens, and the post-service reveal displays the outcome, hidden mood, secret reason, turn-by-turn score progression, and Congregation closing summary.

## Tech Stack

- **Backend:** Python 3.10+, FastAPI, Pydantic, Server-Sent Events (SSE)
- **LLM:** Google `gemini-3.1-flash-lite` via `google-genai` (native function calling + `response_schema` structured JSON)
- **Voice Synthesis:** Google Gemini TTS (`gemini-3.8-flash-lite-tts`, native WAV output)
- **Frontend:** Vanilla HTML/CSS/JS + Browser Web Audio API (no build step, no database, no authentication)
- **Deployment:** Docker container (`python:3.11-slim`) ready for Google Cloud Run Free Tier

## Quick Start (Local)

### 1. Install Dependencies

```powershell
cd Agentic_AI\Sunday_Service
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in `Agentic_AI/Sunday_Service/`:

```env
GEMINI_API_KEY=your_gemini_api_key
```

### 3. Run the App

```powershell
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser, enter a sermon subject (1–100 characters), optionally check **Mock TTS**, and click **Begin Service**.

## Running Tests

```powershell
python -m pytest tests/ -v
```

## Docker & Cloud Run Deployment

Build and run locally with Docker:

```powershell
docker build -t sunday-service .
docker run -p 8080:8080 --env-file .env sunday-service
```

The container binds `uvicorn` to `0.0.0.0:${PORT:-8080}` and reads `GEMINI_API_KEY` from the runtime environment.

## Project Structure

```text
Agentic_AI/Sunday_Service/
├── app/
│   ├── main.py           # FastAPI app, SSE stream endpoint, and static file mounts
│   ├── orchestrator.py   # Service loop, deterministic Heat/substance gate, circuit breakers
│   ├── gemini_agents.py  # Gemini 3.1 Flash-Lite agent calls, tool schemas, & Gemini TTS client
│   └── models.py         # Pydantic boundary contracts (DC-01..DC-07) & organ catalog
├── static/
│   ├── index.html        # Sanctuary stage UI, controls, telemetry panel, & reveal panel
│   ├── styles.css        # Royal navy & gold sanctuary palette and 4 Heat-band themes
│   ├── app.js            # SSE client, sequential playback queue, & Web Audio engine
│   ├── images/           # Title banner (sunday_service.jpg)
│   └── audio/            # Organ stab/building clips and shout.mp3
├── tests/                # Pytest acceptance suite (45 tests)
├── docs/                 # Kickoff design/plan, engineering log, trim report, & close-out
├── Dockerfile
├── pyproject.toml
├── requirements.txt
└── SPEC.md
```

## Attribution

Voice synthesis powered by [Google Gemini TTS](https://ai.google.dev).
