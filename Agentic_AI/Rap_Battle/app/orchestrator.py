"""Asyncio battle orchestrator emitting SSE events for a battle session."""

import asyncio
import json
from collections.abc import AsyncIterator, Awaitable, Callable

from app.models import BattleSession, MCName, VerseRecord, validate_heat_index

MAX_ROUNDS = 3
MOCK_BAR_DELAY_SECONDS = 0.5
HEAT_INTERRUPT_THRESHOLD = 8
RECORD_SCRATCH_SFX = "/static/audio/scratch3.wav"

VerseGenerator = Callable[
    [MCName, int, str, list[VerseRecord]],
    Awaitable[list[str]],
]
HeatEvaluator = Callable[
    [MCName, int, str, list[str]],
    Awaitable[int],
]
SecurityResponder = Callable[
    [MCName, int, int],
    Awaitable[str],
]
ModeratorIntroFn = Callable[
    [str],
    Awaitable[tuple[str, MCName]],
]
JudgeVerdictFn = Callable[
    [str, list[VerseRecord]],
    Awaitable[dict[str, object]],
]


def format_sse(event: str, data: dict[str, object]) -> str:
    """Format a Server-Sent Events frame."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def _opposing_mc(mc: MCName) -> MCName:
    return "West Coast" if mc == "East Coast" else "East Coast"


async def _handle_interrupt(
    session: BattleSession,
    mc: MCName,
    round_num: int,
    delivered_bars: list[str],
    heat_index: int,
    security_fn: SecurityResponder,
) -> AsyncIterator[str]:
    """Emit security_interrupt and DQ verdict when Heat Index >= 8."""
    session.transcript.append(
        VerseRecord(
            round=round_num,
            mc=mc,
            bars=delivered_bars,
            heat_index=heat_index,
            interrupted=True,
        )
    )
    message = await security_fn(mc, round_num, heat_index)
    yield format_sse(
        "security_interrupt",
        {
            "round": round_num,
            "mc": mc,
            "heat_index": heat_index,
            "message": message,
            "sfx": RECORD_SCRATCH_SFX,
        },
    )
    winner = _opposing_mc(mc)
    yield format_sse(
        "verdict",
        {
            "winner": winner,
            "outcome": "disqualification",
            "rationale": (
                f"{mc} was disqualified in Round {round_num} after Security cut "
                f"the mic at Heat Index {heat_index}."
            ),
        },
    )


async def _finish_heat_check(
    session: BattleSession,
    mc: MCName,
    round_num: int,
    delivered: list[str],
    heat_task: asyncio.Task[int],
    security_fn: SecurityResponder,
) -> tuple[list[str], int, bool]:
    """Await heat_task, validate score, and build SSE frames (plus interrupt flag)."""
    heat_index = validate_heat_index(await heat_task)
    frames = [
        format_sse(
            "heat_update",
            {"round": round_num, "mc": mc, "heat_index": heat_index},
        )
    ]
    if heat_index < HEAT_INTERRUPT_THRESHOLD:
        return frames, heat_index, False
    async for frame in _handle_interrupt(
        session, mc, round_num, delivered, heat_index, security_fn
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
) -> AsyncIterator[tuple[str, bool]]:
    """Stream one verse with parallel Heat Index check; yields (sse_frame, interrupted)."""
    bars = await generate_verse_fn(mc, round_num, session.subject, session.transcript)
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
            if session.mock_tts and MOCK_BAR_DELAY_SECONDS > 0:
                await asyncio.sleep(MOCK_BAR_DELAY_SECONDS)
            if heat_index is None and heat_task.done():
                frames, heat_index, interrupted = await _finish_heat_check(
                    session, mc, round_num, delivered, heat_task, security_fn
                )
                for frame in frames:
                    yield (frame, False)
                if interrupted:
                    yield ("", True)
                    return

        if heat_index is None:
            frames, heat_index, interrupted = await _finish_heat_check(
                session, mc, round_num, delivered, heat_task, security_fn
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
) -> AsyncIterator[str]:
    """Run Moderator intro, up to 3 alternating MC rounds, and Judge verdict."""
    yield format_sse(
        "battle_started",
        {
            "session_id": session.session_id,
            "subject": session.subject,
            "mock_tts": session.mock_tts,
        },
    )
    try:
        intro_text, first_mc = await moderator_fn(session.subject)
        yield format_sse("moderator_intro", {"text": intro_text, "first_mc": first_mc})
        mc_order: tuple[MCName, ...] = (first_mc, _opposing_mc(first_mc))

        for round_num in range(1, MAX_ROUNDS + 1):
            for mc in mc_order:
                interrupted = False
                async for frame, was_interrupted in _stream_single_verse(
                    session, mc, round_num, generate_verse_fn, evaluate_heat_fn, security_fn
                ):
                    if frame:
                        yield frame
                    if was_interrupted:
                        interrupted = True
                if interrupted:
                    return

        verdict = await judge_fn(session.subject, session.transcript)
        yield format_sse("verdict", verdict)
        yield format_sse(
            "battle_complete",
            {
                "session_id": session.session_id,
                "total_verses": len(session.transcript),
                "tts_credits": 0,
            },
        )
    except Exception as exc:
        yield format_sse("error", {"message": str(exc)})
    finally:
        session.active = False
