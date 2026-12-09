# 📉 CringeMaxxing

**Peer-reviewed Gen-Z brainrot engineered to tank your aura in front of your kids.**

CringeMaxxing is a single-page multi-agent AI app built with **Streamlit**, **Gemini 3.1 Flash-Lite**, and **Gemini 3.8 Flash TTS**. A parent enters a normal everyday phrase (e.g., _"Clean your room before dinner"_), and two clashing Gen-Z AI personas translate it and argue live in a writers' room. The app can synthesize their argument into a 2-speaker audio clip, then merges their worst instincts into one maximally embarrassing Dad Script with a client-side "Hear Dad Say It" voice button.

---

## ✨ Features

- **Live Multi-Agent Debate:** Two distinct personas—**Kyle (Brainrot Maximalist)** and **Chloe (Aesthetic Snob)**—stream their takes and rebuttals in real time via `gemini-3.1-flash-lite`.
- **Multi-Speaker Writers' Room Audio (Gemini 3.8 Flash TTS):** Toggleable 2-speaker audio synthesis that renders Kyle (`Fenrir`) and Chloe (`Kore`) arguing in a single API call with per-turn style cues.
- **Hybrid Zero-Cost "Hear Dad Say It" TTS:** Client-side Web Speech API integration reads the final Dad Script aloud in a stiff, slightly slowed-down cadence at zero API cost—creating an intentional contrast against the expressive Gemini consultant voices.
- **Dynamic Cringe Intensity:** A 1–5 slider adjusts both system-prompt directives and sampling temperature (`0.7` to `1.1`).
- **Structured JSON Output:** Final output is schema-enforced via Pydantic (`DadScript`), returning a final phrase, an Aura Loss score, stage-direction delivery notes, and a Dad's Slang Glossary.
- **Under-the-Hood Telemetry:** Built-in observability drawer tracking per-step model ID, latency, and input/output token counts across both text and audio stages.

---

## 🏗️ Pipeline Architecture

1. **Initial Takes (`gemini-3.1-flash-lite`):** Kyle and Chloe independently translate the user's input phrase while logging structured dialogue turns.
2. **Bounded Argument (1–2 Rounds):** Each agent reads the live transcript, roasts the other's slang choices, and pitches a tweak.
3. **Writers' Room Audio (Optional — `gemini-3.8-flash-tts`):** Sends all collected dialogue turns in a single multi-speaker request with per-turn `speech_metadata` (`speaker` + `style`) and renders the returned WAV via `st.audio()`.
4. **Forced Consensus (Structured Output):** A synthesizer call combines the clashing suggestions into a single `DadScript` JSON payload, paired with the browser-native "Hear Dad Say It" button.

---

## 🚀 Quickstart

### 1. Clone & Install

```bash
git clone [https://github.com/](https://github.com/)<your-username>/cringemaxxing.git
cd cringemaxxing
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

_(Requires `google-genai>=2.33.0` for Gemini 3.8 TTS support.)_

### 2. Set Your API Key

```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

_(You can also paste the key directly into the app's sidebar at runtime.)_

### 3. Run Locally

```bash
streamlit run app.py
```

---

## ☁️ Deploying to Streamlit Community Cloud

1. Push `app.py` and `requirements.txt` to a GitHub repository.
2. Create a new app in [Streamlit Community Cloud](https://share.streamlit.io/) pointing to `app.py`.
3. In **App Settings → Secrets**, add:
   ```toml
   GEMINI_API_KEY = "your-gemini-api-key"
   ```
   `app.py` checks `os.getenv("GEMINI_API_KEY")` first and falls back to `st.secrets`.

---

## 📂 Project Structure

```text
cringemaxxing/
├── app.py               # Single-page Streamlit app, agent loop, Gemini TTS, & Web Speech UI
├── requirements.txt     # Python dependencies (including google-genai>=2.33.0)
├── README.md            # Project overview & setup instructions
└── ENGINEERING_LOG.md   # Architecture decisions, hybrid audio trade-offs, & roadmap
```
