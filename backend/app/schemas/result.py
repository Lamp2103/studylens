"""Schema cho ghi nhận kết quả làm bài mới (FR08)."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import Timestamp
from app.schemas.topic import AttemptItem


class ResultCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    assessment_id: Annotated[int, Field(ge=1)]
    score: Annotated[float, Field(ge=0)]
    wrong_count: Annotated[int, Field(ge=0)]
    started_at: Timestamp | None = None
    completed_at: Timestamp | None = None
    duration_seconds: Annotated[int, Field(ge=0)] | None = None


class CreatedResult(AttemptItem):
    assessment_id: int
    max_score: Annotated[float, Field(gt=0)]


class ResultCreated(BaseModel):
    result: CreatedResult
    recommendations_regenerated: bool
