"""Bộ tính toán chỉ số học tập theo `docs/03-api/metrics-definition.md`.

Độc lập hoàn toàn khỏi FastAPI và SQLAlchemy. Mọi phép làm tròn và so sánh ngưỡng
đều dùng `Decimal` (`ROUND_HALF_UP`, 1 chữ số thập phân) để khớp tuyệt đối với
`tests/reference_metrics.py` (NFR03).
"""

from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from app.analytics.constants import (
    MEDIUM_MIN_PCT,
    MIN_ASSESSMENTS_FOR_LABEL,
    ROUNDING_QUANTUM,
    STRONG_MIN_PCT,
    TOPIC_TREND_THRESHOLD,
    VN_TZ,
    WEEK_TREND_THRESHOLD,
)
from app.analytics.types import (
    AssessmentInput,
    AssessmentProgressResult,
    AttemptItemResult,
    CompletionResult,
    Label,
    LabelCountsResult,
    ResultInput,
    StrengthsWeaknessesResult,
    StudentCourseData,
    StudentMetricsResult,
    StudyTimeResult,
    TopicHighlightResult,
    TopicResultsDetail,
    TopicStatResult,
    TopicTrendResult,
    TrendResult,
    TrendStatus,
    WeekProgressResult,
    WeekState,
    WeekTopicResult,
)


def r1(value: Decimal | float | int) -> Decimal:
    """Làm tròn half-up 1 chữ số thập phân, loại nhiễu số thực trước khi làm tròn."""
    d = value if isinstance(value, Decimal) else Decimal(str(round(float(value), 9)))
    return d.quantize(ROUNDING_QUANTUM, rounding=ROUND_HALF_UP)


def fmt_vn(value: Decimal) -> str:
    """Định dạng số kiểu Việt Nam (dấu phẩy), bỏ ',0' thừa: 45,0 -> '45'; 78,3 -> '78,3'."""
    text = f"{value:.1f}".replace(".", ",")
    return text[:-2] if text.endswith(",0") else text


def _score_pct(score: float, max_score: float) -> float:
    return score / max_score * 100.0


def compute_current_week(start_date: str, total_weeks: int, today: date) -> int:
    """Tuần hiện tại: 0 = môn chưa bắt đầu; không vượt quá `total_weeks`."""
    days = (today - date.fromisoformat(start_date)).days
    if days < 0:
        return 0
    return min(days // 7 + 1, total_weeks)


def label_for(avg_pct: float | None, done: int) -> Label:
    """Gán nhãn chủ đề theo thứ tự ưu tiên ở metrics-definition.md mục 4.3."""
    if done == 0 or avg_pct is None:
        return "no_data"
    if done < MIN_ASSESSMENTS_FOR_LABEL:
        return "insufficient"
    rounded = r1(avg_pct)
    if rounded >= STRONG_MIN_PCT:
        return "strong"
    if rounded >= MEDIUM_MIN_PCT:
        return "medium"
    return "weak"


def trend_for(delta: Decimal | None, threshold: Decimal = WEEK_TREND_THRESHOLD) -> TrendStatus:
    """Xác định xu hướng từ độ lệch đã làm tròn (mục 4.6, 4.7)."""
    if delta is None:
        return "insufficient"
    if delta >= threshold:
        return "up"
    if delta <= -threshold:
        return "down"
    return "stable"


def _latest_attempts_by_assessment(results: list[ResultInput]) -> dict[int, ResultInput]:
    """Với mỗi bài đánh giá, chỉ lấy lần làm gần nhất (`attempt_no` lớn nhất)."""
    best: dict[int, ResultInput] = {}
    for res in results:
        cur = best.get(res.assessment_id)
        if cur is None or res.attempt_no > cur.attempt_no:
            best[res.assessment_id] = res
    return best


def _parse_iso_to_vn(iso_str: str) -> datetime:
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(VN_TZ)


def _compute_study_time(data: StudentCourseData, today: date) -> StudyTimeResult:
    """Tính tổng số phút học và số phút học trong tuần hiện tại (từ 00:00 thứ Hai giờ VN)."""
    total_seconds = sum(s.duration_seconds for s in data.study_sessions)
    monday = today - timedelta(days=today.weekday())
    week_start = datetime(monday.year, monday.month, monday.day, tzinfo=VN_TZ)
    week_end = week_start + timedelta(days=7)

    current_week_seconds = 0
    for session in data.study_sessions:
        started_vn = _parse_iso_to_vn(session.started_at)
        if week_start <= started_vn < week_end:
            current_week_seconds += session.duration_seconds

    return StudyTimeResult(
        total_minutes=total_seconds // 60,
        current_week_minutes=current_week_seconds // 60,
    )


def _compute_topic_stats(
    data: StudentCourseData,
    latest_by_assessment: dict[int, ResultInput],
    week_now: int,
) -> list[TopicStatResult]:
    assessments_by_topic: dict[int, list[AssessmentInput]] = {}
    for assessment in data.assessments:
        assessments_by_topic.setdefault(assessment.topic_id, []).append(assessment)

    topics_sorted = sorted(data.topics, key=lambda t: t.order_no)
    stats: list[TopicStatResult] = []
    for topic in topics_sorted:
        topic_assessments = assessments_by_topic.get(topic.id, [])
        n_assigned = sum(1 for a in topic_assessments if a.week_no <= week_now)

        mine = sorted(
            (
                (latest_by_assessment[a.id], a)
                for a in topic_assessments
                if a.id in latest_by_assessment
            ),
            key=lambda ra: (ra[1].week_no, ra[1].id),
        )
        done = len(mine)
        raw_avg = sum(_score_pct(r.score, a.max_score) for r, a in mine) / done if done else None
        avg_pct = None if raw_avg is None else float(r1(raw_avg))
        wrong_total = sum(r.wrong_count for r, _ in mine)
        total_questions = sum(a.total_questions for _, a in mine)
        wrong_rate_pct = (
            float(r1(Decimal(wrong_total) / Decimal(total_questions) * 100))
            if total_questions > 0
            else None
        )

        if done >= 2:
            (r_last, a_last), (r_prev, a_prev) = mine[-1], mine[-2]
            last_pct = r1(_score_pct(r_last.score, a_last.max_score))
            prev_pct = r1(_score_pct(r_prev.score, a_prev.max_score))
            delta = last_pct - prev_pct
            topic_trend = TopicTrendResult(
                status=trend_for(delta, TOPIC_TREND_THRESHOLD),
                delta_pct=float(delta),
                latest_pct=float(last_pct),
                previous_pct=float(prev_pct),
                latest_title=a_last.title,
            )
        else:
            topic_trend = TopicTrendResult(
                status="insufficient",
                delta_pct=None,
                latest_pct=None,
                previous_pct=None,
                latest_title=None,
            )

        stats.append(
            TopicStatResult(
                id=topic.id,
                name=topic.name,
                order_no=topic.order_no,
                description=topic.description,
                avg_pct=avg_pct,
                label=label_for(raw_avg, done),
                assessments_done=done,
                assessments_assigned=n_assigned,
                wrong_total=wrong_total,
                total_questions=total_questions,
                wrong_rate_pct=wrong_rate_pct,
                trend=topic_trend,
            )
        )
    return stats


def _compute_weekly_progress(
    data: StudentCourseData,
    latest_by_assessment: dict[int, ResultInput],
    week_now: int,
) -> tuple[list[WeekProgressResult], TrendResult]:
    topic_by_id = {t.id: t for t in data.topics}
    assessments_by_week: dict[int, list[AssessmentInput]] = {}
    for assessment in data.assessments:
        assessments_by_week.setdefault(assessment.week_no, []).append(assessment)

    weeks: list[WeekProgressResult] = []
    weekly_avg_dec: dict[int, Decimal] = {}

    for week_no in range(1, data.course.total_weeks + 1):
        if week_no < week_now:
            state: WeekState = "past"
        elif week_no == week_now:
            state = "current"
        else:
            state = "future"

        if state == "future":
            weeks.append(
                WeekProgressResult(
                    week_no=week_no,
                    state="future",
                    avg_pct=None,
                    assessments_done=0,
                    assessments_assigned=0,
                    by_topic=[],
                )
            )
            continue

        week_assessments = assessments_by_week.get(week_no, [])
        done_pairs = [
            (latest_by_assessment[a.id], a)
            for a in week_assessments
            if a.id in latest_by_assessment
        ]
        if done_pairs:
            avg_dec = r1(
                sum(_score_pct(r.score, a.max_score) for r, a in done_pairs) / len(done_pairs)
            )
            weekly_avg_dec[week_no] = avg_dec
            avg_pct: float | None = float(avg_dec)
        else:
            avg_pct = None

        by_topic_pcts: dict[int, list[float]] = {}
        for res, assessment in done_pairs:
            by_topic_pcts.setdefault(assessment.topic_id, []).append(
                _score_pct(res.score, assessment.max_score)
            )

        by_topic: list[WeekTopicResult] = []
        for tid in sorted(by_topic_pcts, key=lambda i: topic_by_id[i].order_no):
            pcts = by_topic_pcts[tid]
            by_topic.append(
                WeekTopicResult(
                    topic_id=tid,
                    name=topic_by_id[tid].name,
                    avg_pct=float(r1(sum(pcts) / len(pcts))),
                    done=len(pcts),
                )
            )

        weeks.append(
            WeekProgressResult(
                week_no=week_no,
                state=state,
                avg_pct=avg_pct,
                assessments_done=len(done_pairs),
                assessments_assigned=len(week_assessments),
                by_topic=by_topic,
            )
        )

    weeks_with_data = sorted(weekly_avg_dec)
    if len(weeks_with_data) >= 2:
        latest_w, prev_w = weeks_with_data[-1], weeks_with_data[-2]
        delta = weekly_avg_dec[latest_w] - weekly_avg_dec[prev_w]
        trend = TrendResult(
            status=trend_for(delta, WEEK_TREND_THRESHOLD),
            delta_pct=float(delta),
            latest_week=latest_w,
            previous_week=prev_w,
        )
    elif len(weeks_with_data) == 1:
        trend = TrendResult(
            status="insufficient",
            delta_pct=None,
            latest_week=weeks_with_data[0],
            previous_week=None,
        )
    else:
        trend = TrendResult(
            status="insufficient",
            delta_pct=None,
            latest_week=None,
            previous_week=None,
        )

    return weeks, trend


def compute_student_metrics(
    data: StudentCourseData,
    *,
    today: date | None = None,
) -> StudentMetricsResult:
    """Tính toàn bộ chỉ số của một sinh viên tại ngày `today` (mặc định hôm nay theo giờ VN)."""
    today_vn = today if today is not None else datetime.now(VN_TZ).date()
    week_now = compute_current_week(data.course.start_date, data.course.total_weeks, today_vn)
    latest_by_assessment = _latest_attempts_by_assessment(data.results)

    topics = _compute_topic_stats(data, latest_by_assessment, week_now)
    weeks, trend = _compute_weekly_progress(data, latest_by_assessment, week_now)

    assessment_by_id = {a.id: a for a in data.assessments}
    latest_pairs = [
        (res, assessment_by_id[aid])
        for aid, res in latest_by_assessment.items()
        if aid in assessment_by_id
    ]
    average_pct = (
        float(
            r1(
                sum(_score_pct(res.score, a.max_score) for res, a in latest_pairs)
                / len(latest_pairs)
            )
        )
        if latest_pairs
        else None
    )

    assigned_ids = {a.id for a in data.assessments if a.week_no <= week_now}
    done_in_assigned = len(assigned_ids & set(latest_by_assessment))
    assigned_count = len(assigned_ids)
    completion = CompletionResult(
        done=done_in_assigned,
        assigned=assigned_count,
        pct=(
            float(r1(Decimal(done_in_assigned) / Decimal(assigned_count) * 100))
            if assigned_count > 0
            else None
        ),
    )

    study_time = _compute_study_time(data, today_vn)

    label_counts = LabelCountsResult(
        strong=sum(1 for t in topics if t.label == "strong"),
        medium=sum(1 for t in topics if t.label == "medium"),
        weak=sum(1 for t in topics if t.label == "weak"),
        insufficient=sum(1 for t in topics if t.label == "insufficient"),
        no_data=sum(1 for t in topics if t.label == "no_data"),
    )

    rated = [t for t in topics if t.label in ("strong", "medium", "weak") and t.avg_pct is not None]
    if rated:
        low = min(rated, key=lambda t: (t.avg_pct, t.order_no))
        high = max(rated, key=lambda t: (t.avg_pct, -t.order_no))
        lowest_topic: TopicHighlightResult | None = TopicHighlightResult(
            id=low.id,
            name=low.name,
            avg_pct=low.avg_pct,  # type: ignore[arg-type]
        )
        highest_topic: TopicHighlightResult | None = TopicHighlightResult(
            id=high.id,
            name=high.name,
            avg_pct=high.avg_pct,  # type: ignore[arg-type]
        )
    else:
        lowest_topic = None
        highest_topic = None

    return StudentMetricsResult(
        current_week=week_now,
        total_weeks=data.course.total_weeks,
        average_pct=average_pct,
        completion=completion,
        trend=trend,
        study_time=study_time,
        label_counts=label_counts,
        lowest_topic=lowest_topic,
        highest_topic=highest_topic,
        topics=topics,
        weeks=weeks,
    )


def compute_topic_results(
    data: StudentCourseData,
    topic_id: int,
    *,
    today: date | None = None,
) -> TopicResultsDetail | None:
    """Tính thống kê và danh sách bài (kèm lịch sử các lần làm) của một chủ đề."""
    today_vn = today if today is not None else datetime.now(VN_TZ).date()
    week_now = compute_current_week(data.course.start_date, data.course.total_weeks, today_vn)
    latest_by_assessment = _latest_attempts_by_assessment(data.results)

    topic_stats = _compute_topic_stats(data, latest_by_assessment, week_now)
    topic_stat = next((t for t in topic_stats if t.id == topic_id), None)
    if topic_stat is None:
        return None

    results_by_assessment: dict[int, list[ResultInput]] = {}
    for res in data.results:
        results_by_assessment.setdefault(res.assessment_id, []).append(res)

    topic_assessments = sorted(
        (a for a in data.assessments if a.topic_id == topic_id),
        key=lambda a: (a.week_no, a.id),
    )

    assessment_items: list[AssessmentProgressResult] = []
    for assessment in topic_assessments:
        raw_attempts = sorted(
            results_by_assessment.get(assessment.id, []),
            key=lambda r: r.attempt_no,
        )
        attempts = [
            AttemptItemResult(
                id=r.id,
                attempt_no=r.attempt_no,
                score=float(r.score),
                pct=float(r1(_score_pct(r.score, assessment.max_score))),
                wrong_count=r.wrong_count,
                started_at=r.started_at,
                completed_at=r.completed_at,
                duration_seconds=r.duration_seconds,
            )
            for r in raw_attempts
        ]
        if attempts:
            status = "done"
            latest: AttemptItemResult | None = attempts[-1]
        elif assessment.week_no <= week_now:
            status = "not_done"
            latest = None
        else:
            status = "not_assigned"
            latest = None

        assessment_items.append(
            AssessmentProgressResult(
                assessment_id=assessment.id,
                title=assessment.title,
                type=assessment.type,
                week_no=assessment.week_no,
                total_questions=assessment.total_questions,
                max_score=float(assessment.max_score),
                due_date=assessment.due_date,
                status=status,
                latest=latest,
                attempts=attempts,
            )
        )

    return TopicResultsDetail(
        current_week=week_now,
        topic=topic_stat,
        assessments=assessment_items,
    )


def group_strengths_weaknesses(topics: list[TopicStatResult]) -> StrengthsWeaknessesResult:
    """Phân nhóm chủ đề theo 5 nhãn với thứ tự chuẩn của openapi.yaml."""
    strong = sorted(
        (t for t in topics if t.label == "strong"),
        key=lambda t: (-(t.avg_pct or 0.0), t.order_no),
    )
    medium = sorted(
        (t for t in topics if t.label == "medium"),
        key=lambda t: (-(t.avg_pct or 0.0), t.order_no),
    )
    weak = sorted(
        (t for t in topics if t.label == "weak"),
        key=lambda t: (t.avg_pct if t.avg_pct is not None else 0.0, t.order_no),
    )
    insufficient = sorted(
        (t for t in topics if t.label == "insufficient"),
        key=lambda t: t.order_no,
    )
    no_data = sorted(
        (t for t in topics if t.label == "no_data"),
        key=lambda t: t.order_no,
    )
    return StrengthsWeaknessesResult(
        strong=strong,
        medium=medium,
        weak=weak,
        insufficient=insufficient,
        no_data=no_data,
    )
