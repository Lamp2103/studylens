"""Điểm khởi động của backend StudyLens.

Chạy phát triển (từ thư mục backend/):
    uvicorn app.main:app --reload
Tài liệu API tự sinh: http://127.0.0.1:8000/docs
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import api_router
from app.core.config import settings
from app.models.enums import ErrorCode

logger = logging.getLogger("studylens")

_STATUS_TO_ERROR_CODE: dict[int, str] = {
    401: ErrorCode.UNAUTHORIZED.value,
    404: ErrorCode.NOT_FOUND.value,
    409: ErrorCode.ASSESSMENT_NOT_ASSIGNED.value,
    422: ErrorCode.VALIDATION_ERROR.value,
}


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    logger.info(
        "Khởi động %s v%s (%s)", settings.app_name, settings.app_version, settings.environment
    )
    yield
    logger.info("Dừng %s", settings.app_name)


def _register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        _request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        detail = exc.detail
        if isinstance(detail, dict) and "error" in detail:
            content = detail
        elif isinstance(detail, dict) and "code" in detail and "message" in detail:
            content = {"error": detail}
        else:
            code = _STATUS_TO_ERROR_CODE.get(exc.status_code, ErrorCode.INTERNAL_ERROR.value)
            content = {"error": {"code": code, "message": str(detail)}}
        return JSONResponse(status_code=exc.status_code, content=content, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        fields = []
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", ()) if part != "body"]
            field_name = ".".join(loc) if loc else "body"
            fields.append({"field": field_name, "message": err.get("msg", "Giá trị không hợp lệ.")})
        content = {
            "error": {
                "code": ErrorCode.VALIDATION_ERROR.value,
                "message": "Dữ liệu không hợp lệ.",
                "fields": fields,
            }
        }
        return JSONResponse(status_code=422, content=content)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="API cho StudyLens: phân tích và gợi ý ôn tập cá nhân hóa.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    _register_exception_handlers(app)
    app.include_router(api_router)
    return app


app = create_app()
