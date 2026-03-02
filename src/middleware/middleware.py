"""Application Middleware."""

import time
import logging
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.config import settings
from src.exceptions.exceptions import AppException

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Request/response logging middleware."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Log request and response."""
        start_time = time.time()
        
        try:
            response = await call_next(request)
            
            process_time = time.time() - start_time
            
            logger.info(
                f"{request.method} {request.url.path} - "
                f"Status: {response.status_code} - "
                f"Duration: {process_time:.3f}s"
            )
            
            return response
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"{request.method} {request.url.path} - "
                f"Error: {str(e)} - "
                f"Duration: {process_time:.3f}s"
            )
            raise


class ExceptionMiddleware(BaseHTTPMiddleware):
    """Exception handling middleware."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Handle exceptions and return proper responses."""
        try:
            response = await call_next(request)
            return response
        except AppException as e:
            return Response(
                status_code=e.status_code,
                content=f'{{"error": "{e.error_code}", "message": "{e.message}"}}',
                media_type="application/json",
            )
        except Exception as e:
            logger.exception(f"Unhandled exception: {e}")
            return Response(
                status_code=500,
                content='{"error": "INTERNAL_SERVER_ERROR", "message": "Internal server error"}',
                media_type="application/json",
            )


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware."""
    
    def __init__(self, app):
        """Initialize rate limit middleware."""
        super().__init__(app)
        self.request_counts = {}
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Check rate limits."""
        if not settings.ENABLE_RATE_LIMITING:
            return await call_next(request)
        
        client_ip = request.client.host if request.client else "unknown"
        key = f"{client_ip}:{int(time.time() // settings.RATE_LIMIT_PERIOD)}"
        
        self.request_counts[key] = self.request_counts.get(key, 0) + 1
        
        if self.request_counts[key] > settings.RATE_LIMIT_REQUESTS:
            return Response(
                status_code=429,
                content='{"error": "RATE_LIMIT_EXCEEDED", "message": "Too many requests"}',
                media_type="application/json",
            )
        
        return await call_next(request)
