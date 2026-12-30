from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FileDecision(BaseModel):
    model_config = ConfigDict(frozen=True)

    action: Literal["keep", "move", "quarantine"]
    target_folder: str
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str = Field(min_length=1)


def validate_decision(
    decision: FileDecision, approved_folders: tuple[str, ...], confidence_threshold: float
) -> FileDecision:
    if decision.confidence < confidence_threshold:
        return review_decision(decision.confidence, decision.reason)
    if decision.action == "quarantine":
        return decision.model_copy(update={"target_folder": "_Quarantine"})
    if decision.target_folder not in approved_folders:
        return review_decision(decision.confidence, decision.reason)
    return decision


def review_decision(confidence: float, reason: str) -> FileDecision:
    return FileDecision(
        action="move", target_folder="_Review", confidence=confidence, reason=reason
    )
