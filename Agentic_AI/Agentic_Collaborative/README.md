# TMNT Agentic Poet

A compound, multimodal Streamlit workflow that turns an uploaded or camera-captured image into a short narrated performance. The TMNT framing makes the handoffs memorable, while each step owns a focused transformation. Your photo of lunch gets a poem, a critic, and background music.

What it shows: a chain of specialised steps from image to audio, with a quality check that can send work back and local checks that avoid paying for a model call.

## Design and architecture

### Agent pipeline

```text
Image -> Donatello: scene JSON -> Michelangelo: four-line poem
                                      ^
                                      | Leonardo rejects it (up to two rewrites)
                                      v
                  Raphael: mood -> Master Splinter: narration + local music
```

| Agent | Output |
| --- | --- |
| Donatello, Visionary | Structured image description, entities, and setting |
| Michelangelo, Bard | A four-line scene-based poem |
| Leonardo, Moderator | Relevance approval: looks for the entities as whole words locally, then uses semantic review only when needed |
| Raphael, Sentiment | One of `MELANCHOLY`, `WHIMSICAL`, `EPIC`, or `EERIE` |
| Master Splinter | `edge-tts` narration plus a matching local MP3 when available |

In Gemini mode, `gemini-3.1-flash-lite` handles image understanding and the text steps. In Groq mode, `qwen/qwen3.8-27b` handles image extraction (GPT-OSS 120B is text-only) and `openai/gpt-oss-120b` handles every later text step. The image is downscaled before the vision request, and inference starts only when you press the button.

If narration fails, you keep the scene, poem, and mood, with a warning and the music if a track exists.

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
- Network access for narration, which uses Edge TTS.

## Configuration

Set these in `.streamlit/secrets.toml`. The Gemini key can be named `GENAI_API_KEY` or `GEMINI_API_KEY`. Never commit that file.

```toml
secured = true # false bypasses the password gate and session usage limit
gemini = true  # false selects the Groq-backed pipeline
```

Both default to `true` when omitted. Use TOML booleans, not quoted strings.

When `secured = true`, the private-demo gate runs before the provider client is initialized. The `owner` code is unlimited; other codes use `limits.max_llm_calls_per_session` (default: 20). Vision, poem, semantic moderation when needed, and mood classification consume quota. Local music lookup and Edge TTS do not. When `secured = false`, the password gate, usage counter, quota, and End session control are disabled.

Results stay in session state during ordinary reruns to avoid repeating inference. The session quota is a demo safeguard, not a substitute for user authentication or provider-side spending limits.

## Usage

1. Upload an image, or use a phone or webcam camera.
2. Press **CREATE LAIR PERFORMANCE**.
3. Play the narrated result, or press **START OVER**.

## Layout

```text
app.py                  Streamlit UI and compound agent pipeline
security.py             access gate and per-session quota helpers
audio_library/          mood-named MP3 files; narration works without a match
images/                 character portraits
.streamlit/             local secrets and the tracked safe template
SPEC.md                 requirements
ENGINEERING_LOG.md      decisions and changes
```

## Skills and technologies demonstrated

- Multimodal image-to-text-to-audio orchestration
- Explicit agent handoffs and closed-loop quality control
- Cost-aware local verification before a semantic model call
- Separate local-asset and remote-model responsibilities
- Graceful degradation when a voice service fails

## Attribution

Released under the MIT License; see [license](license).
