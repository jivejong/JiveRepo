import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

OrganCue = Literal[
    "none",
    "solemn_bed",
    "reflective_bed",
    "urgent_bed",
    "joyful_bed",
    "solemn_stab",
    "reflective_stab",
    "urgent_stab",
    "joyful_stab",
    "building",
]
OrganPlaybackMode = Literal["bed", "stab"]
ORGAN_CATALOG: dict[str, OrganPlaybackMode] = {
    "solemn_bed": "bed",
    "reflective_bed": "bed",
    "urgent_bed": "bed",
    "joyful_bed": "bed",
    "solemn_stab": "stab",
    "reflective_stab": "stab",
    "urgent_stab": "stab",
    "joyful_stab": "stab",
    "building": "stab",
}
ClosingMode = Literal["none", "final_movement", "benediction", "shout_climax"]
ImplicitCue = Literal[
    "EYES_ROLLING",
    "CHECKING_WATCH",
    "ARMS_CROSSED",
    "FANNING_VIGOROUSLY",
    "NODDING_SLOWLY",
    "LEANING_FORWARD",
    "HANDS_RAISED",
    "ON_THEIR_FEET",
]
CalloutVoice = Literal["male", "female"]
ServiceOutcome = Literal["completed", "quenched", "shout"]


def strip_stage_notes(value: str) -> str:
    cleaned = re.sub(r"\([^)]*\)|\[[^\]]*\]|\*[^*]*\*", "", value)
    return " ".join(cleaned.split())


def _require_non_empty(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} must not be empty.")
    return cleaned


class ServiceInput(BaseModel):
    subject: str
    mock_tts: bool = False

    @field_validator("subject")
    @classmethod
    def validate_subject(cls, value: str) -> str:
        trimmed = value.strip()
        if not 1 <= len(trimmed) <= 100:
            raise ValueError("Sermon subject must be 1 to 100 characters.")
        return trimmed


class HiddenCongregationSeed(BaseModel):
    mood: str
    secret_reason: str
    starting_heat: int = Field(ge=3, le=7)

    @field_validator("mood", "secret_reason")
    @classmethod
    def validate_non_empty(cls, value: str, info) -> str:
        return _require_non_empty(value, info.field_name)


class PreacherMovementRecord(BaseModel):
    movement: int = Field(ge=1, le=7)
    vocal_direction: str
    spoken_text: str
    organ_cue: OrganCue = "none"
    closing_mode: ClosingMode = "none"

    @field_validator("vocal_direction", "spoken_text")
    @classmethod
    def validate_non_empty(cls, value: str, info) -> str:
        text = strip_stage_notes(value) if info.field_name == "spoken_text" else value
        return _require_non_empty(text, info.field_name)


class CongregationToolFeedback(BaseModel):
    movement: int = Field(ge=1, le=7)
    implicit_cues: list[ImplicitCue] = Field(min_length=1, max_length=3)
    explicit_call: str | None = None
    callout_voice: CalloutVoice | None = None
    substance_score: int = Field(ge=1, le=5)
    resonance_score: int = Field(ge=1, le=5)
    heat_index: int = Field(ge=1, le=10)
    internal_thought: str

    @field_validator("internal_thought")
    @classmethod
    def validate_thought(cls, value: str) -> str:
        return _require_non_empty(value, "internal_thought")

    @field_validator("explicit_call")
    @classmethod
    def validate_explicit_call(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            return None
        if len(cleaned.split()) > 5:
            raise ValueError("explicit_call must be at most 5 words.")
        return cleaned

    @model_validator(mode="after")
    def validate_voice_pairing(self) -> "CongregationToolFeedback":
        if self.explicit_call is not None and self.callout_voice is None:
            raise ValueError("callout_voice is required when explicit_call is set.")
        if self.explicit_call is None and self.callout_voice is not None:
            raise ValueError("callout_voice must be None when explicit_call is omitted.")
        return self


class TurnScore(BaseModel):
    movement: int = Field(ge=1, le=7)
    substance: int = Field(ge=1, le=5)
    resonance: int = Field(ge=1, le=5)
    heat_index: int = Field(ge=1, le=10)


class ServiceReveal(BaseModel):
    outcome: ServiceOutcome
    mood: str
    secret_reason: str
    turn_scores: list[TurnScore]
    summary: str

    @field_validator("mood", "secret_reason", "summary")
    @classmethod
    def validate_non_empty(cls, value: str, info) -> str:
        return _require_non_empty(value, info.field_name)


class SessionTelemetry(BaseModel):
    llm_tokens: int = Field(default=0, ge=0)
    tool_calls: int = Field(default=0, ge=0)
    tts_audio_tokens: int = Field(default=0, ge=0)
