"""Unit test cho `app/analytics/recommender.py` (W3-C3): lý do, điểm ưu tiên, xếp hạng và evidence."""

from datetime import datetime

import pytest
from sqlalchemy import select

from app.analytics.constants import MAX_RECOMMENDATIONS, VN_TZ
from app.analytics.metrics import compute_student_metrics, fmt_vn, r1
from app.analytics.recommender import generate_recommendations
from app.analytics.types import TopicStatResult, TopicTrendResult
from app.models import Course, User
from app.schemas import Reason, RecommendationMetrics
from app.seed.seed_data import DEMO_COURSE_CODE, seed_demo_data
from app.services.learning import load_student_course_data
from tests import reference_metrics as ref

NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)


def _topic(**kw) -> TopicStatResult:
    trend = kw.pop(
        "trend",
        TopicTrendResult(
            status="stable",
            delta_pct=0.0,
            latest_pct=60.0,
            previous_pct=60.0,
            latest_title="Bài tập 2",
        ),
    )
    base = {
        "id": 1,
        "name": "Chủ đề mẫu",
        "order_no": 1,
        "description": None,
        "avg_pct": 60.0,
        "label": "medium",
        "assessments_done": 2,
        "assessments_assigned": 2,
        "wrong_total": 8,
        "total_questions": 20,
        "wrong_rate_pct": 40.0,
        "trend": trend,
    }
    return TopicStatResult(**{**base, **kw})


def test_recommender_rules_priority_tiebreak_and_cap():
    # Chủ đề strong dù trend down vẫn KHÔNG được gợi ý
    strong_down = _topic(
        id=1,
        name="Mạnh giảm",
        order_no=1,
        avg_pct=85.0,
        label="strong",
        wrong_total=3,
        total_questions=20,
        wrong_rate_pct=15.0,
        trend=TopicTrendResult(
            status="down", delta_pct=-15.0, latest_pct=75.0, previous_pct=90.0, latest_title="Quiz"
        ),
    )
    # Chủ đề insufficient / no_data không được gợi ý
    insuff = _topic(id=2, order_no=2, label="insufficient", assessments_done=1)
    no_data = _topic(
        id=3, order_no=3, label="no_data", avg_pct=None, assessments_done=0, wrong_rate_pct=None
    )

    # 6 chủ đề yếu để kiểm tra giới hạn MAX_RECOMMENDATIONS = 5 và tie-break theo order_no
    weak_topics = [
        _topic(
            id=10 + i,
            name=f"Yếu {i}",
            order_no=10 + i,
            avg_pct=40.0,
            label="weak",
            wrong_total=12,
            total_questions=20,
            wrong_rate_pct=60.0,
        )
        for i in range(6)
    ]

    result = generate_recommendations([strong_down, insuff, no_data, *weak_topics])
    assert result.empty_reason is None
    assert len(result.items) == MAX_RECOMMENDATIONS
    assert [item.rank for item in result.items] == [1, 2, 3, 4, 5]
    assert [item.topic_id for item in result.items] == [10, 11, 12, 13, 14]
    # Kiểm tra công thức ưu tiên: 0.5*(100-40) + 0.3*60 + 0.2*0 = 30 + 18 = 48.0
    assert result.items[0].priority_score == 48.0
    assert [r.code for r in result.items[0].reasons] == ["low_average", "many_wrong_answers"]
    assert result.items[0].evidence_json["reasons"][0]["code"] == "low_average"
    assert result.items[0].evidence_json["metrics"]["avg_pct"] == 40.0


def test_empty_reasons():
    only_unrated = [
        _topic(id=1, order_no=1, label="no_data", avg_pct=None, wrong_rate_pct=None),
        _topic(id=2, order_no=2, label="insufficient", assessments_done=1),
    ]
    res_insuff = generate_recommendations(only_unrated)
    assert res_insuff.items == []
    assert res_insuff.empty_reason == "insufficient_data"

    all_strong = [
        _topic(id=1, order_no=1, label="strong", avg_pct=90.0, wrong_rate_pct=10.0),
    ]
    res_strong = generate_recommendations(all_strong)
    assert res_strong.items == []
    assert res_strong.empty_reason == "no_topic_needs_review"


@pytest.mark.parametrize("username", ["sv01", "sv02", "sv03", "sv04", "sv05"])
def test_generate_recommendations_matches_reference_on_seed_data(session, username):
    """Đối chiếu tuyệt đối NFR03: mọi gợi ý, điểm ưu tiên, lý do và chuỗi giải thích."""
    seed_demo_data(session, now=NOW)
    session.commit()
    user = session.scalar(select(User).where(User.username == username))
    course = session.scalar(select(Course).where(Course.code == DEMO_COURSE_CODE))

    ref_metrics = ref.compute(session, user.id, course, NOW.date())
    expected = ref.recommend(ref_metrics)
    metrics = compute_student_metrics(load_student_course_data(session, user.id), today=NOW.date())
    actual = generate_recommendations(metrics.topics)

    assert len(actual.items) == len(expected)
    if expected:
        assert actual.empty_reason is None
    else:
        has_rated = any(t.label in ("strong", "medium", "weak") for t in metrics.topics)
        assert actual.empty_reason == (
            "no_topic_needs_review" if has_rated else "insufficient_data"
        )

    order_by_id = {t.id: t.order_no for t in metrics.topics}
    for got, exp in zip(actual.items, expected, strict=True):
        assert got.rank == exp.rank
        assert order_by_id[got.topic_id] == exp.topic_no
        assert got.topic_name == exp.topic_name
        assert got.type == "review_topic"
        assert got.status == "pending"
        assert got.resource_url is None
        assert got.assessment_id is None
        assert got.priority_score == exp.priority_score
        assert [(r.code, r.detail) for r in got.reasons] == exp.reasons
        assert got.reason_text == exp.reason_text
        assert got.evidence_json["reasons"] == [
            {"code": code, "detail": detail} for code, detail in exp.reasons
        ]
        assert got.evidence_json["metrics"] == exp.metrics


# ------------------------------------------------------------------ Ca biên & NFR05 (W4-C2, W4-C3)
def test_threshold_transition_removes_or_triggers_recommendation():
    # Vừa lên đúng ngưỡng 50.0% (medium), wrong_rate < 40%, trend stable -> không còn gợi ý
    improved = _topic(
        id=1,
        order_no=1,
        avg_pct=50.0,
        label="medium",
        wrong_total=7,
        total_questions=20,
        wrong_rate_pct=35.0,
    )
    res_ok = generate_recommendations([improved])
    assert res_ok.items == [] and res_ok.empty_reason == "no_topic_needs_review"

    # Chạm đúng ngưỡng wrong_rate_pct = 40.0% -> kích hoạt đúng lý do many_wrong_answers
    at_wrong_threshold = _topic(
        id=1,
        order_no=1,
        avg_pct=60.0,
        label="medium",
        wrong_total=8,
        total_questions=20,
        wrong_rate_pct=40.0,
    )
    res_warn = generate_recommendations([at_wrong_threshold])
    assert len(res_warn.items) == 1
    assert [r.code for r in res_warn.items[0].reasons] == ["many_wrong_answers"]


@pytest.mark.parametrize("username", ["sv01", "sv02", "sv03", "sv04", "sv05"])
def test_nfr05_explainability_invariants_across_all_demo_students(session, username):
    """Kiểm tra NFR05: mọi gợi ý có >= 1 lý do, reason_text khớp reasons, số khớp metrics."""
    seed_demo_data(session, now=NOW)
    session.commit()
    user = session.scalar(select(User).where(User.username == username))

    metrics = compute_student_metrics(load_student_course_data(session, user.id), today=NOW.date())
    rec_set = generate_recommendations(metrics.topics)

    for item in rec_set.items:
        # 1. Ít nhất 1 lý do và evidence_json hợp lệ theo schema API
        assert len(item.reasons) >= 1
        assert len(item.evidence_json["reasons"]) == len(item.reasons)
        for raw_r in item.evidence_json["reasons"]:
            Reason.model_validate(raw_r)
        RecommendationMetrics.model_validate(item.evidence_json["metrics"])

        # 2. reason_text khớp tuyệt đối với danh sách reasons
        assert item.reason_text == " ".join(r.detail for r in item.reasons)

        # 3. Mọi con số trong câu giải thích đều đối chiếu được với metrics (NFR05)
        m = item.metrics
        for reason in item.reasons:
            if reason.code == "low_average":
                assert m.avg_pct is not None and m.avg_pct < 50.0
                assert f"{fmt_vn(r1(m.avg_pct))}%" in reason.detail
            elif reason.code == "many_wrong_answers":
                assert m.wrong_rate_pct is not None and m.wrong_rate_pct >= 40.0
                assert f"{m.wrong_total}/{m.total_questions} câu" in reason.detail
                assert f"({fmt_vn(r1(m.wrong_rate_pct))}%)" in reason.detail
            elif reason.code == "declining_trend":
                assert m.trend.status == "down"
                assert m.trend.delta_pct is not None
                assert m.trend.latest_pct is not None and m.trend.previous_pct is not None
                assert f"{fmt_vn(r1(m.trend.latest_pct))}%" in reason.detail
                assert f"{fmt_vn(-r1(m.trend.delta_pct))} điểm %" in reason.detail
                assert f"({fmt_vn(r1(m.trend.previous_pct))}%)" in reason.detail
