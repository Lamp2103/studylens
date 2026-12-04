"""Schema cho phân tích điểm mạnh, điểm yếu theo nhóm nhãn (FR04)."""

from pydantic import BaseModel

from app.schemas.common import Timestamp, TopicStat


class Thresholds(BaseModel):
    strong_min_pct: int | float
    medium_min_pct: int | float
    min_assessments: int


class TopicGroups(BaseModel):
    strong: list[TopicStat]
    medium: list[TopicStat]
    weak: list[TopicStat]
    insufficient: list[TopicStat]
    no_data: list[TopicStat]


class StrengthsWeaknesses(BaseModel):
    as_of: Timestamp
    thresholds: Thresholds
    groups: TopicGroups
