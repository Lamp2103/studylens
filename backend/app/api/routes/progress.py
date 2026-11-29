"""Endpoint tiến bộ theo từng tuần (FR07)."""

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas import Error, WeeklyProgress
from app.services.learning import get_weekly_progress

router = APIRouter(tags=["Progress"])


@router.get(
    "/progress/weekly",
    operation_id="getWeeklyProgress",
    response_model=WeeklyProgress,
    summary="Tiến bộ theo từng tuần",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
    },
)
def weekly_progress(db: DbSession, current_user: CurrentUser) -> WeeklyProgress:
    return get_weekly_progress(db, current_user)
