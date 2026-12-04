"""Kiểm thử API tổng hợp (W3-B5):
- Xác thực 401 khi thiếu / sai / hết hạn token hoặc tài khoản bị khóa trên mọi route bảo vệ.
- Cô lập dữ liệu giữa các sinh viên (người này không đọc/sửa được dữ liệu người kia).
- Đầy đủ mã lỗi của `POST /results` (401, 404, 409 assessment_not_assigned, 422).
- Khớp hợp đồng `docs/03-api/openapi.yaml` cho tất cả các route đã cài đặt.
"""

from datetime import datetime, timedelta
from pathlib import Path

import anyio
import httpx
import pytest
import yaml
from sqlalchemy import select

from app.analytics.constants import VN_TZ
from app.core.database import get_db
from app.core.security import create_access_token, hash_password
from app.core.time import to_iso
from app.main import app
from app.models import Assessment, User
from app.seed.seed_data import seed_demo_data
from app.services import results as results_service

API_DIR = Path(__file__).resolve().parents[2] / "docs" / "03-api"
NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)  # Tuần 5 (bài tuần 6 chưa giao)

PROTECTED_GET_ROUTES = [
    "/dashboard/summary",
    "/topics",
    "/topics/4/results",
    "/analysis/strengths-weaknesses",
    "/recommendations",
    "/progress/weekly",
]


@pytest.fixture
def api_session(session):
    seed_demo_data(session, now=NOW)
    session.commit()

    def _override_db():
        yield session

    app.dependency_overrides[get_db] = _override_db
    try:
        yield session
    finally:
        app.dependency_overrides.clear()


def _user(session, username: str) -> User:
    return session.scalar(select(User).where(User.username == username))


def _auth_header(user_id: int, *, expires_delta: timedelta | None = None) -> dict[str, str]:
    token = create_access_token(user_id, expires_delta=expires_delta)
    return {"Authorization": f"Bearer {token}"}


# ------------------------------------------------------------------ 1. Không có / sai token -> 401
def test_protected_routes_require_valid_bearer_token(api_session):
    sv02 = _user(api_session, "sv02")
    inactive = User(
        username="sv_locked",
        password_hash=hash_password("Demo@123"),
        display_name="SV bị khóa",
        is_active=False,
    )
    api_session.add(inactive)
    api_session.commit()

    bad_headers = [
        {},
        {"Authorization": "Bearer khong-hop-le"},
        {"Authorization": f"Basic {create_access_token(sv02.id)}"},
        _auth_header(sv02.id, expires_delta=timedelta(seconds=-5)),
        _auth_header(inactive.id),
        _auth_header(999999),
    ]

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            for headers in bad_headers:
                for path in PROTECTED_GET_ROUTES:
                    res = await client.get(path, headers=headers)
                    assert res.status_code == 401, (path, headers)
                    body = res.json()
                    assert body["error"]["code"] == "unauthorized"
                    assert body["error"]["message"]

                post_res = await client.post(
                    "/results",
                    json={"assessment_id": 15, "score": 12, "wrong_count": 8},
                    headers=headers,
                )
                assert post_res.status_code == 401
                assert post_res.json()["error"]["code"] == "unauthorized"

    anyio.run(_run)


# ------------------------------------------------------------------ 2. Cô lập dữ liệu giữa sinh viên
def test_student_cannot_read_or_affect_another_students_data(api_session):
    sv01 = _user(api_session, "sv01")
    sv02 = _user(api_session, "sv02")
    sv03 = _user(api_session, "sv03")

    h_sv01 = _auth_header(sv01.id)
    h_sv02 = _auth_header(sv02.id)
    h_sv03 = _auth_header(sv03.id)

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            # Dashboard: sv02 và sv03 nhận thống kê riêng
            d2 = (await client.get("/dashboard/summary", headers=h_sv02)).json()
            d3 = (await client.get("/dashboard/summary", headers=h_sv03)).json()
            assert d2["label_counts"]["weak"] > 0
            assert d3["label_counts"]["weak"] == 0
            assert d2["average_pct"] != d3["average_pct"]

            # Chi tiết chủ đề Đồ thị (id=5): sv02 yếu, sv03 mạnh, lịch sử làm bài không lẫn
            t2 = (await client.get("/topics/5/results", headers=h_sv02)).json()
            t3 = (await client.get("/topics/5/results", headers=h_sv03)).json()
            assert t2["topic"]["label"] == "weak"
            assert t3["topic"]["label"] == "strong"
            ids_sv02 = {att["id"] for a in t2["assessments"] for att in a["attempts"]}
            ids_sv03 = {att["id"] for a in t3["assessments"] for att in a["attempts"]}
            assert ids_sv02 and ids_sv03 and ids_sv02.isdisjoint(ids_sv03)

            # Phân tích điểm mạnh/yếu
            sw2 = (await client.get("/analysis/strengths-weaknesses", headers=h_sv02)).json()
            sw3 = (await client.get("/analysis/strengths-weaknesses", headers=h_sv03)).json()
            assert len(sw2["groups"]["weak"]) == 2
            assert sw3["groups"]["weak"] == []

            # Gợi ý ôn tập: sv02 có 3 gợi ý trong DB; sv03 vẫn rỗng, không đọc nhầm gợi ý sv02
            rec2 = (await client.get("/recommendations", headers=h_sv02)).json()
            rec3 = (await client.get("/recommendations", headers=h_sv03)).json()
            assert len(rec2["items"]) == 3
            assert rec3["items"] == []
            assert rec3["empty_reason"] == "no_topic_needs_review"

            # Tiến bộ tuần: sv01 đi lên, sv02 đi xuống
            p1 = (await client.get("/progress/weekly", headers=h_sv01)).json()
            p2 = (await client.get("/progress/weekly", headers=h_sv02)).json()
            assert p1["trend"]["status"] == "up"
            assert p2["trend"]["status"] == "down"

            # Ghi kết quả của sv02 không làm thay đổi dữ liệu của sv01 và sv03
            d1_before = (await client.get("/dashboard/summary", headers=h_sv01)).json()
            d3_before = (await client.get("/dashboard/summary", headers=h_sv03)).json()

            post = await client.post(
                "/results",
                json={"assessment_id": 15, "score": 18, "wrong_count": 2},
                headers=h_sv02,
            )
            assert post.status_code == 201

            d1_after = (await client.get("/dashboard/summary", headers=h_sv01)).json()
            d3_after = (await client.get("/dashboard/summary", headers=h_sv03)).json()
            assert d1_after["average_pct"] == d1_before["average_pct"]
            assert d1_after["completion"] == d1_before["completion"]
            assert d3_after["average_pct"] == d3_before["average_pct"]
            assert d3_after["completion"] == d3_before["completion"]

    anyio.run(_run)


# ------------------------------------------------------------------ 3. Các mã lỗi của POST /results
def test_post_results_all_error_codes(api_session, monkeypatch):
    # Cố định mốc thời gian về tuần 5 (NOW) để kiểm tra chính xác lỗi 409 bài tuần 6 và lỗi tương lai
    monkeypatch.setattr(results_service, "_resolve_now", lambda _now=None: NOW)

    sv02 = _user(api_session, "sv02")
    headers = _auth_header(sv02.id)
    future_assessment = api_session.scalars(
        select(Assessment).where(Assessment.week_no == 6)
    ).first()
    assert future_assessment is not None

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            # 404 not_found
            r404 = await client.post(
                "/results",
                json={"assessment_id": 99999, "score": 5, "wrong_count": 5},
                headers=headers,
            )
            assert r404.status_code == 404
            assert r404.json()["error"]["code"] == "not_found"

            # 409 assessment_not_assigned (bài tuần 6 khi hiện tại đang là tuần 5)
            r409 = await client.post(
                "/results",
                json={"assessment_id": future_assessment.id, "score": 5, "wrong_count": 5},
                headers=headers,
            )
            assert r409.status_code == 409
            assert r409.json()["error"]["code"] == "assessment_not_assigned"

            # 422 score > max_score
            r_score = await client.post(
                "/results",
                json={"assessment_id": 15, "score": 25, "wrong_count": 5},
                headers=headers,
            )
            assert r_score.status_code == 422
            assert r_score.json()["error"]["code"] == "validation_error"
            assert any(f["field"] == "score" for f in r_score.json()["error"]["fields"])

            # 422 wrong_count > total_questions
            r_wrong = await client.post(
                "/results",
                json={"assessment_id": 15, "score": 10, "wrong_count": 21},
                headers=headers,
            )
            assert r_wrong.status_code == 422
            assert r_wrong.json()["error"]["code"] == "validation_error"
            assert any(f["field"] == "wrong_count" for f in r_wrong.json()["error"]["fields"])

            # 422 completed_at ở tương lai
            r_future_end = await client.post(
                "/results",
                json={
                    "assessment_id": 15,
                    "score": 10,
                    "wrong_count": 5,
                    "completed_at": to_iso(NOW + timedelta(hours=2)),
                },
                headers=headers,
            )
            assert r_future_end.status_code == 422
            assert any(f["field"] == "completed_at" for f in r_future_end.json()["error"]["fields"])

            # 422 started_at ở tương lai
            r_future_start = await client.post(
                "/results",
                json={
                    "assessment_id": 15,
                    "score": 10,
                    "wrong_count": 5,
                    "started_at": to_iso(NOW + timedelta(minutes=30)),
                },
                headers=headers,
            )
            assert r_future_start.status_code == 422
            assert any(f["field"] == "started_at" for f in r_future_start.json()["error"]["fields"])

            # 422 started_at > completed_at
            r_order = await client.post(
                "/results",
                json={
                    "assessment_id": 15,
                    "score": 10,
                    "wrong_count": 5,
                    "started_at": to_iso(NOW - timedelta(minutes=5)),
                    "completed_at": to_iso(NOW - timedelta(minutes=15)),
                },
                headers=headers,
            )
            assert r_order.status_code == 422
            assert any(f["field"] == "started_at" for f in r_order.json()["error"]["fields"])

            # 422 schema validation (score âm hoặc trường thừa)
            r_extra = await client.post(
                "/results",
                json={"assessment_id": 15, "score": -1, "wrong_count": 0, "extra_key": 1},
                headers=headers,
            )
            assert r_extra.status_code == 422
            assert r_extra.json()["error"]["code"] == "validation_error"
            assert len(r_extra.json()["error"]["fields"]) >= 1

    anyio.run(_run)


# ------------------------------------------------------------------ 4. Khớp hợp đồng openapi.yaml
def test_implemented_routes_and_schemas_match_openapi_contract():
    spec = yaml.safe_load((API_DIR / "openapi.yaml").read_text(encoding="utf-8"))
    implemented = app.openapi()

    expected_routes = {
        ("/health", "get"),
        ("/dashboard/summary", "get"),
        ("/topics", "get"),
        ("/topics/{topic_id}/results", "get"),
        ("/analysis/strengths-weaknesses", "get"),
        ("/recommendations", "get"),
        ("/progress/weekly", "get"),
        ("/results", "post"),
    }
    actual_routes = {
        (path, method.lower())
        for path, methods in implemented["paths"].items()
        for method in methods
    }
    assert expected_routes <= actual_routes

    for path, methods in implemented["paths"].items():
        assert path in spec["paths"]
        for method, op in methods.items():
            spec_op = spec["paths"][path][method]
            assert set(op["responses"]) <= set(spec_op["responses"]), (path, method)
            assert op["operationId"] == spec_op["operationId"], (path, method)

    impl_schemas = implemented["components"]["schemas"]
    spec_schemas = spec["components"]["schemas"]
    shared = [
        name
        for name, schema in impl_schemas.items()
        if name in spec_schemas
        and isinstance(schema.get("properties"), dict)
        and isinstance(spec_schemas[name].get("properties"), dict)
    ]
    assert len(shared) >= 15
    for name in shared:
        assert set(impl_schemas[name]["properties"]) == set(spec_schemas[name]["properties"]), name
        assert set(impl_schemas[name].get("required", [])) == set(
            spec_schemas[name].get("required", [])
        ), name
