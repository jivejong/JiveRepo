# 📉 CringeMaxxing

**Gen-Z brainrot engineered to tank your aura in front of your kids.**

A single-page multi-agent Streamlit app. A parent enters an everyday phrase, such as "Clean your room before dinner", and two clashing Gen-Z personas translate it and argue in a writers' room. Their worst instincts are then merged into one Dad Script.

What it shows: a bounded agent debate, two kinds of text-to-speech, schema-enforced output, and token and latency figures for each step.

## Design and architecture

1. **Initial takes:** Kyle (Brainrot Maximalist) and Chloe (Aesthetic Snob) each translate the phrase, streamed live from `gemini-3.1-flash-lite`.
2. **Bounded argument:** for one or two rounds, each reads the transcript, roasts the other's slang, and pitches a tweak.
3. **Writers' room audio (optional):** `gemini-3.8-flash-tts` voices the whole argument in one two-speaker request (`Fenrir` and `Kore`) with per-turn style cues.
4. **Forced consensus:** one final call returns a Pydantic-validated `DadScript`: the phrase, an Aura Loss score from 1 to 10, delivery notes, and a slang glossary.

The **Hear Dad Say It** button uses the browser's Web Speech API, so it costs nothing and sounds suitably stiff next to the Gemini voices. If audio generation fails, you still get the script.

## Quick start

From this folder:

```powershell
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Add your API key to the copy.
streamlit run app.py
```

## Requirements

- A Gemini API key.
- `google-genai` 2.33.0 or later for the TTS features; the requirements file asks for it.

## Configuration

`GEMINI_API_KEY` comes from the environment first, then `.streamlit/secrets.toml`. The app has no key field, so the key stays on the server. Never commit the secrets file.

## Usage

1. In the sidebar, set **Maxxing Intensity** (1 to 5; default 4), **Argument Rounds** (1 or 2; default 1), and whether to generate audio. Intensity changes both the prompts and the sampling temperature (0.7 to 1.1).
2. Type what you want to say to your kids.
3. Press **Initiate Aura Loss**.

**Show Under-the-Hood Metrics** lists model, latency, and token counts per step, text and audio included.

## Layout

```text
app.py              Streamlit app, agent loop, Gemini TTS, and Web Speech button
requirements.txt    Python dependencies
.streamlit/         local secrets and the tracked safe template
SPEC.md             requirements
ENGINEERING_LOG.md  design decisions, audio trade-offs, and roadmap
```

## Skills and technologies demonstrated

- Persona design with deliberate friction between agents
- A bounded two-round debate instead of an open-ended loop
- Multi-speaker TTS alongside free client-side speech
- Structured output with Pydantic
- Per-step telemetry across text and audio

## Notes

- There is no access gate or rate limit. Add one before hosting the app publicly with your own key.
- To deploy on Streamlit Community Cloud, point it at `app.py` and add `GEMINI_API_KEY` under **App Settings -> Secrets**.

## Attribution

Released under the MIT License; see [license](license).
