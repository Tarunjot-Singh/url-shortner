"""URL Request/Response Schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class URLCreateRequest(BaseModel):
    """Create short URL request."""
    
    original_url: HttpUrl = Field(..., description="The original URL to shorten")
    custom_code: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=10,
        description="Custom short code (optional)",
    )
    title: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = Field(default=None)
    expires_at: Optional[datetime] = Field(
        default=None,
        description="Optional expiration datetime",
    )
    tags: Optional[list[str]] = Field(default=None)


class URLResponse(BaseModel):
    """Base URL response."""
    
    id: str
    short_code: str
    original_url: str
    title: Optional[str]
    description: Optional[str]
    click_count: int
    is_active: bool
    created_at: datetime
    expires_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class URLDetailResponse(URLResponse):
    """Detailed URL response."""
    
    last_accessed: Optional[datetime]
    updated_at: datetime


class AnalyticsResponse(BaseModel):
    """Analytics response."""
    
    short_code: str
    total_clicks: int
    unique_visitors: int
    top_referrers: dict
    countries: dict
    last_30_days_clicks: list[dict]
    
    class Config:
        from_attributes = True
