from pathlib import Path
import os
import sys

from google import genai
from google.genai import errors, types
from pydantic import BaseModel

LLM_MODEL = "gemini-3.1-flash-lite"
TTS_MODEL = "gemini-3.8-flash-lite-tts"
VOICES = {
    "preacher": "Charon",
    "male_congregation": "Puck",
    "female_congregation": "Kore",
}


class SeedProbe(BaseModel):
    mood: str
    starting_heat: int


class MovementProbe(BaseModel):
    vocal_direction: str
    spoken_text: str


def select_organ_cue(cue: str) -> str:
    """Select an organ accompaniment cue from the catalog."""
    return cue


def load_api_key(env_path: Path) -> str:
    if value := os.environ.get("GEMINI_API_KEY", "").strip():
        return value
    if not env_path.is_file():
        raise RuntimeError("GEMINI_API_KEY missing from environment and .env")
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        cleaned = val.strip().strip('"').strip("'")
        if key.strip() == "GEMINI_API_KEY" and cleaned:
            return cleaned
    raise RuntimeError("GEMINI_API_KEY missing from environment and .env")


def check_structured_output(client: genai.Client) -> None:
    response = client.models.generate_content(
        model=LLM_MODEL,
        contents="Return mood='expectant' and starting_heat=5.",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=SeedProbe,
        ),
    )
    parsed = SeedProbe.model_validate_json(response.text)
    total_tokens = response.usage_metadata.total_token_count or 0
    assert total_tokens > 0, "LLM structured output returned 0 total tokens"
    print(f"STRUCTURED_OK model={LLM_MODEL} parsed={parsed.model_dump()} total_tokens={total_tokens}")


def check_tool_calling(client: genai.Client) -> None:
    response = client.models.generate_content(
        model=LLM_MODEL,
        contents="Call select_organ_cue with cue='solemn_bed'.",
        config=types.GenerateContentConfig(
            tools=[select_organ_cue],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        ),
    )
    calls = response.function_calls or []
    matching = [c for c in calls if c.name == "select_organ_cue" and c.args.get("cue")]
    assert matching, f"Expected select_organ_cue call, got: {calls}"
    total_tokens = response.usage_metadata.total_token_count or 0
    assert total_tokens > 0, "LLM tool calling returned 0 total tokens"
    print(f"TOOL_OK name={matching[0].name} args={matching[0].args} total_tokens={total_tokens}")


def check_combined_tools_and_schema(client: genai.Client) -> bool:
    try:
        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=(
                "Call select_organ_cue with cue='solemn_bed' and also return JSON "
                "with vocal_direction and spoken_text."
            ),
            config=types.GenerateContentConfig(
                tools=[select_organ_cue],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
                response_mime_type="application/json",
                response_schema=MovementProbe,
            ),
        )
        print(
            f"COMBINED_OK calls={[(c.name, c.args) for c in (response.function_calls or [])]} "
            f"text={response.text!r}"
        )
        return True
    except Exception as exc:
        print(f"COMBINED_UNSUPPORTED: {exc}")
        return False


def _extract_audio_part(response: types.GenerateContentResponse) -> tuple[bytes, str]:
    for candidate in response.candidates or []:
        for part in candidate.content.parts or []:
            if part.inline_data and part.inline_data.data:
                return part.inline_data.data, (part.inline_data.mime_type or "")
    raise RuntimeError("TTS response contained no inline_data audio bytes")


def _extract_audio_tokens(usage: types.GenerateContentResponseUsageMetadata | None) -> int:
    if not usage:
        return 0
    for detail in usage.candidates_tokens_details or []:
        if str(detail.modality).endswith("AUDIO"):
            return detail.token_count or 0
    return usage.candidates_token_count or 0


def check_tts_voices(client: genai.Client) -> bool:
    all_wav = True
    for role, voice in VOICES.items():
        response = client.models.generate_content(
            model=TTS_MODEL,
            contents="Amen, walk by faith.",
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice)
                    )
                ),
            ),
        )
        audio_bytes, mime_type = _extract_audio_part(response)
        is_wav = audio_bytes[:4] == b"RIFF" and audio_bytes[8:12] == b"WAVE"
        usage = response.usage_metadata
        audio_tokens = _extract_audio_tokens(usage)
        assert len(audio_bytes) > 0, f"Empty audio for {role}/{voice}"
        assert audio_tokens > 0, f"Zero audio tokens for {role}/{voice}: {usage}"
        if not is_wav:
            all_wav = False
        print(
            f"TTS_OK role={role} voice={voice} mime={mime_type} bytes={len(audio_bytes)} "
            f"is_wav={is_wav} audio_tokens={audio_tokens} "
            f"candidates_tokens={usage.candidates_token_count if usage else None} "
            f"details={usage.candidates_tokens_details if usage else None} "
            f"total_tokens={usage.total_token_count if usage else None}"
        )
    return all_wav


def list_matching_models(client: genai.Client) -> None:
    print("MATCHING_MODELS:")
    for model in client.models.list():
        name = model.name or ""
        if "flash" in name.lower() or "tts" in name.lower():
            print(f"  {name} (actions={model.supported_actions})")


def main() -> int:
    api_key = load_api_key(Path(".env"))
    client = genai.Client(api_key=api_key)
    try:
        check_structured_output(client)
        check_tool_calling(client)
        check_combined_tools_and_schema(client)
        check_tts_voices(client)
    except errors.APIError as exc:
        print(f"API_ERROR: {exc}", file=sys.stderr)
        list_matching_models(client)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
