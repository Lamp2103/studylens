"""Endpoint ghi nhận một lần làm bài mới (FR08)."""

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession
from app.schemas import Error, ResultCreate, ResultCreated
from app.services.results import create_result

router = APIRouter(tags=["Results"])


@router.post(
    "/results",
    operation_id="createResult",
    status_code=status.HTTP_201_CREATED,
    response_model=ResultCreated,
    summary="Ghi nhận một lần làm bài mới",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
        404: {"model": Error, "description": "Không có bài với `assessment_id` này."},
        409: {"model": Error, "description": "Bài chưa được giao (`assessment_not_assigned`)."},
        422: {
            "model": Error,
            "description": (
                "Dữ liệu không hợp lệ (điểm vượt điểm tối đa, số câu sai vượt số câu, "
                "thời gian ở tương lai...)."
            ),
        },
    },
)
def post_result(
    payload: ResultCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> ResultCreated:
    return create_result(db, current_user, payload)
