"""Kiểm thử xử lý lỗi toàn cục theo khuôn `Error` (W4-B1): 401, 404, 409, 422, 500."""

from datetime import datetime

import anyio
import httpx
import pytest
from sqlalchemy import select

from app import schemas
from app.analytics.constants import VN_TZ
from app.core.database import get_db
from app.core.errors import INTERNAL_ERROR_MESSAGE, NOT_FOUND_MESSAGE
from app.core.security import create_access_token
from app.main import app
from app.models import Assessment, User
from app.seed.seed_data import seed_demo_data
from app.services import results as results_service

NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)


@pytest.fixture
def seeded_api(session):
    seed_demo_data(session, now=NOW)
    session.commit()

    def _override_db():
        yield session

    app.dependency_overrides[get_db] = _override_db
    try:
        yield session
    finally:
        app.dependency_overrides.clear()


def test_global_error_handlers_401_404_409_422(seeded_api, monkeypatch):
    monkeypatch.setattr(results_service, "_resolve_now", lambda _now=None: NOW)
    sv02 = seeded_api.scalar(select(User).where(User.username == "sv02"))
    future_a = seeded_api.scalars(select(Assessment).where(Assessment.week_no == 6)).first()
    headers = {"Authorization": f"Bearer {create_access_token(sv02.id)}"}

    async def _run():
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            # 401 unauthorized
            r401 = await client.get("/dashboard/summary")
            assert r401.status_code == 401
            assert r401.headers.get("www-authenticate") == "Bearer"
            e401 = schemas.Error.model_validate(r401.json())
            assert e401.error.code == "unauthorized"
            assert "fields" not in r401.json()["error"]

            # 404 trên đường dẫn không tồn tại (Starlette mặc định) -> tiếng Việt đúng khuôn Error
            r404_path = await client.get("/duong-dan-khong-ton-tai")
            assert r404_path.status_code == 404
            e404_path = schemas.Error.model_validate(r404_path.json())
            assert e404_path.error.code == "not_found"
            assert e404_path.error.message == NOT_FOUND_MESSAGE

            # 404 trên chủ đề không tồn tại
            r404_topic = await client.get("/topics/99999/results", headers=headers)
            assert r404_topic.status_code == 404
            assert schemas.Error.model_validate(r404_topic.json()).error.code == "not_found"

            # 409 assessment_not_assigned
            r409 = await client.post(
                "/results",
                json={"assessment_id": future_a.id, "score": 5, "wrong_count": 5},
                headers=headers,
            )
            assert r409.status_code == 409
            assert schemas.Error.model_validate(r409.json()).error.code == "assessment_not_assigned"

            # 422 validation_error từ Pydantic (thiếu trường, điểm âm, trường thừa) -> tiếng Việt
            r422_schema = await client.post(
                "/results",
                json={"assessment_id": 15, "score": -2, "extra_field": "abc"},
                headers=headers,
            )
            assert r422_schema.status_code == 422
            e422 = schemas.Error.model_validate(r422_schema.json())
            assert e422.error.code == "validation_error"
            assert e422.error.fields and len(e422.error.fields) >= 3
            field_map = {f.field: f.message for f in e422.error.fields}
            assert "wrong_count" in field_map and "bắt buộc" in field_map["wrong_count"]
            assert "score" in field_map and "lớn hơn hoặc bằng 0" in field_map["score"]
            assert "extra_field" in field_map and "không được phép" in field_map["extra_field"]

            # 422 JSON hỏng
            r422_json = await client.post(
                "/results",
                content="{bad json",
                headers={**headers, "Content-Type": "application/json"},
            )
            assert r422_json.status_code == 422
            e422_json = schemas.Error.model_validate(r422_json.json())
            assert e422_json.error.code == "validation_error"
            assert e422_json.error.fields

    anyio.run(_run)


def test_unhandled_exception_returns_500_without_leaking_internals(seeded_api):
    sv02 = seeded_api.scalar(select(User).where(User.username == "sv02"))
    headers = {"Authorization": f"Bearer {create_access_token(sv02.id)}"}

    class ExplodingSession:
        def get(self, *_args, **_kwargs):
            return sv02

        def scalars(self, *_args, **_kwargs):
            raise RuntimeError("SECRET_SQL_PATH=/var/private/studylens.db password=topsecret")

    app.dependency_overrides[get_db] = lambda: ExplodingSession()

    async def _run():
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            r500 = await client.get("/dashboard/summary", headers=headers)
            assert r500.status_code == 500
            body = r500.json()
            err = schemas.Error.model_validate(body)
            assert err.error.code == "internal_error"
            assert err.error.message == INTERNAL_ERROR_MESSAGE
            assert "fields" not in body["error"]
            # Không rò rỉ bất kỳ chi tiết nội bộ nào (NFR06)
            for secret in (
                "SECRET_SQL_PATH",
                "studylens.db",
                "topsecret",
                "RuntimeError",
                "Traceback",
            ):
                assert secret not in r500.text

    anyio.run(_run)
