"""FastAPI Application Entry Point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from src.api.v1 import router as v1_router
from src.core.config import settings
from src.core.logging import setup_logging
from src.db.database import init_db
from src.middleware import (
    ExceptionMiddleware,
    LoggingMiddleware,
    RateLimitMiddleware,
)
from src.services.cache import RedisCache
from src.services.messaging import KafkaProducer

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle - startup and shutdown events."""
    # Startup
    logger.info("Starting up URL Shortener Application")
    
    # Initialize database
    await init_db()
    
    # Initialize Redis connection
    redis = RedisCache()
    await redis.connect()
    app.state.redis = redis
    
    # Initialize Kafka producer
    kafka = KafkaProducer()
    await kafka.connect()
    app.state.kafka = kafka
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down URL Shortener Application")
    
    # Cleanup resources
    if hasattr(app.state, 'redis'):
        await app.state.redis.disconnect()
    
    if hasattr(app.state, 'kafka'):
        await app.state.kafka.disconnect()
    
    logger.info("Application shutdown complete")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    
    # Setup logging
    setup_logging(settings.LOG_LEVEL)
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.APP_NAME,
        description="Professional URL Shortener Microservice",
        version=settings.APP_VERSION,
        docs_url="/api/docs" if settings.ENABLE_DOCS else None,
        redoc_url="/api/redoc" if settings.ENABLE_DOCS else None,
        openapi_url="/api/openapi.json" if settings.ENABLE_DOCS else None,
        lifespan=lifespan,
    )
    
    # Add middleware
    # Security
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.allowed_hosts,
    )
    
    # CORS
    if settings.ENABLE_CORS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
            allow_methods=settings.cors_allow_methods,
            allow_headers=settings.cors_allow_headers,
        )
    
    # Custom middleware (reverse order - last added is first executed)
    app.add_middleware(ExceptionMiddleware)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(RateLimitMiddleware)
    
    # Include routers
    app.include_router(v1_router, prefix="/api/v1", tags=["v1"])
    
    # Health check endpoint
    @app.get("/health", tags=["health"])
    async def health_check():
        """Health check endpoint."""
        return {"status": "healthy", "version": settings.APP_VERSION}
    
    @app.get("/ready", tags=["health"])
    async def readiness_check():
        """Readiness probe for Kubernetes."""
        return {"status": "ready"}
    
    return app


# Create the application instance
app = create_app()

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        workers=settings.WORKERS,
        log_level=settings.LOG_LEVEL.lower(),
    )
