"""Xử lý lỗi toàn cục theo khuôn `Error` của `docs/03-api/openapi.yaml` (W4-B1, NFR06, NFR08).

Đảm bảo mọi lỗi HTTP (`401`, `404`, `409`, `422`) và mọi ngoại lệ chưa xử lý (`500`) đều trả về
JSON đúng cấu trúc:
    {"error": {"code": "...", "message": "...", "fields": [...]}}
và tuyệt đối không rò rỉ stack trace, câu lệnh SQL hay chi tiết nội bộ ra ngoài (NFR06).
"""

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.models.enums import ErrorCode

logger = logging.getLogger("studylens")

UNAUTHORIZED_MESSAGE = "Bạn chưa đăng nhập hoặc phiên đã hết hạn. Vui lòng đăng nhập lại."
NOT_FOUND_MESSAGE = "Không tìm thấy tài nguyên."
VALIDATION_ERROR_MESSAGE = "Dữ liệu không hợp lệ."
INTERNAL_ERROR_MESSAGE = "Đã xảy ra lỗi hệ thống. Vui lòng thử lại sau."

_STATUS_TO_ERROR_CODE: dict[int, str] = {
    status.HTTP_401_UNAUTHORIZED: ErrorCode.UNAUTHORIZED.value,
    status.HTTP_404_NOT_FOUND: ErrorCode.NOT_FOUND.value,
    status.HTTP_409_CONFLICT: ErrorCode.ASSESSMENT_NOT_ASSIGNED.value,
    status.HTTP_422_UNPROCESSABLE_CONTENT: ErrorCode.VALIDATION_ERROR.value,
}

_DEFAULT_STATUS_MESSAGES: dict[int, str] = {
    status.HTTP_401_UNAUTHORIZED: UNAUTHORIZED_MESSAGE,
    status.HTTP_404_NOT_FOUND: NOT_FOUND_MESSAGE,
    status.HTTP_405_METHOD_NOT_ALLOWED: "Phương thức HTTP không được hỗ trợ.",
    status.HTTP_409_CONFLICT: "Yêu cầu xung đột với trạng thái hiện tại.",
    status.HTTP_422_UNPROCESSABLE_CONTENT: VALIDATION_ERROR_MESSAGE,
}


def build_error_payload(
    code: ErrorCode | str,
    message: str,
    *,
    fields: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Đóng gói phản hồi lỗi đúng khuôn `Error` trong `openapi.yaml`."""
    code_value = code.value if isinstance(code, ErrorCode) else str(code)
    error_obj: dict[str, Any] = {"code": code_value, "message": message}
    if fields is not None:
        error_obj["fields"] = fields
    return {"error": error_obj}


def _translate_validation_error(err: dict[str, Any]) -> str:
    """Chuyển thông báo lỗi Pydantic sang tiếng Việt rõ ràng, không lộ chi tiết nội bộ."""
    err_type = str(err.get("type", ""))
    ctx = err.get("ctx") or {}

    if err_type == "missing":
        return "Trường này là bắt buộc."
    if err_type == "extra_forbidden":
        return "Trường không được phép gửi lên."
    if err_type == "json_invalid":
        return "Dữ liệu JSON không đúng định dạng."
    if err_type in {"int_parsing", "int_type", "int_from_float"}:
        return "Giá trị phải là số nguyên hợp lệ."
    if err_type in {"float_parsing", "float_type"}:
        return "Giá trị phải là số hợp lệ."
    if err_type in {"bool_parsing", "bool_type"}:
        return "Giá trị phải là kiểu đúng/sai."
    if err_type == "greater_than_equal" and "ge" in ctx:
        return f"Giá trị phải lớn hơn hoặc bằng {ctx['ge']}."
    if err_type == "greater_than" and "gt" in ctx:
        return f"Giá trị phải lớn hơn {ctx['gt']}."
    if err_type == "less_than_equal" and "le" in ctx:
        return f"Giá trị phải nhỏ hơn hoặc bằng {ctx['le']}."
    if err_type == "string_too_short" and "min_length" in ctx:
        return f"Độ dài tối thiểu là {ctx['min_length']} ký tự."
    if err_type == "string_too_long" and "max_length" in ctx:
        return f"Độ dài tối đa là {ctx['max_length']} ký tự."
    if err_type == "string_pattern_mismatch":
        return "Định dạng giá trị không hợp lệ."
    return "Giá trị không hợp lệ."


def register_exception_handlers(app: FastAPI) -> None:
    """Đăng ký các bộ xử lý lỗi toàn cục cho ứng dụng FastAPI."""

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        # Không bao giờ để lọt chi tiết nội bộ với lỗi 5xx
        if exc.status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
            logger.error(
                "HTTP %s tại %s %s: %r",
                exc.status_code,
                request.method,
                request.url.path,
                exc.detail,
            )
            return JSONResponse(
                status_code=exc.status_code,
                content=build_error_payload(ErrorCode.INTERNAL_ERROR, INTERNAL_ERROR_MESSAGE),
                headers=exc.headers,
            )

        detail = exc.detail
        if isinstance(detail, dict) and "error" in detail:
            content = detail
        elif isinstance(detail, dict) and "code" in detail and "message" in detail:
            content = {"error": detail}
        else:
            code = _STATUS_TO_ERROR_CODE.get(exc.status_code, ErrorCode.INTERNAL_ERROR.value)
            if (
                isinstance(detail, str)
                and detail
                and detail
                not in {
                    "Not Found",
                    "Method Not Allowed",
                    "Unauthorized",
                    "Not authenticated",
                }
            ):
                message = detail
            else:
                message = _DEFAULT_STATUS_MESSAGES.get(exc.status_code, INTERNAL_ERROR_MESSAGE)
            content = build_error_payload(code, message)

        return JSONResponse(status_code=exc.status_code, content=content, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        fields: list[dict[str, str]] = []
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", ()) if part != "body"]
            field_name = ".".join(loc) if loc else "body"
            fields.append({"field": field_name, "message": _translate_validation_error(err)})
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=build_error_payload(
                ErrorCode.VALIDATION_ERROR,
                VALIDATION_ERROR_MESSAGE,
                fields=fields,
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, _exc: Exception) -> JSONResponse:
        logger.exception("Lỗi nội bộ chưa xử lý tại %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=build_error_payload(ErrorCode.INTERNAL_ERROR, INTERNAL_ERROR_MESSAGE),
        )
