"""Analytics Schemas."""

from pydantic import BaseModel


class AnalyticsResponse(BaseModel):
    """Analytics response."""
    
    short_code: str
    total_clicks: int
    unique_visitors: int
    top_referrers: dict
    countries: dict
    last_30_days_clicks: list[dict]
