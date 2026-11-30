"""ElevenLabs REST TTS integration with character credit accounting."""

import base64
import os

import httpx
from dotenv import load_dotenv

ELEVENLABS_BASE_URL = "https://api.elevenlabs.io/v1/text-to-speech"
TTS_MODEL_ID = "eleven_multilingual_v2"
TTS_TIMEOUT_SECONDS = 20.0

ROLE_VOICE_CONFIG: dict[str, tuple[str, str]] = {
    "East Coast": ("ELEVENLABS_VOICE_EAST", "pNInz6obpgDQGcFmaJgB"),
    "West Coast": ("ELEVENLABS_VOICE_WEST", "TxGEqnHWrfWFTfGW9XjX"),
    "Security": ("ELEVENLABS_VOICE_SECURITY", "VR6AewLTigWG4xSOukaG"),
    "Judges": ("ELEVENLABS_VOICE_JUDGES", "ErXwobaYiN019PkySvjV"),
    "Moderator": ("ELEVENLABS_VOICE_MODERATOR", "EXAVITQu4vr4xnSDxMaL"),
}


def resolve_voice_id(speaker: str) -> str:
    """Return configured ElevenLabs voice ID for a speaker role."""
    env_key, default_id = ROLE_VOICE_CONFIG.get(
        speaker, ("ELEVENLABS_VOICE_MODERATOR", "EXAVITQu4vr4xnSDxMaL")
    )
    return os.environ.get(env_key, "").strip() or default_id


async def synthesize_speech(
    speaker: str, text: str
) -> tuple[str | None, int, str | None]:
    """Synthesize MP3 via ElevenLabs REST API; returns (audio_b64, credits, error)."""
    load_dotenv()
    api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        return None, 0, f"TTS unavailable for {speaker}: ELEVENLABS_API_KEY is not set."

    voice_id = resolve_voice_id(speaker)
    url = f"{ELEVENLABS_BASE_URL}/{voice_id}"
    headers = {"xi-api-key": api_key, "Accept": "audio/mpeg"}
    payload = {"text": text, "model_id": TTS_MODEL_ID}

    try:
        async with httpx.AsyncClient(timeout=TTS_TIMEOUT_SECONDS) as client:
            res = await client.post(url, headers=headers, json=payload)
        if res.status_code != 200:
            return None, 0, f"TTS failed for {speaker} (HTTP {res.status_code})."
        audio_b64 = base64.b64encode(res.content).decode("ascii")
        return audio_b64, len(text), None
    except httpx.HTTPError as exc:
        return None, 0, f"TTS network error for {speaker}: {exc}"
