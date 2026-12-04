"""Kiểm tra hằng số và hợp đồng kiểu dataclass của `app/analytics/` (W3-C1)."""

import subprocess
import sys
from dataclasses import is_dataclass
from decimal import Decimal
from pathlib import Path

from app.analytics import constants, types
from app.models.enums import (
    EmptyReason,
    Label,
    RecommendationStatus,
    RecommendationType,
    TrendStatus,
)
from tests import reference_metrics as ref

BACKEND_DIR = Path(__file__).resolve().parents[1]


def test_constants_match_reference_metrics():
    assert constants.STRONG_MIN_PCT == ref.STRONG_MIN == Decimal("75")
    assert constants.MEDIUM_MIN_PCT == ref.MEDIUM_MIN == Decimal("50")
    assert constants.MIN_ASSESSMENTS_FOR_LABEL == ref.MIN_ASSESSMENTS_FOR_LABEL == 2
    assert constants.WEEK_TREND_THRESHOLD == Decimal(str(ref.TREND_THRESHOLD)) == Decimal("5")
    assert constants.TOPIC_TREND_THRESHOLD == ref.TOPIC_TREND_THRESHOLD == Decimal("10")
    assert constants.WRONG_RATE_TRIGGER == ref.WRONG_RATE_TRIGGER == Decimal("40")
    assert constants.W_LOW_AVERAGE == ref.W_LOW_AVERAGE == Decimal("0.5")
    assert constants.W_WRONG == ref.W_WRONG == Decimal("0.3")
    assert constants.W_DECLINE == ref.W_DECLINE == Decimal("0.2")
    assert constants.W_LOW_AVERAGE + constants.W_WRONG + constants.W_DECLINE == Decimal("1.0")
    assert constants.DECLINE_CAP == ref.DECLINE_CAP == Decimal("30")
    assert constants.MAX_RECOMMENDATIONS == ref.MAX_RECOMMENDATIONS == 5


def test_analytics_types_are_dataclasses():
    for name in types.__all__:
        cls = getattr(types, name)
        assert is_dataclass(cls), f"{name} phải là dataclass"


def test_analytics_does_not_depend_on_fastapi_or_sqlalchemy():
    code = (
        "import sys, app.analytics, app.analytics.constants, app.analytics.types, "
        "app.analytics.metrics, app.analytics.recommender; "
        "assert 'fastapi' not in sys.modules; "
        "assert 'sqlalchemy' not in sys.modules"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr


def test_dataclass_roundtrip_construction():
    course = types.CourseInput(
        id=1, code="DEMO101", name="CTDL & GT", start_date="2026-10-12", total_weeks=6
    )
    topic = types.TopicInput(id=1, name="Mảng và chuỗi", order_no=1, description=None)
    assessment = types.AssessmentInput(
        id=1,
        topic_id=1,
        title="BT1",
        type="exercise",
        week_no=1,
        total_questions=10,
        max_score=10.0,
    )
    result = types.ResultInput(
        id=1,
        assessment_id=1,
        attempt_no=1,
        score=8.0,
        wrong_count=2,
        started_at="2026-10-15T08:00:00.000Z",
        completed_at="2026-10-15T08:20:00.000Z",
        duration_seconds=1200,
    )
    data = types.StudentCourseData(
        course=course, topics=[topic], assessments=[assessment], results=[result]
    )
    assert data.study_sessions == []

    trend = types.TopicTrendResult(
        status=TrendStatus.INSUFFICIENT,
        delta_pct=None,
        latest_pct=None,
        previous_pct=None,
    )
    stat = types.TopicStatResult(
        id=1,
        name="Mảng và chuỗi",
        order_no=1,
        description=None,
        avg_pct=80.0,
        label=Label.INSUFFICIENT,
        assessments_done=1,
        assessments_assigned=1,
        wrong_total=2,
        total_questions=10,
        wrong_rate_pct=20.0,
        trend=trend,
    )
    assert stat.label == Label.INSUFFICIENT

    empty_recs = types.RecommendationSetResult(items=[], empty_reason=EmptyReason.INSUFFICIENT_DATA)
    assert empty_recs.empty_reason == EmptyReason.INSUFFICIENT_DATA
    assert RecommendationType.REVIEW_TOPIC == "review_topic"
    assert RecommendationStatus.PENDING == "pending"
