"""Băm và kiểm tra mật khẩu (bcrypt), tạo, giải mã và thu hồi JWT (FR01, FR12, NFR06).

Dùng thư viện `bcrypt` trực tiếp cho mật khẩu và HMAC-SHA256 chuẩn RFC 7519 cho JWT.
Không lưu và không ghi log mật khẩu thô (NFR06).

Thu hồi token khi đăng xuất (FR12): dùng danh sách `jti` bị thu hồi trong bộ nhớ
(tự dọn các mục đã hết hạn). Giới hạn MVP: danh sách nằm trong bộ nhớ tiến trình nên
sẽ trống lại nếu máy chủ khởi động lại (`docs/03-api/metrics-definition.md` mục 9 #15).
"""

import base64
import hashlib
import hmac
import json
import threading
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt

from app.core.config import settings

# bcrypt chỉ xử lý tối đa 72 byte đầu của mật khẩu. Từ chối thay vì âm thầm cắt bớt.
MAX_PASSWORD_BYTES = 72

# Danh sách jti bị thu hồi -> mốc hết hạn (Unix timestamp UTC).
_REVOKED_LOCK = threading.Lock()
_REVOKED_TOKENS: dict[str, float] = {}


class InvalidTokenError(ValueError):
    """Token JWT không hợp lệ hoặc đã hết hạn."""


TokenError = InvalidTokenError


def hash_password(password: str, *, rounds: int | None = None) -> str:
    raw = password.encode("utf-8")
    if len(raw) > MAX_PASSWORD_BYTES:
        raise ValueError(f"Mật khẩu dài quá {MAX_PASSWORD_BYTES} byte")
    salt = bcrypt.gensalt(rounds=settings.bcrypt_rounds if rounds is None else rounds)
    return bcrypt.hashpw(raw, salt).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("ascii"))
    except ValueError:  # mật khẩu quá dài hoặc hash hỏng: coi là không khớp
        return False


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    try:
        padding = "=" * (-len(segment) % 4)
        return base64.urlsafe_b64decode((segment + padding).encode("ascii"))
    except Exception as exc:
        raise InvalidTokenError("Định dạng base64url của token không hợp lệ") from exc


def _sign_hs256(signing_input: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return _b64url_encode(digest)


def create_access_token(
    subject: int | str | dict[str, Any],
    *,
    expires_delta: timedelta | None = None,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Tạo JWT HS256 với `sub`, `iat`, `exp`."""
    if settings.jwt_algorithm != "HS256":
        raise ValueError(f"Chỉ hỗ trợ thuật toán HS256, nhận được: {settings.jwt_algorithm}")

    now = datetime.now(UTC)
    delta = (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload: dict[str, Any] = {}
    if isinstance(subject, dict):
        payload.update(subject)
        if "sub" in payload and payload["sub"] is not None:
            payload["sub"] = str(payload["sub"])
    else:
        payload["sub"] = str(subject)

    if extra_claims:
        payload.update(extra_claims)

    payload.setdefault("iat", int(now.timestamp()))
    payload.setdefault("jti", uuid.uuid4().hex)
    payload["exp"] = int((now + delta).timestamp())

    header = {"alg": settings.jwt_algorithm, "typ": "JWT"}
    header_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    signature_b64 = _sign_hs256(signing_input, settings.secret_key)
    return f"{header_b64}.{payload_b64}.{signature_b64}"


def _prune_revoked_locked(now_ts: float) -> None:
    expired = [jti for jti, exp in _REVOKED_TOKENS.items() if exp <= now_ts]
    for jti in expired:
        _REVOKED_TOKENS.pop(jti, None)


def revoke_access_token(token: str) -> None:
    """Đưa `jti` của token hợp lệ vào danh sách thu hồi trong bộ nhớ cho tới khi hết hạn."""
    payload = decode_access_token(token)
    jti = payload.get("jti")
    exp = payload.get("exp")
    if isinstance(jti, str) and jti and isinstance(exp, int | float):
        now_ts = datetime.now(UTC).timestamp()
        with _REVOKED_LOCK:
            _prune_revoked_locked(now_ts)
            _REVOKED_TOKENS[jti] = float(exp)


def is_token_revoked(jti: str | None) -> bool:
    """Kiểm tra `jti` có nằm trong danh sách token đã đăng xuất hay không."""
    if not isinstance(jti, str) or not jti:
        return False
    now_ts = datetime.now(UTC).timestamp()
    with _REVOKED_LOCK:
        _prune_revoked_locked(now_ts)
        return jti in _REVOKED_TOKENS


def clear_revoked_tokens() -> None:
    """Xóa danh sách token bị thu hồi trong bộ nhớ (chỉ dùng trong kiểm thử)."""
    with _REVOKED_LOCK:
        _REVOKED_TOKENS.clear()


def decode_access_token(token: str) -> dict[str, Any]:
    """Kiểm tra chữ ký và hạn của JWT HS256; trả payload hoặc ném `InvalidTokenError`."""
    if not isinstance(token, str) or not token:
        raise InvalidTokenError("Token trống")

    parts = token.split(".")
    if len(parts) != 3 or not all(parts):
        raise InvalidTokenError("Cấu trúc JWT không hợp lệ")

    header_b64, payload_b64, signature_b64 = parts
    try:
        header = json.loads(_b64url_decode(header_b64).decode("utf-8"))
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, InvalidTokenError) as exc:
        raise InvalidTokenError("Nội dung JWT không phải JSON hợp lệ") from exc

    if not isinstance(header, dict) or not isinstance(payload, dict):
        raise InvalidTokenError("Header hoặc payload của JWT không hợp lệ")

    if header.get("alg") != settings.jwt_algorithm or settings.jwt_algorithm != "HS256":
        raise InvalidTokenError("Thuật toán JWT không khớp")

    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected_sig = _sign_hs256(signing_input, settings.secret_key)
    if not hmac.compare_digest(signature_b64, expected_sig):
        raise InvalidTokenError("Chữ ký JWT không hợp lệ")

    exp = payload.get("exp")
    if isinstance(exp, bool) or not isinstance(exp, int | float):
        raise InvalidTokenError("Token thiếu hạn sử dụng (exp)")
    if exp <= datetime.now(UTC).timestamp():
        raise InvalidTokenError("Token đã hết hạn")

    sub = payload.get("sub")
    if sub is None or isinstance(sub, bool) or str(sub).strip() == "":
        raise InvalidTokenError("Token thiếu định danh người dùng (sub)")

    if is_token_revoked(payload.get("jti")):
        raise InvalidTokenError("Token đã bị thu hồi")

    return payload
