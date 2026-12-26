# Agentic MIDI Band

A single-page web app where four LLM-backed musicians (Drums, Bass, Keys, and Guitar) share a 4-bar musical blackboard and write the next phrase while the current one plays. A four-piece band that never argues about the set list.

What it shows: agents coordinating through shared state, streaming their results into real-time audio, and staying musical when one of them fails.

## Design and architecture

- A FastAPI backend runs a two-stage `google-genai` pipeline: Keys and Drums in parallel, then Bass and Guitar in parallel. Updates stream over Server-Sent Events (SSE).
- A vanilla JavaScript front end synthesizes audio with the Web Audio API, swaps phrases atomically on Bar 1 Step 0, and shows a 16-step tracker readout with live Stage Chatter. It can also send notes out over the Web MIDI API.
- The Guitar agent writes each note as a compact string such as `"4:C5:2:80"` (step, pitch, duration in steps, velocity) instead of a JSON object. That cuts its output to about a third of the tokens, which keeps its call as fast as Bass's (about 2 s) so it fits the per-stage time limit. The server expands the strings into normal note events and drops malformed ones.
- If an agent fails, its previous line is held, and the browser moves that line onto the new key and chords.

| Endpoint | Purpose |
| --- | --- |
| `GET /` | The tracker UI (`static/index.html`) |
| `GET /api/config` | Returns `{"auto_jam_cap": <int>}` without exposing secrets |
| `POST /api/cycle` | Takes the 4-bar blackboard as JSON and streams `agent_update`, `cycle_ready`, and `cycle_error` frames |

## Quick start

From this folder:

```powershell
pip install -r requirements.txt
# Optional, for AI cycles: create a .env file containing GEMINI_API_KEY=your-key
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000> and click **PLAY**.

## Requirements

- Python 3.10 or later
- A modern desktop browser; Web MIDI output needs a Chromium-based one
- Optional: a Gemini API key. Without it, the built-in starter groove still plays.

## Configuration

Server-side environment variables, loaded from `.env` and never sent to the browser. Never commit that file.

| Variable | Default | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | none | Required for AI cycles. |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Model used by all four musicians. |
| `AUTO_JAM_CAP` | `8` | Auto-Jam cycles allowed per session; an integer of 1 or more. |

There is no authentication.

## Usage

### Playing and prompting

- **PLAY** starts the starter groove (112 BPM, A minor: `Am7`, `Fmaj7`, `Dm7`, `E7`) with no model calls. **STOP** returns to it.
- **EVOLVE** generates the next 4 bars in the background and swaps them in on Bar 1.
- Type a bandleader request (1 to 200 characters, such as `switch to C minor, drop keys on bar 4`) and click **SEND**. A request sent during bars 3 or 4, or while a cycle is in flight, waits for the next Bar 1.
- **AUTO-JAM** runs cycles back to back until the session cap reaches 0.

### Editing

- Set **BPM** (70 to 160) and **KEY** (24 major and minor keys). A new key loads its default progression (major: `I maj7 – vi7 – IV maj7 – V7`; minor: `i7 – VI maj7 – iv7 – V7`).
- Each bar's chord is a dropdown of chords in the key (diatonic triads and sevenths, plus I7 in major and V / V7 in minor). That bar's Bass, Keys, and Guitar notes move to the new chord.
- Edits during playback apply immediately and discard any cycle composed from the old state.

### Mixer

Each instrument has a volume slider, a mute button, and a sound choice. **MASTER VOL** scales everything. None of this stops playback.

| Instrument | Sounds |
| --- | --- |
| Drums | 808 or acoustic kit |
| Bass | Synth or electric |
| Keys | Synth, piano, or organ |
| Guitar | Clean or distorted, both plucked-string models |

### MIDI output

Where the browser supports it, pick a port and toggle **MIDI OUT**.

| Part | Channel | General MIDI programs |
| --- | --- | --- |
| Keys | 1 | Piano 0, organ 16, synth 80 |
| Bass | 2 | Electric 33, synth 38 |
| Guitar | 3 | Clean 27, distorted 30 |
| Drums | 10 | 808 kit 25, acoustic kit 0 |

Drum notes are `kick=36`, `snare=38`, `hat=42`, `perc=39`, and cowbell `56`. Stopping or disabling MIDI sends Note-Off, All Notes Off (CC 123), and All Sound Off (CC 120).

### Easter eggs

Try `more cowbell` in the prompt. `rick roll`, `rickroll`, or `rick astley` stops the band and plays `static/rickroll.mid`.

## Tests

```powershell
python -m pytest tests -q
node --test "tests/*.mjs"
```

The second command needs Node.js.

## Layout

```text
app/                server, orchestrator, and input sanitizer
static/             tracker UI, synth, scheduler, and MIDI code
tests/              Python and JavaScript tests
requirements.txt    pinned Python dependencies
SPEC.md             requirements
docs/               design, plan, engineering log, close-out, trim reports
```

## Skills and technologies demonstrated

- Blackboard multi-agent coordination with parallel and dependent stages
- Server-Sent Events feeding real-time Web Audio scheduling
- Compact output formats to cut latency and tokens
- Graceful degradation: held lines and an offline starter groove
- Web MIDI integration with external instruments

## Attribution

Released under the MIT License; see [license](license). `static/rickroll.mid` is a third-party musical work and is excluded from that license.
