"""Analytics Endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.db.schemas.analytics import AnalyticsResponse
from src.services.url.service import URLService

router = APIRouter()


@router.get(
    "/{short_code}",
    response_model=AnalyticsResponse,
    summary="Get URL analytics",
)
async def get_url_analytics(
    short_code: str,
    db: AsyncSession = Depends(get_db),
):
    """Get analytics for a shortened URL."""
    service = URLService(db)
    analytics = await service.get_analytics(short_code)
    
    if not analytics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analytics not found",
        )
    
    return analytics


@router.get(
    "",
    summary="Get system analytics",
)
async def get_system_analytics(
    db: AsyncSession = Depends(get_db),
):
    """Get overall system analytics."""
    service = URLService(db)
    analytics = await service.get_system_analytics()
    return analytics
