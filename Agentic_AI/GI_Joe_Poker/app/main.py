import asyncio
import random
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.agents import Agent, HeuristicAgent
from app.engine import TableEngine
from app.isolation import build_view
from app.models import AgentContextView, BettingDecision, DrawDecision, TableConfig

TURN_DELAY_SECONDS = 1.5
TABLE_TTL_SECONDS = 30 * 60
MAX_DISCARDS = 3
HAND_SIZE = 5
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
T = TypeVar("T")


@dataclass
class Table:
    engine: TableEngine
    agents: list[Agent]
    last_access: float
    stream_token: object | None = None


app = FastAPI()
tables: dict[str, Table] = {}


def sweep_expired_tables() -> None:
    cutoff = time.monotonic() - TABLE_TTL_SECONDS
    for table_id in [table_id for table_id, table in tables.items() if table.last_access < cutoff]:
        del tables[table_id]


@app.post("/tables")
def create_table(config: TableConfig) -> dict:
    if (config.mode, len(config.seats)) != ("spectate", 4):
        raise HTTPException(
            422,
            f"Unsupported table: mode={config.mode!r}, seats={len(config.seats)}; expected spectate, 4",
        )
    sweep_expired_tables()
    table_id = uuid.uuid4().hex
    rng = random.Random()
    agents = [HeuristicAgent(profile, rng) for profile in config.seats]
    tables[table_id] = Table(TableEngine(config, rng), agents, time.monotonic())
    return {"table_id": table_id}


@app.get("/tables/{table_id}/stream")
async def stream_table(table_id: str, last_event_id: int | None = Header(default=None)):
    sweep_expired_tables()
    table = tables.get(table_id)
    if table is None:
        raise HTTPException(404, f"Unknown or expired table: {table_id}")
    table.last_access = time.monotonic()
    token = object()
    table.stream_token = token  # a newer stream replaces this one
    first_unsent = 0 if last_event_id is None else last_event_id + 1
    return StreamingResponse(
        drive_table(table, token, first_unsent),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


async def drive_table(table: Table, token: object, first_unsent: int):
    """Streams events and advances the table; it advances only while this stream is open and current."""
    engine = table.engine
    while True:
        batch = engine.events[first_unsent:]
        first_unsent += len(batch)
        for event in batch:
            yield f"id: {event.public_event.event_id}\ndata: {event.model_dump_json()}\n\n"
        if engine.current_seat() is None:
            return
        await asyncio.sleep(TURN_DELAY_SECONDS)
        if table.stream_token is not token:
            return
        table.last_access = time.monotonic()
        seat = engine.current_seat()
        view = build_view(engine, seat)
        if engine.phase == engine.variant.draw_phase:
            draw = draw_decision(table.agents[seat], view)
            engine.apply_draw(seat, draw.discard_indices, draw)
        else:
            bet = bet_decision(table.agents[seat], view)
            engine.apply_action(seat, bet.action_id, bet)


def decide_with_retry(ask: Callable[[], T], is_valid: Callable[[T], bool], fallback: T) -> T:
    """An agent error or invalid reply gets one retry, then the safe fallback (D-004, R-005)."""
    for _ in range(2):
        try:
            reply = ask()
        except Exception:
            continue
        if is_valid(reply):
            return reply
    return fallback


def bet_decision(agent: Agent, view: AgentContextView) -> BettingDecision:
    legal_ids = {option.action_id for option in view.legal_actions}
    fallback = BettingDecision(
        private_thought="Fallback: no valid reply after one retry.",
        bluffing=False,
        action_id="check" if "check" in legal_ids else "fold",
        table_talk="",
    )
    return decide_with_retry(lambda: agent.decide_bet(view), lambda reply: reply.action_id in legal_ids, fallback)


def valid_discards(indices: list[int]) -> bool:
    return len(indices) <= MAX_DISCARDS and len(set(indices)) == len(indices) and all(0 <= i < HAND_SIZE for i in indices)


def draw_decision(agent: Agent, view: AgentContextView) -> DrawDecision:
    fallback = DrawDecision(private_thought="Fallback: standing pat.", discard_indices=[], table_talk="")
    return decide_with_retry(
        lambda: agent.decide_draw(view), lambda reply: valid_discards(reply.discard_indices), fallback
    )


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
