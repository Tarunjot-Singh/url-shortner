"""Base Repository Pattern."""

from typing import TypeVar, Generic, Type, Optional, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """Base repository for database operations."""
    
    def __init__(self, db: AsyncSession, model: Type[T]):
        """Initialize repository with database session and model."""
        self.db = db
        self.model = model
    
    async def create(self, obj_data: dict) -> T:
        """Create a new record."""
        db_obj = self.model(**obj_data)
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj
    
    async def get_by_id(self, obj_id: str) -> Optional[T]:
        """Get record by ID."""
        return await self.db.get(self.model, obj_id)
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Get all records with pagination."""
        query = select(self.model).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def update(self, obj_id: str, obj_data: dict) -> Optional[T]:
        """Update a record."""
        db_obj = await self.get_by_id(obj_id)
        if not db_obj:
            return None
        
        for key, value in obj_data.items():
            setattr(db_obj, key, value)
        
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj
    
    async def delete(self, obj_id: str) -> bool:
        """Delete a record."""
        db_obj = await self.get_by_id(obj_id)
        if not db_obj:
            return False
        
        await self.db.delete(db_obj)
        await self.db.commit()
        return True
