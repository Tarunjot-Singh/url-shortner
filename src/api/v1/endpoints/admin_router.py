"""Admin Endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.services.url.service import URLService

router = APIRouter()


@router.post(
    "/cleanup",
    status_code=status.HTTP_200_OK,
    summary="Cleanup expired URLs",
)
async def cleanup_expired_urls(
    db: AsyncSession = Depends(get_db),
):
    """Delete expired URLs."""
    service = URLService(db)
    count = await service.cleanup_expired_urls()
    return {"deleted_count": count}


@router.get(
    "/stats",
    summary="Get admin statistics",
)
async def get_admin_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get administrative statistics."""
    service = URLService(db)
    stats = await service.get_admin_stats()
    return stats
