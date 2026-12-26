# GI Joe Agentic Poker ("Friday Night at The Pit")

A four-seat poker web app running Texas Hold'em or 5-Card Draw, with isolated AI personas playing against you or each other. Five action heroes, one card table, and no real money.

What it shows: LLM agents kept behind a deterministic game engine, so the models choose moves but never own the rules, with a heuristic player ready when the model is unavailable.

## Design and architecture

- A deterministic dealer engine (`app/engine.py`) owns the cards, the rules, and the pot.
- Each persona is isolated: five built-in G.I. Joe characters, plus custom ones from the Custom Table Forge. Personas build private reads on opponents across hands.
- Tables stream over Server-Sent Events (SSE).
- With no API key, AI seats use the `HeuristicAgent` fallback and make no external calls.

| Mode | What happens |
| --- | --- |
| Play | You take Seat 1 against three AI seats. |
| Spectate | Four AI seats, with Pause, Resume, Step, and an X-Ray toggle. |

| Endpoint | Purpose |
| --- | --- |
| `POST /tables` | Create a table and return its ID |
| `GET /tables/{table_id}/stream` | Table events over SSE; resumes with `Last-Event-ID` |
| `POST /tables/{table_id}/action` | Submit Seat 1's bet or discards |
| `POST /tables/{table_id}/control` | Pause, resume, or step a spectated table |
| `GET /tables/{table_id}/hands/{hand_number}` | Full audit of a completed hand |
| `POST /forge` | Build a custom character; needs an API key |

## Quick start

From this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --env-file .env
```

Open <http://127.0.0.1:8000>. The `.env` file is optional: drop `--env-file .env` to play against the heuristic seats with no API key.

## Requirements

- Python 3.11 or later (verified on 3.14)
- A modern desktop browser
- Optional: a Gemini API key, for live play and the Custom Table Forge

## Configuration

`GEMINI_API_KEY` is the only environment variable. Without it, `POST /forge` returns `503`. Never commit `.env`. There is no authentication.

| Constant | Value | Where |
| --- | --- | --- |
| `MODEL` | `gemini-3.1-flash-lite` | `app/llm_client.py` |
| `REQUEST_TIMEOUT_MS` | 30,000 | `app/llm_client.py` |
| `TURN_DELAY_SECONDS` | 1.5 | `app/main.py` |
| `LLM_CALL_CAP` | 150 per table | `app/main.py` |
| `TABLE_TTL_SECONDS` | 1800 | `app/main.py` |
| `FORGE_LIMIT`, `FORGE_WINDOW_SECONDS` | 5 requests per 600 s | `app/main.py` |

## Usage

1. Choose **Play (Seat 1)** or **Spectate**, then **Texas Hold'em** or **5-Card Draw**.
2. Assign seats from the roster (Snake Eyes, Shipwreck, Scarlett, Roadblock, Duke) and click **Start**.
3. To unlock the **Custom Table Forge**, enter `knowing is half the battle` as the Seat 1 player name. The browser remembers it.

## Tests

With the virtual environment from the quick start:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
```

## Layout

```text
app/        dealer engine, agents, persona isolation, and server
static/     browser client and character roster
tests/      table tests
SPEC.md     requirements
docs/       design, plan, engineering log, close-out, trim reports
```

## Skills and technologies demonstrated

- LLM personas constrained by a deterministic engine
- Information isolation between agents at one table
- Automatic fallback when the model is unavailable
- Server-Sent Events with resumable streams
- Spend controls: a per-table call cap and a rate limit

## Notes

The call cap is checked once per turn, so a retry can take a table to 151 calls.

## Attribution

Released under the MIT License; see [license](license).
