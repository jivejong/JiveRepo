# The Bundy Approval Desk

A Streamlit, voice-driven state-machine demo styled as a *Married... with Children* household. You record an idea, choose Peg or Al Bundy as the household responder, and follow an escalating response route based on an LLM score. Record your bright idea and find out how much trouble it gets you into.

What it shows: speech in and speech out around an explicit workflow, with OpenTelemetry instrumentation on the model and voice steps.

## Design and architecture

### Flow

```text
choose responder -> record idea -> review transcript -> evaluate
                                              |-> 1-2: safe
                                              |-> 3-7: friend -> spouse warning -> rage -> exile
                                              `-> 8-10: friend -> rage -> exile
```

At each intervention stage you can abort or escalate. The final exile branch plays a countdown and resets the session. The score means marital risk for Peg and household compatibility for Al. When Peg is the responder, Jefferson warns Al; when Al is the responder, Marcy warns Peg.

### Components

| Component | Responsibility |
| --- | --- |
| Ear Agent | Sends the WAV microphone recording to the provider for transcription. |
| Logic Engine | Scores the reviewed idea from 1 to 10 and selects the route. |
| Spouse and Friend agents | Generate the warnings and interventions. |
| Voice Synthesizer | Produces role-specific Microsoft Neural voice audio with `edge-tts`. |
| Telemetry | Emits OpenTelemetry traces and metrics for model, TTS, and workflow stages. |

Gemini mode uses `gemini-3.1-flash-lite` for transcription and text generation. Groq mode uses `whisper-large-v3-turbo` for transcription (GPT-OSS 120B is text-only) and `openai/gpt-oss-120b` for scoring and character responses. Streamlit session state holds the workflow stage, generated text, audio, tokens, and the sidebar orchestration trace.

### Observability

`telemetry.py` uses OpenTelemetry GenAI-style spans and metrics. With no exporter settings, it writes telemetry to the console; standard OTLP exporter environment variables send it to a compatible collector.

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
- A microphone.
- Network access for speech synthesis, which uses Microsoft's online neural voice service.

## Configuration

Set these in `.streamlit/secrets.toml`. `GEMINI_API_KEY` can also come from the environment. Keep real credentials only in local or deployed Streamlit Secrets, and never commit them.

```toml
secured = true # false bypasses the password gate and session usage limit
gemini = true  # false selects Groq Whisper and GPT-OSS 120B
```

Both default to `true` when omitted. Use TOML booleans, not quoted strings.

When `secured = true`, the app checks its password-only demo gate before a model request can run. The `owner` code is unlimited; other codes use `limits.max_llm_calls_per_session` (default: 20). Transcription and each provider-generated score or response consume a call; TTS does not. The sidebar shows access status and usage. When `secured = false`, the password gate, usage counter, quota, and Lock app control are disabled.

This is lightweight demo protection, not account management or persistent rate limiting.

## Usage

1. Choose **Talk to Peg** or **Talk to Al**.
2. Record your idea, press **Transcribe**, and edit the text if the transcription got it wrong.
3. Press **Submit for Evaluation**, then follow the route: back down, or carry on.

## Layout

```text
app.py                  workflow, provider calls, and audio interaction
security.py             access gate and quota controls
telemetry.py            OpenTelemetry setup and instrumentation helpers
images/                 character and set images
.streamlit/             local secrets and the tracked safe template
SPEC.md                 requirements
ENGINEERING_LOG.md      decisions and changes
```

## Skills and technologies demonstrated

- Explicit state transitions and escalation routing
- Audio transcription, human review of the transcript, and neural TTS
- Persona-aware output and voice assignment
- Session-scoped memory and a visible orchestration log
- OpenTelemetry instrumentation across agentic operations

## Attribution

Released under the MIT License; see [license](license).
