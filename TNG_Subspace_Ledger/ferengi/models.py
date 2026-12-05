"""Ferengi field constraints and record shapes, plus the error every layer raises."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

ContractState = Literal["NEGOTIATING", "EXECUTED", "DISPUTED", "LIQUIDATED"]
Latinum = Annotated[Decimal, Field(max_digits=14, decimal_places=2)]
Text = Annotated[str, Field(min_length=1)]


class Problem(Exception):
    """A failure that is returned to the caller as RFC 9457 problem details."""

    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


class ClosedModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewLog(ClosedModel):
    sector: Text
    latinum_net: Latinum
    contract_state: ContractState
    cargo_manifest: dict[str, Any] = Field(default_factory=dict)
    summary: Text


class VersionedRequest(ClosedModel):
    version: int = Field(ge=1)


class LogPatch(VersionedRequest):
    latinum_net: Latinum | None = None
    contract_state: ContractState | None = None
    cargo_manifest: dict[str, Any] | None = None
    summary: Text | None = None

    @model_validator(mode="after")
    def require_changes(self) -> Self:
        changes = self.model_dump(exclude={"version"}, exclude_unset=True)
        if not changes or None in changes.values():
            raise ValueError("an update needs version plus at least one mutable field, none of them null")
        return self


class CargoManifest(ClosedModel):
    commodity: Text
    quantity: int


class SynthesizedEscalation(ClosedModel):
    latinum_net: Latinum
    contract_state: ContractState
    cargo_manifest: CargoManifest
    summary: Text


class SynthesizedLog(SynthesizedEscalation):
    sector: Text


class LogRecord(BaseModel):
    id: int
    sector: str
    latinum_net: Decimal
    contract_state: str
    cargo_manifest: dict[str, Any]
    summary: str
    version: int
    created_at: datetime
    updated_at: datetime


class TokenUsage(BaseModel):
    promptTokenCount: int
    candidatesTokenCount: int
