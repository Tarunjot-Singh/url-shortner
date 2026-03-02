"""Background Task Worker."""

import asyncio
import logging

from src.core.config import settings
from src.core.logging import setup_logging
from src.db.database import AsyncSessionLocal, init_db
from src.services.url.service import URLService

logger = logging.getLogger(__name__)


async def cleanup_expired_urls_task():
    """Worker task to cleanup expired URLs."""
    async with AsyncSessionLocal() as db:
        service = URLService(db)
        count = await service.cleanup_expired_urls()
        logger.info(f"Cleanup task completed. Deleted {count} expired URLs.")


async def run_worker_tasks():
    """Run all background worker tasks."""
    logger.info("Starting background worker tasks")
    
    while True:
        try:
            # Run cleanup task every hour
            await cleanup_expired_urls_task()
            await asyncio.sleep(3600)  # 1 hour
        except Exception as e:
            logger.error(f"Worker task failed: {e}")
            await asyncio.sleep(60)  # Retry after 1 minute


async def main() -> None:
    """Worker process entrypoint."""
    setup_logging(settings.LOG_LEVEL)
    await init_db()
    await run_worker_tasks()


if __name__ == "__main__":
    asyncio.run(main())
