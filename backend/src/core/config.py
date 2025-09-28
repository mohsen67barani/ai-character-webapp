"""
Configuration module for the AI Character Webapp backend

This module handles all configuration settings using environment variables
with sensible defaults for development.
"""

import os
from typing import List, Optional
from pydantic import BaseSettings, validator


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    
    # Application settings
    APP_NAME: str = "AI Character Webapp"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Security settings
    SECRET_KEY: str = "your-super-secret-key-change-this-in-production"
    JWT_SECRET_KEY: str = "your-jwt-secret-key-change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    # Database settings
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/ai_characters"
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "ai_characters"
    DATABASE_USER: str = "postgres"
    DATABASE_PASSWORD: str = "password"
    
    # Redis settings
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # MinIO settings
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "ai-characters"
    MINIO_USE_SSL: bool = False
    
    # Vector Database settings (Milvus)
    VECTOR_DB_HOST: str = "localhost"
    VECTOR_DB_PORT: int = 19530
    VECTOR_DB_NAME: str = "ai_characters_vectors"
    
    # AI Services settings
    LLM_SERVICE_URL: str = "http://localhost:8080"
    IMAGE_GEN_SERVICE_URL: str = "http://localhost:8081"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # CORS settings
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",  # Vite dev server
        "http://127.0.0.1:5173"
    ]
    
    # File upload settings
    MAX_FILE_SIZE_MB: int = 10
    ALLOWED_FILE_TYPES: List[str] = ["pdf", "txt", "docx", "png", "jpg", "jpeg", "gif"]
    UPLOAD_DIR: str = "uploads"
    
    # Rate limiting settings
    RATE_LIMIT_PER_MINUTE: int = 60
    CHAT_RATE_LIMIT_PER_MINUTE: int = 30
    
    # WebSocket settings
    WEBSOCKET_PING_INTERVAL: int = 30
    WEBSOCKET_PING_TIMEOUT: int = 10
    
    # Logging settings
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    
    # RAG settings
    RAG_CHUNK_SIZE: int = 500
    RAG_CHUNK_OVERLAP: int = 50
    RAG_TOP_K: int = 5
    RAG_MAX_CONTEXT_LENGTH: int = 2000
    
    # Character limits
    MAX_CHARACTERS_PER_USER: int = 50
    MAX_CHAT_SESSIONS_PER_USER: int = 100
    MAX_MESSAGES_PER_SESSION: int = 1000
    
    @validator("CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        """
        Parse CORS origins from string or list
        """
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    @validator("ALLOWED_FILE_TYPES", pre=True)
    def assemble_file_types(cls, v):
        """
        Parse allowed file types from string or list
        """
        if isinstance(v, str):
            return [i.strip().lower() for i in v.split(",")]
        return v
    
    @property
    def database_url_sync(self) -> str:
        """
        Synchronous database URL for SQLAlchemy
        """
        return self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")
    
    @property
    def database_url_async(self) -> str:
        """
        Asynchronous database URL for asyncpg
        """
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
    
    @property
    def max_file_size_bytes(self) -> int:
        """
        Maximum file size in bytes
        """
        return self.MAX_FILE_SIZE_MB * 1024 * 1024
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()


# Environment-specific configurations
def get_settings() -> Settings:
    """
    Get settings instance (useful for dependency injection)
    """
    return settings


def is_development() -> bool:
    """
    Check if running in development environment
    """
    return settings.ENVIRONMENT.lower() in ["development", "dev", "local"]


def is_production() -> bool:
    """
    Check if running in production environment
    """
    return settings.ENVIRONMENT.lower() in ["production", "prod"]


def is_testing() -> bool:
    """
    Check if running in testing environment
    """
    return settings.ENVIRONMENT.lower() in ["testing", "test"]
