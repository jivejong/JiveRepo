import asyncio
import json
import os
import re
import time
from collections.abc import AsyncIterator, Callable, Iterable
from typing import Any, Literal

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.sanitizer import (
    BARS_COUNT,
    AgentUpdateEvent,
    BassNoteEvent,
    BlackboardRequest,
    CycleReadyEvent,
    DrumBar,
    DrumsTrack,
    GuitarTrack,
    KeysTrack,
    TracksBundle,
    TTrack,
    sanitize_band_note,
    sanitize_bass,
    sanitize_bpm,
    sanitize_drums,
    sanitize_guitar,
    sanitize_keys,
)

DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite"
CYCLE_BUDGET_RATIO = 0.85
STAGE_BUDGET_RATIO = 0.45
MIN_STAGE_TIMEOUT_S = 1.5
MAX_STAGE_TIMEOUT_S = 6.0
AGENT_TEMPERATURE = 0.7

FALLBACK_NOTES = {
    "keys": "Keys timed out or failed; holding previous groove.",
    "drums": "Drums timed out or failed; holding previous groove.",
    "bass": "Bass timed out or failed; holding previous groove.",
    "guitar": "Guitar timed out or failed; holding previous groove.",
}


class DrumsAgentSchema(BaseModel):
    bars: list[DrumBar]
    band_note: str


class KeysAgentSchema(BaseModel):
    bpm: int
    key: str
    chords: list[str]
    keys: KeysTrack
    band_note: str


class BassAgentSchema(BaseModel):
    bars: list[list[BassNoteEvent]]
    band_note: str


class GuitarAgentSchema(BaseModel):
    # Compact "step:pitch:dur:vel" strings (about a third of the tokens of event objects), expanded by the sanitizer.
    bars: list[list[str]]
    band_note: str


def compute_deadlines(bpm: int) -> tuple[float, float]:
    phrase_s = 960.0 / bpm
    total_s = CYCLE_BUDGET_RATIO * phrase_s
    stage_cap_s = max(MIN_STAGE_TIMEOUT_S, min(MAX_STAGE_TIMEOUT_S, STAGE_BUDGET_RATIO * phrase_s))
    return total_s, stage_cap_s


def _build_keys_prompt(req: BlackboardRequest, user_request: str) -> str:
    req_line = user_request or "Evolve the chord progression and voicing subtly."
    kicks = [bar.kick for bar in req.tracks.drums.bars]
    return (
        "You are Keys in a 3-piece MIDI band. Produce exactly 4 bars (16 steps 0..15). "
        f"Current state: bpm={req.bpm}, key={req.key!r}, chords={req.chords}, "
        f"style={req.tracks.keys.style!r}, kick_bars={kicks}. "
        f"Bandleader request: {req_line!r}. "
        "Return bpm (70..160), key, chords (4 strings), keys (style stabs|pad|arp, 4 bars), "
        "and a 1-line band_note (<=160 chars). Use pitch strings like C4, Eb3, F#4. "
        "Use an empty bar [] when a dropout is requested."
    )


def _build_drums_prompt(req: BlackboardRequest, user_request: str) -> str:
    req_line = user_request or "Evolve the groove subtly while keeping the pocket."
    drums_bars = [bar.model_dump() for bar in req.tracks.drums.bars]
    return (
        "You are Drums in a 3-piece MIDI band. Produce exactly 4 bars of step indices (0..15) "
        "for kick, snare, hat, perc. "
        f"Current state: bpm={req.bpm}, key={req.key!r}, chords={req.chords}, drums={drums_bars}. "
        f"Bandleader request: {req_line!r}. "
        "Return 4 bars and a 1-line band_note (<=160 chars)."
    )


def _build_bass_prompt(
    bpm: int,
    key: str,
    chords: list[str],
    drums: DrumsTrack,
    user_request: str,
) -> str:
    kicks = [bar.kick for bar in drums.bars]
    req_line = user_request or "Lock to the new chords and kick hits."
    return (
        "You are Bass in a 3-piece MIDI band. Produce exactly 4 bars (steps 0..15, "
        "pitch like C2/Eb2, vel 0.1..1.0, dur 1..16). "
        f"New bpm={bpm}, key={key!r}, chords={chords}, kick_bars={kicks}. "
        f"Bandleader request: {req_line!r}. "
        "Lock root/chord tones to the chords and kick hits. Return 4 bars and a 1-line band_note (<=160 chars)."
    )


def _build_guitar_prompt(
    bpm: int,
    key: str,
    chords: list[str],
    drums: DrumsTrack,
    prior: GuitarTrack,
    user_request: str,
) -> str:
    kicks = [bar.kick for bar in drums.bars]
    previous = [[f"{e.step}:{e.note}" for e in bar] for bar in prior.bars]
    req_line = user_request or "Evolve the melody; keep it flowing and memorable."
    return (
        "You are the electric Guitar, the melody and lead voice of a 4-piece MIDI band. Produce exactly 4 bars. "
        "Write each note as one short string 'step:pitch:dur:vel', e.g. '0:A4:3:80' or '6:G#4:2:65' "
        "(step 0..15, pitch like E4/G#4/Bb4 in range E3..E6, dur 1..16 steps, vel 10..100); a bar is a list of such "
        "strings and an empty bar is []. "
        f"Bandleader request: {req_line!r}. Follow it, especially anything about the guitar: a solo or lead means a "
        "very busy line (11-16 notes per bar: fast runs, bends, fills); a drop-out or silence request means empty bars [] exactly "
        "where asked; a style or mood request changes your phrasing, rhythm and register. "
        "Otherwise play a singable melody of 4-8 notes per bar with some rests, and never leave a bar empty. "
        f"New bpm={bpm}, key={key!r}, chords={chords} (one per bar), kick_bars={kicks}, "
        f"previous_guitar_step:note={previous}. "
        "Build the line from the key's scale and put the current bar's chord tones on strong steps (0, 4, 8, 12). "
        "Return 4 bars and a 1-line band_note (<=160 chars) saying what you played."
    )


async def _call_agent_json(
    client: genai.Client,
    model: str,
    prompt: str,
    schema: type[BaseModel],
) -> dict[str, Any]:
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=schema,
        temperature=AGENT_TEMPERATURE,
    )
    response = await client.aio.models.generate_content(model=model, contents=prompt, config=config)
    if not response.text:
        raise ValueError(f"Empty response for {schema.__name__}")
    parsed = json.loads(response.text)
    if not isinstance(parsed, dict):
        raise ValueError(f"Expected JSON object for {schema.__name__}")
    return parsed


def _validate_keys_payload(
    raw: dict[str, Any] | None,
    req: BlackboardRequest,
) -> tuple[int, str, list[str], KeysTrack, AgentUpdateEvent] | None:
    if raw is None:
        return None
    raw_key = raw.get("key")
    raw_chords = raw.get("chords")
    if not isinstance(raw_key, str) or not raw_key.strip():
        return None
    if not isinstance(raw_chords, list) or len(raw_chords) != BARS_COUNT:
        return None
    chords = [c.strip() for c in raw_chords if isinstance(c, str) and c.strip()]
    if len(chords) != BARS_COUNT:
        return None
    try:
        bpm = sanitize_bpm(raw.get("bpm"))
    except ValueError:
        return None
    keys_track, is_fb = sanitize_keys(raw.get("keys"), req.tracks.keys)
    if is_fb:
        return None
    note = sanitize_band_note(raw.get("band_note"), "Keys updated.")
    upd = AgentUpdateEvent(target_cycle=req.target_cycle, instrument="keys", band_note=note, fallback=False)
    return bpm, raw_key.strip(), chords, keys_track, upd


def _parse_keys_result(
    raw: dict[str, Any] | None,
    req: BlackboardRequest,
) -> tuple[int, str, list[str], KeysTrack, AgentUpdateEvent]:
    parsed = _validate_keys_payload(raw, req)
    if parsed is not None:
        return parsed
    upd = AgentUpdateEvent(
        target_cycle=req.target_cycle,
        instrument="keys",
        band_note=FALLBACK_NOTES["keys"],
        fallback=True,
    )
    return req.bpm, req.key, list(req.chords), req.tracks.keys.model_copy(deep=True), upd


def _parse_track_result(
    instrument: Literal["drums", "bass", "guitar"],
    raw: dict[str, Any] | None,
    prior: TTrack,
    sanitizer: Callable[[Any, TTrack], tuple[TTrack, bool]],
    target_cycle: int,
) -> tuple[TTrack, AgentUpdateEvent]:
    track, is_fb = sanitizer(raw, prior)
    default_note = FALLBACK_NOTES[instrument] if is_fb else f"{instrument.capitalize()} updated."
    raw_note = None if is_fb or raw is None else raw.get("band_note")
    note = sanitize_band_note(raw_note, default_note)
    upd = AgentUpdateEvent(target_cycle=target_cycle, instrument=instrument, band_note=note, fallback=is_fb)
    return track, upd


_SILENCE_WORDS = re.compile(
    r"drop|mute|silen|\brest|\bout\b|quiet|breakdown|tacet|without|\bno guitar|stop|sparse|space|minimal|empty|nothing",
    re.IGNORECASE,
)


def _hold_if_silent(
    track: GuitarTrack,
    upd: AgentUpdateEvent,
    prior: GuitarTrack,
    user_request: str,
) -> tuple[GuitarTrack, AgentUpdateEvent]:
    """A melody instrument that returns no notes at all was not asked to be silent unless the request says so."""
    if upd.fallback or any(track.bars) or _SILENCE_WORDS.search(user_request):
        return track, upd
    held = AgentUpdateEvent(
        target_cycle=upd.target_cycle,
        instrument="guitar",
        band_note="Guitar returned no notes; holding previous groove.",
        fallback=True,
    )
    return prior.model_copy(deep=True), held


def _extract_task_dict(task: asyncio.Task[dict[str, Any]]) -> dict[str, Any] | None:
    if task.cancelled() or task.exception() is not None:
        return None
    return task.result()


async def _cancel_tasks(tasks: Iterable[asyncio.Task[Any]]) -> None:
    pending = [t for t in tasks if not t.done()]
    for task in pending:
        task.cancel()
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)


async def _run_stage_one(
    client: genai.Client,
    model: str,
    req: BlackboardRequest,
    user_request: str,
    stage_timeout: float,
) -> AsyncIterator[tuple[str, dict[str, Any] | None]]:
    tasks = {
        asyncio.create_task(_call_agent_json(client, model, _build_keys_prompt(req, user_request), KeysAgentSchema)): "keys",
        asyncio.create_task(_call_agent_json(client, model, _build_drums_prompt(req, user_request), DrumsAgentSchema)): "drums",
    }
    pending: set[asyncio.Task[dict[str, Any]]] = set(tasks)
    deadline = time.monotonic() + stage_timeout
    try:
        while pending:
            remaining = deadline - time.monotonic()
            if remaining <= 0.0:
                break
            done, pending = await asyncio.wait(pending, timeout=remaining, return_when=asyncio.FIRST_COMPLETED)
            if not done:
                break
            for task in done:
                yield tasks[task], _extract_task_dict(task)
        if pending:
            await _cancel_tasks(pending)
            for task in pending:
                yield tasks[task], None
    finally:
        await _cancel_tasks(pending)


async def _run_stage_two(
    client: genai.Client,
    model: str,
    prompt: str,
    schema: type[BaseModel],
    timeout_s: float,
) -> dict[str, Any] | None:
    if timeout_s <= 0.0:
        return None
    try:
        return await asyncio.wait_for(_call_agent_json(client, model, prompt, schema), timeout=timeout_s)
    except Exception:
        return None


async def stream_cycle_events(req: BlackboardRequest) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        yield "cycle_error", {"target_cycle": req.target_cycle, "reason": "GEMINI_API_KEY is missing on the server."}
        return
    model = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    user_request = req.user_request.strip()
    total_budget, stage_cap = compute_deadlines(req.bpm)
    cycle_deadline = time.monotonic() + total_budget
    client = genai.Client(api_key=api_key)
    try:
        bpm, key, chords = req.bpm, req.key, list(req.chords)
        keys_track, drums_track = req.tracks.keys.model_copy(deep=True), req.tracks.drums.model_copy(deep=True)
        keys_fb = drums_fb = True
        s1_timeout = min(max(0.0, cycle_deadline - time.monotonic()), stage_cap)
        async for inst, raw in _run_stage_one(client, model, req, user_request, s1_timeout):
            if inst == "keys":
                bpm, key, chords, keys_track, upd = _parse_keys_result(raw, req)
                keys_fb = upd.fallback
            else:
                drums_track, upd = _parse_track_result("drums", raw, req.tracks.drums, sanitize_drums, req.target_cycle)
                drums_fb = upd.fallback
            yield "agent_update", upd.model_dump()
        s2_timeout = min(max(0.0, cycle_deadline - time.monotonic()), stage_cap)
        bass_raw, guitar_raw = await asyncio.gather(
            _run_stage_two(client, model, _build_bass_prompt(bpm, key, chords, drums_track, user_request), BassAgentSchema, s2_timeout),
            _run_stage_two(client, model, _build_guitar_prompt(bpm, key, chords, drums_track, req.tracks.guitar, user_request), GuitarAgentSchema, s2_timeout),
        )
        bass_track, bass_upd = _parse_track_result("bass", bass_raw, req.tracks.bass, sanitize_bass, req.target_cycle)
        guitar_track, guitar_upd = _parse_track_result("guitar", guitar_raw, req.tracks.guitar, sanitize_guitar, req.target_cycle)
        guitar_track, guitar_upd = _hold_if_silent(guitar_track, guitar_upd, req.tracks.guitar, user_request)
        yield "agent_update", bass_upd.model_dump()
        yield "agent_update", guitar_upd.model_dump()
        if keys_fb and drums_fb and bass_upd.fallback and guitar_upd.fallback:
            yield "cycle_error", {"target_cycle": req.target_cycle, "reason": "All band agents timed out or failed; holding current groove."}
            return
        ready = CycleReadyEvent(
            target_cycle=req.target_cycle, bpm=bpm, key=key, chords=chords,
            tracks=TracksBundle(drums=drums_track, bass=bass_track, keys=keys_track, guitar=guitar_track),
        )
        yield "cycle_ready", ready.model_dump()
    finally:
        await client.aio.aclose()
        client.close()
