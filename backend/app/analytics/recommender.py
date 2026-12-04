"""Bộ sinh gợi ý ôn tập có giải thích theo `docs/03-api/metrics-definition.md` (mục 5).

Độc lập hoàn toàn khỏi FastAPI và SQLAlchemy. Mọi ngưỡng, trọng số và câu giải thích
khớp tuyệt đối với `tests/reference_metrics.py` (`NFR03`, `NFR05`).
"""

from decimal import Decimal
from typing import Any

from app.analytics.constants import (
    DECLINE_CAP,
    MAX_RECOMMENDATIONS,
    W_DECLINE,
    W_LOW_AVERAGE,
    W_WRONG,
    WRONG_RATE_TRIGGER,
)
from app.analytics.metrics import fmt_vn, r1
from app.analytics.types import (
    EmptyReason,
    ReasonResult,
    RecommendationItemResult,
    RecommendationMetricsResult,
    RecommendationSetResult,
    TopicStatResult,
)


def _build_evidence_json(
    reasons: list[ReasonResult],
    topic: TopicStatResult,
) -> dict[str, Any]:
    """Tạo `evidence_json` đúng mẫu metrics-definition.md mục 5.5."""
    return {
        "reasons": [{"code": r.code, "detail": r.detail} for r in reasons],
        "metrics": {
            "avg_pct": topic.avg_pct,
            "done": topic.assessments_done,
            "wrong_total": topic.wrong_total,
            "total_questions": topic.total_questions,
            "wrong_rate_pct": topic.wrong_rate_pct,
            "trend": {
                "status": topic.trend.status,
                "delta_pct": topic.trend.delta_pct,
                "latest_pct": topic.trend.latest_pct,
                "previous_pct": topic.trend.previous_pct,
            },
        },
    }


def generate_recommendations(topics: list[TopicStatResult]) -> RecommendationSetResult:
    """Sinh tối đa `MAX_RECOMMENDATIONS` gợi ý ôn tập kèm lý do và `empty_reason` khi rỗng."""
    has_rated_topic = False
    candidates: list[tuple[Decimal, Decimal, int, TopicStatResult, list[ReasonResult]]] = []

    for topic in topics:
        if topic.label in ("insufficient", "no_data"):
            continue
        has_rated_topic = True

        avg = Decimal(str(topic.avg_pct))
        wrong_rate = (
            Decimal(str(topic.wrong_rate_pct)) if topic.wrong_rate_pct is not None else Decimal(0)
        )
        reasons: list[ReasonResult] = []

        if topic.label == "weak":
            reasons.append(
                ReasonResult(
                    code="low_average",
                    detail=(
                        f"Điểm trung bình của chủ đề là {fmt_vn(avg)}%, thuộc mức yếu (dưới 50%)."
                    ),
                )
            )

        if topic.wrong_rate_pct is not None and wrong_rate >= WRONG_RATE_TRIGGER:
            reasons.append(
                ReasonResult(
                    code="many_wrong_answers",
                    detail=(
                        f"Bạn trả lời sai {topic.wrong_total}/{topic.total_questions} câu "
                        f"({fmt_vn(wrong_rate)}%) ở các bài đã làm."
                    ),
                )
            )

        decline = Decimal(0)
        if topic.trend.status == "down" and topic.label != "strong":
            delta = Decimal(str(topic.trend.delta_pct))
            latest_pct = Decimal(str(topic.trend.latest_pct))
            previous_pct = Decimal(str(topic.trend.previous_pct))
            decline = min(-delta, DECLINE_CAP) / DECLINE_CAP * 100
            reasons.append(
                ReasonResult(
                    code="declining_trend",
                    detail=(
                        f"Bài gần nhất ({topic.trend.latest_title}) đạt {fmt_vn(latest_pct)}%, "
                        f"giảm {fmt_vn(-delta)} điểm % so với bài trước ({fmt_vn(previous_pct)}%)."
                    ),
                )
            )

        if not reasons:
            continue

        priority = r1(W_LOW_AVERAGE * (100 - avg) + W_WRONG * wrong_rate + W_DECLINE * decline)
        candidates.append((priority, avg, topic.order_no, topic, reasons))

    candidates.sort(key=lambda item: (-item[0], item[1], item[2]))

    items: list[RecommendationItemResult] = []
    for rank, (priority, _avg, _order_no, topic, reasons) in enumerate(
        candidates[:MAX_RECOMMENDATIONS], start=1
    ):
        reason_text = " ".join(r.detail for r in reasons)
        items.append(
            RecommendationItemResult(
                rank=rank,
                type="review_topic",
                topic_id=topic.id,
                topic_name=topic.name,
                assessment_id=None,
                assessment_title=None,
                priority_score=float(priority),
                reason_text=reason_text,
                reasons=reasons,
                metrics=RecommendationMetricsResult(
                    avg_pct=topic.avg_pct,
                    done=topic.assessments_done,
                    wrong_total=topic.wrong_total,
                    total_questions=topic.total_questions,
                    wrong_rate_pct=topic.wrong_rate_pct,
                    trend=topic.trend,
                ),
                evidence_json=_build_evidence_json(reasons, topic),
                resource_url=None,
                status="pending",
            )
        )

    if items:
        empty_reason: EmptyReason | None = None
    elif has_rated_topic:
        empty_reason = "no_topic_needs_review"
    else:
        empty_reason = "insufficient_data"

    return RecommendationSetResult(items=items, empty_reason=empty_reason)
