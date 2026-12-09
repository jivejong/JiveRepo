import random
from typing import Protocol

from treys.lookup import LookupTable

from app.engine import EVALUATOR, RANKS, rank_hand
from app.models import (
    AgentContextView,
    BettingDecision,
    CharacterProfile,
    DrawDecision,
    LegalActionOption,
    OpponentReadUpdate,
    PublicTableEvent,
)

RANK_VALUES = {rank: value for value, rank in enumerate(RANKS, start=2)}
STRAIGHT_RANK_CLASS = 5  # treys classes: lower is stronger; 5 is a straight
AGGRESSIVE_TYPES = ("bet", "raise", "all_in")
BLUFF_BONUS = 0.3
BIG_WAGER_STRENGTH = 0.85


class Agent(Protocol):
    def decide_bet(self, view: AgentContextView) -> BettingDecision: ...

    def decide_draw(self, view: AgentContextView) -> DrawDecision: ...

    def reflect(
        self,
        public_hand_log: list[PublicTableEvent],
        showdown_reveals: dict[str, list[str]],
        reads: dict[str, str],
    ) -> OpponentReadUpdate: ...


def preflop_strength(hole_cards: list[str]) -> float:
    high, low = sorted((RANK_VALUES[card[0]] for card in hole_cards), reverse=True)
    if high == low:
        return 0.5 + high / 28
    strength = (high + low) / 28
    if hole_cards[0][1] == hole_cards[1][1]:
        strength += 0.05
    if high - low == 1:
        strength += 0.05
    return strength


def hand_strength(hole_cards: list[str], community_cards: list[str]) -> float:
    if len(hole_cards) + len(community_cards) < 5:
        return preflop_strength(hole_cards)
    rank, _ = rank_hand(hole_cards, community_cards)
    return 1 - rank / LookupTable.MAX_HIGH_CARD


def find_option(options: list[LegalActionOption], *id_prefixes: str) -> LegalActionOption | None:
    """The first option matching the earliest prefix that matches any option."""
    for prefix in id_prefixes:
        for option in options:
            if option.action_id.startswith(prefix):
                return option
    return None


class HeuristicAgent:
    """Zero-LLM player driven by its profile's strategy sliders."""

    def __init__(self, profile: CharacterProfile, rng: random.Random):
        self.strategy = profile.base_strategy
        self.table_talk = profile.sample_table_talk
        self.rng = rng

    def decide_bet(self, view: AgentContextView) -> BettingDecision:
        strength = hand_strength(view.your_hole_cards, view.community_cards)
        bluffing = self.rng.random() < self.strategy.bluff_frequency
        option = self._choose_option(view, strength + (BLUFF_BONUS if bluffing else 0))
        return BettingDecision(
            private_thought=f"Heuristic: strength {strength:.2f}",
            bluffing=bluffing and option.action_type in AGGRESSIVE_TYPES,
            action_id=option.action_id,
            table_talk=self.table_talk,
        )

    def _choose_option(self, view: AgentContextView, effective_strength: float) -> LegalActionOption:
        stay_in = find_option(view.legal_actions, "check", "call", "all_in")
        if view.to_call > 0 and effective_strength < self.strategy.tightness * 0.5:
            return find_option(view.legal_actions, "fold")
        if effective_strength > 1 - self.strategy.aggression * 0.5:
            sizes = ("raise_pot", "bet_pot") if effective_strength > BIG_WAGER_STRENGTH else ("raise_min", "bet_min")
            return find_option(view.legal_actions, *sizes) or stay_in
        return stay_in

    def decide_draw(self, view: AgentContextView) -> DrawDecision:
        cards = view.your_hole_cards
        rank, _ = rank_hand(cards, [])
        discards: list[int] = []
        if EVALUATOR.get_rank_class(rank) > STRAIGHT_RANK_CLASS:
            ranks = [card[0] for card in cards]
            unpaired = [i for i in range(len(cards)) if ranks.count(ranks[i]) == 1]
            lowest_first = sorted(unpaired, key=lambda i: RANK_VALUES[ranks[i]])
            discards = sorted(lowest_first[:3])
        return DrawDecision(
            private_thought=f"Heuristic: drawing {len(discards)}", discard_indices=discards, table_talk=self.table_talk
        )

    def reflect(
        self,
        public_hand_log: list[PublicTableEvent],
        showdown_reveals: dict[str, list[str]],
        reads: dict[str, str],
    ) -> OpponentReadUpdate:
        return OpponentReadUpdate(updated_reads=reads)
