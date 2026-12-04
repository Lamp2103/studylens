"""Các kiểu dữ liệu và schema dùng chung theo docs/03-api/openapi.yaml."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import (
    AssessmentStatus,
    AssessmentType,
    EmptyReason,
    ErrorCode,
    Label,
    ReasonCode,
    RecommendationStatus,
    RecommendationType,
    Role,
    TrendStatus,
    WeekState,
)

# ------------------------------------------------------------------ kiểu cơ bản
Timestamp = Annotated[
    str,
    Field(
        pattern=r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$",
        description="Thời điểm, ISO 8601 UTC, đúng 3 chữ số mili giây, kết thúc bằng `Z`.",
        examples=["2026-11-12T11:00:00.000Z"],
    ),
]

Date = Annotated[
    str,
    Field(
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="Ngày `YYYY-MM-DD`.",
        examples=["2026-10-12"],
    ),
]

Percent = Annotated[
    float,
    Field(
        ge=0,
        le=100,
        description="Phần trăm từ 0 đến 100, làm tròn 1 chữ số thập phân.",
    ),
]

PercentOrNull = Percent | None

DeltaPct = (
    Annotated[
        float,
        Field(
            ge=-100,
            le=100,
            description=(
                "Chênh lệch theo điểm phần trăm (có dấu), 1 chữ số thập phân. "
                "`null` khi chưa đủ dữ liệu để so sánh."
            ),
        ),
    ]
    | None
)

TimestampOrNull = Timestamp | None


# ------------------------------------------------------------------ thành phần dùng chung
class CourseRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str


class TopicRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class Trend(BaseModel):
    """Xu hướng theo tuần của cả môn (metrics-definition.md mục 4.7)."""

    status: TrendStatus
    delta_pct: DeltaPct
    latest_week: int | None
    previous_week: int | None


class TopicTrend(BaseModel):
    """Xu hướng theo chủ đề, so bài gần nhất với bài liền trước (metrics-definition.md mục 4.8)."""

    status: TrendStatus
    delta_pct: DeltaPct
    latest_pct: PercentOrNull
    previous_pct: PercentOrNull


class Completion(BaseModel):
    """Tiến độ hoàn thành (metrics-definition.md mục 4.6)."""

    done: Annotated[int, Field(ge=0)]
    assigned: Annotated[int, Field(ge=0)]
    pct: PercentOrNull


class TopicStat(BaseModel):
    """Thống kê một chủ đề của người dùng hiện tại."""

    id: int
    name: str
    order_no: Annotated[int, Field(ge=1)]
    description: str | None
    avg_pct: PercentOrNull
    label: Label
    assessments_done: Annotated[int, Field(ge=0)]
    assessments_assigned: Annotated[int, Field(ge=0)]
    wrong_total: Annotated[int, Field(ge=0)]
    total_questions: Annotated[int, Field(ge=0)]
    wrong_rate_pct: PercentOrNull
    trend: TopicTrend


__all__ = [
    "AssessmentStatus",
    "AssessmentType",
    "Completion",
    "CourseRef",
    "Date",
    "DeltaPct",
    "EmptyReason",
    "ErrorCode",
    "Label",
    "Percent",
    "PercentOrNull",
    "ReasonCode",
    "RecommendationStatus",
    "RecommendationType",
    "Role",
    "Timestamp",
    "TimestampOrNull",
    "TopicRef",
    "TopicStat",
    "TopicTrend",
    "Trend",
    "TrendStatus",
    "WeekState",
]
