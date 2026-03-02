"""URL Business Logic Service."""

import string
import random
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.db.repositories.url import URLRepository
from src.db.schemas.url import URLCreateRequest
from src.exceptions.exceptions import ConflictException

logger = logging.getLogger(__name__)


class URLService:
    """Service for URL operations."""
    
    def __init__(self, db: AsyncSession):
        """Initialize URL service."""
        self.db = db
        self.repository = URLRepository(db)
    
    @staticmethod
    def _to_naive_utc(dt: Optional[datetime]) -> Optional[datetime]:
        """Convert timezone-aware datetime to naive UTC datetime."""
        if dt is None:
            return None
        if dt.tzinfo is not None:
            # Convert to UTC and remove timezone info
            return dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt
    
    async def create_short_url(self, url_data: URLCreateRequest) -> dict:
        """Create a new shortened URL."""
        # Generate or validate short code
        if url_data.custom_code:
            short_code = url_data.custom_code
            # Check if custom code already exists
            existing = await self.repository.get_by_short_code(short_code)
            if existing:
                raise ConflictException(
                    f"Short code '{short_code}' already exists",
                    error_code="DUPLICATE_SHORT_CODE"
                )
        else:
            short_code = self._generate_short_code()
        
        # Prepare data
        db_data = {
            "short_code": short_code,
            "original_url": str(url_data.original_url),
            "title": url_data.title,
            "description": url_data.description,
            "is_active": True,
        }
        
        # Set expiration
        if url_data.expires_at:
            db_data["expires_at"] = self._to_naive_utc(url_data.expires_at)
        else:
            db_data["expires_at"] = datetime.utcnow() + timedelta(
                days=settings.URL_EXPIRATION_DAYS
            )
        
        # Create URL
        url_obj = await self.repository.create(db_data)
        
        # Publish event to Kafka
        await self._publish_event("url.created", {"short_code": short_code})
        
        return {
            "id": url_obj.id,
            "short_code": url_obj.short_code,
            "original_url": url_obj.original_url,
            "short_url": f"{settings.SHORT_URL_BASE_URL}/{url_obj.short_code}",
            "title": url_obj.title,
            "description": url_obj.description,
            "click_count": url_obj.click_count,
            "is_active": url_obj.is_active,
            "created_at": url_obj.created_at,
            "expires_at": url_obj.expires_at,
        }
    
    async def get_url(self, short_code: str) -> Optional[dict]:
        """Get URL by short code."""
        url_obj = await self.repository.get_by_short_code(short_code)
        
        if not url_obj or not url_obj.is_active:
            return None
        
        # Check expiration
        if url_obj.expires_at and url_obj.expires_at < datetime.utcnow():
            url_obj.is_active = False
            await self.db.commit()
            return None
        
        return {
            "id": url_obj.id,
            "short_code": url_obj.short_code,
            "original_url": url_obj.original_url,
            "title": url_obj.title,
            "description": url_obj.description,
            "click_count": url_obj.click_count,
            "is_active": url_obj.is_active,
            "created_at": url_obj.created_at,
            "expires_at": url_obj.expires_at,
            "last_accessed": url_obj.last_accessed,
            "updated_at": url_obj.updated_at,
        }
    
    async def get_url_and_track(self, short_code: str) -> Optional[dict]:
        """Get URL by short code and track click (increment counter and update last_accessed)."""
        url_obj = await self.repository.get_by_short_code(short_code)
        
        if not url_obj or not url_obj.is_active:
            return None
        
        # Check expiration
        if url_obj.expires_at and url_obj.expires_at < datetime.utcnow():
            url_obj.is_active = False
            await self.db.commit()
            return None
        
        # Track the click
        url_obj.click_count += 1
        url_obj.last_accessed = datetime.utcnow()
        await self.db.commit()
        
        # Publish event
        await self._publish_event("url.accessed", {"short_code": short_code})
        
        # Return minimal data (don't access expired attributes after commit)
        return {
            "original_url": url_obj.original_url,
        }
    
    async def list_urls(self, skip: int = 0, limit: int = 100):
        """List all URLs."""
        urls = await self.repository.get_all(skip=skip, limit=limit)
        return [
            {
                "id": url.id,
                "short_code": url.short_code,
                "original_url": url.original_url,
                "title": url.title,
                "description": url.description,
                "click_count": url.click_count,
                "is_active": url.is_active,
                "created_at": url.created_at,
                "expires_at": url.expires_at,
            }
            for url in urls
        ]
    
    async def delete_url(self, short_code: str) -> bool:
        """Delete a URL."""
        url_obj = await self.repository.get_by_short_code(short_code)
        
        if not url_obj:
            return False
        
        await self.repository.delete(url_obj.id)
        
        # Publish event
        await self._publish_event("url.deleted", {"short_code": short_code})
        
        return True
    
    async def get_analytics(self, short_code: str) -> Optional[dict]:
        """Get analytics for a URL."""
        url_obj = await self.repository.get_by_short_code(short_code)
        
        if not url_obj:
            return None
        
        return {
            "short_code": short_code,
            "total_clicks": url_obj.click_count,
            "unique_visitors": url_obj.click_count,  # Simplified for demo
            "top_referrers": {},
            "countries": {},
            "last_30_days_clicks": [],
        }
    
    async def get_system_analytics(self) -> dict:
        """Get system-wide analytics."""
        urls = await self.repository.get_all(skip=0, limit=10000)
        
        total_urls = len(urls)
        total_clicks = sum(url.click_count for url in urls)
        
        return {
            "total_urls": total_urls,
            "total_clicks": total_clicks,
            "active_urls": sum(1 for url in urls if url.is_active),
        }
    
    async def cleanup_expired_urls(self) -> int:
        """Delete expired URLs."""
        count = await self.repository.delete_expired_urls()
        logger.info(f"Cleaned up {count} expired URLs")
        return count
    
    async def get_admin_stats(self) -> dict:
        """Get administrative statistics."""
        urls = await self.repository.get_all(skip=0, limit=10000)
        
        return {
            "total_urls": len(urls),
            "active_urls": sum(1 for url in urls if url.is_active),
            "total_clicks": sum(url.click_count for url in urls),
        }
    
    def _generate_short_code(self) -> str:
        """Generate a random short code."""
        characters = string.ascii_letters + string.digits
        return "".join(
            random.choice(characters) for _ in range(settings.SHORT_URL_LENGTH)
        )
    
    async def _publish_event(self, event_type: str, data: dict) -> None:
        """Publish event to message queue."""
        try:
            # Implementation depends on Kafka/message broker setup
            logger.debug(f"Event published: {event_type} - {data}")
        except Exception as e:
            logger.error(f"Failed to publish event: {e}")
