"""Schema cho danh sách chủ đề và kết quả chi tiết theo chủ đề (FR03, FR04)."""

from typing import Annotated

from pydantic import BaseModel, Field

from app.models.enums import AssessmentStatus, AssessmentType
from app.schemas.common import (
    Date,
    Percent,
    Timestamp,
    TimestampOrNull,
    TopicStat,
)


class TopicList(BaseModel):
    as_of: Timestamp
    items: list[TopicStat]


class AttemptItem(BaseModel):
    id: int
    attempt_no: Annotated[int, Field(ge=1)]
    score: Annotated[float, Field(ge=0)]
    pct: Percent
    wrong_count: Annotated[int, Field(ge=0)]
    started_at: TimestampOrNull
    completed_at: Timestamp
    duration_seconds: Annotated[int, Field(ge=0)] | None


class AssessmentProgress(BaseModel):
    assessment_id: int
    title: str
    type: AssessmentType
    week_no: Annotated[int, Field(ge=1)]
    total_questions: Annotated[int, Field(ge=1)]
    max_score: Annotated[float, Field(gt=0)]
    due_date: Date | None
    status: AssessmentStatus
    latest: AttemptItem | None
    attempts: list[AttemptItem]


class TopicResults(BaseModel):
    as_of: Timestamp
    current_week: Annotated[int, Field(ge=0)]
    topic: TopicStat
    assessments: list[AssessmentProgress]
