"""Schema chuẩn cho mọi phản hồi lỗi (docs/03-api/openapi.yaml)."""

from typing import Any

from pydantic import BaseModel, model_serializer

from app.models.enums import ErrorCode


class ErrorField(BaseModel):
    field: str
    message: str


class ErrorDetail(BaseModel):
    code: ErrorCode
    message: str
    fields: list[ErrorField] | None = None

    @model_serializer(mode="wrap")
    def _omit_empty_fields(self, handler: Any) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if data.get("fields") is None:
            data.pop("fields", None)
        return data


class Error(BaseModel):
    error: ErrorDetail
