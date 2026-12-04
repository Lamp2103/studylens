"""Endpoint gợi ý ôn tập kèm lý do giải thích (FR05, FR06)."""

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas import Error, RecommendationList
from app.services.recommendations import get_recommendations

router = APIRouter(tags=["Recommendations"])


@router.get(
    "/recommendations",
    operation_id="listRecommendations",
    response_model=RecommendationList,
    summary="Gợi ý ôn tập kèm lý do",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
    },
)
def list_recommendations(db: DbSession, current_user: CurrentUser) -> RecommendationList:
    return get_recommendations(db, current_user)
