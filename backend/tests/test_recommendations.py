"""Kiểm thử W3-B3: GET /recommendations, tạo lười, lưu DB và đối chiếu reference_metrics."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import anyio
import httpx
import pytest
import yaml
from sqlalchemy import select

from app.analytics.constants import VN_TZ
from app.analytics.metrics import compute_student_metrics
from app.analytics.recommender import generate_recommendations
from app.core.database import get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models import Course, Recommendation, User
from app.seed.seed_data import DEMO_COURSE_CODE, seed_demo_data
from app.services.learning import load_student_course_data
from app.services.recommendations import get_recommendations, regenerate_recommendations
from tests import reference_metrics as ref

API_DIR = Path(__file__).resolve().parents[2] / "docs" / "03-api"
NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)  # 2026-11-12T11:00:00.000Z


@pytest.fixture
def seeded_session(session):
    seed_demo_data(session, now=NOW)
    session.commit()
    return session


def _example(name: str) -> dict:
    return json.loads((API_DIR / "examples" / f"{name}.json").read_text(encoding="utf-8"))


def _user(session, username: str) -> User:
    return session.scalar(select(User).where(User.username == username))


# ------------------------------------------------------------------ Đối chiếu 5 sinh viên (NFR03)
@pytest.mark.parametrize("username", ["sv01", "sv02", "sv03", "sv04", "sv05"])
def test_recommender_matches_reference_for_all_demo_students(seeded_session, username):
    user = _user(seeded_session, username)
    course = seeded_session.scalar(select(Course).where(Course.code == DEMO_COURSE_CODE))
    ref_metrics = ref.compute(seeded_session, user.id, course, NOW.date())
    expected = ref.recommend(ref_metrics)

    data = load_student_course_data(seeded_session, user.id)
    metrics = compute_student_metrics(data, today=NOW.date())
    actual = generate_recommendations(metrics.topics)

    assert len(actual.items) == len(expected)
    for got, exp in zip(actual.items, expected, strict=True):
        assert got.rank == exp.rank
        assert got.topic_name == exp.topic_name
        assert got.priority_score == exp.priority_score
        assert [(r.code, r.detail) for r in got.reasons] == exp.reasons
        assert got.reason_text == exp.reason_text
        assert got.evidence_json["metrics"] == exp.metrics


# ------------------------------------------------------------------ Khớp JSON mẫu & tạo lười
def test_sv02_recommendations_lazy_create_and_match_example(seeded_session):
    sv02 = _user(seeded_session, "sv02")
    assert (
        seeded_session.scalars(
            select(Recommendation).where(Recommendation.user_id == sv02.id)
        ).all()
        == []
    )

    first = get_recommendations(seeded_session, sv02, now=NOW)
    assert first.model_dump(mode="json") == _example("recommendations")

    saved = seeded_session.scalars(
        select(Recommendation)
        .where(Recommendation.user_id == sv02.id, Recommendation.is_current.is_(True))
        .order_by(Recommendation.rank)
    ).all()
    assert len(saved) == 3
    assert all(r.reason_text and r.evidence_json["reasons"] for r in saved)

    # Gọi lại lần 2 trả đúng các bản ghi đã lưu (không tạo trùng)
    later = NOW + timedelta(minutes=5)
    second = get_recommendations(seeded_session, sv02, now=later)
    assert [i.id for i in second.items] == [i.id for i in first.items]
    assert [i.generated_at for i in second.items] == [i.generated_at for i in first.items]
    assert (
        len(
            seeded_session.scalars(
                select(Recommendation).where(Recommendation.user_id == sv02.id)
            ).all()
        )
        == 3
    )


def test_empty_recommendations_for_strong_and_insufficient_students(seeded_session):
    sv03 = _user(seeded_session, "sv03")
    res_sv03 = get_recommendations(seeded_session, sv03, now=NOW)
    assert res_sv03.model_dump(mode="json") == _example("recommendations-empty")

    # Sinh viên mới chưa làm bài nào -> empty_reason = insufficient_data
    newbie = User(username="sv_new", password_hash=hash_password("Demo@123"), display_name="SV Mới")
    seeded_session.add(newbie)
    seeded_session.commit()

    res_newbie = get_recommendations(seeded_session, newbie, now=NOW)
    assert res_newbie.items == []
    assert res_newbie.empty_reason == "insufficient_data"


def test_regenerate_recommendations_archives_old_rows(seeded_session):
    sv02 = _user(seeded_session, "sv02")
    first = get_recommendations(seeded_session, sv02, now=NOW)
    old_ids = {i.id for i in first.items}

    later = NOW + timedelta(hours=1)
    new_rows, empty_reason = regenerate_recommendations(
        seeded_session, sv02.id, now=later, commit=True
    )
    assert empty_reason is None
    assert len(new_rows) == 3
    assert {r.id for r in new_rows}.isdisjoint(old_ids)

    all_rows = seeded_session.scalars(
        select(Recommendation).where(Recommendation.user_id == sv02.id)
    ).all()
    assert len(all_rows) == 6
    assert sum(1 for r in all_rows if r.is_current) == 3
    assert sum(1 for r in all_rows if not r.is_current) == 3


# ------------------------------------------------------------------ Kiểm thử HTTP & hợp đồng OpenAPI
def test_recommendations_route_http_auth_and_responses(seeded_session):
    sv02 = _user(seeded_session, "sv02")
    sv03 = _user(seeded_session, "sv03")
    token_sv02 = create_access_token(sv02.id)
    token_sv03 = create_access_token(sv03.id)

    def _override_db():
        yield seeded_session

    app.dependency_overrides[get_db] = _override_db

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            unauth = await client.get("/recommendations")
            assert unauth.status_code == 401
            assert unauth.json()["error"]["code"] == "unauthorized"

            res_sv02 = await client.get(
                "/recommendations", headers={"Authorization": f"Bearer {token_sv02}"}
            )
            assert res_sv02.status_code == 200
            body_sv02 = res_sv02.json()
            assert body_sv02["empty_reason"] is None
            assert len(body_sv02["items"]) == 3

            res_sv03 = await client.get(
                "/recommendations", headers={"Authorization": f"Bearer {token_sv03}"}
            )
            assert res_sv03.status_code == 200
            body_sv03 = res_sv03.json()
            assert body_sv03["items"] == []
            assert body_sv03["empty_reason"] == "no_topic_needs_review"

    try:
        anyio.run(_run)
    finally:
        app.dependency_overrides.clear()


def test_recommendations_route_matches_openapi_spec():
    spec = yaml.safe_load((API_DIR / "openapi.yaml").read_text(encoding="utf-8"))
    implemented = app.openapi()
    assert "/recommendations" in implemented["paths"]
    op = implemented["paths"]["/recommendations"]["get"]
    assert set(op["responses"]) <= set(spec["paths"]["/recommendations"]["get"]["responses"])
