"""URL Management Endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.db.schemas.url import URLCreateRequest, URLResponse, URLDetailResponse
from src.services.url.service import URLService

router = APIRouter()


@router.post(
    "",
    response_model=URLResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a short URL",
)
async def create_short_url(
    url_data: URLCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create a new shortened URL."""
    service = URLService(db)
    result = await service.create_short_url(url_data)
    return result


@router.get(
    "/redirect/{short_code}",
    summary="Redirect to original URL",
)
async def redirect_to_url(
    short_code: str,
    db: AsyncSession = Depends(get_db),
):
    """Redirect to the original URL and track the click."""
    service = URLService(db)
    url_data = await service.get_url_and_track(short_code)
    
    if not url_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found",
        )
    
    return RedirectResponse(url=url_data["original_url"], status_code=status.HTTP_302_FOUND)


@router.get(
    "/{short_code}",
    response_model=URLDetailResponse,
    summary="Get URL details",
)
async def get_url_details(
    short_code: str,
    db: AsyncSession = Depends(get_db),
):
    """Get details of a shortened URL."""
    service = URLService(db)
    url_data = await service.get_url(short_code)
    
    if not url_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found",
        )
    
    return url_data


@router.get(
    "",
    response_model=list[URLResponse],
    summary="List all URLs",
)
async def list_urls(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """List all shortened URLs with pagination."""
    service = URLService(db)
    urls = await service.list_urls(skip=skip, limit=limit)
    return urls


@router.delete(
    "/{short_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a short URL",
)
async def delete_url(
    short_code: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a shortened URL."""
    service = URLService(db)
    deleted = await service.delete_url(short_code)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found",
        )
    
    return None
