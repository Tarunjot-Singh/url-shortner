"""Application Settings and Configuration."""

import json
import os
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )
    
    # Application
    APP_NAME: str = Field(default="URL Shortener", description="Application name")
    APP_VERSION: str = Field(default="1.0.0", description="Application version")
    ENVIRONMENT: Literal["development", "staging", "production"] = Field(
        default="development"
    )
    DEBUG: bool = Field(default=False)
    
    # Server
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    WORKERS: int = Field(default=4)
    
    # Database
    DATABASE_URL: str = Field(default="postgresql+asyncpg://user:password@localhost/urlshortner")
    DATABASE_POOL_SIZE: int = Field(default=20)
    DATABASE_POOL_RECYCLE: int = Field(default=3600)
    DATABASE_ECHO: bool = Field(default=False)
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    REDIS_CACHE_TTL: int = Field(default=3600)
    REDIS_POOL_SIZE: int = Field(default=10)
    
    # Kafka
    KAFKA_BOOTSTRAP_SERVERS: str = Field(default="localhost:9092")
    KAFKA_TOPIC_ANALYTICS: str = Field(default="url.analytics")
    KAFKA_TOPIC_EVENTS: str = Field(default="url.events")
    KAFKA_CONSUMER_GROUP: str = Field(default="url-shortener-group")
    
    # Security
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production")
    ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    
    # CORS
    ENABLE_CORS: bool = Field(default=True)
    CORS_ORIGINS: str = Field(default="http://localhost:3000,http://localhost:8080")
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True)
    CORS_ALLOW_METHODS: str = Field(default="*")
    CORS_ALLOW_HEADERS: str = Field(default="*")
    
    # Hosts
    ALLOWED_HOSTS: str = Field(default="localhost,127.0.0.1")
    
    # API Documentation
    ENABLE_DOCS: bool = Field(default=True)
    
    # Logging
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO"
    )
    LOG_FORMAT: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Features
    ENABLE_RATE_LIMITING: bool = Field(default=True)
    RATE_LIMIT_REQUESTS: int = Field(default=100)
    RATE_LIMIT_PERIOD: int = Field(default=60)
    
    # URL Configuration
    SHORT_URL_LENGTH: int = Field(default=6)
    SHORT_URL_BASE_URL: str = Field(default="https://short.url")
    URL_EXPIRATION_DAYS: int = Field(default=365)
    
    @staticmethod
    def _parse_list_value(value: str) -> list[str]:
        """Parse list-like configuration from JSON array or comma-separated string."""
        if not value:
            return []

        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except (json.JSONDecodeError, ValueError, TypeError):
            pass

        return [item.strip() for item in value.split(",") if item.strip()]

    @property
    def kafka_bootstrap_servers(self) -> list[str]:
        """Kafka bootstrap servers as a list."""
        return self._parse_list_value(self.KAFKA_BOOTSTRAP_SERVERS)

    @property
    def cors_origins(self) -> list[str]:
        """CORS origins as a list."""
        return self._parse_list_value(self.CORS_ORIGINS)

    @property
    def cors_allow_methods(self) -> list[str]:
        """CORS methods as a list."""
        return self._parse_list_value(self.CORS_ALLOW_METHODS)

    @property
    def cors_allow_headers(self) -> list[str]:
        """CORS headers as a list."""
        return self._parse_list_value(self.CORS_ALLOW_HEADERS)

    @property
    def allowed_hosts(self) -> list[str]:
        """Trusted allowed hosts as a list."""
        return self._parse_list_value(self.ALLOWED_HOSTS)
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"


settings = Settings()
