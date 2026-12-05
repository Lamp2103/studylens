"""Tầng dịch vụ ghi nhận kết quả làm bài mới và tính lại gợi ý trong một giao dịch (W3-B4, FR08)."""

from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.analytics.constants import VN_TZ
from app.analytics.metrics import compute_current_week, r1
from app.core.time import to_iso
from app.models import Assessment, Result, Topic, User
from app.models.enums import ErrorCode
from app.schemas import CreatedResult, ResultCreate, ResultCreated
from app.services.recommendations import regenerate_recommendations


def _resolve_now(now: datetime | None) -> datetime:
    if now is None:
        return datetime.now(UTC)
    return now if now.tzinfo is not None else now.replace(tzinfo=UTC)


def _parse_iso_utc(iso_str: str) -> datetime:
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _fmt_number(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else str(value)


def create_result(
    db: Session,
    user: User,
    payload: ResultCreate,
    *,
    now: datetime | None = None,
) -> ResultCreated:
    """Lưu lần làm bài mới (`attempt_no` tự tăng) và tính lại gợi ý trong cùng một giao dịch."""
    ts = _resolve_now(now)
    ts_utc = ts.astimezone(UTC)

    assessment = db.scalars(
        select(Assessment)
        .options(joinedload(Assessment.topic).joinedload(Topic.course))
        .where(Assessment.id == payload.assessment_id)
    ).first()
    if assessment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": ErrorCode.NOT_FOUND.value,
                "message": "Không tìm thấy bài đánh giá.",
            },
        )

    course = assessment.topic.course
    week_now = compute_current_week(
        course.start_date, course.total_weeks, ts.astimezone(VN_TZ).date()
    )
    if assessment.week_no > week_now:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": ErrorCode.ASSESSMENT_NOT_ASSIGNED.value,
                "message": "Bài đánh giá này chưa được giao.",
            },
        )

    fields: list[dict[str, str]] = []
    if payload.score > assessment.max_score:
        fields.append(
            {
                "field": "score",
                "message": (
                    "Điểm không được lớn hơn điểm tối đa của bài "
                    f"({_fmt_number(assessment.max_score)})."
                ),
            }
        )
    if payload.wrong_count > assessment.total_questions:
        fields.append(
            {
                "field": "wrong_count",
                "message": (
                    "Số câu sai không được lớn hơn tổng số câu của bài "
                    f"({assessment.total_questions})."
                ),
            }
        )

    completed_at_str = payload.completed_at if payload.completed_at is not None else to_iso(ts_utc)
    completed_dt: datetime | None = None
    try:
        completed_dt = _parse_iso_utc(completed_at_str)
    except ValueError:
        fields.append(
            {
                "field": "completed_at",
                "message": "Thời điểm hoàn thành không phải ngày giờ hợp lệ.",
            }
        )
    else:
        if completed_dt > ts_utc:
            fields.append(
                {
                    "field": "completed_at",
                    "message": "Thời điểm hoàn thành không được ở tương lai.",
                }
            )

    if payload.started_at is not None:
        try:
            started_dt = _parse_iso_utc(payload.started_at)
        except ValueError:
            fields.append(
                {
                    "field": "started_at",
                    "message": "Thời điểm bắt đầu không phải ngày giờ hợp lệ.",
                }
            )
        else:
            if started_dt > ts_utc:
                fields.append(
                    {
                        "field": "started_at",
                        "message": "Thời điểm bắt đầu không được ở tương lai.",
                    }
                )
            elif completed_dt is not None and started_dt > completed_dt:
                fields.append(
                    {
                        "field": "started_at",
                        "message": "Thời điểm bắt đầu không được sau thời điểm hoàn thành.",
                    }
                )

    if fields:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "code": ErrorCode.VALIDATION_ERROR.value,
                "message": "Dữ liệu không hợp lệ.",
                "fields": fields,
            },
        )

    max_attempt = (
        db.scalar(
            select(func.max(Result.attempt_no)).where(
                Result.user_id == user.id,
                Result.assessment_id == assessment.id,
            )
        )
        or 0
    )
    next_attempt_no = max_attempt + 1

    try:
        result = Result(
            user_id=user.id,
            assessment_id=assessment.id,
            attempt_no=next_attempt_no,
            score=float(payload.score),
            wrong_count=payload.wrong_count,
            started_at=payload.started_at,
            completed_at=completed_at_str,
            duration_seconds=payload.duration_seconds,
        )
        db.add(result)
        db.flush()

        regenerate_recommendations(db, user.id, now=ts_utc, commit=False)
        db.commit()
    except Exception:
        db.rollback()
        raise

    pct = float(r1(result.score / assessment.max_score * 100.0))
    return ResultCreated(
        result=CreatedResult(
            id=result.id,
            assessment_id=assessment.id,
            attempt_no=result.attempt_no,
            score=float(result.score),
            max_score=float(assessment.max_score),
            pct=pct,
            wrong_count=result.wrong_count,
            started_at=result.started_at,
            completed_at=result.completed_at,
            duration_seconds=result.duration_seconds,
        ),
        recommendations_regenerated=True,
    )
