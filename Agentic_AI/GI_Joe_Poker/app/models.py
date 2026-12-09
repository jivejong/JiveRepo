from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class BaseStrategy(BaseModel):
    tightness: float = Field(ge=0, le=1)
    aggression: float = Field(ge=0, le=1)
    bluff_frequency: float = Field(ge=0, le=1)
    archetype_label: str


class CharacterProfile(BaseModel):  # DC-02
    character_id: str
    name: str
    roster: Literal["gi_joe", "custom"]
    persona_prompt: str
    speech_constraints: str
    base_strategy: BaseStrategy
    sample_table_talk: str
    hooks: list[str]
    hook_config: dict[str, Any]


class ForgeRequest(BaseModel):  # DC-07
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=40)
    short_description: str = Field(min_length=1, max_length=250)
    archetype_override: str | None = Field(default=None, max_length=40)


class ForgedPersona(BaseModel):
    """The part of DC-02 the LLM writes; the server sets the rest, and hook_config is left out because the
    Gemini Developer API rejects open maps."""

    persona_prompt: str
    speech_constraints: str
    base_strategy: BaseStrategy
    sample_table_talk: str


class TableConfig(BaseModel):  # DC-01
    variant: Literal["texas_holdem", "five_card_draw"]
    mode: Literal["play", "spectate"]
    human_name: str | None
    seats: list[CharacterProfile] = Field(min_length=3, max_length=4)
    hand_limit: int = Field(default=5, gt=0)
    starting_chips: int = Field(default=1000, gt=0)
    small_blind: int = Field(default=10, gt=0)
    big_blind: int = Field(default=20, gt=0)


class LegalActionOption(BaseModel):  # DC-03
    action_id: str
    action_type: Literal["fold", "check", "call", "bet", "raise", "all_in"]
    amount: int = Field(ge=0)
    description: str


class PublicTableEvent(BaseModel):  # DC-06
    event_id: int
    hand_number: int
    phase: str
    actor_name: str
    event_type: Literal[
        "deal", "action", "draw_count", "table_talk", "tell", "showdown", "pot_award", "match_end"
    ]
    message: str
    table_snapshot: dict[str, Any]


class OmniscientAuditEvent(BaseModel):  # DC-06
    public_event: PublicTableEvent
    private_thought: str | None = None
    bluffing: bool | None = None
    actor_hole_cards: list[str] | None = None
    opponent_reads_snapshot: dict[str, dict[str, str]] | None = None


class SeatSummary(BaseModel):  # DC-05 players[]
    seat_index: int
    name: str
    chips: int
    current_bet: int
    is_folded: bool
    is_all_in: bool
    is_dealer: bool
    cards_in_hand: int


class AgentContextView(BaseModel):  # DC-05
    variant: str
    hand_number: int
    phase: str
    your_name: str
    your_hole_cards: list[str]
    community_cards: list[str]
    your_chips: int
    pot_total: int
    to_call: int
    players: list[SeatSummary]
    legal_actions: list[LegalActionOption]
    public_history: list[PublicTableEvent]
    your_opponent_reads: dict[str, str] = {}


class Telemetry(BaseModel):  # DC-08
    llm_calls: int = Field(default=0, ge=0)
    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    estimated_cost_usd: float = Field(default=0, ge=0)
    fallback_mode: bool = True  # False only while LLM agents play


class ControlRequest(BaseModel):  # D-007
    command: Literal["pause", "resume", "step"]


class PlayStreamMessage(BaseModel):  # D-002: everything a Play Mode client is sent per event
    public_event: PublicTableEvent
    seat_view: AgentContextView
    your_turn: bool


class ActionRequest(BaseModel):  # D-007
    action_id: str | None = None
    discard_indices: list[int] | None = None


class BettingDecision(BaseModel):  # DC-04
    private_thought: str
    bluffing: bool
    action_id: str
    table_talk: str


class DrawDecision(BaseModel):  # DC-04
    private_thought: str
    discard_indices: list[int]
    table_talk: str


class OpponentReadUpdate(BaseModel):  # DC-04
    updated_reads: dict[str, str]


class OpponentRead(BaseModel):
    opponent: str
    read: str


class ReflectionReply(BaseModel):
    """DC-04's OpponentReadUpdate as a list, because the Gemini Developer API rejects schemas with open maps."""

    reads: list[OpponentRead]
