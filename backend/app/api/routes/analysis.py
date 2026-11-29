"""Endpoint phân nhóm chủ đề theo điểm mạnh, điểm yếu (FR04)."""

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas import Error, StrengthsWeaknesses
from app.services.learning import get_strengths_weaknesses

router = APIRouter(tags=["Analysis"])


@router.get(
    "/analysis/strengths-weaknesses",
    operation_id="getStrengthsWeaknesses",
    response_model=StrengthsWeaknesses,
    summary="Phân nhóm chủ đề theo điểm mạnh, điểm yếu",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
    },
)
def strengths_weaknesses(db: DbSession, current_user: CurrentUser) -> StrengthsWeaknesses:
    return get_strengths_weaknesses(db, current_user)
