"""Asyncio battle orchestrator emitting SSE events for a battle session."""

import asyncio
import json
from collections.abc import AsyncIterator, Awaitable, Callable

from app.models import (
    LIGHTING_THEMES,
    STROBE_STATES,
    BattleSession,
    MCName,
    VerseRecord,
    load_beats_catalog,
    validate_heat_index,
)

MAX_ROUNDS = 3
MOCK_BAR_DELAY_SECONDS = 0.5
HEAT_INTERRUPT_THRESHOLD = 8
RECORD_SCRATCH_SFX = "/static/audio/scratch3.wav"

StageCall = tuple[str, dict[str, object]]
VerseGenerator = Callable[
    [MCName, int, str, list[VerseRecord]],
    Awaitable[tuple[list[str], int, list[StageCall]]],
]
HeatEvaluator = Callable[
    [MCName, int, str, list[str]],
    Awaitable[tuple[int, int]],
]
SecurityResponder = Callable[
    [MCName, int, int],
    Awaitable[tuple[str, int, list[StageCall]]],
]
ModeratorIntroFn = Callable[
    [str],
    Awaitable[tuple[str, MCName, int]],
]
JudgeVerdictFn = Callable[
    [str, list[VerseRecord]],
    Awaitable[tuple[dict[str, object], int]],
]
TtsSynthesizer = Callable[
    [str, str],
    Awaitable[tuple[str | None, int, str | None]],
]


async def _noop_tts(_speaker: str, _text: str) -> tuple[str | None, int, str | None]:
    return None, 0, None


def format_sse(event: str, data: dict[str, object]) -> str:
    """Format a Server-Sent Events frame."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def _opposing_mc(mc: MCName) -> MCName:
    return "West Coast" if mc == "East Coast" else "East Coast"


def _apply_stage_calls(
    session: BattleSession,
    stage_calls: list[StageCall],
    beats_catalog: dict[str, dict[str, str]],
) -> list[str]:
    """Validate and apply MC/Security stage tool calls; return SSE frames."""
    frames: list[str] = []
    for name, args in stage_calls:
        session.telemetry.tool_calls += 1
        if name == "change_beat":
            beat_id = str(args.get("beat_id", ""))
            track = beats_catalog.get(beat_id)
            if track is None:
                frames.append(
                    format_sse(
                        "stage_error",
                        {
                            "control": "beat",
                            "message": f"Unknown beat_id {beat_id!r}; keeping {session.current_beat_id}.",
                        },
                    )
                )
            else:
                session.current_beat_id = beat_id
                frames.append(
                    format_sse(
                        "stage_beat",
                        {"beat_id": beat_id, "name": track["name"], "file": track["file"]},
                    )
                )
        elif name == "change_lighting":
            theme = str(args.get("theme", ""))
            strobe = str(args.get("strobe", ""))
            if theme not in LIGHTING_THEMES or strobe not in STROBE_STATES:
                frames.append(
                    format_sse(
                        "stage_error",
                        {
                            "control": "lighting",
                            "message": f"Unknown lighting {theme!r}/{strobe!r}; keeping {session.lighting_theme}/{session.strobe}.",
                        },
                    )
                )
            else:
                session.lighting_theme = theme
                session.strobe = strobe
                frames.append(format_sse("stage_lighting", {"theme": theme, "strobe": strobe}))
    return frames


def _telemetry_frame(session: BattleSession) -> str:
    return format_sse("telemetry_update", session.telemetry.to_dict())


async def _attach_tts(
    session: BattleSession,
    speaker: str,
    text: str,
    tts_fn: TtsSynthesizer,
) -> tuple[dict[str, object], list[str]]:
    """Synthesize speech when mock_tts=False; return audio fields and extra SSE frames."""
    if session.mock_tts:
        return {}, []
    audio_b64, credits, err = await tts_fn(speaker, text)
    if err:
        return {}, [format_sse("tts_error", {"speaker": speaker, "message": err})]
    session.telemetry.tts_credits += credits
    return {"audio_b64": audio_b64, "mime_type": "audio/mpeg"}, [_telemetry_frame(session)]


async def _handle_interrupt(
    session: BattleSession,
    mc: MCName,
    round_num: int,
    delivered_bars: list[str],
    heat_index: int,
    security_fn: SecurityResponder,
    beats_catalog: dict[str, dict[str, str]],
    tts_fn: TtsSynthesizer,
) -> AsyncIterator[str]:
    """Emit security_interrupt, stage updates, and DQ verdict when Heat Index >= 8."""
    session.transcript.append(
        VerseRecord(
            round=round_num,
            mc=mc,
            bars=delivered_bars,
            heat_index=heat_index,
            interrupted=True,
        )
    )
    message, tokens, stage_calls = await security_fn(mc, round_num, heat_index)
    session.telemetry.llm_tokens += tokens
    for frame in _apply_stage_calls(session, stage_calls, beats_catalog):
        yield frame
    yield _telemetry_frame(session)
    sec_audio, sec_extra = await _attach_tts(session, "Security", message, tts_fn)
    yield format_sse(
        "security_interrupt",
        {
            "round": round_num,
            "mc": mc,
            "heat_index": heat_index,
            "message": message,
            "sfx": RECORD_SCRATCH_SFX,
            **sec_audio,
        },
    )
    for frame in sec_extra:
        yield frame
    winner = _opposing_mc(mc)
    rationale = (
        f"{mc} was disqualified in Round {round_num} after Security cut "
        f"the mic at Heat Index {heat_index}."
    )
    judge_audio, judge_extra = await _attach_tts(session, "Judges", rationale, tts_fn)
    yield format_sse(
        "verdict",
        {"winner": winner, "outcome": "disqualification", "rationale": rationale, **judge_audio},
    )
    for frame in judge_extra:
        yield frame


async def _finish_heat_check(
    session: BattleSession,
    mc: MCName,
    round_num: int,
    delivered: list[str],
    heat_task: asyncio.Task[tuple[int, int]],
    security_fn: SecurityResponder,
    beats_catalog: dict[str, dict[str, str]],
    tts_fn: TtsSynthesizer,
) -> tuple[list[str], int, bool]:
    """Await heat_task, validate score, update telemetry, and build SSE frames."""
    raw_heat, tokens = await heat_task
    session.telemetry.llm_tokens += tokens
    heat_index = validate_heat_index(raw_heat)
    frames = [
        format_sse("heat_update", {"round": round_num, "mc": mc, "heat_index": heat_index}),
        _telemetry_frame(session),
    ]
    if heat_index < HEAT_INTERRUPT_THRESHOLD:
        return frames, heat_index, False
    async for frame in _handle_interrupt(
        session, mc, round_num, delivered, heat_index, security_fn, beats_catalog, tts_fn
    ):
        frames.append(frame)
    return frames, heat_index, True


async def _stream_single_verse(
    session: BattleSession,
    mc: MCName,
    round_num: int,
    generate_verse_fn: VerseGenerator,
    evaluate_heat_fn: HeatEvaluator,
    security_fn: SecurityResponder,
    beats_catalog: dict[str, dict[str, str]],
    tts_fn: TtsSynthesizer,
) -> AsyncIterator[tuple[str, bool]]:
    """Stream one verse with stage tool calls, optional TTS, and parallel Heat check."""
    bars, tokens, stage_calls = await generate_verse_fn(
        mc, round_num, session.subject, session.transcript
    )
    session.telemetry.llm_tokens += tokens
    for frame in _apply_stage_calls(session, stage_calls, beats_catalog):
        yield (frame, False)
    yield (_telemetry_frame(session), False)

    verse_audio, audio_extra = await _attach_tts(session, mc, "\n".join(bars), tts_fn)
    if verse_audio:
        yield (format_sse("verse_audio", {"round": round_num, "mc": mc, **verse_audio}), False)
    for frame in audio_extra:
        yield (frame, False)

    heat_task = asyncio.create_task(
        evaluate_heat_fn(mc, round_num, session.subject, bars)
    )
    delivered: list[str] = []
    heat_index: int | None = None

    try:
        for bar_index, text in enumerate(bars, start=1):
            delivered.append(text)
            yield (
                format_sse(
                    "verse_bar",
                    {"round": round_num, "mc": mc, "bar_index": bar_index, "text": text},
                ),
                False,
            )
            if MOCK_BAR_DELAY_SECONDS > 0:
                await asyncio.sleep(MOCK_BAR_DELAY_SECONDS)
            if heat_index is None and heat_task.done():
                frames, heat_index, interrupted = await _finish_heat_check(
                    session, mc, round_num, delivered, heat_task, security_fn, beats_catalog, tts_fn
                )
                for frame in frames:
                    yield (frame, False)
                if interrupted:
                    yield ("", True)
                    return

        if heat_index is None:
            frames, heat_index, interrupted = await _finish_heat_check(
                session, mc, round_num, delivered, heat_task, security_fn, beats_catalog, tts_fn
            )
            for frame in frames:
                yield (frame, False)
            if interrupted:
                yield ("", True)
                return

        record = VerseRecord(
            round=round_num, mc=mc, bars=bars, heat_index=heat_index, interrupted=False
        )
        session.transcript.append(record)
        yield (
            format_sse(
                "verse_complete",
                {
                    "round": round_num,
                    "mc": mc,
                    "bars": bars,
                    "heat_index": heat_index,
                    "interrupted": False,
                },
            ),
            False,
        )
    finally:
        if not heat_task.done():
            heat_task.cancel()


async def stream_battle_events(
    session: BattleSession,
    generate_verse_fn: VerseGenerator,
    evaluate_heat_fn: HeatEvaluator,
    security_fn: SecurityResponder,
    moderator_fn: ModeratorIntroFn,
    judge_fn: JudgeVerdictFn,
    tts_fn: TtsSynthesizer = _noop_tts,
) -> AsyncIterator[str]:
    """Run Moderator intro, up to 3 alternating MC rounds, and Judge verdict."""
    beats_catalog = load_beats_catalog()
    initial_track = beats_catalog[session.current_beat_id]
    yield format_sse(
        "battle_started",
        {
            "session_id": session.session_id,
            "subject": session.subject,
            "mock_tts": session.mock_tts,
        },
    )
    yield format_sse(
        "stage_beat",
        {
            "beat_id": session.current_beat_id,
            "name": initial_track["name"],
            "file": initial_track["file"],
        },
    )
    yield format_sse(
        "stage_lighting",
        {"theme": session.lighting_theme, "strobe": session.strobe},
    )
    try:
        intro_text, first_mc, intro_tokens = await moderator_fn(session.subject)
        session.telemetry.llm_tokens += intro_tokens
        intro_audio, intro_extra = await _attach_tts(session, "Moderator", intro_text, tts_fn)
        yield format_sse(
            "moderator_intro", {"text": intro_text, "first_mc": first_mc, **intro_audio}
        )
        for frame in intro_extra:
            yield frame
        yield _telemetry_frame(session)
        mc_order: tuple[MCName, ...] = (first_mc, _opposing_mc(first_mc))

        for round_num in range(1, MAX_ROUNDS + 1):
            for mc in mc_order:
                interrupted = False
                async for frame, was_interrupted in _stream_single_verse(
                    session,
                    mc,
                    round_num,
                    generate_verse_fn,
                    evaluate_heat_fn,
                    security_fn,
                    beats_catalog,
                    tts_fn,
                ):
                    if frame:
                        yield frame
                    if was_interrupted:
                        interrupted = True
                if interrupted:
                    return

        verdict, judge_tokens = await judge_fn(session.subject, session.transcript)
        session.telemetry.llm_tokens += judge_tokens
        judge_audio, judge_extra = await _attach_tts(
            session, "Judges", str(verdict["rationale"]), tts_fn
        )
        yield format_sse("verdict", {**verdict, **judge_audio})
        for frame in judge_extra:
            yield frame
        yield _telemetry_frame(session)
        yield format_sse(
            "battle_complete",
            {
                "session_id": session.session_id,
                "total_verses": len(session.transcript),
                "tts_credits": session.telemetry.tts_credits,
            },
        )
    except Exception as exc:
        yield format_sse("error", {"message": str(exc)})
    finally:
        session.active = False
