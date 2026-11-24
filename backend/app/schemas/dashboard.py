"""Schema cho tổng quan Dashboard (FR02)."""

from typing import Annotated

from pydantic import BaseModel, Field

from app.schemas.common import (
    Completion,
    CourseRef,
    Percent,
    PercentOrNull,
    Timestamp,
    Trend,
)


class StudyTime(BaseModel):
    total_minutes: Annotated[int, Field(ge=0)]
    current_week_minutes: Annotated[int, Field(ge=0)]


class LabelCounts(BaseModel):
    strong: Annotated[int, Field(ge=0)]
    medium: Annotated[int, Field(ge=0)]
    weak: Annotated[int, Field(ge=0)]
    insufficient: Annotated[int, Field(ge=0)]
    no_data: Annotated[int, Field(ge=0)]


class TopicHighlight(BaseModel):
    id: int
    name: str
    avg_pct: Percent


class DashboardSummary(BaseModel):
    as_of: Timestamp
    is_synthetic: bool
    course: CourseRef
    current_week: Annotated[int, Field(ge=0)]
    total_weeks: Annotated[int, Field(ge=1)]
    average_pct: PercentOrNull
    completion: Completion
    trend: Trend
    study_time: StudyTime
    label_counts: LabelCounts
    lowest_topic: TopicHighlight | None
    highest_topic: TopicHighlight | None
