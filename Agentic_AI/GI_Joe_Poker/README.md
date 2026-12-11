# GI Joe Agentic Poker ("Friday Night at The Pit")

## Purpose

A four-seat poker web app running Texas Hold'em or 5-Card Draw on a deterministic dealer engine (`app/engine.py`) with isolated AI personas (five built-in G.I. Joe characters plus an unlockable Custom Table Forge). Tables stream incrementally over Server-Sent Events (SSE) in either Play Mode (human in Seat 1 against three AI seats) or Auto-Play Spectator Mode (four AI seats with Pause, Resume, Step, and an X-Ray toggle), with cross-hand private opponent reads and automatic zero-LLM heuristic fallback.

## Prerequisites

- Python 3.11+ (verified on Python 3.14)
- `pip`
- A modern desktop browser
- Optional: a Gemini API key (`GEMINI_API_KEY`) for live `gemini-3.1-flash-lite` play and the Custom Table Forge; without a key, AI seats use the deterministic `HeuristicAgent` fallback with zero external calls

## Setup

```powershell
cd Agentic_AI/GI_Joe_Poker
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Usage

Start the server in offline/fallback mode (no API key required):

```powershell
.\.venv\Scripts\uvicorn.exe app.main:app
```

Start the server with a Gemini API key in `.env`:

```powershell
.\.venv\Scripts\uvicorn.exe app.main:app --env-file .env
```

Open `http://127.0.0.1:8000/` in a browser:

1. Select **Play (Seat 1)** or **Spectate**, and **Texas Hold'em** or **5-Card Draw**.
2. Assign seats from the built-in roster (`Snake Eyes`, `Shipwreck`, `Scarlett`, `Roadblock`, `Duke`) and click **Start**.
3. To unlock the **Custom Table Forge**, enter `knowing is half the battle` in the Seat 1 player name input (persisted in browser `localStorage` under `gijoe.unlocked` and `gijoe.custom`).

HTTP endpoints served by `app/main.py`:

- `POST /tables` — create a table (`TableConfig`) and return `{"table_id": ...}`
- `GET /tables/{table_id}/stream` — SSE stream of table events (resumes via `Last-Event-ID`)
- `POST /tables/{table_id}/action` — submit Seat 1's betting `action_id` or `discard_indices` in Play Mode
- `POST /tables/{table_id}/control` — `pause`, `resume`, or `step` a Spectate table
- `GET /tables/{table_id}/hands/{hand_number}` — omniscient audit events for a completed hand
- `POST /forge` — compile a custom `CharacterProfile` from a name and description (requires `GEMINI_API_KEY`)
- `/` — static HTML/CSS/JS client (`static/`)

## Configuration

- `GEMINI_API_KEY` (environment variable, optional): read by `app/llm_client.py`. When unset, tables run in heuristic fallback mode and `POST /forge` returns `503`.
- Module constants:
  - `app/llm_client.py`: `MODEL = "gemini-3.1-flash-lite"`, `REQUEST_TIMEOUT_MS = 30_000`
  - `app/main.py`: `TURN_DELAY_SECONDS = 1.5`, `LLM_CALL_CAP = 150`, `TABLE_TTL_SECONDS = 1800`, `FORGE_LIMIT = 5`, `FORGE_WINDOW_SECONDS = 600`
