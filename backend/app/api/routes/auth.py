"""Các endpoint xác thực: POST /auth/login, POST /auth/logout, GET /auth/me (FR01, FR12)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import CurrentUser, DbSession, bearer_scheme
from app.core.security import revoke_access_token
from app.schemas import Error, LoginRequest, LoginResponse, User
from app.services.auth import authenticate_user

router = APIRouter(tags=["Auth"])


@router.post(
    "/auth/login",
    operation_id="login",
    response_model=LoginResponse,
    summary="Đăng nhập",
    responses={
        401: {"model": Error, "description": "Sai tên đăng nhập hoặc mật khẩu."},
        422: {"model": Error, "description": "Dữ liệu gửi lên không hợp lệ."},
    },
)
def login(payload: LoginRequest, db: DbSession) -> LoginResponse:
    return authenticate_user(db, payload)


@router.post(
    "/auth/logout",
    operation_id="logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Đăng xuất",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
    },
)
def logout(
    _current_user: CurrentUser,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)] = None,
) -> Response:
    if credentials is not None and credentials.credentials:
        revoke_access_token(credentials.credentials.strip())
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/auth/me",
    operation_id="getCurrentUser",
    response_model=User,
    summary="Thông tin người đang đăng nhập",
    responses={
        401: {"model": Error, "description": "Chưa đăng nhập, token sai hoặc đã hết hạn."},
    },
)
def get_me(current_user: CurrentUser) -> User:
    return User.model_validate(current_user)
