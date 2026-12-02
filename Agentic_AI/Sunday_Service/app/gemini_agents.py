import json
import os
from pathlib import Path
import re
import threading
import time

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.models import (
    ORGAN_CATALOG,
    ClosingMode,
    HiddenCongregationSeed,
    PreacherMovementRecord,
    ServiceOutcome,
    TurnScore,
    strip_stage_notes,
)

LLM_MODEL = "gemini-3.1-flash-lite"
TTS_MODEL = "gemini-3.8-flash-lite-tts"
TTS_VOICES = {
    "preacher": "Sadachbia",
    "male": "Charon",
    "female": "Vindemiatrix",
}
TTS_MIN_INTERVAL_SECONDS = 6.2
TTS_RETRY_FLOORS = (2.0, 6.5, 15.0, 30.0)
_TTS_LOCK = threading.Lock()
_next_tts_slot_at = 0.0
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
IMPLICIT_CUE_CATALOG = [
    "EYES_ROLLING",
    "CHECKING_WATCH",
    "ARMS_CROSSED",
    "FANNING_VIGOROUSLY",
    "NODDING_SLOWLY",
    "LEANING_FORWARD",
    "HANDS_RAISED",
    "ON_THEIR_FEET",
]


_CLOSING_NOTES: dict[ClosingMode, str] = {
    "final_movement": "FINAL MOVEMENT (7 of 7): bring the sermon to a natural, faithful close.",
    "benediction": (
        "CLOSING BENEDICTION (the sanctuary spirit has cooled): halt remaining movements "
        "and deliver one gracious 3 to 5 sentence closing benediction to conclude the service."
    ),
    "shout_climax": (
        "SHOUT CLIMAX (the sanctuary has erupted in praise): deliver one triumphant, "
        "celebratory 3 to 5 sentence climax movement over the Shout music to conclude the service."
    ),
}


class _PreacherOutput(BaseModel):
    vocal_direction: str
    spoken_text: str


class _ClosingSummaryOutput(BaseModel):
    summary: str


def load_api_key() -> str:
    if value := os.environ.get("GEMINI_API_KEY", "").strip():
        return value
    if not ENV_PATH.is_file():
        raise RuntimeError("GEMINI_API_KEY missing from environment and .env")
    for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        cleaned = val.strip().strip('"').strip("'")
        if key.strip() == "GEMINI_API_KEY" and cleaned:
            return cleaned
    raise RuntimeError("GEMINI_API_KEY missing from environment and .env")


def _extract_total_tokens(response: types.GenerateContentResponse) -> int:
    if not response.usage_metadata:
        return 0
    return response.usage_metadata.total_token_count or 0


def _extract_audio_part(response: types.GenerateContentResponse) -> bytes:
    for candidate in response.candidates or []:
        parts = candidate.content.parts if candidate.content else []
        for part in parts or []:
            if part.inline_data and part.inline_data.data:
                return part.inline_data.data
    raise RuntimeError("TTS response returned no audio bytes.")


def _extract_audio_tokens(response: types.GenerateContentResponse) -> int:
    usage = response.usage_metadata
    if not usage:
        return 0
    for detail in usage.candidates_tokens_details or []:
        if str(detail.modality).endswith("AUDIO"):
            return detail.token_count or 0
    return usage.candidates_token_count or 0


def _parse_congregation_calls(calls: list) -> dict:
    feedback: dict = {}
    for call in calls:
        args = dict(call.args or {})
        if call.name == "submit_feedback":
            feedback.update(args)
        elif call.name == "emit_callout":
            feedback["explicit_call"] = args.get("explicit_call")
            feedback["callout_voice"] = args.get("callout_voice")
    return feedback


def _build_preacher_prompt(
    subject: str,
    movement: int,
    prior_movements: list[PreacherMovementRecord],
    last_feedback: dict | None,
    closing_mode: ClosingMode,
) -> str:
    history = "\n".join(f"M{m.movement}: {m.spoken_text}" for m in prior_movements[-2:]) or "None yet."
    cues = ", ".join(last_feedback["implicit_cues"]) if last_feedback else "None yet"
    callout = last_feedback["explicit_call"] if last_feedback and last_feedback["explicit_call"] else "Silence"
    closing_note = _CLOSING_NOTES.get(closing_mode, f"Movement {movement} of 7.")
    organ_hint = (
        "Shout music is already playing; do not call select_organ_cue."
        if closing_mode == "shout_climax"
        else (
            "You may call select_organ_cue with a one-shot organ clip "
            "(solemn_stab, reflective_stab, urgent_stab, joyful_stab, or building) "
            "to accompany the movement."
        )
    )
    return (
        f"You are a Pentecostal preacher delivering a sermon on {subject!r}.\n"
        f"{closing_note}\nRecent movements:\n{history}\n"
        f"Visible congregation response from prior turn: cues=[{cues}], spoken_callout={callout!r}.\n"
        f"{organ_hint}\nWrite spoken_text as pure spoken words only (3 to 5 sentences, no stage "
        "directions, parenthetical notes, brackets, angle brackets, or asterisks), and keep vocal_direction "
        "to a short 2 to 5 word delivery cue adapting to the room's visible cues and callout (or silence)."
    )


def _build_preacher_tools() -> list[types.Tool]:
    select_organ_cue = types.FunctionDeclaration(
        name="select_organ_cue",
        description=(
            "Select a one-shot organ accompaniment clip ('*_stab' or 'building') "
            "to accompany the movement."
        ),
        parameters_json_schema={
            "type": "object",
            "properties": {"cue": {"type": "string", "enum": list(ORGAN_CATALOG)}},
            "required": ["cue"],
        },
    )
    return [types.Tool(function_declarations=[select_organ_cue])]


def _build_congregation_tools() -> list[types.Tool]:
    submit_feedback = types.FunctionDeclaration(
        name="submit_feedback",
        description="Submit required body-language cues and independent substance/resonance scores.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "implicit_cues": {
                    "type": "array",
                    "items": {"type": "string", "enum": IMPLICIT_CUE_CATALOG},
                    "minItems": 1,
                    "maxItems": 3,
                },
                "substance_score": {"type": "integer", "minimum": 1, "maximum": 5},
                "resonance_score": {"type": "integer", "minimum": 1, "maximum": 5},
                "internal_thought": {"type": "string"},
            },
            "required": ["implicit_cues", "substance_score", "resonance_score", "internal_thought"],
        },
    )
    emit_callout = types.FunctionDeclaration(
        name="emit_callout",
        description=(
            "Optional short church callout when moved to speak aloud. "
            "MUST be 1 to 5 words total (count words strictly, e.g. 'Amen!', 'Preach!', 'Help us, Lord!')."
        ),
        parameters_json_schema={
            "type": "object",
            "properties": {
                "explicit_call": {
                    "type": "string",
                    "description": "1 to 5 words maximum, e.g. 'Preach!' or 'Lord, help us!'. Never 6+ words.",
                },
                "callout_voice": {"type": "string", "enum": ["male", "female"]},
            },
            "required": ["explicit_call", "callout_voice"],
        },
    )
    return [types.Tool(function_declarations=[submit_feedback, emit_callout])]


def _wait_for_tts_slot() -> None:
    global _next_tts_slot_at
    with _TTS_LOCK:
        now = time.monotonic()
        scheduled = max(now, _next_tts_slot_at)
        _next_tts_slot_at = scheduled + TTS_MIN_INTERVAL_SECONDS
    wait_for = scheduled - now
    if wait_for > 0:
        time.sleep(wait_for)


def _push_next_tts_slot() -> None:
    global _next_tts_slot_at
    with _TTS_LOCK:
        _next_tts_slot_at = max(_next_tts_slot_at, time.monotonic() + TTS_MIN_INTERVAL_SECONDS)


def _is_rate_limit_error(exc: Exception) -> bool:
    if getattr(exc, "code", None) == 429:
        return True
    msg = str(exc)
    return "429" in msg or "RESOURCE_EXHAUSTED" in msg


def _retry_delay_seconds(exc: Exception, attempt: int) -> float:
    floor = TTS_RETRY_FLOORS[min(attempt, len(TTS_RETRY_FLOORS) - 1)]
    match = re.search(r"retry in (\d+(?:\.\d+)?)(ms|s)", str(exc), re.IGNORECASE)
    if match:
        value = float(match.group(1))
        delay = value / 1000.0 if match.group(2).lower() == "ms" else value
        if delay > 0:
            return min(max(delay + 0.5, floor), 61.0)
    return floor


class GeminiAgentAdapter:
    def __init__(self) -> None:
        self._client: genai.Client | None = None

    def _get_client(self) -> genai.Client:
        if self._client is None:
            self._client = genai.Client(api_key=load_api_key())
        return self._client

    def generate_seed(self, subject: str) -> tuple[dict, int]:
        prompt = (
            f"You are seeding a Pentecostal church congregation before a sermon on: {subject!r}.\n"
            "Generate a realistic pre-service mood (1-3 words), a concrete hidden secret_reason "
            "explaining why the congregation feels that way (unknown to the preacher), and an "
            "integer starting_heat between 3 and 7."
        )
        response = self._get_client().models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=HiddenCongregationSeed,
            ),
        )
        return json.loads(response.text), _extract_total_tokens(response)

    def _complete_preacher_tool_call(
        self,
        prompt: str,
        response: types.GenerateContentResponse,
        call: types.FunctionCall,
    ) -> tuple[dict, int]:
        requested_cue = str((call.args or {}).get("cue", "")).strip()
        tool_response = (
            {"status": "accepted", "cue": requested_cue}
            if requested_cue in ORGAN_CATALOG
            else {"status": "rejected", "error": f"Unknown organ cue: {requested_cue}"}
        )
        followup = self._get_client().models.generate_content(
            model=LLM_MODEL,
            contents=[
                types.Content(role="user", parts=[types.Part.from_text(text=prompt)]),
                response.candidates[0].content,
                types.Content(
                    role="user",
                    parts=[types.Part.from_function_response(name=call.name, response=tool_response)],
                ),
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=_PreacherOutput,
            ),
        )
        payload = json.loads(followup.text)
        payload["organ_cue"] = requested_cue
        return payload, _extract_total_tokens(followup)

    def generate_preacher_movement(
        self,
        subject: str,
        movement: int,
        prior_movements: list[PreacherMovementRecord],
        last_feedback: dict | None,
        closing_mode: ClosingMode,
    ) -> tuple[dict, int, int]:
        prompt = _build_preacher_prompt(subject, movement, prior_movements, last_feedback, closing_mode)
        config_kwargs: dict = {"response_mime_type": "application/json", "response_schema": _PreacherOutput}
        if closing_mode != "shout_climax":
            config_kwargs["tools"] = _build_preacher_tools()
            config_kwargs["automatic_function_calling"] = types.AutomaticFunctionCallingConfig(disable=True)
        response = self._get_client().models.generate_content(
            model=LLM_MODEL, contents=prompt, config=types.GenerateContentConfig(**config_kwargs)
        )
        total_tokens = _extract_total_tokens(response)
        calls = response.function_calls or []
        if calls and closing_mode != "shout_climax":
            payload, followup_tokens = self._complete_preacher_tool_call(prompt, response, calls[0])
            return payload, total_tokens + followup_tokens, len(calls)
        payload = json.loads(response.text)
        payload["organ_cue"] = "none"
        return payload, total_tokens, 0

    def evaluate_movement(
        self,
        subject: str,
        seed: HiddenCongregationSeed,
        movement: int,
        preacher_movement: PreacherMovementRecord,
        current_heat: int,
    ) -> tuple[dict, int, int]:
        prompt = (
            f"You are the congregation during movement {movement} on {subject!r}.\n"
            f"Your hidden mood is {seed.mood!r} because: {seed.secret_reason!r}.\n"
            f"Current Heat Index: {current_heat}/10.\n"
            f"Preacher ({preacher_movement.vocal_direction}): {preacher_movement.spoken_text}\n"
            "Always call submit_feedback with 1-3 implicit_cues from the catalog, "
            "substance_score (1-5: theological/subject depth independent of hype), "
            "resonance_score (1-5: tonal fit to your mood/room), and internal_thought. "
            "Optionally also call emit_callout (STRICTLY 1 to 5 words max, e.g. 'Amen!', 'Preach!', "
            "'Yes, Lord!'; never 6 or more words; male or female voice) only if moved to speak aloud."
        )
        response = self._get_client().models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=_build_congregation_tools(),
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
                tool_config=types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(
                        mode=types.FunctionCallingConfigMode.ANY,
                        allowed_function_names=["submit_feedback", "emit_callout"],
                    )
                ),
            ),
        )
        calls = response.function_calls or []
        return _parse_congregation_calls(calls), _extract_total_tokens(response), len(calls)

    def generate_closing_summary(
        self,
        subject: str,
        seed: HiddenCongregationSeed,
        outcome: ServiceOutcome,
        turn_scores: list[TurnScore],
    ) -> tuple[dict, int]:
        scores_text = "\n".join(
            f"M{s.movement}: substance={s.substance}, resonance={s.resonance}, heat={s.heat_index}"
            for s in turn_scores
        )
        prompt = (
            f"The Pentecostal service on {subject!r} has concluded with outcome {outcome!r}.\n"
            f"Your hidden pre-service mood was {seed.mood!r} because: {seed.secret_reason!r}.\n"
            f"Turn progression:\n{scores_text}\n"
            "Write a brief 2 to 3 sentence closing summary from the congregation's perspective "
            "explaining how the sermon met or missed the room and why the service ended this way."
        )
        response = self._get_client().models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=_ClosingSummaryOutput,
            ),
        )
        return json.loads(response.text), _extract_total_tokens(response)

    def synthesize_speech(
        self, text: str, voice: str, vocal_direction: str = ""
    ) -> tuple[bytes, int]:
        voice_name = TTS_VOICES.get(voice, voice)
        clean_text = strip_stage_notes(text) or text.strip()
        config = types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name)
                )
            ),
        )
        _wait_for_tts_slot()
        for attempt in range(len(TTS_RETRY_FLOORS) + 1):
            try:
                response = self._get_client().models.generate_content(
                    model=TTS_MODEL, contents=clean_text, config=config
                )
                return _extract_audio_part(response), _extract_audio_tokens(response)
            except Exception as exc:
                if not _is_rate_limit_error(exc) or attempt >= len(TTS_RETRY_FLOORS):
                    raise
                time.sleep(_retry_delay_seconds(exc, attempt))
                _push_next_tts_slot()
        raise RuntimeError("TTS synthesis failed after retries.")
