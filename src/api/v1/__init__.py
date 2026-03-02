"""API v1 Package."""

from fastapi import APIRouter

from .endpoints import url_router, analytics_router, admin_router

router = APIRouter()

router.include_router(url_router.router, prefix="/urls", tags=["URLs"])
router.include_router(analytics_router.router, prefix="/analytics", tags=["Analytics"])
router.include_router(admin_router.router, prefix="/admin", tags=["Admin"])

__all__ = ["router"]
