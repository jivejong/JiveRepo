from app.engine import TableEngine
from app.models import AgentContextView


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
        public_history=[event.public_event for event in engine.events],
    )
