"""Asyncio battle orchestrator emitting SSE events for a battle session."""

import asyncio
import json
from collections.abc import AsyncIterator, Awaitable, Callable

from app.models import BattleSession, MCName, VerseRecord

MAX_ROUNDS = 3
MC_ORDER: tuple[MCName, ...] = ("East Coast", "West Coast")
MOCK_BAR_DELAY_SECONDS = 0.5

VerseGenerator = Callable[
    [MCName, int, str, list[VerseRecord]],
    Awaitable[list[str]],
]


def format_sse(event: str, data: dict[str, object]) -> str:
    """Format a Server-Sent Events frame."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _stream_single_verse(
    session: BattleSession,
    mc: MCName,
    round_num: int,
    generate_verse_fn: VerseGenerator,
) -> AsyncIterator[str]:
    """Generate one 8-bar verse and stream each bar followed by verse_complete."""
    bars = await generate_verse_fn(mc, round_num, session.subject, session.transcript)
    for bar_index, text in enumerate(bars, start=1):
        yield format_sse(
            "verse_bar",
            {"round": round_num, "mc": mc, "bar_index": bar_index, "text": text},
        )
        if session.mock_tts and MOCK_BAR_DELAY_SECONDS > 0:
            await asyncio.sleep(MOCK_BAR_DELAY_SECONDS)
    record = VerseRecord(round=round_num, mc=mc, bars=bars)
    session.transcript.append(record)
    yield format_sse(
        "verse_complete",
        {"round": round_num, "mc": mc, "bars": bars, "interrupted": record.interrupted},
    )


async def stream_battle_events(
    session: BattleSession,
    generate_verse_fn: VerseGenerator,
) -> AsyncIterator[str]:
    """Run 3 alternating MC rounds and yield SSE-formatted battle events."""
    yield format_sse(
        "battle_started",
        {
            "session_id": session.session_id,
            "subject": session.subject,
            "mock_tts": session.mock_tts,
        },
    )
    try:
        for round_num in range(1, MAX_ROUNDS + 1):
            for mc in MC_ORDER:
                async for frame in _stream_single_verse(
                    session, mc, round_num, generate_verse_fn
                ):
                    yield frame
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
