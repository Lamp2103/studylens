"""Unit test cho `app/analytics/metrics.py` (W3-C2): các ca biên và đối chiếu reference_metrics."""

from datetime import date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.analytics.constants import TOPIC_TREND_THRESHOLD, VN_TZ
from app.analytics.metrics import (
    compute_current_week,
    compute_student_metrics,
    compute_topic_results,
    fmt_vn,
    group_strengths_weaknesses,
    label_for,
    r1,
    trend_for,
)
from app.analytics.types import (
    AssessmentInput,
    CourseInput,
    ResultInput,
    StudentCourseData,
    StudySessionInput,
    TopicInput,
)
from app.models import Course, User
from app.seed.seed_data import DEMO_COURSE_CODE, seed_demo_data
from app.services.learning import load_student_course_data
from tests import reference_metrics as ref

D = Decimal
NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (74.99999999999999, "75.0"),
        (74.95, "75.0"),
        (74.94, "74.9"),
        (49.95, "50.0"),
        (0.05, "0.1"),
        (100, "100.0"),
    ],
)
def test_r1_half_up_and_float_noise(raw, expected):
    assert r1(raw) == D(expected)


@pytest.mark.parametrize(
    ("value", "text"),
    [(D("45.0"), "45"), (D("78.3"), "78,3"), (D("100.0"), "100"), (D("0.0"), "0")],
)
def test_fmt_vn(value, text):
    assert fmt_vn(value) == text


@pytest.mark.parametrize(
    ("avg", "done", "expected"),
    [
        (75.0, 2, "strong"),
        (74.96, 2, "strong"),
        (74.94, 2, "medium"),
        (50.0, 2, "medium"),
        (49.95, 2, "medium"),
        (49.94, 2, "weak"),
        (0.0, 2, "weak"),
        (95.0, 1, "insufficient"),
        (None, 0, "no_data"),
    ],
)
def test_label_for_boundaries(avg, done, expected):
    assert label_for(avg, done) == expected


@pytest.mark.parametrize(
    ("delta", "threshold", "expected"),
    [
        (D("5.0"), D("5"), "up"),
        (D("4.9"), D("5"), "stable"),
        (D("-4.9"), D("5"), "stable"),
        (D("-5.0"), D("5"), "down"),
        (None, D("5"), "insufficient"),
        (D("9.9"), TOPIC_TREND_THRESHOLD, "stable"),
        (D("-10.0"), TOPIC_TREND_THRESHOLD, "down"),
    ],
)
def test_trend_for_boundaries(delta, threshold, expected):
    assert trend_for(delta, threshold) == expected


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 10, 11), 0),
        (date(2026, 10, 12), 1),
        (date(2026, 10, 18), 1),
        (date(2026, 10, 19), 2),
        (date(2026, 11, 12), 5),
        (date(2027, 1, 1), 6),
    ],
)
def test_compute_current_week_clamping(today, expected):
    assert compute_current_week("2026-10-12", 6, today) == expected


def test_edge_cases_no_results_week0_skipped_week_and_study_time():
    course = CourseInput(id=1, code="DEMO101", name="DSA", start_date="2026-10-12", total_weeks=4)
    topics = [
        TopicInput(id=1, name="Chủ đề 1", order_no=1),
        TopicInput(id=2, name="Chủ đề 2", order_no=2),
    ]
    assessments = [
        AssessmentInput(
            id=1,
            topic_id=1,
            title="BT1",
            type="exercise",
            week_no=1,
            total_questions=10,
            max_score=10.0,
        ),
        AssessmentInput(
            id=2,
            topic_id=1,
            title="BT2",
            type="exercise",
            week_no=3,
            total_questions=10,
            max_score=10.0,
        ),
        AssessmentInput(
            id=3,
            topic_id=2,
            title="BT3",
            type="exercise",
            week_no=3,
            total_questions=10,
            max_score=10.0,
        ),
    ]

    # Môn chưa bắt đầu (tuần 0) và chưa làm bài nào
    empty_data = StudentCourseData(
        course=course, topics=topics, assessments=assessments, results=[]
    )
    m0 = compute_student_metrics(empty_data, today=date(2026, 10, 11))
    assert m0.current_week == 0
    assert m0.average_pct is None
    assert m0.completion.assigned == 0 and m0.completion.pct is None
    assert m0.trend.status == "insufficient" and m0.trend.delta_pct is None
    assert all(w.state == "future" and w.avg_pct is None for w in m0.weeks)
    assert m0.lowest_topic is None and m0.highest_topic is None

    # Bỏ trống tuần 2: xu hướng tuần so tuần 3 với tuần 1; làm lại bài điểm thấp hơn vẫn lấy lần cuối
    results = [
        ResultInput(
            id=1,
            assessment_id=1,
            attempt_no=1,
            score=9.0,
            wrong_count=1,
            started_at=None,
            completed_at="2026-10-14T08:00:00.000Z",
            duration_seconds=600,
        ),
        ResultInput(
            id=2,
            assessment_id=1,
            attempt_no=2,
            score=6.0,
            wrong_count=4,
            started_at=None,
            completed_at="2026-10-15T08:00:00.000Z",
            duration_seconds=600,
        ),
        ResultInput(
            id=3,
            assessment_id=2,
            attempt_no=1,
            score=0.0,
            wrong_count=10,
            started_at=None,
            completed_at="2026-10-28T08:00:00.000Z",
            duration_seconds=600,
        ),
    ]
    # Phiên học: 23:30 CN tuần 2 giờ VN (16:30 UTC CN) -> KHÔNG thuộc tuần 3;
    # 00:15 thứ Hai tuần 3 giờ VN (17:15 UTC CN) -> THUỘC tuần 3!
    sessions = [
        StudySessionInput(started_at="2026-10-25T16:30:00.000Z", duration_seconds=90),
        StudySessionInput(started_at="2026-10-25T17:15:00.000Z", duration_seconds=125),
    ]
    data = StudentCourseData(
        course=course,
        topics=topics,
        assessments=assessments,
        results=results,
        study_sessions=sessions,
    )
    m3 = compute_student_metrics(data, today=date(2026, 10, 29))
    assert m3.current_week == 3
    assert m3.trend.latest_week == 3 and m3.trend.previous_week == 1
    assert m3.trend.delta_pct == -60.0 and m3.trend.status == "down"
    assert m3.study_time.total_minutes == (90 + 125) // 60
    assert m3.study_time.current_week_minutes == 125 // 60
    assert m3.topics[0].avg_pct == 30.0 and m3.topics[0].label == "weak"

    grouped = group_strengths_weaknesses(m3.topics)
    assert [t.id for t in grouped.weak] == [1]
    assert [t.id for t in grouped.no_data] == [2]

    detail = compute_topic_results(data, topic_id=1, today=date(2026, 10, 29))
    assert detail is not None
    assert detail.assessments[0].latest is not None
    assert detail.assessments[0].latest.attempt_no == 2
    assert detail.assessments[0].latest.pct == 60.0


@pytest.mark.parametrize("username", ["sv01", "sv02", "sv03", "sv04", "sv05"])
@pytest.mark.parametrize(
    "check_date",
    [
        NOW.date(),  # Tuần 5 (mốc mặc định của dữ liệu mô phỏng)
        date(2026, 11, 22),  # Tuần 6 (môn kết thúc)
    ],
)
def test_compute_student_metrics_matches_reference_on_seed_data(session, username, check_date):
    """Đối chiếu tuyệt đối NFR03: mọi chủ đề, mọi tuần, mọi chỉ số khớp reference_metrics."""
    seed_demo_data(session, now=NOW)
    session.commit()
    user = session.scalar(select(User).where(User.username == username))
    course = session.scalar(select(Course).where(Course.code == DEMO_COURSE_CODE))

    expected = ref.compute(session, user.id, course, check_date)
    actual = compute_student_metrics(load_student_course_data(session, user.id), today=check_date)

    assert actual.current_week == ref.current_week(course, check_date)
    assert actual.total_weeks == course.total_weeks
    assert actual.average_pct == expected.overall_avg_pct
    assert (actual.completion.done, actual.completion.assigned) == expected.completion
    assert actual.trend.status == expected.trend
    assert actual.trend.delta_pct == expected.trend_delta

    # Đối chiếu mọi tuần (1..total_weeks)
    assert [w.week_no for w in actual.weeks] == list(range(1, course.total_weeks + 1))
    assert {
        w.week_no: w.avg_pct for w in actual.weeks if w.avg_pct is not None
    } == expected.weekly_avg
    for w in actual.weeks:
        if w.week_no > actual.current_week:
            assert w.state == "future"
            assert w.avg_pct is None
            assert w.assessments_done == 0
            assert w.assessments_assigned == 0
            assert w.by_topic == []

    # Đối chiếu toàn bộ 6 chủ đề
    assert len(actual.topics) == len(expected.topics)
    for topic in actual.topics:
        ref_t = expected.topics[topic.order_no]
        assert topic.name == ref_t.name
        assert topic.avg_pct == ref_t.avg_pct
        assert topic.label == ref_t.label
        assert topic.assessments_done == ref_t.done
        assert topic.assessments_assigned == ref_t.assigned
        assert topic.wrong_total == ref_t.wrong_total
        assert topic.total_questions == ref_t.total_questions
        assert topic.wrong_rate_pct == ref_t.wrong_rate_pct
        assert topic.trend.status == ref_t.trend
        assert topic.trend.delta_pct == ref_t.trend_delta
        assert topic.trend.latest_pct == ref_t.latest_pct
        assert topic.trend.previous_pct == ref_t.previous_pct
        assert topic.trend.latest_title == ref_t.latest_title


# ------------------------------------------------------------------ Ca biên nâng cao (W4-C2)
def test_multiple_retries_skipped_weeks_same_week_topic_and_threshold_transition():
    course = CourseInput(id=1, code="DEMO101", name="DSA", start_date="2026-10-12", total_weeks=5)
    topics = [
        TopicInput(id=1, name="Chủ đề A", order_no=1),
        TopicInput(id=2, name="Chủ đề B", order_no=2),
    ]
    assessments = [
        # Hai bài cùng chủ đề 1 trong CÙNG tuần 1 (id=10 trước, id=11 sau)
        AssessmentInput(
            id=10,
            topic_id=1,
            title="A-BT1",
            type="exercise",
            week_no=1,
            total_questions=10,
            max_score=10.0,
        ),
        AssessmentInput(
            id=11,
            topic_id=1,
            title="A-BT2",
            type="exercise",
            week_no=1,
            total_questions=10,
            max_score=10.0,
        ),
        # Bài tuần 4 (bỏ trống tuần 2 và tuần 3)
        AssessmentInput(
            id=12,
            topic_id=2,
            title="B-BT1",
            type="exercise",
            week_no=4,
            total_questions=10,
            max_score=10.0,
        ),
        AssessmentInput(
            id=13,
            topic_id=2,
            title="B-BT2",
            type="exercise",
            week_no=4,
            total_questions=10,
            max_score=10.0,
        ),
    ]

    # 3 lần làm lại trên bài 10 (9 -> 6 -> 4): chỉ lần 3 (4/10 = 40%) được tính
    results_before = [
        ResultInput(
            id=1,
            assessment_id=10,
            attempt_no=1,
            score=9.0,
            wrong_count=1,
            started_at=None,
            completed_at="2026-10-13T08:00:00.000Z",
            duration_seconds=600,
        ),
        ResultInput(
            id=2,
            assessment_id=10,
            attempt_no=2,
            score=6.0,
            wrong_count=4,
            started_at=None,
            completed_at="2026-10-14T08:00:00.000Z",
            duration_seconds=600,
        ),
        ResultInput(
            id=3,
            assessment_id=10,
            attempt_no=3,
            score=4.0,
            wrong_count=6,
            started_at=None,
            completed_at="2026-10-15T08:00:00.000Z",
            duration_seconds=600,
        ),
        # Bài 11 (cùng tuần 1, id lớn hơn) được 5/10 = 50% -> TB chủ đề 1 = 45.0% (weak)
        ResultInput(
            id=4,
            assessment_id=11,
            attempt_no=1,
            score=5.0,
            wrong_count=5,
            started_at=None,
            completed_at="2026-10-16T08:00:00.000Z",
            duration_seconds=600,
        ),
        # Bài tuần 4 (bỏ trống tuần 2 và 3): 7/10 và 8/10 -> TB chủ đề 2 = 75.0% (đúng ngưỡng strong)
        ResultInput(
            id=5,
            assessment_id=12,
            attempt_no=1,
            score=7.0,
            wrong_count=3,
            started_at=None,
            completed_at="2026-11-03T08:00:00.000Z",
            duration_seconds=600,
        ),
        ResultInput(
            id=6,
            assessment_id=13,
            attempt_no=1,
            score=8.0,
            wrong_count=2,
            started_at=None,
            completed_at="2026-11-04T08:00:00.000Z",
            duration_seconds=600,
        ),
    ]

    data_before = StudentCourseData(
        course=course, topics=topics, assessments=assessments, results=results_before
    )
    m_before = compute_student_metrics(data_before, today=date(2026, 11, 5))

    # 1. Hai bài cùng chủ đề cùng tuần: sắp theo (week_no, assessment.id) -> A-BT2 là bài cuối
    t1 = m_before.topics[0]
    assert t1.avg_pct == 45.0 and t1.label == "weak"
    assert t1.trend.latest_title == "A-BT2"
    assert t1.trend.latest_pct == 50.0 and t1.trend.previous_pct == 40.0
    assert t1.trend.delta_pct == 10.0 and t1.trend.status == "up"

    # Lịch sử vẫn giữ đủ 3 lần làm của bài 10
    detail = compute_topic_results(data_before, topic_id=1, today=date(2026, 11, 5))
    assert detail is not None
    assert [a.attempt_no for a in detail.assessments[0].attempts] == [1, 2, 3]
    assert detail.assessments[0].latest is not None and detail.assessments[0].latest.attempt_no == 3

    # 2. Bỏ trống tuần 2 và tuần 3 -> xu hướng tuần so tuần 4 với tuần 1
    assert m_before.weeks[1].avg_pct is None and m_before.weeks[2].avg_pct is None
    assert m_before.trend.latest_week == 4 and m_before.trend.previous_week == 1
    assert m_before.trend.delta_pct == 30.0 and m_before.trend.status == "up"

    # 3. Chủ đề 2 đạt đúng ngưỡng 75.0% -> strong
    t2 = m_before.topics[1]
    assert t2.avg_pct == 75.0 and t2.label == "strong"

    # 4. Nhập kết quả mới (lần 2 bài 11: 6/10 = 60%) -> TB chủ đề 1 lên đúng 50.0% (weak -> medium)
    results_after = [
        *results_before,
        ResultInput(
            id=7,
            assessment_id=11,
            attempt_no=2,
            score=6.0,
            wrong_count=4,
            started_at=None,
            completed_at="2026-11-05T08:00:00.000Z",
            duration_seconds=600,
        ),
    ]
    m_after = compute_student_metrics(
        StudentCourseData(
            course=course, topics=topics, assessments=assessments, results=results_after
        ),
        today=date(2026, 11, 5),
    )
    assert m_after.topics[0].avg_pct == 50.0
    assert m_after.topics[0].label == "medium"
