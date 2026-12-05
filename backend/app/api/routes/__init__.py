from fastapi import APIRouter

from app.api.routes import (
    analysis,
    auth,
    dashboard,
    health,
    progress,
    recommendations,
    results,
    topics,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(topics.router)
api_router.include_router(analysis.router)
api_router.include_router(progress.router)
api_router.include_router(recommendations.router)
api_router.include_router(results.router)
