"""URL ORM Models."""

from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import Column, String, Text, DateTime, Integer, Boolean, Index
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class URL(Base):
    """URL Model."""
    
    __tablename__ = "urls"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    short_code = Column(String(10), unique=True, nullable=False, index=True)
    original_url = Column(Text, nullable=False)
    
    # Metadata
    title = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    
    # Analytics
    click_count = Column(Integer, default=0)
    last_accessed = Column(DateTime, nullable=True)
    
    # Lifecycle
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    expires_at = Column(DateTime, default=lambda: datetime.utcnow() + timedelta(days=30), nullable=False)
    
    # User/Organization
    user_id = Column(String(36), nullable=True, index=True)
    organization_id = Column(String(36), nullable=True, index=True)
    
    # Tags
    tags = Column(String(500), nullable=True)  # JSON string
    
    __table_args__ = (
        Index("idx_urls_short_code", "short_code"),
        Index("idx_urls_user_id", "user_id"),
        Index("idx_urls_created_at", "created_at"),
        Index("idx_urls_expires_at", "expires_at"),
    )


class URLAnalytics(Base):
    """URL Analytics Model."""
    
    __tablename__ = "url_analytics"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    url_id = Column(String(36), nullable=False, index=True)
    short_code = Column(String(10), nullable=False, index=True)
    
    # Click information
    user_agent = Column(String(500), nullable=True)
    referer = Column(String(500), nullable=True)
    ip_address = Column(String(45), nullable=True)
    country = Column(String(2), nullable=True)
    city = Column(String(100), nullable=True)
    
    # Timestamp
    accessed_at = Column(DateTime, default=func.now(), nullable=False)
    
    __table_args__ = (
        Index("idx_url_analytics_url_id", "url_id"),
        Index("idx_url_analytics_short_code", "short_code"),
        Index("idx_url_analytics_accessed_at", "accessed_at"),
    )


class AuditLog(Base):
    """Audit Log Model."""
    
    __tablename__ = "audit_logs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    action = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(36), nullable=False)
    
    # User information
    user_id = Column(String(36), nullable=True)
    
    # Changes
    old_values = Column(Text, nullable=True)  # JSON string
    new_values = Column(Text, nullable=True)  # JSON string
    
    # Metadata
    timestamp = Column(DateTime, default=func.now(), nullable=False)
    ip_address = Column(String(45), nullable=True)
    
    __table_args__ = (
        Index("idx_audit_logs_entity_type_id", "entity_type", "entity_id"),
        Index("idx_audit_logs_user_id", "user_id"),
        Index("idx_audit_logs_timestamp", "timestamp"),
    )
