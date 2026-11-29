"""Kiểm thử các route và service của W3-B2:
- GET /dashboard/summary
- GET /topics
- GET /topics/{topic_id}/results (kèm 404 khi không có chủ đề)
- GET /analysis/strengths-weaknesses
- GET /progress/weekly
"""

import json
from datetime import datetime
from pathlib import Path

import anyio
import httpx
import pytest
import yaml
from fastapi import HTTPException
from sqlalchemy import select

from app.analytics.constants import VN_TZ
from app.analytics.metrics import compute_student_metrics
from app.core.database import get_db
from app.core.security import create_access_token
from app.main import app
from app.models import Course, User
from app.seed.seed_data import DEMO_COURSE_CODE, seed_demo_data
from app.services.learning import (
    get_dashboard_summary,
    get_strengths_weaknesses,
    get_topic_list,
    get_topic_results,
    get_weekly_progress,
    load_student_course_data,
)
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


# ------------------------------------------------------------------ Đối chiếu với JSON mẫu (sv02)
def test_sv02_services_match_all_openapi_examples_exactly(seeded_session):
    sv02 = _user(seeded_session, "sv02")

    assert get_dashboard_summary(seeded_session, sv02, now=NOW).model_dump(mode="json") == _example(
        "dashboard-summary"
    )
    assert get_topic_list(seeded_session, sv02, now=NOW).model_dump(mode="json") == _example(
        "topics"
    )
    assert get_topic_results(seeded_session, sv02, topic_id=4, now=NOW).model_dump(
        mode="json"
    ) == _example("topic-results")
    assert get_strengths_weaknesses(seeded_session, sv02, now=NOW).model_dump(
        mode="json"
    ) == _example("analysis-strengths-weaknesses")
    assert get_weekly_progress(seeded_session, sv02, now=NOW).model_dump(mode="json") == _example(
        "progress-weekly"
    )


def test_topic_results_returns_404_when_topic_not_found(seeded_session):
    sv02 = _user(seeded_session, "sv02")
    with pytest.raises(HTTPException) as exc_info:
        get_topic_results(seeded_session, sv02, topic_id=9999, now=NOW)
    assert exc_info.value.status_code == 404
    assert exc_info.value.detail["code"] == "not_found"


# ------------------------------------------------------------------ Đối chiếu 5 sinh viên với reference_metrics
@pytest.mark.parametrize("username", ["sv01", "sv02", "sv03", "sv04", "sv05"])
def test_metrics_match_reference_for_all_demo_students(seeded_session, username):
    user = _user(seeded_session, username)
    course = seeded_session.scalar(select(Course).where(Course.code == DEMO_COURSE_CODE))
    expected = ref.compute(seeded_session, user.id, course, NOW.date())

    data = load_student_course_data(seeded_session, user.id)
    actual = compute_student_metrics(data, today=NOW.date())

    assert actual.average_pct == expected.overall_avg_pct
    assert (actual.completion.done, actual.completion.assigned) == expected.completion
    assert actual.trend.status == expected.trend
    assert actual.trend.delta_pct == expected.trend_delta

    actual_weekly = {w.week_no: w.avg_pct for w in actual.weeks if w.avg_pct is not None}
    assert actual_weekly == expected.weekly_avg

    for t in actual.topics:
        ref_t = expected.topics[t.order_no]
        assert t.avg_pct == ref_t.avg_pct
        assert t.label == ref_t.label
        assert t.assessments_done == ref_t.done
        assert t.assessments_assigned == ref_t.assigned
        assert t.wrong_total == ref_t.wrong_total
        assert t.total_questions == ref_t.total_questions
        assert t.wrong_rate_pct == ref_t.wrong_rate_pct
        assert t.trend.status == ref_t.trend
        assert t.trend.delta_pct == ref_t.trend_delta
        assert t.trend.latest_pct == ref_t.latest_pct
        assert t.trend.previous_pct == ref_t.previous_pct


# ------------------------------------------------------------------ Kiểm thử HTTP qua ASGI
def test_w3_b2_routes_http_auth_404_and_200(seeded_session):
    sv01 = _user(seeded_session, "sv01")
    sv02 = _user(seeded_session, "sv02")
    token_sv01 = create_access_token(sv01.id)
    token_sv02 = create_access_token(sv02.id)

    def _override_db():
        yield seeded_session

    app.dependency_overrides[get_db] = _override_db

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            protected = [
                "/dashboard/summary",
                "/topics",
                "/topics/4/results",
                "/analysis/strengths-weaknesses",
                "/progress/weekly",
            ]
            # Không có token -> 401 đúng khuôn Error
            for path in protected:
                res = await client.get(path)
                assert res.status_code == 401, path
                assert res.json()["error"]["code"] == "unauthorized"

            # Có token hợp lệ -> 200 cho tất cả 5 endpoint
            headers_sv02 = {"Authorization": f"Bearer {token_sv02}"}
            for path in protected:
                res = await client.get(path, headers=headers_sv02)
                assert res.status_code == 200, path

            # Chủ đề không tồn tại -> 404
            missing = await client.get("/topics/9999/results", headers=headers_sv02)
            assert missing.status_code == 404
            assert missing.json()["error"]["code"] == "not_found"

            # Cô lập dữ liệu giữa sv01 và sv02
            d1 = (
                await client.get(
                    "/dashboard/summary",
                    headers={"Authorization": f"Bearer {token_sv01}"},
                )
            ).json()
            d2 = (await client.get("/dashboard/summary", headers=headers_sv02)).json()
            assert d1["average_pct"] != d2["average_pct"]

    try:
        anyio.run(_run)
    finally:
        app.dependency_overrides.clear()


# ------------------------------------------------------------------ Khớp hợp đồng OpenAPI
def test_all_implemented_routes_match_openapi_spec():
    spec = yaml.safe_load((API_DIR / "openapi.yaml").read_text(encoding="utf-8"))
    implemented = app.openapi()

    expected_paths = {
        "/health",
        "/dashboard/summary",
        "/topics",
        "/topics/{topic_id}/results",
        "/analysis/strengths-weaknesses",
        "/progress/weekly",
    }
    assert expected_paths <= set(implemented["paths"])

    for path, methods in implemented["paths"].items():
        assert path in spec["paths"], f"route {path} thiếu trong openapi.yaml"
        for method, op in methods.items():
            assert method in spec["paths"][path], f"{method.upper()} {path} thiếu trong spec"
            assert set(op["responses"]) <= set(spec["paths"][path][method]["responses"]), (
                f"{method.upper()} {path}: {set(op['responses'])} vs "
                f"{set(spec['paths'][path][method]['responses'])}"
            )
