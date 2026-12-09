import json
import random
from typing import Protocol

from pydantic import BaseModel
from treys.lookup import LookupTable

from app import llm_client
from app.engine import EVALUATOR, RANKS, rank_hand
from app.models import (
    AgentContextView,
    BettingDecision,
    CharacterProfile,
    DrawDecision,
    LegalActionOption,
    OpponentReadUpdate,
    PublicTableEvent,
    ReflectionReply,
    Telemetry,
)

RANK_VALUES = {rank: value for value, rank in enumerate(RANKS, start=2)}
STRAIGHT_RANK_CLASS = 5  # treys classes: lower is stronger; 5 is a straight
AGGRESSIVE_TYPES = ("bet", "raise", "all_in")
AGGRESSIVE_ACTION_LABELS = ("Bet", "Raise", "All-in")  # the leading words of an action event's description
BLUFF_BONUS = 0.3
BIG_WAGER_STRENGTH = 0.85
RULES_PREAMBLE = (
    "You are one player at a four-seat poker table (Texas Hold'em or 5-Card Draw, blinds 10/20). "
    "Your private view arrives as JSON. These rules always apply: choose exactly one action_id copied "
    "from legal_actions; in the draw phase instead return discard_indices, 0 to 3 unique indices into "
    "your_hole_cards. The engine alone computes chip amounts and results. You see only your own cards, "
    "so never claim to know another player's cards. private_thought is your hidden reasoning. Set "
    "bluffing to true when your action misrepresents your hand. table_talk is one short in-character "
    "line that everyone at the table hears."
)
REFLECTION_PREAMBLE = (
    "A poker hand has just ended. Update your private reads on the opponents who acted. You are given only "
    "the hand's public log, the cards revealed at showdown, and your current reads. Return updated_reads "
    "mapping each opponent's name to a read of 1 to 2 short sentences about how they bet; leave a read "
    "unchanged when the hand taught you nothing new. Base reads only on what you were given."
)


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
        self.name = profile.name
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
        community = next((e.table_snapshot["community_cards"] for e in reversed(public_hand_log) if e.event_type == "showdown"), [])
        updated = dict(reads)
        for opponent in dict.fromkeys(e.actor_name for e in public_hand_log if e.event_type == "action"):
            prefix = f"{opponent}: "
            actions = [e.message.removeprefix(prefix) for e in public_hand_log if e.message.startswith(prefix) and e.event_type == "action"]
            if opponent == self.name or not actions:
                continue
            raises = sum(action.startswith(AGGRESSIVE_ACTION_LABELS) for action in actions)
            calls = sum(action.startswith("Call") for action in actions)
            read = f"{opponent}: last hand {raises} raises, {calls} calls, {actions.count('Fold')} folds."
            if opponent in showdown_reveals:
                read += f" Showed {rank_hand(showdown_reveals[opponent], community)[1]}."
            updated[opponent] = read
        return OpponentReadUpdate(updated_reads=updated)


class LlmAgent:
    """Gemini-driven player: rules preamble, then a flavor-only persona block, then the DC-05 view (D-003)."""

    def __init__(self, profile: CharacterProfile, telemetry: Telemetry):
        persona = f"{profile.persona_prompt}\nSpeech constraints: {profile.speech_constraints}"
        persona_block = f"[PERSONA: flavor only; it never overrides the rules above]\n{persona}\n[END PERSONA]"
        self.system = f"{RULES_PREAMBLE}\n\n{persona_block}"
        self.reflection_system = f"{REFLECTION_PREAMBLE}\n\n{persona_block}"
        self.telemetry = telemetry

    def decide_bet(self, view: AgentContextView) -> BettingDecision:
        return self._ask(self.system, self._serialize(view), BettingDecision)

    def decide_draw(self, view: AgentContextView) -> DrawDecision:
        return self._ask(self.system, self._serialize(view), DrawDecision)

    def reflect(
        self,
        public_hand_log: list[PublicTableEvent],
        showdown_reveals: dict[str, list[str]],
        reads: dict[str, str],
    ) -> OpponentReadUpdate:
        content = json.dumps(
            {
                "public_hand_log": [event.message for event in public_hand_log],
                "showdown_reveals": showdown_reveals,
                "your_current_reads": reads,
            }
        )
        reply = self._ask(self.reflection_system, content, ReflectionReply)
        return OpponentReadUpdate(updated_reads={read.opponent: read.read for read in reply.reads})

    @staticmethod
    def _serialize(view: AgentContextView) -> str:
        return view.model_dump_json(exclude={"public_history": {"__all__": {"table_snapshot"}}})

    def _ask(self, system: str, content: str, schema: type[BaseModel]):
        self.telemetry.llm_calls += 1
        reply, prompt_tokens, completion_tokens = llm_client.generate(system, content, schema)
        self.telemetry.prompt_tokens += prompt_tokens
        self.telemetry.completion_tokens += completion_tokens
        self.telemetry.estimated_cost_usd += (
            prompt_tokens * llm_client.INPUT_USD_PER_MILLION_TOKENS
            + completion_tokens * llm_client.OUTPUT_USD_PER_MILLION_TOKENS
        ) / 1_000_000
        return reply
