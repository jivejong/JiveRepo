import random

from treys import Card, Evaluator

from app.models import (
    BettingDecision,
    DrawDecision,
    LegalActionOption,
    OmniscientAuditEvent,
    PublicTableEvent,
    TableConfig,
    Telemetry,
)

RANKS = "23456789TJQKA"
SUITS = "cdhs"
MAX_RAISES = 3
EVALUATOR = Evaluator()


def rank_hand(hole_cards: list[str], community_cards: list[str]) -> tuple[int, str]:
    """Best five-card rank (lower is stronger) and its name, from 5 cards or any 2 + 3-5 split."""
    rank = EVALUATOR.evaluate(
        [Card.new(card) for card in community_cards],
        [Card.new(card) for card in hole_cards],
    )
    return rank, EVALUATOR.class_to_string(EVALUATOR.get_rank_class(rank))


class HoldemVariant:
    hole_card_count = 2
    # (phase, community cards dealt on entering it)
    streets = (("pre_flop", 0), ("flop", 3), ("turn", 1), ("river", 1))
    draw_phase = None


class DrawVariant:
    hole_card_count = 5
    streets = (("pre_draw", 0), ("draw", 0), ("post_draw", 0))
    draw_phase = "draw"  # a non-betting street where every live seat replaces 0-3 cards


VARIANTS = {"texas_holdem": HoldemVariant, "five_card_draw": DrawVariant}


def _option(action_type: str, amount: int, size: str = "") -> LegalActionOption:
    parts = [action_type]
    if size:
        parts.append(size)
    if amount:
        parts.append(str(amount))
    label = action_type.replace("_", "-").capitalize()
    description = f"{label} {amount}" if amount else label
    if size:
        description += f" ({size})"
    return LegalActionOption(
        action_id="_".join(parts), action_type=action_type, amount=amount, description=description
    )


def _fit_to_stack(options: list[LegalActionOption], stack: int, add_all_in: bool) -> list[LegalActionOption]:
    """Replace options the stack cannot cover with all-in; of equal amounts keep the first id."""
    fitted: list[LegalActionOption] = []
    amounts: set[int] = set()
    for option in options:
        if option.amount >= stack:
            option = _option("all_in", stack)
        if option.amount not in amounts:
            amounts.add(option.amount)
            fitted.append(option)
    if add_all_in and stack not in amounts:
        fitted.append(_option("all_in", stack))
    return fitted


class TableEngine:
    """Deterministic dealer. Advances only through apply_action; every event lands in self.events."""

    def __init__(self, config: TableConfig, rng: random.Random):
        self.config = config
        self.rng = rng
        self.variant = VARIANTS[config.variant]()
        self.names = [seat.name for seat in config.seats]
        self.stacks = [config.starting_chips] * len(config.seats)
        self.events: list[OmniscientAuditEvent] = []
        self.telemetry = Telemetry()
        self.reads: dict[str, dict[str, str]] = {name: {} for name in self.names}  # reader -> opponent -> read
        self.hand_number = 0
        self.button = -1
        self.pending: list[int] = []
        self._start_hand()

    def current_seat(self) -> int | None:
        return self.pending[0] if self.pending else None

    def legal_actions(self, seat: int) -> list[LegalActionOption]:
        if self.phase == self.variant.draw_phase:
            return []
        to_call = max(self.round_bets) - self.round_bets[seat]
        if to_call == 0:
            options = [_option("check", 0)]
            wager_type, min_wager = "bet", self.config.big_blind
        else:
            options = [_option("fold", 0), _option("call", to_call)]
            wager_type, min_wager = "raise", max(self.last_increment, self.config.big_blind)
        can_raise = self.raises < MAX_RAISES
        if can_raise:
            pot_after_call = self.pot + to_call
            options += [
                _option(wager_type, to_call + min_wager, "min"),
                _option(wager_type, to_call + pot_after_call // 2, "half"),
                _option(wager_type, to_call + pot_after_call, "pot"),
            ]
        return _fit_to_stack(options, self.stacks[seat], add_all_in=can_raise)

    def apply_action(self, seat: int, action_id: str, decision: BettingDecision | None = None) -> None:
        option = {o.action_id: o for o in self.legal_actions(seat)}[action_id]
        self.pending.remove(seat)
        if option.action_type == "fold":
            self.folded[seat] = True
        else:
            self._bet(seat, option.amount)
        audit = {}
        if decision is not None:
            reads = self.reads[self.names[seat]]
            audit = {
                "private_thought": decision.private_thought,
                "bluffing": decision.bluffing,
                "opponent_reads_snapshot": {self.names[seat]: dict(reads)} if reads else None,
            }
        self._emit("action", seat, f"{self.names[seat]}: {option.description}", **audit)
        if decision is not None:
            self._say(seat, decision.table_talk)
            if decision.bluffing:
                self._roll_tell(seat)
        self._advance()

    def apply_draw(self, seat: int, discard_indices: list[int], decision: DrawDecision | None = None) -> None:
        """Replace the chosen hole cards from the deck; only the actor's audit event shows which cards."""
        self.pending.remove(seat)
        discarded = [self.hole[seat][index] for index in discard_indices]
        for index in discard_indices:
            self.hole[seat][index] = self.deck.pop()
        drawn = [self.hole[seat][index] for index in discard_indices]
        thought = f"Discarded {' '.join(discarded) or 'none'}; drew {' '.join(drawn) or 'none'}."
        if decision is not None:
            thought = f"{decision.private_thought} {thought}"
            self._say(seat, decision.table_talk)
        self._emit("draw_count", seat, f"{self.names[seat]} drew {len(discard_indices)}",
                   private_thought=thought, actor_hole_cards=self.hole[seat])
        self._advance()

    def _say(self, seat: int, table_talk: str) -> None:
        if table_talk:
            self._emit("table_talk", seat, f"{self.names[seat]}: {table_talk}")

    def _roll_tell(self, seat: int) -> None:
        """Shipwreck's Polly squawks at the profile's probability when the seat bluffed."""
        profile = self.config.seats[seat]
        if "polly_bluff_tell" in profile.hooks and self.rng.random() < profile.hook_config["probability"]:
            self._emit("tell", seat, f"Polly squawks on {self.names[seat]}'s shoulder!")

    def _start_hand(self) -> None:
        seat_count = len(self.stacks)
        self.hand_number += 1
        self.folded = [stack == 0 for stack in self.stacks]  # busted seats sit out
        self.button = self._seats_from(self.button + 1)[0]
        in_hand = self._seats_from(0)
        small_blind_seat = self.button if len(in_hand) == 2 else self._seats_from(self.button + 1)[0]
        big_blind_seat = self._seats_from(small_blind_seat + 1)[0]
        self.pot = 0
        self.contributed = [0] * seat_count
        self.community: list[str] = []
        self.street = 0
        self.phase = self.variant.streets[0][0]
        self._reset_round()
        self.deck = [rank + suit for rank in RANKS for suit in SUITS]
        self.rng.shuffle(self.deck)
        self.hole = [
            [] if self.folded[seat] else [self.deck.pop() for _ in range(self.variant.hole_card_count)]
            for seat in range(seat_count)
        ]
        for seat in in_hand:
            self._emit("deal", seat, f"{self.names[seat]} is dealt {self.variant.hole_card_count} hole cards",
                       actor_hole_cards=self.hole[seat])
        self._post_blind(small_blind_seat, self.config.small_blind, "small")
        self._post_blind(big_blind_seat, self.config.big_blind, "big")
        self.pending = self._acting_seats_from(big_blind_seat + 1)
        self._advance()

    def _reset_round(self) -> None:
        self.round_bets = [0] * len(self.stacks)
        self.raises = 0
        self.last_increment = 0

    def _post_blind(self, seat: int, blind: int, kind: str) -> None:
        amount = min(blind, self.stacks[seat])
        self._put_in(seat, amount)
        self._emit("action", seat, f"{self.names[seat]} posts the {kind} blind {amount}")

    def _put_in(self, seat: int, amount: int) -> None:
        self.stacks[seat] -= amount
        self.round_bets[seat] += amount
        self.contributed[seat] += amount
        self.pot += amount

    def _bet(self, seat: int, amount: int) -> None:
        """Move chips for an action; raising the current bet reopens the action for every other seat."""
        previous_bet = max(self.round_bets)
        self._put_in(seat, amount)
        increase = self.round_bets[seat] - previous_bet
        if increase > 0:
            if previous_bet > 0:  # the opening bet is not a raise
                self.raises += 1
            self.last_increment = increase
            self.pending = [other for other in self._acting_seats_from(seat + 1) if other != seat]

    def _seats_from(self, first: int) -> list[int]:
        """Seats still in the hand, clockwise starting at `first`."""
        seat_count = len(self.stacks)
        ordered = [(first + offset) % seat_count for offset in range(seat_count)]
        return [seat for seat in ordered if not self.folded[seat]]

    def _acting_seats_from(self, first: int) -> list[int]:
        return [seat for seat in self._seats_from(first) if self.stacks[seat] > 0]

    def _advance(self) -> None:
        """Moves the hand on until a seat must act or the hand is over."""
        while True:
            live = self._seats_from(0)
            if len(live) == 1:
                self._settle({live[0]: 0})
                break
            if self.pending:
                return
            self._reset_round()
            if self.street == len(self.variant.streets) - 1:
                self._settle(self._showdown())
                break
            self._deal_next_street()
        self._finish_hand()

    def _deal_next_street(self) -> None:
        self.street += 1
        self.phase, card_count = self.variant.streets[self.street]
        if card_count:
            new_cards = [self.deck.pop() for _ in range(card_count)]
            self.community += new_cards
            self._emit("deal", None, f"{self.phase.capitalize()}: {' '.join(new_cards)}")
        if self.phase == self.variant.draw_phase:
            self.pending = self._seats_from(self.button + 1)  # all-in seats draw too
        else:
            acting = self._acting_seats_from(self.button + 1)
            self.pending = acting if len(acting) >= 2 else []  # nobody to bet against: run the board out

    def _showdown(self) -> dict[int, int]:
        self.phase = "showdown"
        ranks = {}
        for seat in self._seats_from(0):
            ranks[seat], hand_name = rank_hand(self.hole[seat], self.community)
            self._emit("showdown", seat, f"{self.names[seat]} shows {' '.join(self.hole[seat])}: {hand_name}")
        return ranks

    def _settle(self, ranks: dict[int, int]) -> None:
        """Award the main pot and each side pot to its best eligible hands, then clear the pot.

        Pot levels come from the live seats' total contributions. Equal hands split a pot evenly,
        and odd chips go one each to the first winners left of the button.
        """
        awards = []
        previous_level = 0
        for index, level in enumerate(sorted({self.contributed[seat] for seat in ranks})):
            amount = sum(min(paid, level) - min(paid, previous_level) for paid in self.contributed)
            eligible = [seat for seat in ranks if self.contributed[seat] >= level]
            best_rank = min(ranks[seat] for seat in eligible)
            winners = [
                seat for seat in self._seats_from(self.button + 1) if seat in eligible and ranks[seat] == best_rank
            ]
            share, odd_chips = divmod(amount, len(winners))
            label = "main pot" if index == 0 else f"side pot {index}"
            for position, seat in enumerate(winners):
                awards.append((seat, share + (1 if position < odd_chips else 0), label))
            previous_level = level
        for seat, amount, _ in awards:
            self.stacks[seat] += amount
        self.pot = 0
        for seat, amount, label in awards:
            self._emit("pot_award", seat, f"{self.names[seat]} wins {amount} ({label})")

    def _finish_hand(self) -> None:
        seats_with_chips = sum(stack > 0 for stack in self.stacks)
        if self.hand_number == self.config.hand_limit or seats_with_chips == 1:
            self._end_match()
        else:
            self._start_hand()

    def _end_match(self) -> None:
        self.phase = "match_end"
        self.pending = []
        standings = ", ".join(f"{name} {chips}" for name, chips in zip(self.names, self.stacks))
        winners = ", ".join(name for name, chips in zip(self.names, self.stacks) if chips == max(self.stacks))
        self._emit("match_end", None, f"Match over. Winner: {winners}. Final stacks: {standings}")

    def _emit(self, event_type: str, seat: int | None, message: str, **audit_fields) -> None:
        public_event = PublicTableEvent(
            event_id=len(self.events),
            hand_number=self.hand_number,
            phase=self.phase,
            actor_name="Dealer" if seat is None else self.names[seat],
            event_type=event_type,
            message=message,
            table_snapshot=self.snapshot(),
        )
        self.events.append(OmniscientAuditEvent(public_event=public_event, **audit_fields))

    def snapshot(self) -> dict:
        return {
            "hand_number": self.hand_number,
            "phase": self.phase,
            "pot_total": self.pot,
            "community_cards": list(self.community),
            "telemetry": self.telemetry.model_dump(),
            "seats": [
                {
                    "seat_index": seat,
                    "name": self.names[seat],
                    "chips": self.stacks[seat],
                    "current_bet": self.round_bets[seat],
                    "is_folded": self.folded[seat],
                    "is_all_in": self.stacks[seat] == 0 and not self.folded[seat],
                    "is_dealer": seat == self.button,
                    "cards_in_hand": 0 if self.folded[seat] else self.variant.hole_card_count,
                }
                for seat in range(len(self.stacks))
            ],
        }
