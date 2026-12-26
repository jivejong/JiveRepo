# South Park: Town Hall Debate

A Streamlit multi-agent debate simulator. You pick two characters and a number of rounds; a generated town-hall topic, character arguments, three independent judge evaluations, and a final announcement are produced step by step. Nobody in town is qualified to judge, so three of them do.

What it shows: separate agent roles passing a transcript along, a call budget checked before the run starts, and live telemetry for every model call.

## Design and architecture

### Debate orchestration

1. Mayor McDaniels generates a family-friendly, absurd topic.
2. One contender calls heads or tails. The winner chooses FOR or AGAINST, while the loser takes the opposite stance and opens the debate.
3. Chef, Mr. Mackey, and Wendy independently assess the transcript.
4. Terrance and Phillip synthesize the judges' conclusions into the final announcement.

The character roster has more than 25 scoped persona prompts, with distinct system prompts for combatant, moderator, judge, and announcer. A completed debate is saved in session state and can be re-rendered without another model request.

### Cost model and telemetry

Each debate uses `5 + (2 x rounds)` provider calls: one topic, two arguments per round, three judges, and one announcer. Before a secured run starts, the app checks that the whole debate fits the remaining quota.

The sidebar shows OpenTelemetry-backed information for every model call, including agent, role, latency, status, and token counts, using an in-memory exporter.

## Quick start

From this folder:

```powershell
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Add your API key and strong access codes to the copy.
streamlit run app.py
```

## Requirements

- A Gemini API key, or a Groq API key when `gemini = false`.

## Configuration

Set these in `.streamlit/secrets.toml`. Keep the real file local or in your deployment's protected secret store.

```toml
secured = true # false bypasses the password gate and session usage limit
gemini = true  # false selects GPT-OSS 120B through Groq
```

Both default to `true` when omitted. Use TOML booleans, not quoted strings. Gemini mode uses `gemini-3.1-flash-lite`; Groq mode uses `openai/gpt-oss-120b`.

When `secured = true`, the access-code screen comes before client and telemetry initialization. The `owner` code is unlimited; other codes use `limits.max_billable_operations_per_session` (default: 20). The app reserves one quota unit per model call and blocks overlapping calls. When `secured = false`, the password gate, usage counter, quota, and Lock app control are disabled, while overlapping-call protection stays on.

The quota is intentionally session-scoped for a private demo: **Lock app** or a new browser session resets it. It is not a replacement for user accounts, persistent auditing, revocation, rate limiting, or provider-side spend controls.

## Usage

1. In the sidebar, set the temperature, the number of rounds (1 to 5; default 2), and the roster (Children or Adults).
2. Pick two contenders.
3. Press **Generate Topic & Start Debate**.

## Tests

The unit tests cover access and quota behavior:

```powershell
python -m unittest tests.test_security
```

## Layout

```text
app.py                  debate orchestration, provider calls, and live telemetry UI
security.py             access gate, capacity checks, and session controls
tests/test_security.py  access and quota tests
images/                 character portraits
.streamlit/             local secrets and the tracked safe template
SPEC.md                 requirements
ENGINEERING_LOG.md      decisions and changes
```

## Skills and technologies demonstrated

- Multi-agent role separation and transcript handoffs
- Deterministic call budgeting for a variable-length workflow
- Session-safe rendering that avoids duplicate inference
- In-app OpenTelemetry visibility for agent calls

## Attribution

Released under the MIT License; see [license](license).
