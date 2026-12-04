"""Tầng dịch vụ gợi ý ôn tập: tạo lười, lưu CSDL và tái tính gợi ý (W3-B3, FR05, FR06)."""

from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.analytics.constants import VN_TZ
from app.analytics.metrics import compute_student_metrics
from app.analytics.recommender import generate_recommendations
from app.analytics.types import EmptyReason
from app.core.time import to_iso
from app.models import Recommendation as RecommendationModel
from app.models import User
from app.schemas import (
    AssessmentRef,
    Reason,
    Recommendation,
    RecommendationList,
    RecommendationMetrics,
    TopicRef,
    TopicTrend,
)
from app.services.learning import load_student_course_data


def _resolve_now(now: datetime | None) -> datetime:
    if now is None:
        return datetime.now(UTC)
    return now if now.tzinfo is not None else now.replace(tzinfo=UTC)


def _fetch_current_recommendations(db: Session, user_id: int) -> list[RecommendationModel]:
    return list(
        db.scalars(
            select(RecommendationModel)
            .options(
                joinedload(RecommendationModel.topic),
                joinedload(RecommendationModel.assessment),
            )
            .where(
                RecommendationModel.user_id == user_id,
                RecommendationModel.is_current.is_(True),
            )
            .order_by(RecommendationModel.rank)
        ).all()
    )


def _to_recommendation_schema(row: RecommendationModel) -> Recommendation:
    evidence = row.evidence_json
    raw_reasons = evidence.get("reasons", [])
    raw_metrics = evidence.get("metrics", {})
    raw_trend = raw_metrics.get("trend", {})

    return Recommendation(
        id=row.id,
        rank=row.rank,
        type=row.type,
        topic=TopicRef(id=row.topic.id, name=row.topic.name),
        assessment=(
            AssessmentRef(id=row.assessment.id, title=row.assessment.title)
            if row.assessment is not None
            else None
        ),
        priority_score=float(row.priority_score),
        reason_text=row.reason_text,
        reasons=[Reason(code=r["code"], detail=r["detail"]) for r in raw_reasons],
        metrics=RecommendationMetrics(
            avg_pct=raw_metrics.get("avg_pct"),
            done=raw_metrics["done"],
            wrong_total=raw_metrics["wrong_total"],
            total_questions=raw_metrics["total_questions"],
            wrong_rate_pct=raw_metrics.get("wrong_rate_pct"),
            trend=TopicTrend(
                status=raw_trend["status"],
                delta_pct=raw_trend.get("delta_pct"),
                latest_pct=raw_trend.get("latest_pct"),
                previous_pct=raw_trend.get("previous_pct"),
            ),
        ),
        resource_url=row.resource_url,
        status=row.status,
        generated_at=row.generated_at,
    )


def regenerate_recommendations(
    db: Session,
    user_id: int,
    *,
    now: datetime | None = None,
    commit: bool = False,
) -> tuple[list[RecommendationModel], EmptyReason | None]:
    """Tính lại gợi ý cho `user_id`, đặt gợi ý cũ `is_current = False` và chèn gợi ý mới.

    Mặc định `commit=False` để `POST /results` có thể gọi trong cùng một giao dịch.
    """
    ts = _resolve_now(now)
    generated_at = to_iso(ts)
    data = load_student_course_data(db, user_id)
    metrics = compute_student_metrics(data, today=ts.astimezone(VN_TZ).date())
    rec_set = generate_recommendations(metrics.topics)

    db.execute(
        update(RecommendationModel)
        .where(
            RecommendationModel.user_id == user_id,
            RecommendationModel.is_current.is_(True),
        )
        .values(is_current=False)
    )
    db.flush()

    for item in rec_set.items:
        db.add(
            RecommendationModel(
                user_id=user_id,
                topic_id=item.topic_id,
                assessment_id=item.assessment_id,
                type=item.type,
                rank=item.rank,
                priority_score=item.priority_score,
                reason_text=item.reason_text,
                evidence_json=item.evidence_json,
                resource_url=item.resource_url,
                status=item.status,
                is_current=True,
                generated_at=generated_at,
            )
        )
    db.flush()

    if commit:
        db.commit()

    rows = _fetch_current_recommendations(db, user_id) if rec_set.items else []
    return rows, rec_set.empty_reason


def get_recommendations(
    db: Session,
    user: User,
    *,
    now: datetime | None = None,
) -> RecommendationList:
    """Trả gợi ý hiện hành cho `GET /recommendations`; tạo lười nếu chưa có gợi ý hiện hành."""
    ts = _resolve_now(now)
    rows = _fetch_current_recommendations(db, user.id)
    if rows:
        return RecommendationList(
            as_of=to_iso(ts),
            items=[_to_recommendation_schema(r) for r in rows],
            empty_reason=None,
        )

    rows, empty_reason = regenerate_recommendations(db, user.id, now=ts, commit=True)
    return RecommendationList(
        as_of=to_iso(ts),
        items=[_to_recommendation_schema(r) for r in rows],
        empty_reason=empty_reason,
    )
