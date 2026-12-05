"""Kiểm thử xác thực và bảo mật (W4-B2, FR01, FR12, NFR06):
- POST /auth/login (đúng mật khẩu, sai mật khẩu, sai username, is_active = 0)
- GET /auth/me (token hợp lệ, hết hạn, sai chữ ký, tài khoản bị vô hiệu hóa)
- POST /auth/logout & thu hồi token (token đã đăng xuất không dùng lại được)
- Cô lập dữ liệu giữa người dùng sau khi đăng nhập
- Toàn bộ 11/11 endpoint khớp hợp đồng docs/03-api/openapi.yaml
"""

import json
from datetime import datetime, timedelta
from pathlib import Path

import anyio
import httpx
import pytest
import yaml
from sqlalchemy import select

from app.analytics.constants import VN_TZ
from app.core.database import get_db
from app.core.security import clear_revoked_tokens, create_access_token, hash_password
from app.main import app
from app.models import User
from app.seed.seed_data import DEFAULT_PASSWORD, seed_demo_data

API_DIR = Path(__file__).resolve().parents[2] / "docs" / "03-api"
NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)


@pytest.fixture
def auth_session(session):
    clear_revoked_tokens()
    seed_demo_data(session, now=NOW)
    session.commit()

    def _override_db():
        yield session

    app.dependency_overrides[get_db] = _override_db
    try:
        yield session
    finally:
        app.dependency_overrides.clear()
        clear_revoked_tokens()


def _example(name: str) -> dict:
    return json.loads((API_DIR / "examples" / f"{name}.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ 1. POST /auth/login & GET /auth/me
def test_login_success_and_get_me_match_examples(auth_session):
    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            res = await client.post(
                "/auth/login",
                json={"username": "sv02", "password": DEFAULT_PASSWORD},
            )
            assert res.status_code == 200
            body = res.json()
            assert body["token_type"] == "bearer"
            assert body["expires_in"] == 3600
            assert body["access_token"]
            assert body["user"] == _example("auth-me")

            # Không phân biệt hoa/thường cho username (COLLATE NOCASE)
            res_upper = await client.post(
                "/auth/login",
                json={"username": "SV02", "password": DEFAULT_PASSWORD},
            )
            assert res_upper.status_code == 200
            assert res_upper.json()["user"]["username"] == "sv02"

            # GET /auth/me khớp auth-me.json
            me = await client.get(
                "/auth/me",
                headers={"Authorization": f"Bearer {body['access_token']}"},
            )
            assert me.status_code == 200
            assert me.json() == _example("auth-me")

    anyio.run(_run)

    sv02 = auth_session.scalar(select(User).where(User.username == "sv02"))
    assert sv02.last_login_at is not None and sv02.last_login_at.endswith("Z")


def test_login_failures_return_identical_401_invalid_credentials(auth_session):
    inactive = User(
        username="sv_inactive",
        password_hash=hash_password(DEFAULT_PASSWORD),
        display_name="Tài khoản bị khóa",
        is_active=False,
    )
    auth_session.add(inactive)
    auth_session.commit()

    expected_error = _example("error-invalid-credentials")

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            cases = [
                {"username": "khong_ton_tai", "password": DEFAULT_PASSWORD},
                {"username": "sv02", "password": "SaiMatKhau!"},
                {"username": "sv_inactive", "password": DEFAULT_PASSWORD},
            ]
            for payload in cases:
                res = await client.post("/auth/login", json=payload)
                assert res.status_code == 401
                assert res.json() == expected_error

            # Thiếu mật khẩu -> 422 validation_error
            bad_req = await client.post("/auth/login", json={"username": "sv02", "password": ""})
            assert bad_req.status_code == 422
            assert bad_req.json()["error"]["code"] == "validation_error"

    anyio.run(_run)


# ------------------------------------------------------------------ 2. Bảo mật JWT (NFR06)
def test_expired_tampered_and_deactivated_user_tokens_are_rejected(auth_session):
    sv02 = auth_session.scalar(select(User).where(User.username == "sv02"))
    valid_token = create_access_token(sv02.id)
    expired_token = create_access_token(sv02.id, expires_delta=timedelta(seconds=-10))
    tampered_token = valid_token[:-2] + ("AA" if not valid_token.endswith("AA") else "BB")

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            for bad in (expired_token, tampered_token, "khong.phai.jwt"):
                res = await client.get("/auth/me", headers={"Authorization": f"Bearer {bad}"})
                assert res.status_code == 401
                assert res.json() == _example("error-unauthorized")

            # Khi tài khoản bị vô hiệu hóa (is_active = 0), token đã cấp trước đó cũng bị từ chối
            sv02.is_active = False
            auth_session.commit()

            deactivated = await client.get(
                "/auth/me", headers={"Authorization": f"Bearer {valid_token}"}
            )
            assert deactivated.status_code == 401
            assert deactivated.json()["error"]["code"] == "unauthorized"

    anyio.run(_run)


# ------------------------------------------------------------------ 3. Đăng xuất & thu hồi token (FR12)
def test_logout_revokes_token_immediately_without_affecting_new_sessions(auth_session):
    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            # Không có token -> 401
            unauth = await client.post("/auth/logout")
            assert unauth.status_code == 401
            assert unauth.json()["error"]["code"] == "unauthorized"

            # Đăng nhập phiên 1
            login1 = await client.post(
                "/auth/login", json={"username": "sv02", "password": DEFAULT_PASSWORD}
            )
            token1 = login1.json()["access_token"]
            h1 = {"Authorization": f"Bearer {token1}"}

            # Đăng nhập phiên 2
            login2 = await client.post(
                "/auth/login", json={"username": "sv02", "password": DEFAULT_PASSWORD}
            )
            token2 = login2.json()["access_token"]
            h2 = {"Authorization": f"Bearer {token2}"}

            # Đăng xuất phiên 1 -> 204
            out = await client.post("/auth/logout", headers=h1)
            assert out.status_code == 204
            assert out.content == b""

            # Dùng lại token1 -> bị từ chối 401 trên mọi endpoint bảo vệ
            for path in ("/auth/me", "/dashboard/summary", "/recommendations"):
                rejected = await client.get(path, headers=h1)
                assert rejected.status_code == 401
                assert rejected.json()["error"]["code"] == "unauthorized"

            assert (await client.post("/auth/logout", headers=h1)).status_code == 401

            # Phiên 2 vẫn hoạt động bình thường
            assert (await client.get("/auth/me", headers=h2)).status_code == 200

    anyio.run(_run)


# ------------------------------------------------------------------ 4. Cô lập dữ liệu qua login thật
def test_authenticated_users_only_access_their_own_data(auth_session):
    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            t1 = (
                await client.post(
                    "/auth/login", json={"username": "sv01", "password": DEFAULT_PASSWORD}
                )
            ).json()["access_token"]
            t2 = (
                await client.post(
                    "/auth/login", json={"username": "sv02", "password": DEFAULT_PASSWORD}
                )
            ).json()["access_token"]

            me1 = (await client.get("/auth/me", headers={"Authorization": f"Bearer {t1}"})).json()
            me2 = (await client.get("/auth/me", headers={"Authorization": f"Bearer {t2}"})).json()
            assert me1["username"] == "sv01" and me2["username"] == "sv02"

            d1 = (
                await client.get("/dashboard/summary", headers={"Authorization": f"Bearer {t1}"})
            ).json()
            d2 = (
                await client.get("/dashboard/summary", headers={"Authorization": f"Bearer {t2}"})
            ).json()
            assert d1["average_pct"] != d2["average_pct"]

    anyio.run(_run)


# ------------------------------------------------------------------ 5. Đủ 11/11 route theo OpenAPI
def test_all_eleven_openapi_endpoints_are_implemented_and_match_spec():
    spec = yaml.safe_load((API_DIR / "openapi.yaml").read_text(encoding="utf-8"))
    implemented = app.openapi()

    spec_routes = {
        (path, method.lower()) for path, methods in spec["paths"].items() for method in methods
    }
    impl_routes = {
        (path, method.lower())
        for path, methods in implemented["paths"].items()
        for method in methods
    }
    assert impl_routes == spec_routes
    assert len(impl_routes) == 11


# ------------------------------------------------------------------ 6. Bổ sung bảo mật NFR06 (W5-B4)
def test_all_nine_protected_endpoints_require_valid_bearer_token(auth_session):
    """Mọi endpoint ngoài /health và /auth/login phải từ chối 401 khi thiếu hoặc sai Bearer token."""
    import base64

    # Giả mạo JWT với alg=none (tấn công algorithm confusion)
    header = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode()
    payload = (
        base64.urlsafe_b64encode(b'{"sub":"2","iat":1700000000,"exp":9999999999}')
        .rstrip(b"=")
        .decode()
    )
    alg_none_token = f"{header}.{payload}."

    protected_calls = [
        ("POST", "/auth/logout", None),
        ("GET", "/auth/me", None),
        ("GET", "/dashboard/summary", None),
        ("GET", "/topics", None),
        ("GET", "/topics/1/results", None),
        ("GET", "/analysis/strengths-weaknesses", None),
        ("GET", "/recommendations", None),
        ("GET", "/progress/weekly", None),
        ("POST", "/results", {"assessment_id": 1, "score": 8, "wrong_count": 2}),
    ]

    bad_header_sets = [
        {},
        {"Authorization": "Basic dXNlcjpwYXNz"},
        {"Authorization": f"Bearer {alg_none_token}"},
    ]

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            for method, path, body in protected_calls:
                for hdrs in bad_header_sets:
                    res = await client.request(method, path, headers=hdrs, json=body)
                    assert res.status_code == 401, f"{method} {path} với {hdrs}"
                    assert res.json()["error"]["code"] == "unauthorized"

    anyio.run(_run)


def test_auth_responses_never_leak_password_hash_and_production_rejects_default_secret(
    auth_session,
):
    """Phản hồi xác thực không bao giờ lộ password_hash; production cấm SECRET_KEY mặc định."""
    from pydantic import ValidationError

    from app.core.config import Settings

    with pytest.raises(ValidationError):
        Settings(environment="production", secret_key="dev-only-secret-change-me")

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            login = await client.post(
                "/auth/login", json={"username": "sv02", "password": DEFAULT_PASSWORD}
            )
            assert login.status_code == 200
            assert "password" not in login.text.lower()
            token = login.json()["access_token"]

            me = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
            assert me.status_code == 200
            assert "password" not in me.text.lower()

    anyio.run(_run)


def test_post_result_is_isolated_between_users(auth_session):
    """Ghi nhận kết quả của sv01 không làm thay đổi dữ liệu và gợi ý của sv02."""
    from app.models import Assessment

    week1_a = auth_session.scalars(select(Assessment).where(Assessment.week_no == 1)).first()
    assert week1_a is not None

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            t1 = (
                await client.post(
                    "/auth/login", json={"username": "sv01", "password": DEFAULT_PASSWORD}
                )
            ).json()["access_token"]
            t2 = (
                await client.post(
                    "/auth/login", json={"username": "sv02", "password": DEFAULT_PASSWORD}
                )
            ).json()["access_token"]
            h1 = {"Authorization": f"Bearer {t1}"}
            h2 = {"Authorization": f"Bearer {t2}"}

            sv02_dash_before = (await client.get("/dashboard/summary", headers=h2)).json()
            sv02_recs_before = (await client.get("/recommendations", headers=h2)).json()["items"]

            post = await client.post(
                "/results",
                json={
                    "assessment_id": week1_a.id,
                    "score": 0,
                    "wrong_count": week1_a.total_questions,
                },
                headers=h1,
            )
            assert post.status_code == 201

            sv02_dash_after = (await client.get("/dashboard/summary", headers=h2)).json()
            sv02_recs_after = (await client.get("/recommendations", headers=h2)).json()["items"]

            assert sv02_dash_after["average_pct"] == sv02_dash_before["average_pct"]
            assert sv02_dash_after["completion"] == sv02_dash_before["completion"]
            assert [r["topic"]["id"] for r in sv02_recs_after] == [
                r["topic"]["id"] for r in sv02_recs_before
            ]

    anyio.run(_run)
