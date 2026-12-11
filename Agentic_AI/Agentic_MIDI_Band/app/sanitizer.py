import re
from typing import Any, Literal, TypeVar

from pydantic import BaseModel, Field

MIN_BPM = 70
MAX_BPM = 160
BARS_COUNT = 4
MIN_STEP = 0
MAX_STEP = 15
MIN_VEL = 0.1
MAX_VEL = 1.0
MIN_DUR = 1
MAX_DUR = 16
MAX_REQUEST_LEN = 200
MAX_BAND_NOTE_LEN = 160
VALID_KEYS_STYLES = ("stabs", "pad", "arp")
PITCH_RE = re.compile(r"^[A-G](#|b)?[1-7]$")
# Compact note text an agent may return instead of an event object: "step:pitch:dur[:vel]", e.g. "4:C5:2:80".
COMPACT_NOTE_RE = re.compile(r"^\s*(\d{1,2})\s*:\s*([A-G][#b]?[1-7])\s*:\s*(\d{1,2})(?:\s*:\s*(\d+(?:\.\d+)?))?\s*$")
DEFAULT_COMPACT_VEL = 0.8


class DrumBar(BaseModel):
    kick: list[int]
    snare: list[int]
    hat: list[int]
    perc: list[int]


class DrumsTrack(BaseModel):
    bars: list[DrumBar]


class BassNoteEvent(BaseModel):
    step: int
    note: str
    vel: float
    dur: int


class BassTrack(BaseModel):
    bars: list[list[BassNoteEvent]]


class GuitarTrack(BaseModel):
    bars: list[list[BassNoteEvent]]


class KeysChordEvent(BaseModel):
    step: int
    notes: list[str]
    vel: float
    dur: int


class KeysTrack(BaseModel):
    style: Literal["stabs", "pad", "arp"]
    bars: list[list[KeysChordEvent]]


def _empty_guitar() -> GuitarTrack:
    return GuitarTrack(bars=[[] for _ in range(BARS_COUNT)])


class TracksBundle(BaseModel):
    drums: DrumsTrack
    bass: BassTrack
    keys: KeysTrack
    guitar: GuitarTrack = Field(default_factory=_empty_guitar)


class BlackboardRequest(BaseModel):
    target_cycle: int = Field(ge=1)
    bpm: int = Field(ge=MIN_BPM, le=MAX_BPM)
    key: str = Field(min_length=1)
    chords: list[str] = Field(min_length=BARS_COUNT, max_length=BARS_COUNT)
    user_request: str = Field(default="", max_length=MAX_REQUEST_LEN)
    tracks: TracksBundle


class AgentUpdateEvent(BaseModel):
    target_cycle: int = Field(ge=1)
    instrument: Literal["drums", "bass", "keys", "guitar"]
    band_note: str = Field(max_length=MAX_BAND_NOTE_LEN)
    fallback: bool


class CycleReadyEvent(BaseModel):
    target_cycle: int = Field(ge=1)
    bpm: int = Field(ge=MIN_BPM, le=MAX_BPM)
    key: str = Field(min_length=1)
    chords: list[str] = Field(min_length=BARS_COUNT, max_length=BARS_COUNT)
    tracks: TracksBundle


TTrack = TypeVar("TTrack", DrumsTrack, BassTrack, KeysTrack, GuitarTrack)


def _read_field(obj: Any, name: str) -> Any:
    return obj.get(name) if isinstance(obj, dict) else None


def _is_valid_step(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and MIN_STEP <= value <= MAX_STEP


def _clamp_vel_dur(raw_vel: Any, raw_dur: Any) -> tuple[float, int] | None:
    if isinstance(raw_vel, bool) or not isinstance(raw_vel, (int, float)):
        return None
    if isinstance(raw_dur, bool) or not isinstance(raw_dur, (int, float)):
        return None
    vel = round(max(MIN_VEL, min(MAX_VEL, float(raw_vel))), 3)
    dur = max(MIN_DUR, min(MAX_DUR, int(round(raw_dur))))
    return vel, dur


def sanitize_bpm(raw_bpm: int | float) -> int:
    if isinstance(raw_bpm, bool) or not isinstance(raw_bpm, (int, float)):
        raise ValueError(f"bpm must be numeric, got {raw_bpm!r}")
    return max(MIN_BPM, min(MAX_BPM, int(round(raw_bpm))))


def fallback_track(prior: TTrack) -> tuple[TTrack, bool]:
    return prior.model_copy(deep=True), True


def _read_bars(raw: Any) -> list[Any] | None:
    raw_bars = _read_field(raw, "bars")
    if not isinstance(raw_bars, list) or len(raw_bars) != BARS_COUNT:
        return None
    return raw_bars


def sanitize_drums(raw: Any, prior: DrumsTrack) -> tuple[DrumsTrack, bool]:
    raw_bars = _read_bars(raw)
    if raw_bars is None:
        return fallback_track(prior)

    clean_bars: list[DrumBar] = []
    for bar in raw_bars:
        lanes: dict[str, list[int]] = {}
        for lane in ("kick", "snare", "hat", "perc"):
            steps = _read_field(bar, lane)
            if not isinstance(steps, list):
                return fallback_track(prior)
            lanes[lane] = sorted({s for s in steps if _is_valid_step(s)})
        clean_bars.append(DrumBar(**lanes))
    return DrumsTrack(bars=clean_bars), False


def _expand_compact_note(evt: Any) -> Any:
    """Turns "step:pitch:dur[:vel]" text into an event dict; vel above 1 is read as a percentage. Other values pass through."""
    if not isinstance(evt, str):
        return evt
    match = COMPACT_NOTE_RE.match(evt)
    if match is None:
        return None
    step, note, dur, raw_vel = match.groups()
    vel = DEFAULT_COMPACT_VEL if raw_vel is None else float(raw_vel)
    return {"step": int(step), "note": note, "dur": int(dur), "vel": vel / 100 if vel > 1 else vel}


def _sanitize_bass_event(evt: Any) -> BassNoteEvent | None:
    evt = _expand_compact_note(evt)
    step = _read_field(evt, "step")
    note = _read_field(evt, "note")
    clamped = _clamp_vel_dur(_read_field(evt, "vel"), _read_field(evt, "dur"))
    if not _is_valid_step(step) or not isinstance(note, str) or not PITCH_RE.match(note):
        return None
    if clamped is None:
        return None
    return BassNoteEvent(step=step, note=note, vel=clamped[0], dur=clamped[1])


def _sanitize_note_bars(raw: Any) -> list[list[BassNoteEvent]] | None:
    raw_bars = _read_bars(raw)
    if raw_bars is None:
        return None
    clean_bars: list[list[BassNoteEvent]] = []
    for bar in raw_bars:
        if not isinstance(bar, list):
            return None
        clean_bars.append([clean for evt in bar if (clean := _sanitize_bass_event(evt)) is not None])
    return clean_bars


def sanitize_bass(raw: Any, prior: BassTrack) -> tuple[BassTrack, bool]:
    bars = _sanitize_note_bars(raw)
    if bars is None:
        return fallback_track(prior)
    return BassTrack(bars=bars), False


def sanitize_guitar(raw: Any, prior: GuitarTrack) -> tuple[GuitarTrack, bool]:
    bars = _sanitize_note_bars(raw)
    if bars is None:
        return fallback_track(prior)
    return GuitarTrack(bars=bars), False


def _sanitize_keys_event(evt: Any) -> KeysChordEvent | None:
    step = _read_field(evt, "step")
    notes = _read_field(evt, "notes")
    clamped = _clamp_vel_dur(_read_field(evt, "vel"), _read_field(evt, "dur"))
    if not _is_valid_step(step) or not isinstance(notes, list) or clamped is None:
        return None
    valid_notes = [n for n in notes if isinstance(n, str) and PITCH_RE.match(n)]
    if not valid_notes:
        return None
    return KeysChordEvent(step=step, notes=valid_notes, vel=clamped[0], dur=clamped[1])


def sanitize_keys(raw: Any, prior: KeysTrack) -> tuple[KeysTrack, bool]:
    raw_bars = _read_bars(raw)
    if raw_bars is None:
        return fallback_track(prior)

    raw_style = _read_field(raw, "style")
    style = raw_style if raw_style in VALID_KEYS_STYLES else "stabs"
    clean_bars: list[list[KeysChordEvent]] = []
    for bar in raw_bars:
        if not isinstance(bar, list):
            return fallback_track(prior)
        events = [clean for evt in bar if (clean := _sanitize_keys_event(evt)) is not None]
        clean_bars.append(events)
    return KeysTrack(style=style, bars=clean_bars), False


def sanitize_band_note(raw: str | None, fallback_note: str) -> str:
    text = raw.strip() if isinstance(raw, str) else ""
    if not text:
        text = fallback_note
    return text[:MAX_BAND_NOTE_LEN]
