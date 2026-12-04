"""Schema cho gợi ý ôn tập kèm lý do và số liệu căn cứ (FR05, FR06)."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import (
    EmptyReason,
    ReasonCode,
    RecommendationStatus,
    RecommendationType,
)
from app.schemas.common import (
    Percent,
    PercentOrNull,
    Timestamp,
    TopicRef,
    TopicTrend,
)


class Reason(BaseModel):
    code: ReasonCode
    detail: str


class RecommendationMetrics(BaseModel):
    avg_pct: PercentOrNull
    done: Annotated[int, Field(ge=0)]
    wrong_total: Annotated[int, Field(ge=0)]
    total_questions: Annotated[int, Field(ge=0)]
    wrong_rate_pct: PercentOrNull
    trend: TopicTrend


class AssessmentRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str


class Recommendation(BaseModel):
    id: int
    rank: Annotated[int, Field(ge=1)]
    type: RecommendationType
    topic: TopicRef
    assessment: AssessmentRef | None
    priority_score: Percent
    reason_text: str
    reasons: Annotated[list[Reason], Field(min_length=1)]
    metrics: RecommendationMetrics
    resource_url: str | None
    status: RecommendationStatus
    generated_at: Timestamp


class RecommendationList(BaseModel):
    as_of: Timestamp
    items: Annotated[list[Recommendation], Field(max_length=5)]
    empty_reason: EmptyReason | None
