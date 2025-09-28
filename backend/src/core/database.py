"""
Database connection and session management for the AI Character Webapp

This module handles PostgreSQL database connections using SQLAlchemy with async support.
"""

import asyncio
from typing import AsyncGenerator, Optional
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from src.core.config import settings

# Create declarative base for models
Base = declarative_base()

# Database engines
async_engine: Optional[object] = None
sync_engine: Optional[object] = None

# Session makers
AsyncSessionLocal: Optional[async_sessionmaker] = None
SessionLocal: Optional[sessionmaker] = None


async def init_db():
    """
    Initialize database connections and create tables
    """
    global async_engine, sync_engine, AsyncSessionLocal, SessionLocal
    
    # Create async engine for FastAPI
    async_engine = create_async_engine(
        settings.database_url_async,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_recycle=300,
    )
    
    # Create sync engine for migrations and admin tasks
    sync_engine = create_engine(
        settings.database_url_sync,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_recycle=300,
    )
    
    # Create session makers
    AsyncSessionLocal = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    SessionLocal = sessionmaker(
        sync_engine,
        autocommit=False,
        autoflush=False
    )
    
    # Import models to ensure they are registered
    from src.models import user, character, chat, file_storage
    
    # Create tables (in production, use Alembic migrations instead)
    if settings.DEBUG:
        async with async_engine.begin() as conn:
            # Note: In production, use proper migrations
            # await conn.run_sync(Base.metadata.create_all)
            pass


async def close_db():
    """
    Close database connections
    """
    global async_engine, sync_engine
    
    if async_engine:
        await async_engine.dispose()
    
    if sync_engine:
        sync_engine.dispose()


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get async database session
    """
    if not AsyncSessionLocal:
        raise RuntimeError("Database not initialized")
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def get_sync_session() -> Session:
    """
    Get synchronous database session (for background tasks)
    """
    if not SessionLocal:
        raise RuntimeError("Database not initialized")
    
    return SessionLocal()


# Database utilities
class DatabaseManager:
    """
    Database manager for common operations
    """
    
    @staticmethod
    async def execute_raw_sql(query: str, params: dict = None) -> list:
        """
        Execute raw SQL query
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Query results
        """
        async with AsyncSessionLocal() as session:
            result = await session.execute(query, params or {})
            return result.fetchall()
    
    @staticmethod
    async def check_connection() -> bool:
        """
        Check if database connection is healthy
        
        Returns:
            True if connection is healthy, False otherwise
        """
        try:
            async with AsyncSessionLocal() as session:
                await session.execute("SELECT 1")
                return True
        except Exception:
            return False
    
    @staticmethod
    async def get_table_count(table_name: str) -> int:
        """
        Get row count for a table
        
        Args:
            table_name: Name of the table
            
        Returns:
            Number of rows in the table
        """
        query = f"SELECT COUNT(*) FROM {table_name}"
        result = await DatabaseManager.execute_raw_sql(query)
        return result[0][0] if result else 0


# Database health check
async def health_check() -> dict:
    """
    Perform database health check
    
    Returns:
        Health check results
    """
    try:
        is_healthy = await DatabaseManager.check_connection()
        
        if is_healthy:
            # Get some basic statistics
            user_count = await DatabaseManager.get_table_count("users")
            character_count = await DatabaseManager.get_table_count("characters")
            
            return {
                "status": "healthy",
                "connection": "ok",
                "statistics": {
                    "users": user_count,
                    "characters": character_count
                }
            }
        else:
            return {
                "status": "unhealthy",
                "connection": "failed",
                "error": "Cannot connect to database"
            }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "connection": "error",
            "error": str(e)
        }


# Transaction decorator
def transactional(func):
    """
    Decorator for database transactions
    """
    async def wrapper(*args, **kwargs):
        async with AsyncSessionLocal() as session:
            try:
                result = await func(session, *args, **kwargs)
                await session.commit()
                return result
            except Exception:
                await session.rollback()
                raise
    
    return wrapper


# Migration utilities (for development)
async def create_all_tables():
    """
    Create all tables (development only)
    """
    if not settings.DEBUG:
        raise RuntimeError("Table creation only allowed in debug mode")
    
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_all_tables():
    """
    Drop all tables (development only)
    """
    if not settings.DEBUG:
        raise RuntimeError("Table dropping only allowed in debug mode")
    
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
