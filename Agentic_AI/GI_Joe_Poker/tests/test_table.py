import json
import random
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import main
from app.agents import HeuristicAgent
from app.engine import TableEngine
from app.isolation import build_view
from app.models import BettingDecision, DrawDecision, TableConfig

ROSTER = json.loads((Path(__file__).parent.parent / "static" / "gi_joe.json").read_text())


def make_config(seats=ROSTER[:4], variant="texas_holdem", **overrides) -> TableConfig:
    return TableConfig(variant=variant, mode="spectate", human_name=None, seats=seats, **overrides)


def engine_at(street: str, variant: str = "texas_holdem") -> TableEngine:
    engine = TableEngine(make_config(variant=variant), random.Random(3))
    while engine.phase != street:
        seat = engine.current_seat()
        engine.apply_action(seat, folding()(engine, seat))
    return engine


def play_match(engine: TableEngine, choose, discard=lambda engine, seat: []) -> TableEngine:
    while (seat := engine.current_seat()) is not None:
        if engine.phase == engine.variant.draw_phase:
            engine.apply_draw(seat, discard(engine, seat))
        else:
            engine.apply_action(seat, choose(engine, seat))
    return engine


def folding(*folding_seats):
    """Chooser: the given seats fold when facing a bet; everyone else checks or calls."""
    def choose(engine, seat):
        options = {o.action_type: o.action_id for o in engine.legal_actions(seat)}
        if seat in folding_seats and "fold" in options:
            return options["fold"]
        return options.get("check") or options["call"]

    return choose


class StackedRng:
    """Deals `cards` in order: 2 hole cards per seat for seats 0-3, then flop, turn, river."""
    def __init__(self, cards: str):
        self.cards = cards.split()

    def shuffle(self, deck: list[str]) -> None:
        deck[:] = [card for card in deck if card not in self.cards] + self.cards[::-1]


def test_r001_holdem_phases():
    engine = play_match(TableEngine(make_config(hand_limit=1), random.Random(7)), folding())
    assert [len(e.actor_hole_cards) for e in engine.events if e.public_event.event_type == "deal" and e.actor_hole_cards] == [2] * 4
    community_by_phase = {e.public_event.phase: len(e.public_event.table_snapshot["community_cards"]) for e in engine.events}
    assert community_by_phase == {"pre_flop": 0, "flop": 3, "turn": 4, "river": 5, "showdown": 5, "match_end": 5}
    assert list(community_by_phase) == ["pre_flop", "flop", "turn", "river", "showdown", "match_end"]


def test_r001_draw_phases():
    engine = TableEngine(make_config(variant="five_card_draw", hand_limit=1), random.Random(7))
    play_match(engine, folding(), lambda e, seat: list(range(seat)))  # seat n replaces n cards: 0 to 3
    events = [e.public_event for e in engine.events]
    assert [len(e.actor_hole_cards) for e in engine.events if e.public_event.event_type == "deal"] == [5] * 4
    assert list(dict.fromkeys(e.phase for e in events)) == ["pre_draw", "draw", "post_draw", "showdown", "match_end"]
    assert {e.message for e in events if e.event_type == "draw_count"} == {
        "Snake Eyes drew 0", "Shipwreck drew 1", "Scarlett drew 2", "Roadblock drew 3"
    }


def test_r004_draw_log_hides_cards():
    engine = engine_at("draw", "five_card_draw")
    seat = engine.current_seat()
    discarded = engine.hole[seat][:2]
    engine.apply_draw(seat, [0, 1])
    audit, replacements = engine.events[-1], engine.hole[seat][:2]
    assert audit.public_event.message == f"{engine.names[seat]} drew 2"
    assert audit.actor_hole_cards == engine.hole[seat]
    assert replacements != discarded
    assert all(card in audit.private_thought for card in discarded)
    other_seats_view = build_view(engine, (seat + 1) % 4).model_dump_json()
    assert not any(card in other_seats_view for card in discarded + replacements)


@pytest.mark.parametrize("variant", ["texas_holdem", "five_card_draw"], ids=["holdem", "draw"])
def test_r003_chip_conservation(variant):
    hands_played, seed = 0, 0
    messages = []
    while hands_played < 500:
        rng = random.Random(seed)
        engine = play_match(
            TableEngine(make_config(variant=variant), rng),
            lambda e, seat: rng.choice(e.legal_actions(seat)).action_id,
            lambda e, seat: rng.sample(range(5), rng.randint(0, 3)),
        )
        hands_played += engine.events[-1].public_event.hand_number
        seed += 1
        for event in engine.events:
            snapshot = event.public_event.table_snapshot
            assert sum(seat["chips"] for seat in snapshot["seats"]) + snapshot["pot_total"] == 4000
        messages += [event.public_event.message for event in engine.events]
    assert any("All-in" in m for m in messages) and any("side pot" in m for m in messages)


def test_r003_match_ends_after_5_hands():
    engine = play_match(TableEngine(make_config(), random.Random(1)), folding())
    last = engine.events[-1].public_event
    assert (last.event_type, last.hand_number, engine.current_seat()) == ("match_end", 5, None)


@pytest.mark.parametrize("holes, board, folds, final_stacks", [
    pytest.param("Ah Kd 8h 8c Qs Td 4c 5c", "2c 7d 9h Js 3d", (), [980, 1060, 980, 980], id="pair beats high card"),
    pytest.param("Ah 5c 6h 6c 7h 8c Qs Jd", "2c 3d 4h 9s Kd", (), [1060, 980, 980, 980], id="wheel straight beats pair"),
    pytest.param("Ah Kd As Qd 2h 4h 5h 6h", "Ac 7d 9h Js 3d", (), [1060, 980, 980, 980], id="kicker decides equal pairs"),
    pytest.param("2c 3c 4c 5c 6c 7c 8c 9c", "Th Jh Qh Kh Ah", (), [1000, 1000, 1000, 1000], id="board plays, exact split"),
    pytest.param("2c 3c 4c 5c 6c 7c 8c 9c", "Th Jh Qh Kh Ah", (1,), [1003, 990, 1004, 1003], id="odd chip goes left of the button"),
])
def test_r003_showdown_ranking_vectors(holes, board, folds, final_stacks):
    engine = TableEngine(make_config(hand_limit=1), StackedRng(f"{holes} {board}"))
    play_match(engine, folding(*folds))
    assert engine.stacks == final_stacks


@pytest.mark.parametrize("street, wagers, capped", [
    ("pre_flop", ["raise_min"] * 3, True),
    ("pre_flop", ["raise_min"] * 2, False),
    ("flop", ["bet_min"] + ["raise_min"] * 3, True),
    ("flop", ["bet_min"] + ["raise_min"] * 2, False),  # the opening bet is not a raise
])
def test_r003_raise_cap(street, wagers, capped):
    engine = engine_at(street)
    for id_prefix in wagers:
        seat = engine.current_seat()
        options = engine.legal_actions(seat)
        engine.apply_action(seat, next(o.action_id for o in options if o.action_id.startswith(id_prefix)))
    action_types = {o.action_type for o in engine.legal_actions(engine.current_seat())}
    assert (action_types == {"fold", "call"}) if capped else ("raise" in action_types)


# Seat 1 holds the best hand (pocket aces), then seat 0 (king high), seat 3, seat 2.
RANKED_SEATS_CARDS = "Kc Qd Ah Ad 7h 2c 9s 3d 4c 5d 8h Js Tc"


def always_all_in(engine, seat):
    return next(o.action_id for o in engine.legal_actions(seat) if o.action_type == "all_in")


def test_r003_early_end_when_one_seat_holds_chips():
    engine = play_match(TableEngine(make_config(), StackedRng(RANKED_SEATS_CARDS)), always_all_in)
    last = engine.events[-1].public_event
    assert (last.event_type, last.hand_number, engine.stacks) == ("match_end", 1, [0, 4000, 0, 0])


def test_r003_side_pots_go_to_best_eligible_hand():
    def choose(engine, seat):
        if engine.hand_number == 2:
            return always_all_in(engine, seat)
        return folding(1)(engine, seat)  # hand 1: seat 1 folds the best hand, leaving 1050/990/980/980

    engine = play_match(TableEngine(make_config(hand_limit=2), StackedRng(RANKED_SEATS_CARDS)), choose)
    # Hand 2 contributions 1050/990/980/980: seat 1 wins the 3920 main and 20 side pots; seat 0's uncalled 60 returns.
    assert engine.stacks == [60, 3940, 0, 0]


def test_r005_engine_deducts_precomputed_amount():
    seat = TableEngine(make_config(), random.Random(5)).current_seat()
    options = TableEngine(make_config(), random.Random(5)).legal_actions(seat)
    assert {o.action_id: o.amount for o in options}["call_20"] == 20
    for option in options:
        engine = TableEngine(make_config(), random.Random(5))
        stack_before = engine.stacks[seat]
        engine.apply_action(seat, option.action_id)
        assert stack_before - engine.stacks[seat] == option.amount


def test_r008_stream_resumes_after_last_event_id(monkeypatch):
    monkeypatch.setattr(main, "TURN_DELAY_SECONDS", 0)
    client = TestClient(main.app)
    table_id = client.post("/tables", json=make_config().model_dump(mode="json")).json()["table_id"]

    def read_stream(headers=None) -> list[tuple[int, dict]]:
        with client.stream("GET", f"/tables/{table_id}/stream", headers=headers) as response:
            lines = list(response.iter_lines())
        return [(int(a[4:]), json.loads(b[6:])) for a, b in zip(lines[0::3], lines[1::3])]

    events = read_stream()
    assert [event_id for event_id, _ in events] == list(range(len(events)))
    assert events[-1][1]["public_event"]["event_type"] == "match_end"
    resumed = read_stream({"Last-Event-ID": "9"})
    assert resumed == events[10:]


def decision(action_id: str, bluffing: bool = False) -> BettingDecision:
    return BettingDecision(private_thought="", bluffing=bluffing, action_id=action_id, table_talk="")


class ScriptedAgent:  # replies in turn; an Exception reply is raised
    def __init__(self, *replies):
        self.replies = list(replies)

    def decide_bet(self, view):
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    decide_draw = decide_bet


@pytest.mark.parametrize(
    "street, replies, expected_action",
    [
        ("pre_flop", [decision("bet_999999")] * 2, "fold"),
        ("flop", [decision("bet_999999")] * 2, "check"),
        ("flop", [RuntimeError("API down")] * 2, "check"),
        ("flop", [decision("bet_999999"), decision("bet_min_20")], "bet_min_20"),
    ],
    ids=["bad id facing a bet", "bad id with check legal", "agent error", "valid retry is accepted"],
)
def test_r005_invalid_twice_falls_back(street, replies, expected_action):
    engine = engine_at(street)
    view = build_view(engine, engine.current_seat())
    assert main.bet_decision(ScriptedAgent(*replies), view).action_id == expected_action


def test_r005_four_discards_twice_stands_pat():
    view = build_view(TableEngine(make_config(), random.Random(3)), 0)
    four = DrawDecision(private_thought="", discard_indices=[0, 1, 2, 3], table_talk="")
    for replies in ([four] * 2, [RuntimeError("API down"), four]):
        assert main.draw_decision(ScriptedAgent(*replies), view).discard_indices == []


def test_r006_polly_tell_rate():
    shipwreck_first = make_config(seats=[ROSTER[0], ROSTER[2], ROSTER[3], ROSTER[1]])  # Shipwreck acts first

    def squawk_events(seed: int, bluffing: bool) -> list:
        engine = TableEngine(shipwreck_first, random.Random(seed))
        engine.apply_action(3, "call_20", decision("call_20", bluffing))
        return [e for e in build_view(engine, 0).public_history if e.event_type == "tell"]

    assert 0.30 <= sum(bool(squawk_events(seed, True)) for seed in range(1000)) / 1000 <= 0.40
    assert not any(squawk_events(seed, False) for seed in range(50))


@pytest.mark.parametrize("variant", ["texas_holdem", "five_card_draw"], ids=["holdem", "draw"])
def test_r010_heuristic_full_match_legal(variant):
    for seed in range(20):
        rng = random.Random(seed)
        engine = TableEngine(make_config(variant=variant), rng)
        agents = [HeuristicAgent(profile, rng) for profile in engine.config.seats]
        while (seat := engine.current_seat()) is not None:
            view = build_view(engine, seat)
            if engine.phase == engine.variant.draw_phase:
                reply = main.draw_decision(agents[seat], view)
                engine.apply_draw(seat, reply.discard_indices, reply)
            else:
                reply = main.bet_decision(agents[seat], view)
                engine.apply_action(seat, reply.action_id, reply)
            assert reply.private_thought.startswith("Heuristic")  # a legal reply of its own, not the fallback
        assert sum(engine.stacks) == 4000
        assert engine.events[-1].public_event.event_type == "match_end"
