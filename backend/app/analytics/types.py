"""Hợp đồng kiểu dữ liệu vào/ra bằng dataclass cho `app/analytics/` (W3-C1).

Toàn bộ kiểu ở đây là dataclass Python thuần, KHÔNG phụ thuộc FastAPI hay SQLAlchemy,
giúp tách biệt tầng phân tích khỏi tầng web/CSDL (NFR10) và kiểm thử độc lập (NFR03).

Giao diện hàm chuẩn giữa Thành viên 2 (`app/services/`) và Thành viên 3 (`app/analytics/`):
- `app.analytics.metrics`:
  - `r1(value: Decimal | float | int) -> Decimal`
  - `fmt_vn(value: Decimal) -> str`
  - `compute_current_week(start_date: str, total_weeks: int, today: date) -> int`
  - `compute_student_metrics(data: StudentCourseData, *, today: date | None = None)`
    `-> StudentMetricsResult`
  - `compute_topic_results(data: StudentCourseData, topic_id: int, *, today: date | None = None)`
    `-> TopicResultsDetail | None`
  - `group_strengths_weaknesses(topics: list[TopicStatResult]) -> StrengthsWeaknessesResult`
- `app.analytics.recommender`:
  - `generate_recommendations(topics: list[TopicStatResult]) -> RecommendationSetResult`
"""

from dataclasses import dataclass, field
from typing import Any, Literal

Label = Literal["strong", "medium", "weak", "insufficient", "no_data"]
TrendStatus = Literal["up", "down", "stable", "insufficient"]
ReasonCode = Literal["low_average", "many_wrong_answers", "declining_trend"]
AssessmentStatus = Literal["not_assigned", "not_done", "done"]
WeekState = Literal["past", "current", "future"]
EmptyReason = Literal["no_topic_needs_review", "insufficient_data"]
RecommendationType = Literal["review_topic", "retry_assessment", "practice_more"]
RecommendationStatus = Literal["pending", "accepted", "dismissed", "completed"]


# ------------------------------------------------------------------ Dữ liệu đầu vào
@dataclass(frozen=True, slots=True)
class CourseInput:
    """Thông tin môn học dùng cho tính tuần hiện tại và tổng số tuần."""

    id: int
    code: str
    name: str
    start_date: str  # YYYY-MM-DD (ngày đầu tuần 1 theo giờ Việt Nam)
    total_weeks: int


@dataclass(frozen=True, slots=True)
class TopicInput:
    """Thông tin một chủ đề trong môn học."""

    id: int
    name: str
    order_no: int
    description: str | None = None


@dataclass(frozen=True, slots=True)
class AssessmentInput:
    """Thông tin một bài đánh giá (bài tập / quiz / kiểm tra)."""

    id: int
    topic_id: int
    title: str
    type: str  # exercise | quiz | exam
    week_no: int
    total_questions: int
    max_score: float
    due_date: str | None = None  # YYYY-MM-DD


@dataclass(frozen=True, slots=True)
class ResultInput:
    """Một lần làm bài của sinh viên."""

    id: int
    assessment_id: int
    attempt_no: int
    score: float
    wrong_count: int
    started_at: str | None  # ISO 8601 UTC (...Z)
    completed_at: str  # ISO 8601 UTC (...Z)
    duration_seconds: int | None


@dataclass(frozen=True, slots=True)
class StudySessionInput:
    """Một phiên học của sinh viên dùng tính thời gian học."""

    started_at: str  # ISO 8601 UTC (...Z)
    duration_seconds: int
    topic_id: int | None = None


@dataclass(frozen=True, slots=True)
class StudentCourseData:
    """Gói toàn bộ dữ liệu đầu vào của một sinh viên trên một môn học."""

    course: CourseInput
    topics: list[TopicInput]
    assessments: list[AssessmentInput]
    results: list[ResultInput]
    study_sessions: list[StudySessionInput] = field(default_factory=list)


# ------------------------------------------------------------------ Dữ liệu đầu ra: Chỉ số
@dataclass(frozen=True, slots=True)
class TrendResult:
    """Xu hướng theo tuần của cả môn (metrics-definition.md mục 4.6)."""

    status: TrendStatus
    delta_pct: float | None
    latest_week: int | None
    previous_week: int | None


@dataclass(frozen=True, slots=True)
class TopicTrendResult:
    """Xu hướng theo chủ đề, so bài gần nhất với bài liền trước (mục 4.7)."""

    status: TrendStatus
    delta_pct: float | None
    latest_pct: float | None
    previous_pct: float | None
    latest_title: str | None = None  # dùng khi sinh câu giải thích declining_trend


@dataclass(frozen=True, slots=True)
class CompletionResult:
    """Tiến độ hoàn thành bài đã giao đến tuần hiện tại (mục 4.5)."""

    done: int
    assigned: int
    pct: float | None


@dataclass(frozen=True, slots=True)
class StudyTimeResult:
    """Tổng thời gian học và thời gian học trong tuần hiện tại, tính bằng phút (mục 4.9)."""

    total_minutes: int
    current_week_minutes: int


@dataclass(frozen=True, slots=True)
class LabelCountsResult:
    """Số chủ đề theo từng nhãn; tổng luôn bằng số chủ đề của môn (mục 4.10)."""

    strong: int
    medium: int
    weak: int
    insufficient: int
    no_data: int


@dataclass(frozen=True, slots=True)
class TopicHighlightResult:
    """Chủ đề điểm thấp nhất hoặc cao nhất trong các chủ đề đủ dữ liệu (mục 4.10)."""

    id: int
    name: str
    avg_pct: float


@dataclass(frozen=True, slots=True)
class TopicStatResult:
    """Thống kê đầy đủ của một chủ đề (khớp schema `TopicStat`)."""

    id: int
    name: str
    order_no: int
    description: str | None
    avg_pct: float | None
    label: Label
    assessments_done: int
    assessments_assigned: int
    wrong_total: int
    total_questions: int
    wrong_rate_pct: float | None
    trend: TopicTrendResult


@dataclass(frozen=True, slots=True)
class WeekTopicResult:
    """Điểm TB % theo chủ đề trong một tuần (chỉ gồm chủ đề có bài đã làm)."""

    topic_id: int
    name: str
    avg_pct: float
    done: int


@dataclass(frozen=True, slots=True)
class WeekProgressResult:
    """Tiến độ và điểm TB của một tuần từ 1 đến `total_weeks` (khớp schema `WeekProgress`)."""

    week_no: int
    state: WeekState
    avg_pct: float | None
    assessments_done: int
    assessments_assigned: int
    by_topic: list[WeekTopicResult] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class AttemptItemResult:
    """Một lần làm bài đã quy đổi phần trăm (khớp schema `AttemptItem`)."""

    id: int
    attempt_no: int
    score: float
    pct: float
    wrong_count: int
    started_at: str | None
    completed_at: str
    duration_seconds: int | None


@dataclass(frozen=True, slots=True)
class AssessmentProgressResult:
    """Trạng thái và lịch sử các lần làm của một bài đánh giá (khớp `AssessmentProgress`)."""

    assessment_id: int
    title: str
    type: str
    week_no: int
    total_questions: int
    max_score: float
    due_date: str | None
    status: AssessmentStatus
    latest: AttemptItemResult | None
    attempts: list[AttemptItemResult] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class TopicResultsDetail:
    """Kết quả chi tiết của một chủ đề dùng cho `GET /topics/{topic_id}/results`."""

    current_week: int
    topic: TopicStatResult
    assessments: list[AssessmentProgressResult] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class StrengthsWeaknessesResult:
    """Phân nhóm chủ đề theo 5 nhãn cho `GET /analysis/strengths-weaknesses`."""

    strong: list[TopicStatResult] = field(default_factory=list)
    medium: list[TopicStatResult] = field(default_factory=list)
    weak: list[TopicStatResult] = field(default_factory=list)
    insufficient: list[TopicStatResult] = field(default_factory=list)
    no_data: list[TopicStatResult] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class StudentMetricsResult:
    """Tổng hợp toàn bộ chỉ số của sinh viên dùng cho Dashboard, Topics, Progress và Recommender."""

    current_week: int
    total_weeks: int
    average_pct: float | None
    completion: CompletionResult
    trend: TrendResult
    study_time: StudyTimeResult
    label_counts: LabelCountsResult
    lowest_topic: TopicHighlightResult | None
    highest_topic: TopicHighlightResult | None
    topics: list[TopicStatResult] = field(default_factory=list)
    weeks: list[WeekProgressResult] = field(default_factory=list)


# ------------------------------------------------------------------ Dữ liệu đầu ra: Gợi ý ôn tập
@dataclass(frozen=True, slots=True)
class ReasonResult:
    """Một lý do giải thích cụ thể gắn với mã quy tắc và số liệu thật (NFR05)."""

    code: ReasonCode
    detail: str


@dataclass(frozen=True, slots=True)
class RecommendationMetricsResult:
    """Số liệu căn cứ của gợi ý để kiểm chứng lý do (khớp `RecommendationMetrics`)."""

    avg_pct: float | None
    done: int
    wrong_total: int
    total_questions: int
    wrong_rate_pct: float | None
    trend: TopicTrendResult


@dataclass(frozen=True, slots=True)
class RecommendationItemResult:
    """Một gợi ý ôn tập đã xếp hạng, sẵn sàng lưu bảng `recommendations` và trả API."""

    rank: int
    type: RecommendationType
    topic_id: int
    topic_name: str
    assessment_id: int | None
    assessment_title: str | None
    priority_score: float
    reason_text: str
    reasons: list[ReasonResult]
    metrics: RecommendationMetricsResult
    evidence_json: dict[str, Any]
    resource_url: str | None = None
    status: RecommendationStatus = "pending"


@dataclass(frozen=True, slots=True)
class RecommendationSetResult:
    """Danh sách gợi ý tối đa `MAX_RECOMMENDATIONS` kèm `empty_reason` khi rỗng (mục 5.7)."""

    items: list[RecommendationItemResult] = field(default_factory=list)
    empty_reason: EmptyReason | None = None


__all__ = [
    "AssessmentInput",
    "AssessmentProgressResult",
    "AttemptItemResult",
    "CompletionResult",
    "CourseInput",
    "LabelCountsResult",
    "ReasonResult",
    "RecommendationItemResult",
    "RecommendationMetricsResult",
    "RecommendationSetResult",
    "ResultInput",
    "StrengthsWeaknessesResult",
    "StudentCourseData",
    "StudentMetricsResult",
    "StudySessionInput",
    "StudyTimeResult",
    "TopicHighlightResult",
    "TopicInput",
    "TopicResultsDetail",
    "TopicStatResult",
    "TopicTrendResult",
    "TrendResult",
    "WeekProgressResult",
    "WeekTopicResult",
]
