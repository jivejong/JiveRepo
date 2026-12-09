import base64
import json
import os
import time
import streamlit as st
import streamlit.components.v1 as components
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# Use "gemini-3.1-flash-lite-preview" if your endpoint requires the preview tag
MODEL_ID = "gemini-3.1-flash-lite"
TTS_MODEL_ID = "gemini-3.8-flash-tts"  # or "gemini-3.8-flash-lite-tts" for lower latency


# --- Structured Output Schema ---
class GlossaryItem(BaseModel):
    term: str = Field(description="The slang term used in the final phrase.")
    dad_translation: str = Field(description="Plain-English explanation for a confused dad.")


class DadScript(BaseModel):
    final_phrase: str = Field(description="The ultimate, maximally cringe final phrase for the dad to say.")
    cringe_score: int = Field(description="Aura loss / cringe rating from 1 to 10.")
    delivery_notes: str = Field(description="Stage directions on tone, eye contact, and mispronunciations.")
    glossary: list[GlossaryItem] = Field(description="Definitions of the slang used.")


# --- Persona Prompts ---
CRINGE_LEVELS = {
    1: "Mildly awkward. Sounds like a dad who read one article about Gen Z.",
    2: "Noticeably forced. Mixing eras of slang slightly wrong.",
    3: "Solidly painful. High chance of an audible teenager groan.",
    4: "Severe secondhand embarrassment. Aggressively over-stuffed with internet slang.",
    5: "Full disownment speedrun. Completely unhinged, grammatically broken brainrot mashup.",
}

AGENT_A_BASE = """You are 'Kyle (Brainrot Maximalist)', a chronically online TikTok/Twitch Gen-Z slang consultant.
You LOVE chaotic, absurd meme slang (cooked, aura, glazing, locked in, sigma, skibidi, fanum tax, Ohio, NPC, crash out).
You think subtle slang is boring and want maximum shock value.
Keep every response punchy (2-3 sentences max). Stay in character. Do not include stage directions or speaker labels."""

AGENT_B_BASE = """You are 'Chloe (Aesthetic Snob)', a chronically online Stan-Twitter/TikTok pop-culture consultant.
You care deeply about cadence, irony, and 'correct' slang usage (it's giving, ate, delulu, coded, serve, lowkey, no cap, rent-free, main character).
You actively roast Kyle for sounding like a 12-year-old iPad kid.
Keep every response punchy (2-3 sentences max). Stay in character. Do not include stage directions or speaker labels."""

JUDGE_PROMPT = """You are the CringeMaxxing Synthesizer.
Read the original dad phrase and the argument between Kyle and Chloe.
Combine the absolute worst, most clashing suggestions from BOTH of them into ONE final phrase that will cause maximum embarrassment when spoken aloud by a middle-aged dad.
Return the result strictly matching the requested JSON schema."""


# --- Helpers ---
def get_api_key() -> str:
    """Reads GEMINI_API_KEY from environment variables, falling back to Streamlit secrets."""
    env_key = os.getenv("GEMINI_API_KEY", "")
    if env_key:
        return env_key
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return ""


def stream_agent_turn(
    client,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    telemetry_log: list,
    step_name: str,
):
    """Generator for st.write_stream that also logs latency and token usage."""
    start = time.perf_counter()
    usage = None

    response_stream = client.models.generate_content_stream(
        model=MODEL_ID,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
        ),
    )

    for chunk in response_stream:
        if chunk.usage_metadata:
            usage = chunk.usage_metadata
        if chunk.text:
            yield chunk.text

    elapsed = time.perf_counter() - start
    telemetry_log.append({
        "Step": step_name,
        "Model": MODEL_ID,
        "Latency (s)": round(elapsed, 2),
        "Input Tokens": getattr(usage, "prompt_token_count", 0) if usage else 0,
        "Output Tokens": getattr(usage, "candidates_token_count", 0) if usage else 0,
    })


def generate_debate_audio(api_key: str, dialogue_turns: list[dict], telemetry_log: list) -> bytes:
    """Synthesizes the full 2-speaker Kyle vs. Chloe argument in one Gemini 3.8 TTS call."""
    start = time.perf_counter()

    # Gemini 3.8 TTS speech_metadata features require v1beta
    tts_client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

    contents = [
        {
            "role": "user",
            "parts": [
                {
                    "text": turn["text"],
                    "speech_metadata": {
                        "speaker": turn["speaker"],
                        "style": turn["style"],
                    },
                }
                for turn in dialogue_turns
            ],
        }
    ]

    response = tts_client.models.generate_content(
        model=TTS_MODEL_ID,
        contents=contents,
        config={
            "response_modalities": ["AUDIO"],
            "speech_config": {
                "multi_speaker_voice_config": {
                    "speaker_voice_configs": [
                        {
                            "speaker": "Kyle",
                            "voice_config": {
                                "prebuilt_voice_config": {"voice_name": "Fenrir"}
                            },
                        },
                        {
                            "speaker": "Chloe",
                            "voice_config": {
                                "prebuilt_voice_config": {"voice_name": "Kore"}
                            },
                        },
                    ]
                }
            },
        },
    )

    elapsed = time.perf_counter() - start
    usage = response.usage_metadata
    telemetry_log.append({
        "Step": "Writers' Room Audio (Multi-Speaker TTS)",
        "Model": TTS_MODEL_ID,
        "Latency (s)": round(elapsed, 2),
        "Input Tokens": getattr(usage, "prompt_token_count", 0) if usage else 0,
        "Output Tokens": getattr(usage, "candidates_token_count", 0) if usage else 0,
    })

    for part in response.candidates[0].content.parts:
        if part.inline_data and part.inline_data.data:
            data = part.inline_data.data
            return base64.b64decode(data) if isinstance(data, str) else data

    raise RuntimeError("No audio data returned by Gemini TTS.")


def render_dad_tts_button(phrase: str):
    """Renders a client-side Web Speech API button with zero API cost."""
    safe_phrase = json.dumps(phrase)

    tts_html = f"""
    <div style="display: flex; align-items: center; gap: 10px; font-family: sans-serif; margin: 4px 0;">
        <button id="dad-speak-btn" style="
            background-color: #FF4B4B;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 10px 18px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            transition: opacity 0.15s ease;
        ">
            🔊 Hear Dad Say It
        </button>
        <button id="dad-stop-btn" style="
            background-color: transparent;
            color: #808495;
            border: 1px solid #808495;
            border-radius: 8px;
            padding: 10px 14px;
            font-size: 14px;
            cursor: pointer;
            display: none;
        ">
            ⏹ Stop
        </button>
        <span id="dad-tts-status" style="font-size: 13px; color: #808495;"></span>
    </div>

    <script>
        const phrase = {safe_phrase};
        const speakBtn = document.getElementById("dad-speak-btn");
        const stopBtn = document.getElementById("dad-stop-btn");
        const statusEl = document.getElementById("dad-tts-status");

        if (!("speechSynthesis" in window)) {{
            speakBtn.disabled = true;
            speakBtn.style.opacity = "0.5";
            statusEl.textContent = "Speech synthesis isn't supported in this browser.";
        }}

        function pickDadVoice() {{
            const voices = window.speechSynthesis.getVoices();
            const preferredNames = ["Daniel", "Alex", "Fred", "David", "Mark", "Google US English"];
            for (const name of preferredNames) {{
                const match = voices.find(v => v.lang.startsWith("en") && v.name.includes(name));
                if (match) return match;
            }}
            return voices.find(v => v.lang.startsWith("en")) || null;
        }}

        if ("speechSynthesis" in window) {{
            window.speechSynthesis.onvoiceschanged = pickDadVoice;
        }}

        speakBtn.addEventListener("click", () => {{
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(phrase);

            const voice = pickDadVoice();
            if (voice) utterance.voice = voice;

            // Slightly slower and lower-pitched for stiff dad cadence
            utterance.rate = 0.90;
            utterance.pitch = 0.85;

            utterance.onstart = () => {{
                stopBtn.style.display = "inline-block";
                statusEl.textContent = "Delivering maximum cringe...";
            }};
            utterance.onend = () => {{
                stopBtn.style.display = "none";
                statusEl.textContent = "";
            }};
            utterance.onerror = () => {{
                stopBtn.style.display = "none";
                statusEl.textContent = "Playback interrupted.";
            }};

            window.speechSynthesis.speak(utterance);
        }});

        stopBtn.addEventListener("click", () => {{
            window.speechSynthesis.cancel();
            stopBtn.style.display = "none";
            statusEl.textContent = "";
        }});
    </script>
    """
    components.html(tts_html, height=56)


# --- Streamlit UI ---
st.set_page_config(page_title="CringeMaxxing", page_icon="📉", layout="centered")
st.title("📉 CringeMaxxing")
st.caption("Peer-reviewed Gen-Z brainrot engineered to tank your aura in front of your kids.")

with st.sidebar:
    st.header("Settings")
    cringe_level = st.slider("Maxxing Intensity", min_value=1, max_value=5, value=4)
    st.caption(f"**Level {cringe_level}:** {CRINGE_LEVELS[cringe_level]}")

    debate_rounds = st.slider("Argument Rounds", min_value=1, max_value=2, value=1)
    enable_debate_audio = st.toggle(
        "Enable Writers' Room Audio (Gemini TTS)",
        value=True,
        help="Synthesizes Kyle & Chloe's argument as a 2-speaker audio clip.",
    )
    show_telemetry = st.toggle("Show Under-the-Hood Metrics", value=True)

dad_phrase = st.text_input(
    "What do you want to say to your kids?",
    placeholder="e.g., Clean your room before dinner or no video games tonight.",
    max_chars=160,
)

run_btn = st.button("Initiate Aura Loss", type="primary", use_container_width=True)

if run_btn:
    api_key = get_api_key()
    if not api_key:
        st.error("Missing GEMINI_API_KEY. Set it as an environment variable or in .streamlit/secrets.toml.")
        st.stop()
    if not dad_phrase.strip():
        st.warning("Type a normal dad phrase first.")
        st.stop()

    client = genai.Client(api_key=api_key)
    temp = 0.6 + (cringe_level * 0.1)  # Scales from 0.7 to 1.1
    cringe_directive = f"\nTarget Cringe Level ({cringe_level}/5): {CRINGE_LEVELS[cringe_level]}"

    transcript = []
    dialogue_turns = []
    telemetry = []

    st.subheader("💬 The Writers' Room")

    # Stage 1: Initial Takes
    with st.chat_message("assistant", avatar="💀"):
        st.markdown("**Kyle (Brainrot Maximalist)**")
        a_take = st.write_stream(
            stream_agent_turn(
                client,
                AGENT_A_BASE + cringe_directive,
                f"Translate this dad phrase into peak slang: '{dad_phrase}'",
                temp,
                telemetry,
                "1. Kyle Initial Take",
            )
        )
        transcript.append(f"Kyle: {a_take}")
        dialogue_turns.append({
            "speaker": "Kyle",
            "style": "chaotic, excitable, fast-talking",
            "text": a_take,
        })

    with st.chat_message("assistant", avatar="💅"):
        st.markdown("**Chloe (Aesthetic Snob)**")
        b_take = st.write_stream(
            stream_agent_turn(
                client,
                AGENT_B_BASE + cringe_directive,
                f"Translate this dad phrase into better slang: '{dad_phrase}'. Ignore Kyle for now and give your own version.",
                temp,
                telemetry,
                "2. Chloe Initial Take",
            )
        )
        transcript.append(f"Chloe: {b_take}")
        dialogue_turns.append({
            "speaker": "Chloe",
            "style": "sarcastic, unimpressed, dry",
            "text": b_take,
        })

    # Stage 2: The Argument
    for r in range(1, debate_rounds + 1):
        with st.chat_message("assistant", avatar="💀"):
            st.markdown("**Kyle (Brainrot Maximalist)**")
            a_rebuttal = st.write_stream(
                stream_agent_turn(
                    client,
                    AGENT_A_BASE + cringe_directive,
                    f"Original dad phrase: '{dad_phrase}'\n\nDebate so far:\n" + "\n".join(transcript)
                    + "\n\nRoast Chloe's slang choice and pitch an even more unhinged tweak.",
                    temp,
                    telemetry,
                    f"Round {r} - Kyle Rebuttal",
                )
            )
            transcript.append(f"Kyle: {a_rebuttal}")
            dialogue_turns.append({
                "speaker": "Kyle",
                "style": "defensive, loud, chaotic, fast-talking",
                "text": a_rebuttal,
            })

        with st.chat_message("assistant", avatar="💅"):
            st.markdown("**Chloe (Aesthetic Snob)**")
            b_rebuttal = st.write_stream(
                stream_agent_turn(
                    client,
                    AGENT_B_BASE + cringe_directive,
                    f"Original dad phrase: '{dad_phrase}'\n\nDebate so far:\n" + "\n".join(transcript)
                    + "\n\nRoast Kyle's iPad-kid energy and counter with a sharper, cringier mashup.",
                    temp,
                    telemetry,
                    f"Round {r} - Chloe Rebuttal",
                )
            )
            transcript.append(f"Chloe: {b_rebuttal}")
            dialogue_turns.append({
                "speaker": "Chloe",
                "style": "exasperated, mocking, deadpan",
                "text": b_rebuttal,
            })

    # Optional Stage 2.5: Multi-Speaker Writers' Room Audio
    if enable_debate_audio:
        with st.spinner("Recording Kyle & Chloe in the booth..."):
            try:
                debate_wav = generate_debate_audio(api_key, dialogue_turns, telemetry)
                st.markdown("**🎧 Listen to the Writers' Room Argument**")
                st.audio(debate_wav, format="audio/wav")
            except Exception as exc:
                st.warning(f"Could not generate Writers' Room audio: {exc}")

    # Stage 3: Forced Consensus (Structured Output)
    st.divider()
    with st.spinner("Synthesizing final CringeMaxxed script..."):
        start = time.perf_counter()
        final_resp = client.models.generate_content(
            model=MODEL_ID,
            contents=(
                f"Original dad phrase: '{dad_phrase}'\n"
                f"Target Cringe Level: {cringe_level}/5 ({CRINGE_LEVELS[cringe_level]})\n\n"
                f"Agent Debate:\n" + "\n".join(transcript)
            ),
            config=types.GenerateContentConfig(
                system_instruction=JUDGE_PROMPT,
                response_mime_type="application/json",
                response_schema=DadScript,
                temperature=0.7,
            ),
        )
        elapsed = time.perf_counter() - start
        usage = final_resp.usage_metadata
        telemetry.append({
            "Step": "Final Synthesis (Structured JSON)",
            "Model": MODEL_ID,
            "Latency (s)": round(elapsed, 2),
            "Input Tokens": getattr(usage, "prompt_token_count", 0) if usage else 0,
            "Output Tokens": getattr(usage, "candidates_token_count", 0) if usage else 0,
        })
        script = DadScript.model_validate_json(final_resp.text)

    # Render Final Dad Card
    st.subheader("🎤 Your CringeMaxxed Script")
    st.info(f"### \"{script.final_phrase}\"")
    render_dad_tts_button(script.final_phrase)

    col1, col2 = st.columns([1, 3])
    with col1:
        st.metric("Aura Loss", f"-{script.cringe_score} / 10")
    with col2:
        st.markdown(f"**🎬 Delivery Notes:** {script.delivery_notes}")

    with st.expander("📖 Dad's Slang Glossary (So you know what you're saying)"):
        for item in script.glossary:
            st.markdown(f"- **{item.term}:** {item.dad_translation}")

    # Optional Observability Drawer
    if show_telemetry:
        with st.expander("🛠️ Under the Hood (Latency & Token Telemetry)"):
            st.dataframe(telemetry, use_container_width=True, hide_index=True)
            total_latency = sum(t["Latency (s)"] for t in telemetry)
            total_tokens = sum(t["Input Tokens"] + t["Output Tokens"] for t in telemetry)
            st.caption(
                f"Text: `{MODEL_ID}` | Audio: `{TTS_MODEL_ID}` | "
                f"Total Pipeline Time: **{total_latency:.2f}s** | Total Tokens: **{total_tokens}**"
            )