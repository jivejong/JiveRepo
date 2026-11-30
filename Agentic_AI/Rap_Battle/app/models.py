"""Domain models and boundary validation for Rap_Battle."""

from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, field_validator

MCName = Literal["East Coast", "West Coast"]


class BattleStartRequest(BaseModel):
    """DC-01: Ephemeral battle input validated at the HTTP boundary."""

    subject: str
    mock_tts: bool = False

    @field_validator("subject")
    @classmethod
    def validate_subject(cls, value: str) -> str:
        trimmed = value.strip()
        if not 1 <= len(trimmed) <= 100:
            raise ValueError("Subject must be between 1 and 100 characters.")
        return trimmed


class VerseOutput(BaseModel):
    """Structured 8-bar verse returned by Gemini."""

    bars: list[str]


class HeatIndexOutput(BaseModel):
    """Structured Heat Index score (1-10) returned by Gemini."""

    heat_index: int


def validate_heat_index(value: object) -> int:
    """Validate Heat Index is a strict integer from 1 to 10 (rejecting bools/floats)."""
    if type(value) is not int or not 1 <= value <= 10:
        raise ValueError(f"Invalid Heat Index {value!r}: must be an integer from 1 to 10.")
    return value


@dataclass
class VerseRecord:
    """DC-02: Completed or interrupted verse in the session transcript."""

    round: int
    mc: MCName
    bars: list[str]
    heat_index: int | None = None
    interrupted: bool = False


@dataclass
class BattleSession:
    """In-memory ephemeral state for a single battle session."""

    session_id: str
    subject: str
    mock_tts: bool
    transcript: list[VerseRecord] = field(default_factory=list)
    active: bool = True
