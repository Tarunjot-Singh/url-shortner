"""URL Repository."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models.url import URL
from .base import BaseRepository


class URLRepository(BaseRepository[URL]):
    """URL Repository for database operations."""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db, URL)
    
    async def get_by_short_code(self, short_code: str) -> URL | None:
        """Get URL by short code."""
        query = select(self.model).where(self.model.short_code == short_code)
        result = await self.db.execute(query)
        return result.scalars().first()
    
    async def get_by_user_id(self, user_id: str, skip: int = 0, limit: int = 100):
        """Get URLs by user ID."""
        query = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def count_by_user(self, user_id: str) -> int:
        """Count URLs by user."""
        query = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        result = await self.db.execute(query)
        return result.scalar()
    
    async def get_expired_urls(self):
        """Get expired URLs."""
        from datetime import datetime
        
        query = select(self.model).where(self.model.expires_at < datetime.utcnow())
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def delete_expired_urls(self) -> int:
        """Delete all expired URLs."""
        from datetime import datetime
        
        expired = await self.get_expired_urls()
        count = len(expired)
        
        for url in expired:
            await self.db.delete(url)
        
        await self.db.commit()
        return count
