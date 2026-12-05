"""Kiểm thử độ tin cậy và các ca biên (W4-B5, NFR08):
- Sinh viên chưa làm bài nào (0 kết quả, 0 phiên học): không trả 0 thay cho null.
- Tuần 0 (môn chưa bắt đầu): assigned = 0, completion.pct = null, mọi tuần là future, POST /results -> 409.
- Môn đã kết thúc (sau tuần 6): current_week = 6, bài tuần 6 chuyển sang not_done và nộp được.
- DB lỗi: GET /health trả 503 degraded; endpoint nghiệp vụ trả 500 internal_error, không trả số sai.
"""

from datetime import datetime

import anyio
import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from app.analytics.constants import VN_TZ
from app.core.database import get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models import Assessment, User
from app.seed.seed_data import DEFAULT_PASSWORD, seed_demo_data
from app.services import learning as learning_service
from app.services import recommendations as recommendations_service
from app.services import results as results_service

WEEK5_NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)  # Tuần 5
WEEK0_NOW = datetime(2026, 10, 11, 18, 0, tzinfo=VN_TZ)  # Tuần 0 (trước 2026-10-12)
AFTER_COURSE_NOW = datetime(2027, 3, 1, 18, 0, tzinfo=VN_TZ)  # Sau tuần 6


@pytest.fixture
def rel_session(session):
    seed_demo_data(session, now=WEEK5_NOW)
    session.commit()

    def _override_db():
        yield session

    app.dependency_overrides[get_db] = _override_db
    try:
        yield session
    finally:
        app.dependency_overrides.clear()


def _pin_now(monkeypatch, moment: datetime) -> None:
    monkeypatch.setattr(learning_service, "_resolve_now", lambda _now=None: moment)
    monkeypatch.setattr(recommendations_service, "_resolve_now", lambda _now=None: moment)
    monkeypatch.setattr(results_service, "_resolve_now", lambda _now=None: moment)


# ------------------------------------------------------------------ 1. Sinh viên chưa làm bài nào
def test_student_with_zero_results_returns_nulls_and_insufficient_data(rel_session, monkeypatch):
    _pin_now(monkeypatch, WEEK5_NOW)
    empty_user = User(
        username="sv_empty",
        password_hash=hash_password(DEFAULT_PASSWORD),
        display_name="Sinh viên chưa làm bài",
        is_synthetic=True,
    )
    rel_session.add(empty_user)
    rel_session.commit()
    headers = {"Authorization": f"Bearer {create_access_token(empty_user.id)}"}

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            dash = (await client.get("/dashboard/summary", headers=headers)).json()
            assert dash["average_pct"] is None
            assert dash["completion"] == {"done": 0, "assigned": 17, "pct": 0.0}
            assert dash["trend"] == {
                "status": "insufficient",
                "delta_pct": None,
                "latest_week": None,
                "previous_week": None,
            }
            assert dash["study_time"] == {"total_minutes": 0, "current_week_minutes": 0}
            assert dash["label_counts"] == {
                "strong": 0,
                "medium": 0,
                "weak": 0,
                "insufficient": 0,
                "no_data": 6,
            }
            assert dash["lowest_topic"] is None
            assert dash["highest_topic"] is None

            topics = (await client.get("/topics", headers=headers)).json()["items"]
            assert len(topics) == 6
            for t in topics:
                assert t["label"] == "no_data"
                assert t["avg_pct"] is None
                assert t["wrong_rate_pct"] is None
                assert t["assessments_done"] == 0
                assert t["trend"]["status"] == "insufficient"

            sw = (await client.get("/analysis/strengths-weaknesses", headers=headers)).json()
            assert len(sw["groups"]["no_data"]) == 6
            assert sw["groups"]["weak"] == [] and sw["groups"]["strong"] == []

            prog = (await client.get("/progress/weekly", headers=headers)).json()
            assert all(w["avg_pct"] is None and w["assessments_done"] == 0 for w in prog["weeks"])
            assert prog["trend"]["status"] == "insufficient"

            recs = (await client.get("/recommendations", headers=headers)).json()
            assert recs["items"] == []
            assert recs["empty_reason"] == "insufficient_data"

    anyio.run(_run)


# ------------------------------------------------------------------ 2. Tuần 0 (môn chưa bắt đầu)
def test_week_zero_before_course_starts(rel_session, monkeypatch):
    _pin_now(monkeypatch, WEEK0_NOW)
    empty_user = User(
        username="sv_week0",
        password_hash=hash_password(DEFAULT_PASSWORD),
        display_name="Sinh viên tuần 0",
        is_synthetic=True,
    )
    rel_session.add(empty_user)
    rel_session.commit()
    headers = {"Authorization": f"Bearer {create_access_token(empty_user.id)}"}

    week1_a = rel_session.scalars(select(Assessment).where(Assessment.week_no == 1)).first()
    assert week1_a is not None

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            dash = (await client.get("/dashboard/summary", headers=headers)).json()
            assert dash["current_week"] == 0
            assert dash["completion"] == {"done": 0, "assigned": 0, "pct": None}

            prog = (await client.get("/progress/weekly", headers=headers)).json()
            assert prog["current_week"] == 0
            for w in prog["weeks"]:
                assert w["state"] == "future"
                assert w["avg_pct"] is None
                assert w["assessments_assigned"] == 0
                assert w["assessments_done"] == 0
                assert w["by_topic"] == []

            detail = (
                await client.get(f"/topics/{week1_a.topic_id}/results", headers=headers)
            ).json()
            assert all(a["status"] == "not_assigned" for a in detail["assessments"])

            # Nộp kết quả ở tuần 0 -> 409 assessment_not_assigned
            res = await client.post(
                "/results",
                json={"assessment_id": week1_a.id, "score": 5, "wrong_count": 5},
                headers=headers,
            )
            assert res.status_code == 409
            assert res.json()["error"]["code"] == "assessment_not_assigned"

    anyio.run(_run)


# ------------------------------------------------------------------ 3. Môn đã kết thúc (sau tuần 6)
def test_after_course_ends_clamps_to_total_weeks_and_allows_week6_submission(
    rel_session, monkeypatch
):
    _pin_now(monkeypatch, AFTER_COURSE_NOW)
    sv02 = rel_session.scalar(select(User).where(User.username == "sv02"))
    week6_a = rel_session.scalars(select(Assessment).where(Assessment.week_no == 6)).first()
    assert week6_a is not None
    headers = {"Authorization": f"Bearer {create_access_token(sv02.id)}"}

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            dash = (await client.get("/dashboard/summary", headers=headers)).json()
            assert dash["current_week"] == 6
            assert dash["completion"]["assigned"] == 18

            prog = (await client.get("/progress/weekly", headers=headers)).json()
            assert [w["state"] for w in prog["weeks"]] == [
                "past",
                "past",
                "past",
                "past",
                "past",
                "current",
            ]
            assert prog["weeks"][5]["assessments_assigned"] == 1
            assert prog["weeks"][5]["avg_pct"] is None

            # Bài tuần 6 đã giao -> cho phép nộp kết quả
            post = await client.post(
                "/results",
                json={"assessment_id": week6_a.id, "score": 15, "wrong_count": 5},
                headers=headers,
            )
            assert post.status_code == 201
            assert post.json()["recommendations_regenerated"] is True

    anyio.run(_run)


# ------------------------------------------------------------------ 4. DB lỗi trả 503 / 500 an toàn
def test_database_failure_returns_503_on_health_and_500_on_business_routes(rel_session):
    sv02 = rel_session.scalar(select(User).where(User.username == "sv02"))
    headers = {"Authorization": f"Bearer {create_access_token(sv02.id)}"}

    class BrokenDB:
        def execute(self, *_args, **_kwargs):
            raise OperationalError("SELECT 1", {}, Exception("disk I/O error: /secret/db"))

        def get(self, *_args, **_kwargs):
            return sv02

        def scalars(self, *_args, **_kwargs):
            raise OperationalError("SELECT * FROM courses", {}, Exception("database locked"))

    app.dependency_overrides[get_db] = lambda: BrokenDB()

    async def _run():
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            health = await client.get("/health")
            assert health.status_code == 503
            h_body = health.json()
            assert h_body["status"] == "degraded"
            assert h_body["database"] == "error"
            assert "/secret/db" not in health.text

            # Endpoint nghiệp vụ KHÔNG được trả chỉ số giả 0% mà phải báo lỗi 500 chuẩn
            dash = await client.get("/dashboard/summary", headers=headers)
            assert dash.status_code == 500
            d_body = dash.json()
            assert d_body["error"]["code"] == "internal_error"
            assert "database locked" not in dash.text

    anyio.run(_run)


# ------------------------------------------------------------------ 5. Bổ sung độ tin cậy NFR08 (W5-B4)
def test_invalid_inputs_are_rejected_without_corrupting_database(rel_session, monkeypatch):
    """Dữ liệu sai biên, sai kiểu, JSON hỏng và ID không tồn tại đều bị chặn sạch, DB không đổi."""
    from sqlalchemy import func

    from app.models import Result

    _pin_now(monkeypatch, WEEK5_NOW)
    sv02 = rel_session.scalar(select(User).where(User.username == "sv02"))
    week1_a = rel_session.scalars(select(Assessment).where(Assessment.week_no == 1)).first()
    assert sv02 is not None and week1_a is not None
    headers = {"Authorization": f"Bearer {create_access_token(sv02.id)}"}

    count_before = rel_session.scalar(select(func.count()).select_from(Result))

    invalid_payloads = [
        {"assessment_id": week1_a.id, "score": week1_a.max_score + 1, "wrong_count": 0},
        {"assessment_id": week1_a.id, "score": -1, "wrong_count": 0},
        {"assessment_id": week1_a.id, "score": 5, "wrong_count": week1_a.total_questions + 1},
        {
            "assessment_id": week1_a.id,
            "score": 5,
            "wrong_count": 5,
            "started_at": "2026-11-12T10:00:00.000Z",
            "completed_at": "2026-11-12T09:00:00.000Z",
        },
        {
            "assessment_id": week1_a.id,
            "score": 5,
            "wrong_count": 5,
            "completed_at": "2099-01-01T00:00:00.000Z",
        },
        {
            "assessment_id": week1_a.id,
            "score": 5,
            "wrong_count": 5,
            "completed_at": "2026-02-31T10:00:00.000Z",
        },
        {
            "assessment_id": week1_a.id,
            "score": 5,
            "wrong_count": 5,
            "started_at": "2026-13-01T10:00:00.000Z",
        },
        {"assessment_id": week1_a.id, "score": 5, "wrong_count": 5, "extra_field": "x"},
    ]

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            for payload in invalid_payloads:
                res = await client.post("/results", json=payload, headers=headers)
                assert res.status_code == 422, payload
                assert res.json()["error"]["code"] == "validation_error"

            # JSON hỏng cú pháp -> 422 validation_error
            malformed = await client.post(
                "/results",
                content="{bad-json",
                headers={**headers, "Content-Type": "application/json"},
            )
            assert malformed.status_code == 422
            assert malformed.json()["error"]["code"] == "validation_error"

            # Tài nguyên không tồn tại -> 404 not_found
            missing_topic = await client.get("/topics/9999/results", headers=headers)
            assert missing_topic.status_code == 404
            assert missing_topic.json()["error"]["code"] == "not_found"

            missing_assessment = await client.post(
                "/results",
                json={"assessment_id": 9999, "score": 5, "wrong_count": 5},
                headers=headers,
            )
            assert missing_assessment.status_code == 404
            assert missing_assessment.json()["error"]["code"] == "not_found"

            # Path param sai kiểu -> 422 validation_error (không 500)
            bad_path = await client.get("/topics/abc/results", headers=headers)
            assert bad_path.status_code == 422
            assert bad_path.json()["error"]["code"] == "validation_error"

    anyio.run(_run)

    count_after = rel_session.scalar(select(func.count()).select_from(Result))
    assert count_after == count_before
