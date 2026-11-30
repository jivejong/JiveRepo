# Rap_Battle — East Coast vs. West Coast AI Cypher

A stateless, turn-based multi-agent hip-hop battle web app featuring distinct LLM personas, agent-controlled stage beats and lighting, parallel real-time Heat Index moderation with mid-verse mic cuts, live ElevenLabs voice synthesis, and in-app session telemetry.

## Features

- **Multi-Agent Battle Lifecycle:**
  - **Moderator:** Opens the battle with the user's subject (1–100 chars) and runs a coin toss to choose who performs first.
  - **East Coast & West Coast MCs:** Alternate `1–3` configurable rounds of `2`, `4`, `6`, or `8` bars per verse (default `3` rounds × `8` bars) with enforced rhyme schemes and banned AI filler-word filtering.
  - **Heat Index Evaluator (Parallel):** Scores every verse from `1` to `10` alongside delivery.
  - **Security (Mid-Verse Circuit Breaker):** At the configurable Heat Index trigger (`7–10`, default `9`), cuts the offending MC's mic mid-verse, fires a record-scratch SFX, switches lighting to `lockdown` / `fast` strobe, and immediately hands the win by disqualification to the opponent.
  - **Judges:** On safe 3-round completion, scores both MCs (`1–100`), picks a winner, and delivers a spoken/text rationale.
- **Agentic Stage Controls:** MCs and Security dynamically call `change_beat` (10 pre-generated East/West Coast MP3 tracks in `static/audio/beats.json`) and `change_lighting` (5 CSS themes × 3 strobe states) with strict server-side boundary validation.
- **Synchronized Audio & Text Playback:** Client-side Web Audio API sequencer plays each speaker to completion before advancing to the next turn, paces bars across decoded vocal duration, and auto-ducks the looping beat to 50% during vocals.
- **Live TTS & Mock TTS Modes:** Synthesizes speech via ElevenLabs REST TTS with text-only fallback on upstream errors, plus a pre-battle **Mock TTS** toggle for timed text playback with zero TTS credit usage.
- **Session Telemetry:** Live in-app panel tracking cumulative LLM tokens, tool calls, and ElevenLabs TTS character credits.

## Tech Stack

- **Backend:** Python 3.10+, FastAPI, Server-Sent Events (SSE), `asyncio` state machine
- **LLM:** Google `gemini-3.1-flash-lite` via `google-genai`
- **Voice Synthesis:** ElevenLabs REST TTS (`eleven_flash_v2_5`, 0.5 credits/char, free-tier premade voices)
- **Frontend:** Vanilla HTML/CSS/JS + Browser Web Audio API (no build step, no database, no auth)
- **Deployment:** Docker container ready for Google Cloud Run

## Quick Start (Local)

### 1. Install Dependencies

```bash
cd agentic_ai/rap_battle
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in `agentic_ai/rap_battle/`:

```env
GEMINI_API_KEY=your_gemini_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
```

Optional per-role ElevenLabs voice ID overrides (defaults use active free-tier premade voices):

```env
ELEVENLABS_VOICE_EAST=pNInz6obpgDQGcFmaJgB
ELEVENLABS_VOICE_WEST=CwhRBWXzGAHq8TQ4Fs17
ELEVENLABS_VOICE_SECURITY=nPczCjzI2devNBz1zQrb
ELEVENLABS_VOICE_JUDGES=pqHfZKP75CvOlQylNhV4
ELEVENLABS_VOICE_MODERATOR=EXAVITQu4vr4xnSDxMaL
```

### 3. Run the App

```bash
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser, enter a battle subject, choose **Mock TTS** or live voice synthesis, and click **Start Battle**.

## Running Tests

```bash
python -m pytest tests/ -v
```

## Docker & Cloud Run Deployment

Build and run locally with Docker:

```bash
docker build -t rap-battle .
docker run -p 8080:8080 --env-file .env rap-battle
```

For Google Cloud Run deployment steps, see [docs/CLOUD_RUN_DEPLOY.md](docs/CLOUD_RUN_DEPLOY.md).

## Project Structure

```text
agentic_ai/rap_battle/
├── app/
│   ├── main.py          # FastAPI app, REST start endpoint, SSE stream, static mount
│   ├── orchestrator.py  # Asyncio 3-round battle state machine & SSE emitter
│   ├── agents.py        # Gemini 3.1 Flash Lite prompts, tool calls, & validators
│   ├── models.py        # Pydantic schemas, session state, & catalog loaders
│   └── tts.py           # ElevenLabs REST TTS client & credit accounting
├── static/
│   ├── index.html       # Battle stage UI
│   ├── styles.css       # Stage lighting themes & strobe animations
│   ├── app.js           # SSE client, sequential playback director, Web Audio engine
│   └── audio/           # beats.json manifest, 10 MP3 beats, scratch3.wav SFX
├── tests/               # Pytest acceptance suite (R-001 through R-012)
├── docs/                # Design docs, engineering log, & Cloud Run deploy checklist
├── Dockerfile
├── requirements.txt
└── SPEC.md
```

## Attribution

Voice synthesis powered by [ElevenLabs](https://elevenlabs.io).
