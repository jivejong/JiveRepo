"""Gemini native TTS integration (gemini-3.8-flash-lite-tts) with audio token accounting."""

import asyncio
import base64
import io
import os
import wave

from dotenv import load_dotenv
from google import genai
from google.genai import types

TTS_MODEL_ID = "gemini-3.8-flash-lite-tts"

ROLE_VOICE_CONFIG: dict[str, tuple[str, str]] = {
    "East Coast": ("GEMINI_VOICE_EAST", "Sadachbia"),
    "West Coast": ("GEMINI_VOICE_WEST", "Zubenelgenubi"),
    "Security": ("GEMINI_VOICE_SECURITY", "Orus"),
    "Judges": ("GEMINI_VOICE_JUDGES", "Charon"),
    "Moderator": ("GEMINI_VOICE_MODERATOR", "Autonoe"),
}

_tts_client: genai.Client | None = None


def _get_tts_client() -> genai.Client:
    global _tts_client
    if _tts_client is None:
        load_dotenv()
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set.")
        _tts_client = genai.Client(api_key=api_key)
    return _tts_client


def _ensure_wav(raw_bytes: bytes, mime_type: str) -> bytes:
    """Wrap raw PCM L16 bytes in a WAV container if needed; pass WAV through as-is."""
    if "wav" in mime_type.lower() or raw_bytes[:4] == b"RIFF":
        return raw_bytes
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(raw_bytes)
    return buf.getvalue()


async def synthesize_speech(
    speaker: str, text: str
) -> tuple[str | None, int, str | None]:
    """Synthesize WAV audio via Gemini TTS; returns (audio_b64, audio_tokens, error)."""
    try:
        client = _get_tts_client()
    except Exception as exc:
        return None, 0, f"TTS unavailable for {speaker}: {exc}"

    env_key, default_voice = ROLE_VOICE_CONFIG.get(
        speaker, ("GEMINI_VOICE_MODERATOR", "Autonoe")
    )
    voice_name = os.environ.get(env_key, "").strip() or default_voice
    config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name)
            )
        ),
    )

    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model=TTS_MODEL_ID,
            contents=text,
            config=config,
        )
        candidates = getattr(response, "candidates", None) or []
        parts = (
            getattr(candidates[0].content, "parts", None)
            if candidates and getattr(candidates[0], "content", None)
            else None
        ) or []
        inline = getattr(parts[0], "inline_data", None) if parts else None
        raw_data = getattr(inline, "data", None) if inline else None
        if not raw_data:
            return None, 0, f"TTS returned no audio for {speaker}."
        if isinstance(raw_data, str):
            raw_bytes = base64.b64decode(raw_data)
        else:
            raw_bytes = bytes(raw_data)
        mime_type = str(getattr(inline, "mime_type", "") or "audio/wav")
        wav_bytes = _ensure_wav(raw_bytes, mime_type)
        audio_b64 = base64.b64encode(wav_bytes).decode("ascii")
        usage = getattr(response, "usage_metadata", None)
        audio_tokens = int(getattr(usage, "candidates_token_count", 0) or 0) or len(text)
        return audio_b64, audio_tokens, None
    except Exception as exc:
        return None, 0, f"TTS failed for {speaker}: {exc}"
