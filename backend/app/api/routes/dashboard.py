"""Endpoint tổng quan kết quả học tập (FR02)."""

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas import DashboardSummary, Error
from app.services.learning import get_dashboard_summary

router = APIRouter(tags=["Dashboard"])


@router.get(
    "/dashboard/summary",
    operation_id="getDashboardSummary",
    response_model=DashboardSummary,
    summary="Tổng quan kết quả học tập",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
    },
)
def dashboard_summary(db: DbSession, current_user: CurrentUser) -> DashboardSummary:
    return get_dashboard_summary(db, current_user)
