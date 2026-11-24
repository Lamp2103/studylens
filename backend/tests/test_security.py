import json
from datetime import timedelta
from pathlib import Path

import pytest
import yaml
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import ValidationError

from app import schemas
from app.api.deps import UNAUTHORIZED_MESSAGE, get_current_user
from app.core.security import (
    MAX_PASSWORD_BYTES,
    InvalidTokenError,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User

API_DIR = Path(__file__).resolve().parents[2] / "docs" / "03-api"


def test_hash_and_verify():
    h = hash_password("Demo@123")
    assert h.startswith("$2b$04$")  # conftest đặt BCRYPT_ROUNDS=4
    assert "Demo@123" not in h
    assert verify_password("Demo@123", h)
    assert not verify_password("demo@123", h)


def test_each_hash_has_its_own_salt():
    assert hash_password("x") != hash_password("x")


def test_unicode_password():
    h = hash_password("mật-khẩu-Việt-123")
    assert verify_password("mật-khẩu-Việt-123", h)


def test_too_long_password_is_rejected_not_truncated():
    with pytest.raises(ValueError):
        hash_password("a" * (MAX_PASSWORD_BYTES + 1))
    assert not verify_password("a" * 100, hash_password("a" * 72))


def test_broken_hash_is_not_a_match():
    assert not verify_password("x", "not-a-bcrypt-hash")


# ------------------------------------------------------------------ JWT và get_current_user
def test_create_and_decode_access_token():
    token = create_access_token(2)
    payload = decode_access_token(token)
    assert payload["sub"] == "2"
    assert payload["exp"] > payload["iat"]


def test_expired_or_tampered_token_is_rejected():
    expired = create_access_token(2, expires_delta=timedelta(seconds=-5))
    with pytest.raises(InvalidTokenError):
        decode_access_token(expired)

    valid = create_access_token(2)
    tampered = valid[:-2] + ("AA" if not valid.endswith("AA") else "BB")
    with pytest.raises(InvalidTokenError):
        decode_access_token(tampered)

    with pytest.raises(InvalidTokenError):
        decode_access_token("not.a.jwt")


def test_get_current_user_accepts_valid_jwt_and_rejects_invalid(session):
    user = User(username="sv02", password_hash=hash_password("Demo@123"), display_name="SV 02")
    inactive = User(
        username="sv99",
        password_hash=hash_password("Demo@123"),
        display_name="SV 99",
        is_active=False,
    )
    session.add_all([user, inactive])
    session.commit()

    token = create_access_token(user.id)
    creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    found = get_current_user(db=session, credentials=creds)
    assert found.id == user.id and found.username == "sv02"

    # Không có token, token sai, token hết hạn, user không tồn tại hoặc bị khóa đều trả 401
    bad_cases = [
        None,
        HTTPAuthorizationCredentials(scheme="Basic", credentials=token),
        HTTPAuthorizationCredentials(scheme="Bearer", credentials="sai-token"),
        HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=create_access_token(user.id, expires_delta=timedelta(seconds=-10)),
        ),
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=create_access_token(9999)),
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=create_access_token(inactive.id)),
    ]
    for bad in bad_cases:
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(db=session, credentials=bad)
        assert exc_info.value.status_code == 401
        assert exc_info.value.detail == {
            "code": "unauthorized",
            "message": UNAUTHORIZED_MESSAGE,
        }


# ------------------------------------------------------------------ Pydantic schemas (W3-B1)
def test_all_pydantic_schemas_match_openapi_contract():
    spec = yaml.safe_load((API_DIR / "openapi.yaml").read_text(encoding="utf-8"))
    contract_schemas = spec["components"]["schemas"]

    object_models = [
        schemas.Error,
        schemas.HealthResponse,
        schemas.User,
        schemas.LoginRequest,
        schemas.LoginResponse,
        schemas.CourseRef,
        schemas.TopicRef,
        schemas.Trend,
        schemas.TopicTrend,
        schemas.Completion,
        schemas.TopicStat,
        schemas.StudyTime,
        schemas.LabelCounts,
        schemas.TopicHighlight,
        schemas.DashboardSummary,
        schemas.TopicList,
        schemas.AttemptItem,
        schemas.AssessmentProgress,
        schemas.TopicResults,
        schemas.StrengthsWeaknesses,
        schemas.Reason,
        schemas.RecommendationMetrics,
        schemas.Recommendation,
        schemas.RecommendationList,
        schemas.WeekTopic,
        schemas.WeekProgress,
        schemas.WeeklyProgress,
        schemas.ResultCreate,
        schemas.ResultCreated,
    ]
    for cls in object_models:
        name = cls.__name__
        assert name in contract_schemas
        mine = cls.model_json_schema()
        contract = contract_schemas[name]
        assert set(mine["properties"]) == set(contract["properties"]), name
        assert set(mine.get("required", [])) == set(contract.get("required", [])), name


def test_all_openapi_examples_validate_with_pydantic_schemas():
    example_map = {
        "health.json": schemas.HealthResponse,
        "auth-login-request.json": schemas.LoginRequest,
        "auth-login.json": schemas.LoginResponse,
        "auth-me.json": schemas.User,
        "dashboard-summary.json": schemas.DashboardSummary,
        "topics.json": schemas.TopicList,
        "topic-results.json": schemas.TopicResults,
        "analysis-strengths-weaknesses.json": schemas.StrengthsWeaknesses,
        "recommendations.json": schemas.RecommendationList,
        "recommendations-empty.json": schemas.RecommendationList,
        "progress-weekly.json": schemas.WeeklyProgress,
        "results-create-request.json": schemas.ResultCreate,
        "results-create-response.json": schemas.ResultCreated,
        "error-invalid-credentials.json": schemas.Error,
        "error-unauthorized.json": schemas.Error,
        "error-validation.json": schemas.Error,
    }
    for fname, cls in example_map.items():
        raw = json.loads((API_DIR / "examples" / fname).read_text(encoding="utf-8"))
        validated = cls.model_validate(raw)
        assert validated.model_dump(mode="json") == raw, fname

    # Kiểm tra ràng buộc extra="forbid" và biên phần trăm / thời gian
    with pytest.raises(ValidationError):
        schemas.ResultCreate(assessment_id=1, score=5, wrong_count=5, unknown_field=1)  # type: ignore[call-arg]
