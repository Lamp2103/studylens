"""Điểm khởi động của backend StudyLens.

Chạy phát triển (từ thư mục backend/):
    uvicorn app.main:app --reload
Tài liệu API tự sinh: http://127.0.0.1:8000/docs
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.routing import APIRoute

from app.api.routes import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers

logger = logging.getLogger("studylens")


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    logger.info(
        "Khởi động %s v%s (%s)", settings.app_name, settings.app_version, settings.environment
    )
    yield
    logger.info("Dừng %s", settings.app_name)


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

    register_exception_handlers(app)
    app.include_router(api_router)

    def custom_openapi() -> dict:
        if app.openapi_schema:
            return app.openapi_schema
        schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )
        # Bỏ mã 422 mặc định (HTTPValidationError) trên các route không khai báo 422
        declared_422: set[tuple[str, str]] = set()
        for route in app.routes:
            if isinstance(route, APIRoute) and (422 in route.responses or "422" in route.responses):
                for method in route.methods:
                    declared_422.add((route.path, method.lower()))
        for path, methods in schema.get("paths", {}).items():
            for method, op in methods.items():
                responses = op.get("responses", {})
                if "422" in responses and (path, method.lower()) not in declared_422:
                    responses.pop("422", None)
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi  # type: ignore[method-assign]
    return app


app = create_app()
