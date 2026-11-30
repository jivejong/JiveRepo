"""Domain models and boundary validation for Rap_Battle."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, field_validator

MCName = Literal["East Coast", "West Coast"]
LIGHTING_THEMES = frozenset({"default", "east_coast", "west_coast", "hype", "lockdown"})
STROBE_STATES = frozenset({"off", "slow", "fast"})
VALID_BAR_COUNTS = frozenset({2, 4, 6, 8})
DEFAULT_BARS_PER_VERSE = 8
DEFAULT_MAX_ROUNDS = 3
DEFAULT_HEAT_THRESHOLD = 9
BEATS_MANIFEST_PATH = Path(__file__).resolve().parent.parent / "static" / "audio" / "beats.json"


def load_beats_catalog() -> dict[str, dict[str, str]]:
    """Load the 10-track beats.json manifest keyed by beat id (DC-03)."""
    items = json.loads(BEATS_MANIFEST_PATH.read_text(encoding="utf-8"))
    return {item["id"]: item for item in items}


class BattleStartRequest(BaseModel):
    """DC-01: Ephemeral battle input validated at the HTTP boundary."""

    subject: str
    mock_tts: bool = False
    bars_per_verse: int = DEFAULT_BARS_PER_VERSE
    max_rounds: int = DEFAULT_MAX_ROUNDS
    heat_threshold: int = DEFAULT_HEAT_THRESHOLD

    @field_validator("subject")
    @classmethod
    def validate_subject(cls, value: str) -> str:
        trimmed = value.strip()
        if not 1 <= len(trimmed) <= 100:
            raise ValueError("Subject must be between 1 and 100 characters.")
        return trimmed

    @field_validator("bars_per_verse")
    @classmethod
    def validate_bars_per_verse(cls, value: int) -> int:
        if type(value) is not int or value not in VALID_BAR_COUNTS:
            raise ValueError("Bars per verse must be 2, 4, 6, or 8.")
        return value

    @field_validator("max_rounds")
    @classmethod
    def validate_max_rounds(cls, value: int) -> int:
        if type(value) is not int or not 1 <= value <= 3:
            raise ValueError("Rounds must be between 1 and 3.")
        return value

    @field_validator("heat_threshold")
    @classmethod
    def validate_heat_threshold(cls, value: int) -> int:
        if type(value) is not int or not 7 <= value <= 10:
            raise ValueError("Heat index trigger must be between 7 and 10.")
        return value


class VerseOutput(BaseModel):
    """Structured verse returned by Gemini."""

    bars: list[str]


class HeatIndexOutput(BaseModel):
    """Structured Heat Index score (1-10) returned by Gemini."""

    heat_index: int


class ModeratorIntroOutput(BaseModel):
    """Structured Moderator opening intro and coin toss result."""

    text: str
    first_mc: str | None = None


class JudgeVerdictOutput(BaseModel):
    """Structured 1-100 Judge verdict returned by Gemini."""

    winner: str | None = None
    east_coast_score: int | None = None
    west_coast_score: int | None = None
    rationale: str | None = None


def validate_heat_index(value: object) -> int:
    """Validate Heat Index is a strict integer from 1 to 10 (rejecting bools/floats)."""
    if type(value) is not int or not 1 <= value <= 10:
        raise ValueError(f"Invalid Heat Index {value!r}: must be an integer from 1 to 10.")
    return value


def resolve_first_mc(value: object) -> MCName:
    """Return validated coin toss winner, defaulting to East Coast if omitted."""
    if value in ("East Coast", "West Coast"):
        return value  # type: ignore[return-value]
    return "East Coast"


def validate_judge_verdict(raw: dict[str, object]) -> dict[str, object]:
    """Validate Judge verdict fields (DC-04, D-005: 1-100 scores per MC)."""
    winner = raw.get("winner")
    if winner not in ("East Coast", "West Coast"):
        raise ValueError("Judge verdict missing valid 'winner' (East Coast or West Coast).")
    east = raw.get("east_coast_score")
    west = raw.get("west_coast_score")
    if type(east) is not int or not 1 <= east <= 100:
        raise ValueError("Judge verdict missing valid 'east_coast_score' (1-100).")
    if type(west) is not int or not 1 <= west <= 100:
        raise ValueError("Judge verdict missing valid 'west_coast_score' (1-100).")
    rationale = str(raw.get("rationale") or "").strip()
    if not rationale:
        raise ValueError("Judge verdict missing required 'rationale'.")
    return {
        "winner": winner,
        "outcome": "decision",
        "scores": {"east_coast": east, "west_coast": west},
        "rationale": rationale,
    }


@dataclass
class VerseRecord:
    """DC-02: Completed or interrupted verse in the session transcript."""

    round: int
    mc: MCName
    bars: list[str]
    heat_index: int | None = None
    interrupted: bool = False


@dataclass
class SessionTelemetry:
    """DC-05: Cumulative in-session telemetry counters."""

    llm_tokens: int = 0
    tool_calls: int = 0
    tts_credits: int = 0

    def to_dict(self) -> dict[str, int]:
        return {
            "llm_tokens": self.llm_tokens,
            "tool_calls": self.tool_calls,
            "tts_credits": self.tts_credits,
        }


@dataclass
class BattleSession:
    """In-memory ephemeral state for a single battle session."""

    session_id: str
    subject: str
    mock_tts: bool
    bars_per_verse: int = DEFAULT_BARS_PER_VERSE
    max_rounds: int = DEFAULT_MAX_ROUNDS
    heat_threshold: int = DEFAULT_HEAT_THRESHOLD
    transcript: list[VerseRecord] = field(default_factory=list)
    telemetry: SessionTelemetry = field(default_factory=SessionTelemetry)
    current_beat_id: str = "beat_01"
    lighting_theme: str = "default"
    strobe: str = "off"
