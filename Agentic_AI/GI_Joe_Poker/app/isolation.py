from app.engine import TableEngine
from app.models import AgentContextView, OmniscientAuditEvent, PlayStreamMessage

HUMAN_SEAT = 0  # Play Mode's human always sits in Seat 1


def build_view(engine: TableEngine, seat: int) -> AgentContextView:
    """The only per-turn input an agent receives: its own cards plus public table state."""
    return AgentContextView(
        variant=engine.config.variant,
        hand_number=engine.hand_number,
        phase=engine.phase,
        your_name=engine.names[seat],
        your_hole_cards=engine.hole[seat],
        community_cards=engine.community,
        your_chips=engine.stacks[seat],
        pot_total=engine.pot,
        to_call=max(engine.round_bets) - engine.round_bets[seat],
        players=engine.snapshot()["seats"],
        legal_actions=engine.legal_actions(seat),
        public_history=[e.public_event for e in engine.events if e.public_event.hand_number == engine.hand_number],
        your_opponent_reads=engine.reads[engine.names[seat]],
    )


def stream_payload(engine: TableEngine, event: OmniscientAuditEvent, mode: str, last_in_batch: bool) -> str:
    """The SSE data for one event: full audit fields for a spectator; for a player only public fields
    plus Seat 1's own view, whose legal actions are offered only on Seat 1's turn (D-002). Only the last
    event of a batch can open that turn, so a client never acts on a turn that earlier events of the
    same batch already outdated."""
    if mode == "spectate":
        return event.model_dump_json()
    your_turn = last_in_batch and engine.current_seat() == HUMAN_SEAT
    view = build_view(engine, HUMAN_SEAT)
    if not your_turn:
        view = view.model_copy(update={"legal_actions": []})
    message = PlayStreamMessage(public_event=event.public_event, seat_view=view, your_turn=your_turn)
    return message.model_dump_json(exclude={"seat_view": {"public_history"}})  # the client already has the log
