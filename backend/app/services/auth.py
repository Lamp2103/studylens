"""Tầng dịch vụ xác thực người dùng: đăng nhập và cấp JWT (FR01, FR12, NFR06)."""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.core.time import utc_now_iso
from app.models import User as UserModel
from app.models.enums import ErrorCode
from app.schemas import LoginRequest, LoginResponse, User

INVALID_CREDENTIALS_MESSAGE = "Tên đăng nhập hoặc mật khẩu không đúng."


def authenticate_user(db: Session, payload: LoginRequest) -> LoginResponse:
    """Kiểm tra tài khoản/mật khẩu và trả JWT.

    Sai tên đăng nhập, sai mật khẩu, hoặc tài khoản bị vô hiệu hóa (`is_active = False`)
    đều trả cùng một lỗi 401 `invalid_credentials` để không tiết lộ tài khoản tồn tại (NFR06).
    """
    username = payload.username.strip()
    user = db.scalars(select(UserModel).where(UserModel.username == username)).first()

    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": ErrorCode.INVALID_CREDENTIALS.value,
                "message": INVALID_CREDENTIALS_MESSAGE,
            },
        )

    user.last_login_at = utc_now_iso()
    db.commit()

    access_token = create_access_token(user.id)
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
        user=User.model_validate(user),
    )
