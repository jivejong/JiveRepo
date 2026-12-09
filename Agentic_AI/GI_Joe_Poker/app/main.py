import asyncio
import logging
import random
import re
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TypeVar

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from app import llm_client
from app.agents import Agent, HeuristicAgent, LlmAgent
from app.engine import TableEngine
from app.isolation import HUMAN_SEAT, build_view, stream_payload
from app.models import (
    ActionRequest,
    AgentContextView,
    BaseStrategy,
    BettingDecision,
    CharacterProfile,
    ControlRequest,
    DrawDecision,
    ForgeRequest,
    OmniscientAuditEvent,
    TableConfig,
)
from app.roster import STATIC_DIR, forge_profile, trusted_profile

TURN_DELAY_SECONDS = 1.5
LLM_CALL_CAP = 150
TABLE_TTL_SECONDS = 30 * 60
FORGE_LIMIT = 5
FORGE_WINDOW_SECONDS = 10 * 60
MAX_DISCARDS = 3
HAND_SIZE = 5
T = TypeVar("T")


@dataclass
class Table:
    engine: TableEngine
    agents: list[Agent | None]  # None marks the human's seat
    fallback_agents: list[Agent | None]
    last_access: float
    stream_token: object | None = None
    reflected_hands: int = 0
    turn_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    human_acted: asyncio.Event = field(default_factory=asyncio.Event)
    paused: bool = False
    step_pending: bool = False
    control_changed: asyncio.Event = field(default_factory=asyncio.Event)


app = FastAPI()
tables: dict[str, Table] = {}
forge_requests: dict[str, list[float]] = {}  # client address -> times of its recent forge requests


def sweep_expired_tables() -> None:
    cutoff = time.monotonic() - TABLE_TTL_SECONDS
    for table_id in [table_id for table_id, table in tables.items() if table.last_access < cutoff]:
        del tables[table_id]


def human_profile(name: str) -> CharacterProfile:
    """Seat 1's placeholder profile: the engine reads only its name; the human decides everything else."""
    return CharacterProfile(
        character_id="human",
        name=name,
        roster="custom",
        persona_prompt="",
        speech_constraints="",
        base_strategy=BaseStrategy(tightness=0.5, aggression=0.5, bluff_frequency=0, archetype_label="Human"),
        sample_table_talk="",
        hooks=[],
        hook_config={},
    )


def rename_duplicates(profiles: list[CharacterProfile]) -> list[CharacterProfile]:
    """A later seat whose name repeats an earlier one gets a numeric suffix; "Dealer" is the engine's own name."""
    used = {"dealer"}
    renamed = []
    for profile in profiles:
        name, count = profile.name, 1
        while name.casefold() in used:
            count += 1
            name = f"{profile.name} {count}"
        used.add(name.casefold())
        renamed.append(profile.model_copy(update={"name": name}))
    return renamed


@app.post("/tables")
def create_table(config: TableConfig) -> dict:
    ai_seats = {"spectate": 4, "play": 3}[config.mode]
    if len(config.seats) != ai_seats:
        raise HTTPException(
            422,
            f"Unsupported table: mode={config.mode!r}, seats={len(config.seats)}; expected {ai_seats}",
        )
    human_name = (config.human_name or "").strip()
    if config.mode == "play" and not human_name:
        raise HTTPException(422, "Play mode needs a non-blank human_name")
    sweep_expired_tables()
    table_id = uuid.uuid4().hex
    rng = random.Random()
    try:
        seats = [trusted_profile(seat) for seat in config.seats]
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    if config.mode == "play":
        seats.insert(HUMAN_SEAT, human_profile(human_name))
    engine = TableEngine(config.model_copy(update={"seats": rename_duplicates(seats)}), rng)
    human_seats = [HUMAN_SEAT] if config.mode == "play" else []
    heuristic_agents: list[Agent | None] = [
        None if seat in human_seats else HeuristicAgent(profile, rng) for seat, profile in enumerate(engine.config.seats)
    ]
    agents = heuristic_agents
    if llm_client.api_key_configured():
        engine.telemetry.fallback_mode = False
        agents = [
            None if seat in human_seats else LlmAgent(profile, engine.telemetry)
            for seat, profile in enumerate(engine.config.seats)
        ]
    tables[table_id] = Table(engine, agents, heuristic_agents, time.monotonic())
    return {"table_id": table_id}


def client_address(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    return forwarded_for.split(",")[0].strip() if forwarded_for else request.client.host


def count_forge_request(client: str) -> None:
    """Records a forge request; a client past FORGE_LIMIT in the window gets 429. Stale entries are swept (D-006, R-012)."""
    now = time.monotonic()
    for address in list(forge_requests):
        forge_requests[address] = [t for t in forge_requests[address] if t > now - FORGE_WINDOW_SECONDS]
        if not forge_requests[address]:
            del forge_requests[address]
    recent = forge_requests.setdefault(client, [])
    if len(recent) >= FORGE_LIMIT:
        raise HTTPException(429, f"Forge limit: {FORGE_LIMIT} requests per {FORGE_WINDOW_SECONDS // 60} minutes")
    recent.append(now)


@app.post("/forge")
def forge_character(forge: ForgeRequest, request: Request) -> CharacterProfile:
    if not llm_client.api_key_configured():
        raise HTTPException(503, "Forge requires LLM")
    count_forge_request(client_address(request))
    try:
        return forge_profile(forge)
    except Exception as error:
        raise HTTPException(502, f"Forge could not compile {forge.name!r}: {type(error).__name__}: {error}") from error


def get_table(table_id: str) -> Table:
    sweep_expired_tables()
    table = tables.get(table_id)
    if table is None:
        raise HTTPException(404, f"Unknown or expired table: {table_id}")
    table.last_access = time.monotonic()
    return table


@app.get("/tables/{table_id}/stream")
async def stream_table(table_id: str, last_event_id: int | None = Header(default=None)):
    table = get_table(table_id)
    token = object()
    table.stream_token = token  # a newer stream replaces this one
    first_unsent = 0 if last_event_id is None else last_event_id + 1
    return StreamingResponse(
        drive_table(table, token, first_unsent),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


@app.post("/tables/{table_id}/action", status_code=204)
async def submit_action(table_id: str, submission: ActionRequest) -> None:
    table = get_table(table_id)
    engine = table.engine
    seat = engine.current_seat()
    if seat is None or table.agents[seat] is not None:
        raise HTTPException(409, "It is not Seat 1's turn")
    if engine.phase == engine.variant.draw_phase:
        discards = submission.discard_indices
        if discards is None or not valid_discards(discards):
            raise HTTPException(422, f"Invalid discards: {discards!r}; expected 0 to 3 unique indices in 0..4")
        engine.apply_draw(seat, discards)
    else:
        legal_ids = [option.action_id for option in engine.legal_actions(seat)]
        if submission.action_id not in legal_ids:
            raise HTTPException(422, f"Illegal action: {submission.action_id!r}; legal: {legal_ids}")
        engine.apply_action(seat, submission.action_id)
    table.human_acted.set()


@app.post("/tables/{table_id}/control", status_code=204)
async def control_table(table_id: str, control: ControlRequest) -> None:
    table = get_table(table_id)
    if table.engine.config.mode != "spectate":
        raise HTTPException(409, "Pause, Resume, and Step are for Spectate tables only")
    if control.command == "step":
        if not table.paused:
            raise HTTPException(409, "Step needs a paused table")
        table.step_pending = True
    else:
        table.paused = control.command == "pause"
    table.control_changed.set()


@app.get("/tables/{table_id}/hands/{hand_number}")
def hand_audit(table_id: str, hand_number: int) -> list[OmniscientAuditEvent]:
    """A completed hand's full audit trail; the hand in progress stays private (D-002, R-008)."""
    engine = get_table(table_id).engine
    completed_hands = engine.hand_number if engine.phase == "match_end" else engine.hand_number - 1
    if not 1 <= hand_number <= completed_hands:
        raise HTTPException(409, f"Hand {hand_number} is not complete")
    return [event for event in engine.events if event.public_event.hand_number == hand_number]


async def drive_table(table: Table, token: object, first_unsent: int):
    """Streams events and advances the table; it advances only while this stream is open and current."""
    engine = table.engine
    mode = engine.config.mode
    while True:
        batch = engine.events[first_unsent:]
        first_unsent += len(batch)
        for event in batch:
            yield f"id: {event.public_event.event_id}\ndata: {stream_payload(engine, event, mode, event is batch[-1])}\n\n"
        if len(engine.events) > first_unsent:
            continue  # the human's action landed while this batch was being sent
        seat = engine.current_seat()
        if seat is None:
            return
        if table.agents[seat] is None:
            table.human_acted.clear()
            await table.human_acted.wait()
            if table.stream_token is not token:
                return
            continue
        await asyncio.sleep(TURN_DELAY_SECONDS)
        if table.stream_token is not token or not await wait_for_release(table, token):
            return
        if not await take_ai_turn(table, token, seat):
            return


async def wait_for_release(table: Table, token: object) -> bool:
    """Holds a paused table until Resume or Step; a Step releases exactly one turn. False if replaced."""
    while table.paused and not table.step_pending:
        table.control_changed.clear()
        await table.control_changed.wait()
        if table.stream_token is not token:
            return False
    table.step_pending = False
    return True


async def take_ai_turn(table: Table, token: object, seat: int) -> bool:
    """Plays one AI turn off the event loop, since an LLM call blocks. False if this stream was replaced."""
    async with table.turn_lock:
        if table.stream_token is not token:
            return False
        engine = table.engine
        if engine.current_seat() == seat:  # otherwise a replaced stream already played this turn
            table.last_access = time.monotonic()
            await asyncio.to_thread(reflect_on_finished_hands, table)
            switch_to_fallback_at_cap(table)
            await asyncio.to_thread(play_ai_turn, engine, table.agents[seat], seat)
        return True


def switch_to_fallback_at_cap(table: Table) -> None:
    telemetry = table.engine.telemetry
    if telemetry.llm_calls >= LLM_CALL_CAP and not telemetry.fallback_mode:
        telemetry.fallback_mode = True
        table.agents = table.fallback_agents


def reflect_on_finished_hands(table: Table) -> None:
    """After a hand settles, each AI seat that still has chips updates its reads from that hand's public record.
    It runs before the next AI decision, so the reads are in place for the next hand (R-007, D-003)."""
    engine = table.engine
    while table.reflected_hands < engine.hand_number - 1:
        hand_events = [e for e in engine.events if e.public_event.hand_number == table.reflected_hands + 1]
        public_log = [e.public_event for e in hand_events]
        final_stacks = [seat["chips"] for seat in public_log[-1].table_snapshot["seats"]]
        reveals = showdown_reveals(hand_events)
        for seat, name in enumerate(engine.names):
            if table.agents[seat] is None or final_stacks[seat] == 0:
                continue
            switch_to_fallback_at_cap(table)
            try:
                update = table.agents[seat].reflect(public_log, reveals, engine.reads[name])
            except Exception as error:
                logging.warning("Reflection failed for %s after hand %d: %s: %s", name, table.reflected_hands + 1, type(error).__name__, error)
                continue
            engine.reads[name] |= trimmed_reads(update.updated_reads, name, engine.names)
        table.reflected_hands += 1


def showdown_reveals(hand_events: list[OmniscientAuditEvent]) -> dict[str, list[str]]:
    """The hole cards of every seat that reached showdown, as dealt or last drawn."""
    holes = {e.public_event.actor_name: e.actor_hole_cards for e in hand_events if e.actor_hole_cards}
    return {e.public_event.actor_name: holes[e.public_event.actor_name] for e in hand_events if e.public_event.event_type == "showdown"}


def trimmed_reads(reads: dict[str, str], reader: str, names: list[str]) -> dict[str, str]:
    """One read per other seat, cut to its first 2 sentences (R-007)."""
    return {
        name: " ".join(re.split(r"(?<=[.!?])\s+", text.strip())[:2])
        for name, text in reads.items()
        if name in names and name != reader
    }


def play_ai_turn(engine: TableEngine, agent: Agent, seat: int) -> None:
    view = build_view(engine, seat)
    if engine.phase == engine.variant.draw_phase:
        draw = draw_decision(agent, view)
        engine.apply_draw(seat, draw.discard_indices, draw)
    else:
        bet = bet_decision(agent, view)
        engine.apply_action(seat, bet.action_id, bet)


def decide_with_retry(
    ask: Callable[[], T], problem_with: Callable[[T], str | None], fallback: Callable[[str], T]
) -> T:
    """An agent error or invalid reply gets one retry, then the safe fallback built from the last cause (D-004, R-005)."""
    cause = ""
    for _ in range(2):
        try:
            reply = ask()
        except Exception as error:
            cause = f"{type(error).__name__}: {error}"
            continue
        cause = problem_with(reply)
        if cause is None:
            return reply
    return fallback(cause)


def bet_decision(agent: Agent, view: AgentContextView) -> BettingDecision:
    legal_ids = {option.action_id for option in view.legal_actions}

    def problem_with(reply: BettingDecision) -> str | None:
        return None if reply.action_id in legal_ids else f"illegal action_id {reply.action_id!r}"

    def fallback(cause: str) -> BettingDecision:
        return BettingDecision(
            private_thought=f"Fallback after one retry: {cause}",
            bluffing=False,
            action_id="check" if "check" in legal_ids else "fold",
            table_talk="",
        )

    return decide_with_retry(lambda: agent.decide_bet(view), problem_with, fallback)


def valid_discards(indices: list[int]) -> bool:
    return len(indices) <= MAX_DISCARDS and len(set(indices)) == len(indices) and all(0 <= i < HAND_SIZE for i in indices)


def draw_decision(agent: Agent, view: AgentContextView) -> DrawDecision:

    def problem_with(reply: DrawDecision) -> str | None:
        return None if valid_discards(reply.discard_indices) else f"invalid discard_indices {reply.discard_indices!r}"

    def fallback(cause: str) -> DrawDecision:
        return DrawDecision(
            private_thought=f"Fallback, standing pat after one retry: {cause}", discard_indices=[], table_talk=""
        )

    return decide_with_retry(lambda: agent.decide_draw(view), problem_with, fallback)


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
