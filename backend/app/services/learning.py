"""Tầng dịch vụ kết nối CSDL SQLAlchemy với bộ phân tích `app/analytics/` (W3-B2)."""

from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.constants import (
    MEDIUM_MIN_PCT,
    MIN_ASSESSMENTS_FOR_LABEL,
    STRONG_MIN_PCT,
    VN_TZ,
)
from app.analytics.metrics import (
    compute_student_metrics,
    compute_topic_results,
    group_strengths_weaknesses,
)
from app.analytics.types import (
    AssessmentInput,
    AssessmentProgressResult,
    AttemptItemResult,
    CourseInput,
    ResultInput,
    StudentCourseData,
    StudySessionInput,
    TopicInput,
    TopicStatResult,
    TopicTrendResult,
    TrendResult,
    WeekProgressResult,
)
from app.core.time import to_iso
from app.models import Assessment, Course, Result, StudySession, Topic, User
from app.models.enums import ErrorCode
from app.schemas import (
    AssessmentProgress,
    AttemptItem,
    Completion,
    CourseRef,
    DashboardSummary,
    LabelCounts,
    StrengthsWeaknesses,
    StudyTime,
    Thresholds,
    TopicGroups,
    TopicHighlight,
    TopicList,
    TopicResults,
    TopicStat,
    TopicTrend,
    Trend,
    WeeklyProgress,
    WeekProgress,
    WeekTopic,
)


def _get_active_course(db: Session) -> Course:
    """Lấy môn học duy nhất của MVP."""
    course = db.scalars(select(Course).order_by(Course.id)).first()
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": ErrorCode.NOT_FOUND.value, "message": "Chưa có dữ liệu môn học."},
        )
    return course


def load_student_course_data(db: Session, user_id: int) -> StudentCourseData:
    """Đọc toàn bộ dữ liệu môn học và kết quả của sinh viên từ DB sang dataclass thuần."""
    course = _get_active_course(db)
    topics = db.scalars(
        select(Topic).where(Topic.course_id == course.id).order_by(Topic.order_no)
    ).all()
    topic_ids = [t.id for t in topics]

    assessments = (
        db.scalars(
            select(Assessment)
            .where(Assessment.topic_id.in_(topic_ids))
            .order_by(Assessment.week_no, Assessment.id)
        ).all()
        if topic_ids
        else []
    )
    assessment_ids = [a.id for a in assessments]

    results = (
        db.scalars(
            select(Result)
            .where(Result.user_id == user_id, Result.assessment_id.in_(assessment_ids))
            .order_by(Result.assessment_id, Result.attempt_no)
        ).all()
        if assessment_ids
        else []
    )

    study_sessions = db.scalars(
        select(StudySession).where(
            StudySession.user_id == user_id,
            StudySession.course_id == course.id,
        )
    ).all()

    return StudentCourseData(
        course=CourseInput(
            id=course.id,
            code=course.code,
            name=course.name,
            start_date=course.start_date,
            total_weeks=course.total_weeks,
        ),
        topics=[
            TopicInput(
                id=t.id,
                name=t.name,
                order_no=t.order_no,
                description=t.description,
            )
            for t in topics
        ],
        assessments=[
            AssessmentInput(
                id=a.id,
                topic_id=a.topic_id,
                title=a.title,
                type=a.type,
                week_no=a.week_no,
                total_questions=a.total_questions,
                max_score=float(a.max_score),
                due_date=a.due_date,
            )
            for a in assessments
        ],
        results=[
            ResultInput(
                id=r.id,
                assessment_id=r.assessment_id,
                attempt_no=r.attempt_no,
                score=float(r.score),
                wrong_count=r.wrong_count,
                started_at=r.started_at,
                completed_at=r.completed_at,
                duration_seconds=r.duration_seconds,
            )
            for r in results
        ],
        study_sessions=[
            StudySessionInput(
                started_at=s.started_at,
                duration_seconds=s.duration_seconds,
                topic_id=s.topic_id,
            )
            for s in study_sessions
        ],
    )


def _to_trend(t: TrendResult) -> Trend:
    return Trend(
        status=t.status,
        delta_pct=t.delta_pct,
        latest_week=t.latest_week,
        previous_week=t.previous_week,
    )


def _to_topic_trend(t: TopicTrendResult) -> TopicTrend:
    return TopicTrend(
        status=t.status,
        delta_pct=t.delta_pct,
        latest_pct=t.latest_pct,
        previous_pct=t.previous_pct,
    )


def _to_topic_stat(t: TopicStatResult) -> TopicStat:
    return TopicStat(
        id=t.id,
        name=t.name,
        order_no=t.order_no,
        description=t.description,
        avg_pct=t.avg_pct,
        label=t.label,
        assessments_done=t.assessments_done,
        assessments_assigned=t.assessments_assigned,
        wrong_total=t.wrong_total,
        total_questions=t.total_questions,
        wrong_rate_pct=t.wrong_rate_pct,
        trend=_to_topic_trend(t.trend),
    )


def _to_attempt_item(a: AttemptItemResult) -> AttemptItem:
    return AttemptItem(
        id=a.id,
        attempt_no=a.attempt_no,
        score=a.score,
        pct=a.pct,
        wrong_count=a.wrong_count,
        started_at=a.started_at,
        completed_at=a.completed_at,
        duration_seconds=a.duration_seconds,
    )


def _to_assessment_progress(a: AssessmentProgressResult) -> AssessmentProgress:
    return AssessmentProgress(
        assessment_id=a.assessment_id,
        title=a.title,
        type=a.type,
        week_no=a.week_no,
        total_questions=a.total_questions,
        max_score=a.max_score,
        due_date=a.due_date,
        status=a.status,
        latest=_to_attempt_item(a.latest) if a.latest is not None else None,
        attempts=[_to_attempt_item(item) for item in a.attempts],
    )


def _to_week_progress(w: WeekProgressResult) -> WeekProgress:
    return WeekProgress(
        week_no=w.week_no,
        state=w.state,
        avg_pct=w.avg_pct,
        assessments_done=w.assessments_done,
        assessments_assigned=w.assessments_assigned,
        by_topic=[
            WeekTopic(
                topic_id=bt.topic_id,
                name=bt.name,
                avg_pct=bt.avg_pct,
                done=bt.done,
            )
            for bt in w.by_topic
        ],
    )


def _resolve_now(now: datetime | None) -> datetime:
    if now is None:
        return datetime.now(UTC)
    return now if now.tzinfo is not None else now.replace(tzinfo=UTC)


def get_dashboard_summary(
    db: Session,
    user: User,
    *,
    now: datetime | None = None,
) -> DashboardSummary:
    """Tổng hợp dữ liệu cho `GET /dashboard/summary` (FR02)."""
    ts = _resolve_now(now)
    data = load_student_course_data(db, user.id)
    metrics = compute_student_metrics(data, today=ts.astimezone(VN_TZ).date())

    return DashboardSummary(
        as_of=to_iso(ts),
        is_synthetic=user.is_synthetic,
        course=CourseRef(
            id=data.course.id,
            code=data.course.code,
            name=data.course.name,
        ),
        current_week=metrics.current_week,
        total_weeks=metrics.total_weeks,
        average_pct=metrics.average_pct,
        completion=Completion(
            done=metrics.completion.done,
            assigned=metrics.completion.assigned,
            pct=metrics.completion.pct,
        ),
        trend=_to_trend(metrics.trend),
        study_time=StudyTime(
            total_minutes=metrics.study_time.total_minutes,
            current_week_minutes=metrics.study_time.current_week_minutes,
        ),
        label_counts=LabelCounts(
            strong=metrics.label_counts.strong,
            medium=metrics.label_counts.medium,
            weak=metrics.label_counts.weak,
            insufficient=metrics.label_counts.insufficient,
            no_data=metrics.label_counts.no_data,
        ),
        lowest_topic=(
            TopicHighlight(
                id=metrics.lowest_topic.id,
                name=metrics.lowest_topic.name,
                avg_pct=metrics.lowest_topic.avg_pct,
            )
            if metrics.lowest_topic is not None
            else None
        ),
        highest_topic=(
            TopicHighlight(
                id=metrics.highest_topic.id,
                name=metrics.highest_topic.name,
                avg_pct=metrics.highest_topic.avg_pct,
            )
            if metrics.highest_topic is not None
            else None
        ),
    )


def get_topic_list(
    db: Session,
    user: User,
    *,
    now: datetime | None = None,
) -> TopicList:
    """Danh sách chủ đề kèm thống kê cho `GET /topics` (FR03, FR04)."""
    ts = _resolve_now(now)
    data = load_student_course_data(db, user.id)
    metrics = compute_student_metrics(data, today=ts.astimezone(VN_TZ).date())
    return TopicList(
        as_of=to_iso(ts),
        items=[_to_topic_stat(t) for t in metrics.topics],
    )


def get_topic_results(
    db: Session,
    user: User,
    topic_id: int,
    *,
    now: datetime | None = None,
) -> TopicResults:
    """Kết quả chi tiết một chủ đề cho `GET /topics/{topic_id}/results` (FR03)."""
    ts = _resolve_now(now)
    data = load_student_course_data(db, user.id)
    detail = compute_topic_results(data, topic_id, today=ts.astimezone(VN_TZ).date())
    if detail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": ErrorCode.NOT_FOUND.value, "message": "Không tìm thấy chủ đề."},
        )
    return TopicResults(
        as_of=to_iso(ts),
        current_week=detail.current_week,
        topic=_to_topic_stat(detail.topic),
        assessments=[_to_assessment_progress(a) for a in detail.assessments],
    )


def get_strengths_weaknesses(
    db: Session,
    user: User,
    *,
    now: datetime | None = None,
) -> StrengthsWeaknesses:
    """Phân nhóm chủ đề theo nhãn cho `GET /analysis/strengths-weaknesses` (FR04)."""
    ts = _resolve_now(now)
    data = load_student_course_data(db, user.id)
    metrics = compute_student_metrics(data, today=ts.astimezone(VN_TZ).date())
    grouped = group_strengths_weaknesses(metrics.topics)
    return StrengthsWeaknesses(
        as_of=to_iso(ts),
        thresholds=Thresholds(
            strong_min_pct=int(STRONG_MIN_PCT),
            medium_min_pct=int(MEDIUM_MIN_PCT),
            min_assessments=MIN_ASSESSMENTS_FOR_LABEL,
        ),
        groups=TopicGroups(
            strong=[_to_topic_stat(t) for t in grouped.strong],
            medium=[_to_topic_stat(t) for t in grouped.medium],
            weak=[_to_topic_stat(t) for t in grouped.weak],
            insufficient=[_to_topic_stat(t) for t in grouped.insufficient],
            no_data=[_to_topic_stat(t) for t in grouped.no_data],
        ),
    )


def get_weekly_progress(
    db: Session,
    user: User,
    *,
    now: datetime | None = None,
) -> WeeklyProgress:
    """Tiến bộ theo từng tuần cho `GET /progress/weekly` (FR07)."""
    ts = _resolve_now(now)
    data = load_student_course_data(db, user.id)
    metrics = compute_student_metrics(data, today=ts.astimezone(VN_TZ).date())
    return WeeklyProgress(
        as_of=to_iso(ts),
        current_week=metrics.current_week,
        total_weeks=metrics.total_weeks,
        trend=_to_trend(metrics.trend),
        weeks=[_to_week_progress(w) for w in metrics.weeks],
    )
