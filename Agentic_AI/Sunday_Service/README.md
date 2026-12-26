# Sunday_Service — Closed-Loop Affective AI Sermon Stage

![Sunday Service Banner](static/images/sunday_service.jpg)

A turn-based multi-agent Pentecostal sermon in the browser. A Preacher delivers a voiced sermon with organ cues and adapts to the body language of a Congregation. The congregation has a mood, and it isn't telling.

What it shows: a feedback loop between agents with information deliberately withheld, scoring rules kept in code rather than in the model, and tool calls that drive audio and visuals.

## Design and architecture

### The loop

1. **Seeder.** Before the service, it creates a hidden mood, a secret reason for it, and a starting Heat Index (3 to 7). The Preacher and the UI see neither the mood nor the reason until the end.
2. **Preacher.** Delivers up to 7 movements of 3 to 5 sentences, adjusting to what it can observe from the Congregation's earlier reactions.
3. **Congregation.** Judges each movement through validated function calls: 1 to 3 body-language cues from a set of 8, a `substance_score` and a `resonance_score` (1 to 5 each), and sometimes a short spoken callout.
4. **Orchestrator.** Computes the Heat Index (1 to 10) from the scores. Heat cannot rise when substance is 2 or lower, so volume and music alone never cause a Shout.

| Ending | Trigger | What happens |
| --- | --- | --- |
| `quenched` | Heat 2 or lower | One closing benediction |
| `shout` | Heat 9 or higher | The Shout track and one celebratory movement |
| `completed` | Heat 3 to 8 after movement 7 | The service ends normally |

### Sound and stage

- The Preacher picks an organ cue from a fixed catalog; the music ducks to 40% of its level during speech.
- Preacher and two congregation voices speak in turn. Stage notes are removed before synthesis. Text is the fallback when speech fails; only brief per-minute limits are retried.
- The stage changes across four Heat bands, a panel tracks tokens and tool calls, and the end screen reveals the hidden mood and the score history.

Built with FastAPI, Pydantic, and Server-Sent Events; `gemini-3.1-flash-lite` for the agents and `gemini-3.8-flash-lite-tts` for voices; and a plain HTML, CSS, and JavaScript front end with the Web Audio API.

## Quick start

From this folder:

```powershell
pip install -r requirements.txt
# Create a .env file containing GEMINI_API_KEY=your-key
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>.

## Requirements

- Python 3.10 or later
- A Gemini API key

## Configuration

`GEMINI_API_KEY` is read from the environment or `.env`. Never commit that file. There is no authentication.

## Usage

1. Enter a sermon subject (1 to 100 characters).
2. Optionally check **Mock TTS** for timed text with no TTS tokens. It locks while a service runs.
3. Click **Begin Service**.

## Tests

```powershell
pip install pytest
python -m pytest tests -q
```

## Layout

```text
app/
  main.py           FastAPI app, SSE stream, and static files
  orchestrator.py   service loop, Heat gate, and circuit breakers
  gemini_agents.py  agent calls, tool schemas, and speech
  models.py         data contracts and organ catalog
static/             stage UI, playback engine, organ clips, and banner
tests/              acceptance tests
docs/               design, plan, engineering log, trim report, close-out
SPEC.md             requirements
Dockerfile
```

## Skills and technologies demonstrated

- Closed-loop multi-agent orchestration with hidden state
- Deterministic scoring and gating around model judgments
- Native function calling and structured JSON output
- Event-streamed audio playback with ducking
- Containerized for Cloud Run

## Notes

- If the Heat Index breaks out on movement 7, two cards are labeled movement 7.
- Run it locally in Docker:

```powershell
docker build -t sunday-service .
docker run -p 8080:8080 --env-file .env sunday-service
```

The container listens on `0.0.0.0:${PORT:-8080}` and reads `GEMINI_API_KEY` from its environment. A public deployment has no authentication or rate limit, so anyone with the address can spend your API key.

## Attribution

Voice synthesis by [Google Gemini TTS](https://ai.google.dev). Released under the MIT License; see [license](license).
