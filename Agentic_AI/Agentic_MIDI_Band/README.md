# Agentic MIDI Band

## Purpose

Agentic MIDI Band is a single-page web application where three LLM-backed musician agents (Drums, Bass, and Keys) collaborate over a shared 4-bar musical blackboard ahead of real-time playback. A FastAPI backend runs a two-stage `google-genai` pipeline (Keys and Drums in parallel, followed by Bass) and streams updates over Server-Sent Events (SSE), while a vanilla JavaScript frontend synthesizes audio via the Web Audio API, swaps phrases atomically on Bar 1 Step 0, displays a 16-step hardware-tracker readout with live Stage Chatter, and optionally routes synchronized notes over the Web MIDI API.

## Prerequisites

- Python 3.10+
- Python packages: `fastapi`, `uvicorn`, `google-genai`, `python-dotenv` (`pydantic` is installed with FastAPI)
- A Gemini API key for AI phrase generation (optional if running only the built-in starter groove)
- A modern desktop browser (Chromium-based browser required for optional external Web MIDI output)

## Setup

From `Agentic_AI/Agentic_MIDI_Band/`:

1. Install Python dependencies:

   ```bash
   pip install fastapi uvicorn google-genai python-dotenv
   ```

2. Create a local `.env` file in `Agentic_AI/Agentic_MIDI_Band/` (never committed):

   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

## Usage

Start the local server from `Agentic_AI/Agentic_MIDI_Band/`:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in your browser:

- Click **PLAY** to start the built-in 4-bar starter groove (112 BPM, A minor: `Am7`, `Fmaj7`, `Dm7`, `E7`) with zero LLM calls.
- Click **EVOLVE** to trigger one background 4-bar generation cycle and swap in the next phrase on Bar 1 Step 0.
- Enter a bandleader request (1–200 trimmed characters, e.g., `switch to C minor, drop keys on bar 4`) and click **SEND**. Requests submitted during Bar 3–4 (or while a cycle is already in-flight/staged) queue for the next Bar 1 Step 0.
- Toggle **AUTO-JAM** to trigger consecutive 4-bar cycles automatically until the session cap reaches 0.
- Use **DRUMS / BASS / KEYS** mute buttons and **MASTER VOL** (`0%`–`100%`) without stopping playback.
- On browsers supporting `navigator.requestMIDIAccess`, select a port and toggle **MIDI OUT** to transmit Keys on Ch 1, Bass on Ch 2, and Drums on Ch 10 (`kick=36`, `snare=38`, `hat=42`, `perc=39`). Stopping playback or disabling MIDI sends active Note-Off plus CC 123 (All Notes Off) and CC 120 (All Sound Off).

HTTP endpoints served by `app/main.py`:

- `GET /`: serves the single-page tracker UI (`static/index.html`).
- `GET /api/config`: returns `{"auto_jam_cap": <int>}` without exposing secrets.
- `POST /api/cycle`: accepts the 4-bar blackboard JSON payload and streams `agent_update`, `cycle_ready`, and `cycle_error` SSE frames.

## Configuration

Server-side environment variables loaded from `.env` (never exposed to the browser):

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `GEMINI_API_KEY` | For AI cycles | none | API key used by `POST /api/cycle` via `google-genai`. |
| `GEMINI_MODEL` | No | `gemini-3.1-flash-lite` | Gemini model ID used for Drums, Bass, and Keys structured JSON calls. |
| `AUTO_JAM_CAP` | No | `8` | Integer `>= 1` setting the per-session Auto-Jam cycle cap returned by `GET /api/config`. |
