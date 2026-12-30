from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FileDecision(BaseModel):
    model_config = ConfigDict(frozen=True)

    action: Literal["keep", "move", "quarantine"]
    target_folder: str
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str = Field(min_length=1)
