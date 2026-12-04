"""Kiểm thử W3-B4: POST /results, kiểm tra biên, attempt_no tự tăng và giao dịch tính lại gợi ý."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import anyio
import httpx
import pytest
import yaml
from fastapi import HTTPException
from sqlalchemy import select

from app.analytics.constants import VN_TZ
from app.core.database import get_db
from app.core.security import create_access_token
from app.core.time import to_iso
from app.main import app
from app.models import Assessment, Recommendation, Result, User
from app.schemas import ResultCreate
from app.seed.seed_data import seed_demo_data
from app.services import results as results_service
from app.services.recommendations import get_recommendations
from app.services.results import create_result

API_DIR = Path(__file__).resolve().parents[2] / "docs" / "03-api"
NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)  # 2026-11-12T11:00:00.000Z (tuần 5)


@pytest.fixture
def seeded_session(session):
    seed_demo_data(session, now=NOW)
    session.commit()
    return session


def _example(name: str) -> dict:
    return json.loads((API_DIR / "examples" / f"{name}.json").read_text(encoding="utf-8"))


def _user(session, username: str) -> User:
    return session.scalar(select(User).where(User.username == username))


# ------------------------------------------------------------------ Tạo kết quả & tính lại gợi ý
def test_create_result_matches_example_and_regenerates_recommendations(seeded_session):
    sv02 = _user(seeded_session, "sv02")
    # Tạo sẵn gợi ý hiện hành trước khi nộp bài mới
    before = get_recommendations(seeded_session, sv02, now=NOW)
    old_rec_ids = {item.id for item in before.items}
    assert len(old_rec_ids) == 3

    req_data = _example("results-create-request")
    expected_res = _example("results-create-response")
    payload = ResultCreate.model_validate(req_data)

    created = create_result(seeded_session, sv02, payload, now=NOW)
    dumped = created.model_dump(mode="json")

    assert dumped["recommendations_regenerated"] is True
    assert dumped["result"]["id"] >= 1
    # Mọi trường ngoài id khớp tuyệt đối với results-create-response.json
    got_without_id = {k: v for k, v in dumped["result"].items() if k != "id"}
    exp_without_id = {k: v for k, v in expected_res["result"].items() if k != "id"}
    assert got_without_id == exp_without_id

    # Gợi ý cũ chuyển sang is_current = False, gợi ý mới is_current = True trong cùng giao dịch
    all_recs = seeded_session.scalars(
        select(Recommendation).where(Recommendation.user_id == sv02.id)
    ).all()
    archived = [r for r in all_recs if not r.is_current]
    current = [r for r in all_recs if r.is_current]
    assert {r.id for r in archived} == old_rec_ids
    assert len(current) >= 1
    assert {r.id for r in current}.isdisjoint(old_rec_ids)


def test_create_result_increments_attempt_no_and_defaults_completed_at(seeded_session):
    sv02 = _user(seeded_session, "sv02")
    a15 = seeded_session.get(Assessment, 15)
    assert a15 is not None

    first = create_result(
        seeded_session,
        sv02,
        ResultCreate(assessment_id=15, score=10, wrong_count=10),
        now=NOW,
    )
    assert first.result.attempt_no == 1
    assert first.result.completed_at == to_iso(NOW)

    second = create_result(
        seeded_session,
        sv02,
        ResultCreate(assessment_id=15, score=16, wrong_count=4),
        now=NOW + timedelta(minutes=10),
    )
    assert second.result.attempt_no == 2
    assert second.result.pct == 80.0

    rows = seeded_session.scalars(
        select(Result)
        .where(Result.user_id == sv02.id, Result.assessment_id == 15)
        .order_by(Result.attempt_no)
    ).all()
    assert [r.attempt_no for r in rows] == [1, 2]


def test_create_result_rolls_back_both_result_and_recommendations_on_failure(
    seeded_session, monkeypatch
):
    sv02 = _user(seeded_session, "sv02")
    before_recs = get_recommendations(seeded_session, sv02, now=NOW)
    before_rec_ids = {r.id for r in before_recs.items}
    before_count = len(
        seeded_session.scalars(select(Result).where(Result.user_id == sv02.id)).all()
    )

    def _boom(*_args, **_kwargs):
        raise RuntimeError("lỗi giả lập khi tính lại gợi ý")

    monkeypatch.setattr(results_service, "regenerate_recommendations", _boom)

    with pytest.raises(RuntimeError, match="lỗi giả lập"):
        create_result(
            seeded_session,
            sv02,
            ResultCreate(assessment_id=15, score=12, wrong_count=8),
            now=NOW,
        )

    after_count = len(seeded_session.scalars(select(Result).where(Result.user_id == sv02.id)).all())
    current_recs = seeded_session.scalars(
        select(Recommendation).where(
            Recommendation.user_id == sv02.id, Recommendation.is_current.is_(True)
        )
    ).all()
    assert after_count == before_count
    assert {r.id for r in current_recs} == before_rec_ids


# ------------------------------------------------------------------ Các mã lỗi 404, 409, 422
def test_create_result_error_cases(seeded_session):
    sv02 = _user(seeded_session, "sv02")

    # 404: assessment_id không tồn tại
    with pytest.raises(HTTPException) as exc_404:
        create_result(
            seeded_session,
            sv02,
            ResultCreate(assessment_id=9999, score=5, wrong_count=5),
            now=NOW,
        )
    assert exc_404.value.status_code == 404
    assert exc_404.value.detail["code"] == "not_found"

    # 409: bài thuộc tuần 6 (chưa giao ở tuần 5)
    future_assessment = seeded_session.scalars(
        select(Assessment).where(Assessment.week_no == 6)
    ).first()
    assert future_assessment is not None
    with pytest.raises(HTTPException) as exc_409:
        create_result(
            seeded_session,
            sv02,
            ResultCreate(assessment_id=future_assessment.id, score=5, wrong_count=5),
            now=NOW,
        )
    assert exc_409.value.status_code == 409
    assert exc_409.value.detail["code"] == "assessment_not_assigned"

    # 422: score > max_score (khớp examples/error-validation.json)
    with pytest.raises(HTTPException) as exc_score:
        create_result(
            seeded_session,
            sv02,
            ResultCreate(assessment_id=15, score=25, wrong_count=5),
            now=NOW,
        )
    assert exc_score.value.status_code == 422
    assert {"error": exc_score.value.detail} == _example("error-validation")

    # 422: wrong_count > total_questions
    with pytest.raises(HTTPException) as exc_wrong:
        create_result(
            seeded_session,
            sv02,
            ResultCreate(assessment_id=15, score=10, wrong_count=21),
            now=NOW,
        )
    assert exc_wrong.value.status_code == 422
    assert exc_wrong.value.detail["fields"][0]["field"] == "wrong_count"

    # 422: completed_at ở tương lai
    future_iso = to_iso(NOW + timedelta(hours=1))
    with pytest.raises(HTTPException) as exc_future:
        create_result(
            seeded_session,
            sv02,
            ResultCreate(assessment_id=15, score=10, wrong_count=5, completed_at=future_iso),
            now=NOW,
        )
    assert exc_future.value.status_code == 422
    assert exc_future.value.detail["fields"][0]["field"] == "completed_at"

    # 422: started_at sau completed_at
    with pytest.raises(HTTPException) as exc_order:
        create_result(
            seeded_session,
            sv02,
            ResultCreate(
                assessment_id=15,
                score=10,
                wrong_count=5,
                started_at=to_iso(NOW - timedelta(minutes=5)),
                completed_at=to_iso(NOW - timedelta(minutes=10)),
            ),
            now=NOW,
        )
    assert exc_order.value.status_code == 422
    assert exc_order.value.detail["fields"][0]["field"] == "started_at"


# ------------------------------------------------------------------ Kiểm thử HTTP & hợp đồng OpenAPI
def test_post_results_route_http_and_openapi(seeded_session):
    sv02 = _user(seeded_session, "sv02")
    token = create_access_token(sv02.id)

    def _override_db():
        yield seeded_session

    app.dependency_overrides[get_db] = _override_db

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            unauth = await client.post(
                "/results", json={"assessment_id": 15, "score": 12, "wrong_count": 8}
            )
            assert unauth.status_code == 401
            assert unauth.json()["error"]["code"] == "unauthorized"

            headers = {"Authorization": f"Bearer {token}"}

            res_404 = await client.post(
                "/results",
                json={"assessment_id": 9999, "score": 5, "wrong_count": 5},
                headers=headers,
            )
            assert res_404.status_code == 404
            assert res_404.json()["error"]["code"] == "not_found"

            res_422 = await client.post(
                "/results",
                json={"assessment_id": 15, "score": 25, "wrong_count": 5},
                headers=headers,
            )
            assert res_422.status_code == 422
            assert res_422.json()["error"]["code"] == "validation_error"

            res_201 = await client.post(
                "/results",
                json={"assessment_id": 15, "score": 12, "wrong_count": 8},
                headers=headers,
            )
            assert res_201.status_code == 201
            body = res_201.json()
            assert body["recommendations_regenerated"] is True
            assert body["result"]["attempt_no"] == 1
            assert body["result"]["pct"] == 60.0

    try:
        anyio.run(_run)
    finally:
        app.dependency_overrides.clear()

    spec = yaml.safe_load((API_DIR / "openapi.yaml").read_text(encoding="utf-8"))
    implemented = app.openapi()
    assert "/results" in implemented["paths"]
    op = implemented["paths"]["/results"]["post"]
    assert set(op["responses"]) <= set(spec["paths"]["/results"]["post"]["responses"])
