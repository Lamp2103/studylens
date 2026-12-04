"""Các dependency dùng chung cho endpoint (phiên CSDL và xác thực JWT)."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import InvalidTokenError, decode_access_token
from app.models.enums import ErrorCode
from app.models.user import User

DbSession = Annotated[Session, Depends(get_db)]

bearer_scheme = HTTPBearer(
    scheme_name="bearerAuth",
    bearerFormat="JWT",
    auto_error=False,
)

UNAUTHORIZED_MESSAGE = "Bạn chưa đăng nhập hoặc phiên đã hết hạn. Vui lòng đăng nhập lại."


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={
            "code": ErrorCode.UNAUTHORIZED.value,
            "message": UNAUTHORIZED_MESSAGE,
        },
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    db: DbSession,
    credentials: Annotated[
        HTTPAuthorizationCredentials | str | None, Depends(bearer_scheme)
    ] = None,
) -> User:
    """Xác thực Bearer JWT và trả về người dùng đang hoạt động; ném 401 nếu không hợp lệ."""
    if isinstance(credentials, str):
        token = credentials.strip()
    elif credentials is not None and credentials.scheme.lower() == "bearer":
        token = credentials.credentials.strip()
    else:
        raise _unauthorized()

    if not token:
        raise _unauthorized()

    try:
        payload = decode_access_token(token)
        raw_sub = payload.get("sub")
        if isinstance(raw_sub, bool) or raw_sub is None:
            raise _unauthorized()
        user_id = int(raw_sub)
    except (InvalidTokenError, ValueError, TypeError) as exc:
        raise _unauthorized() from exc

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise _unauthorized()

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
