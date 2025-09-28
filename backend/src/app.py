"""
Main FastAPI application for the AI Character Webapp

This is the main entry point for the backend API server.
"""

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import uvicorn

# Core imports
from src.core.config import settings
from src.core.database import init_db, close_db
from src.core.redis_client import init_redis, close_redis
from src.core.minio_client import init_minio
from src.core.vector_db import init_vector_db, close_vector_db

# Route imports
from src.routes import auth, characters, chat, websocket, users, files, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events
    """
    # Startup
    print("🚀 Starting AI Character Webapp backend...")
    
    try:
        # Initialize database
        await init_db()
        print("✅ Database initialized")
        
        # Initialize Redis
        await init_redis()
        print("✅ Redis initialized")
        
        # Initialize MinIO
        await init_minio()
        print("✅ MinIO initialized")
        
        # Initialize Vector Database
        await init_vector_db()
        print("✅ Vector database initialized")
        
        print("🎉 All services initialized successfully!")
        
    except Exception as e:
        print(f"❌ Failed to initialize services: {e}")
        raise
    
    yield
    
    # Shutdown
    print("🛑 Shutting down AI Character Webapp backend...")
    
    try:
        await close_db()
        await close_redis()
        await close_vector_db()
        print("✅ All services shut down gracefully")
    except Exception as e:
        print(f"❌ Error during shutdown: {e}")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API for AI Character Webapp - Create, chat with, and manage AI characters",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Add trusted host middleware for production
if not settings.DEBUG:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "*.yourdomain.com"]
    )


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unhandled errors
    """
    if settings.DEBUG:
        # In debug mode, show full error details
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal Server Error",
                "detail": str(exc),
                "type": type(exc).__name__
            }
        )
    else:
        # In production, hide error details
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal Server Error",
                "detail": "An unexpected error occurred"
            }
        )


# Rate limiting middleware (placeholder)
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """
    Rate limiting middleware
    
    TODO: Implement actual rate limiting with Redis
    """
    # For now, just pass through
    response = await call_next(request)
    return response


# Health check endpoint
@app.get("/health")
async def health_check():
    """
    Basic health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


# Root endpoint
@app.get("/")
async def root():
    """
    Root endpoint with API information
    """
    return {
        "message": "AI Character Webapp API",
        "version": settings.APP_VERSION,
        "docs_url": "/docs" if settings.DEBUG else None,
        "health_url": "/health"
    }


# Include routers
app.include_router(
    auth.router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

app.include_router(
    characters.router,
    prefix="/api/v1/characters",
    tags=["Characters"]
)

app.include_router(
    chat.router,
    prefix="/api/v1/chat",
    tags=["Chat"]
)

app.include_router(
    websocket.router,
    prefix="/api/v1/ws",
    tags=["WebSocket"]
)

app.include_router(
    users.router,
    prefix="/api/v1/users",
    tags=["Users"]
)

app.include_router(
    files.router,
    prefix="/api/v1/files",
    tags=["Files"]
)

app.include_router(
    admin.router,
    prefix="/api/v1/admin",
    tags=["Admin"]
)


# API versioning endpoints
@app.get("/api/v1")
async def api_v1_info():
    """
    API v1 information
    """
    return {
        "version": "1.0",
        "endpoints": {
            "auth": "/api/v1/auth",
            "characters": "/api/v1/characters",
            "chat": "/api/v1/chat",
            "websocket": "/api/v1/ws",
            "users": "/api/v1/users",
            "files": "/api/v1/files",
            "admin": "/api/v1/admin"
        }
    }


# Development server configuration
if __name__ == "__main__":
    uvicorn.run(
        "src.app:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
