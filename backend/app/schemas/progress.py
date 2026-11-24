"""Schema cho tiến bộ theo từng tuần (FR07)."""

from typing import Annotated

from pydantic import BaseModel, Field

from app.models.enums import WeekState
from app.schemas.common import Percent, PercentOrNull, Timestamp, Trend


class WeekTopic(BaseModel):
    topic_id: int
    name: str
    avg_pct: Percent
    done: Annotated[int, Field(ge=1)]


class WeekProgress(BaseModel):
    week_no: Annotated[int, Field(ge=1)]
    state: WeekState
    avg_pct: PercentOrNull
    assessments_done: Annotated[int, Field(ge=0)]
    assessments_assigned: Annotated[int, Field(ge=0)]
    by_topic: list[WeekTopic]


class WeeklyProgress(BaseModel):
    as_of: Timestamp
    current_week: Annotated[int, Field(ge=0)]
    total_weeks: Annotated[int, Field(ge=1)]
    trend: Trend
    weeks: list[WeekProgress]
