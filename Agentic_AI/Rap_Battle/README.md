# Rap_Battle — East Coast vs. West Coast AI Cypher

![Rap Battle Banner](static/images/Banner.jpg)

A turn-based multi-agent hip-hop battle in the browser: two MC personas trade verses over beats, with live voices and judges. Security is standing by, and it will cut your mic.

What it shows: agents running a show through constrained tool calls, a moderation check running in parallel that can interrupt mid-verse, and audio kept in step with streamed text.

## Design and architecture

### The battle

| Role | Job |
| --- | --- |
| Moderator | Opens with your subject and tosses a coin for who goes first |
| East Coast and West Coast MCs | Alternate verses with enforced rhyme schemes and filtered AI filler words |
| Heat Index evaluator | Scores every verse from 1 to 10, in parallel with delivery |
| Security | At the trigger score, cuts the MC's mic mid-verse, plays a record scratch, and gives the opponent the win by disqualification |
| Judges | If the battle finishes, score both MCs from 1 to 100, pick a winner, and explain why |

### Stage controls and playback

- MCs and Security call `change_beat` (10 tracks listed in `static/audio/beats.json`) and `change_lighting` (5 themes, 3 strobe states). Both use `Literal` tool schemas and are checked again on the server.
- The browser plays each speaker to the end before the next, paces bars to the length of the vocal, and ducks the beat to 60% during vocals.
- If speech synthesis fails, the battle continues as text.

Built with FastAPI, Server-Sent Events, and an `asyncio` state machine; `gemini-3.1-flash-lite` for writing and `gemini-3.8-flash-lite-tts` for voices; and a plain HTML, CSS, and JavaScript front end with the Web Audio API. There is no build step or database.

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

Set these in `.env`. Never commit that file. The voice overrides are optional.

| Variable | Default |
| --- | --- |
| `GEMINI_API_KEY` | required |
| `GEMINI_VOICE_EAST` | `Sadachbia` |
| `GEMINI_VOICE_WEST` | `Zubenelgenubi` |
| `GEMINI_VOICE_SECURITY` | `Orus` |
| `GEMINI_VOICE_JUDGES` | `Charon` |
| `GEMINI_VOICE_MODERATOR` | `Autonoe` |

There is no authentication.

## Usage

1. Enter a battle subject (1 to 100 characters).
2. Set the rounds (1 to 3; default 3), bars per verse (2, 4, 6, or 8; default 8), and Heat Index trigger (7 to 10; default 9).
3. Choose live voices or **Mock TTS**, which plays timed text and uses no TTS tokens.
4. Click **Start Battle**. A panel tracks LLM tokens, tool calls, and audio tokens.

## Tests

```powershell
pip install pytest
python -m pytest tests -q
```

## Layout

```text
app/
  main.py          start endpoint, SSE stream, static files
  orchestrator.py  battle state machine
  agents.py        prompts, tool calls, and validators
  models.py        schemas, battle options, and catalogs
  tts.py           speech synthesis and audio token counts
static/            stage UI, playback engine, beats, and images
tests/             acceptance tests
docs/              design, engineering log, and deployment checklist
SPEC.md            requirements
Dockerfile
```

## Skills and technologies demonstrated

- Multi-agent orchestration as an explicit state machine
- Parallel moderation with a circuit breaker
- Tool calls with closed argument sets and server-side validation
- Sequenced audio playback synchronized with streamed events
- Containerized for Cloud Run

## Notes

Run it locally in Docker:

```powershell
docker build -t rap-battle .
docker run -p 8080:8080 --env-file .env rap-battle
```

For Google Cloud Run, see the [deployment checklist](docs/CLOUD_RUN_DEPLOY.md). It deploys a public service with no authentication or rate limit, so anyone with the address can spend your API key.

## Attribution

Voice synthesis by [Google Gemini TTS](https://ai.google.dev). Released under the MIT License; see [license](license).
