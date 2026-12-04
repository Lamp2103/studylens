"""Endpoint danh sách chủ đề và kết quả chi tiết theo chủ đề (FR03, FR04)."""

from typing import Annotated

from fastapi import APIRouter, Path

from app.api.deps import CurrentUser, DbSession
from app.schemas import Error, TopicList, TopicResults
from app.services.learning import get_topic_list, get_topic_results

router = APIRouter(tags=["Topics"])


@router.get(
    "/topics",
    operation_id="listTopics",
    response_model=TopicList,
    summary="Danh sách chủ đề kèm thống kê",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
    },
)
def list_topics(db: DbSession, current_user: CurrentUser) -> TopicList:
    return get_topic_list(db, current_user)


@router.get(
    "/topics/{topic_id}/results",
    operation_id="getTopicResults",
    response_model=TopicResults,
    summary="Kết quả chi tiết của một chủ đề",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
        404: {"model": Error, "description": "Không tìm thấy chủ đề."},
    },
)
def topic_results(
    topic_id: Annotated[int, Path(ge=1)],
    db: DbSession,
    current_user: CurrentUser,
) -> TopicResults:
    return get_topic_results(db, current_user, topic_id)
