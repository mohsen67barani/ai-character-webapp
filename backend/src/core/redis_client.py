"""
Redis client for job queues, caching, and session management

This module provides Redis connectivity for:
- Job queues (image generation, document processing)
- Caching (frequently accessed data)
- Session storage
- Real-time features (WebSocket connection tracking)
"""

import json
import asyncio
from typing import Any, Optional, Dict, List
import redis.asyncio as redis
from redis.asyncio import Redis

from src.core.config import settings

# Global Redis client
redis_client: Optional[Redis] = None


async def init_redis():
    """
    Initialize Redis connection
    """
    global redis_client
    
    redis_client = redis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
        socket_keepalive=True,
        socket_keepalive_options={},
        health_check_interval=30,
    )
    
    # Test connection
    await redis_client.ping()


async def close_redis():
    """
    Close Redis connection
    """
    global redis_client
    
    if redis_client:
        await redis_client.close()


def get_redis() -> Redis:
    """
    Get Redis client instance
    """
    if not redis_client:
        raise RuntimeError("Redis not initialized")
    return redis_client


class RedisManager:
    """
    Redis manager for common operations
    """
    
    @staticmethod
    async def set_cache(key: str, value: Any, expire: int = 3600) -> bool:
        """
        Set cache value with expiration
        
        Args:
            key: Cache key
            value: Value to cache (will be JSON serialized)
            expire: Expiration time in seconds
            
        Returns:
            True if successful
        """
        try:
            client = get_redis()
            serialized_value = json.dumps(value) if not isinstance(value, str) else value
            return await client.setex(key, expire, serialized_value)
        except Exception as e:
            print(f"Redis cache set error: {e}")
            return False
    
    @staticmethod
    async def get_cache(key: str) -> Optional[Any]:
        """
        Get cache value
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        try:
            client = get_redis()
            value = await client.get(key)
            if value:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        except Exception as e:
            print(f"Redis cache get error: {e}")
            return None
    
    @staticmethod
    async def delete_cache(key: str) -> bool:
        """
        Delete cache key
        
        Args:
            key: Cache key to delete
            
        Returns:
            True if successful
        """
        try:
            client = get_redis()
            return bool(await client.delete(key))
        except Exception as e:
            print(f"Redis cache delete error: {e}")
            return False
    
    @staticmethod
    async def clear_pattern(pattern: str) -> int:
        """
        Clear all keys matching pattern
        
        Args:
            pattern: Key pattern (e.g., "user:*")
            
        Returns:
            Number of keys deleted
        """
        try:
            client = get_redis()
            keys = await client.keys(pattern)
            if keys:
                return await client.delete(*keys)
            return 0
        except Exception as e:
            print(f"Redis pattern clear error: {e}")
            return 0


class JobQueue:
    """
    Job queue manager for background tasks
    """
    
    # Queue names
    IMAGE_GENERATION_QUEUE = "queue:image_generation"
    DOCUMENT_PROCESSING_QUEUE = "queue:document_processing"
    EMAIL_QUEUE = "queue:email"
    CLEANUP_QUEUE = "queue:cleanup"
    
    @staticmethod
    async def enqueue_job(queue_name: str, job_data: Dict[str, Any], priority: int = 0) -> bool:
        """
        Add job to queue
        
        Args:
            queue_name: Name of the queue
            job_data: Job data dictionary
            priority: Job priority (higher = more priority)
            
        Returns:
            True if successful
        """
        try:
            client = get_redis()
            job_payload = {
                "id": job_data.get("id", ""),
                "type": job_data.get("type", ""),
                "data": job_data,
                "priority": priority,
                "created_at": job_data.get("created_at", ""),
                "attempts": 0,
                "max_attempts": 3
            }
            
            # Use sorted set for priority queue
            score = priority * 1000000 + int(job_payload["created_at"].timestamp() if hasattr(job_payload["created_at"], 'timestamp') else 0)
            return await client.zadd(queue_name, {json.dumps(job_payload): score})
        
        except Exception as e:
            print(f"Job enqueue error: {e}")
            return False
    
    @staticmethod
    async def dequeue_job(queue_name: str) -> Optional[Dict[str, Any]]:
        """
        Get next job from queue
        
        Args:
            queue_name: Name of the queue
            
        Returns:
            Job data or None if queue is empty
        """
        try:
            client = get_redis()
            
            # Get highest priority job
            result = await client.zpopmax(queue_name)
            if result:
                job_json, score = result[0]
                return json.loads(job_json)
            
            return None
        
        except Exception as e:
            print(f"Job dequeue error: {e}")
            return None
    
    @staticmethod
    async def get_queue_size(queue_name: str) -> int:
        """
        Get queue size
        
        Args:
            queue_name: Name of the queue
            
        Returns:
            Number of jobs in queue
        """
        try:
            client = get_redis()
            return await client.zcard(queue_name)
        except Exception as e:
            print(f"Queue size error: {e}")
            return 0
    
    @staticmethod
    async def clear_queue(queue_name: str) -> bool:
        """
        Clear all jobs from queue
        
        Args:
            queue_name: Name of the queue
            
        Returns:
            True if successful
        """
        try:
            client = get_redis()
            return bool(await client.delete(queue_name))
        except Exception as e:
            print(f"Queue clear error: {e}")
            return False


class SessionManager:
    """
    Session manager for user sessions and WebSocket connections
    """
    
    @staticmethod
    async def create_session(user_id: str, session_data: Dict[str, Any], expire: int = 86400) -> str:
        """
        Create user session
        
        Args:
            user_id: User ID
            session_data: Session data
            expire: Session expiration in seconds
            
        Returns:
            Session token
        """
        try:
            import uuid
            session_token = str(uuid.uuid4())
            session_key = f"session:{session_token}"
            
            client = get_redis()
            await client.setex(session_key, expire, json.dumps(session_data))
            
            # Track user sessions
            user_sessions_key = f"user_sessions:{user_id}"
            await client.sadd(user_sessions_key, session_token)
            await client.expire(user_sessions_key, expire)
            
            return session_token
        
        except Exception as e:
            print(f"Session create error: {e}")
            return ""
    
    @staticmethod
    async def get_session(session_token: str) -> Optional[Dict[str, Any]]:
        """
        Get session data
        
        Args:
            session_token: Session token
            
        Returns:
            Session data or None if not found
        """
        try:
            client = get_redis()
            session_key = f"session:{session_token}"
            session_data = await client.get(session_key)
            
            if session_data:
                return json.loads(session_data)
            return None
        
        except Exception as e:
            print(f"Session get error: {e}")
            return None
    
    @staticmethod
    async def delete_session(session_token: str) -> bool:
        """
        Delete session
        
        Args:
            session_token: Session token
            
        Returns:
            True if successful
        """
        try:
            client = get_redis()
            session_key = f"session:{session_token}"
            
            # Get session data to find user_id
            session_data = await SessionManager.get_session(session_token)
            if session_data and "user_id" in session_data:
                user_sessions_key = f"user_sessions:{session_data['user_id']}"
                await client.srem(user_sessions_key, session_token)
            
            return bool(await client.delete(session_key))
        
        except Exception as e:
            print(f"Session delete error: {e}")
            return False


class WebSocketManager:
    """
    WebSocket connection manager
    """
    
    @staticmethod
    async def add_connection(user_id: str, connection_id: str) -> bool:
        """
        Add WebSocket connection
        
        Args:
            user_id: User ID
            connection_id: Connection ID
            
        Returns:
            True if successful
        """
        try:
            client = get_redis()
            connections_key = f"ws_connections:{user_id}"
            return await client.sadd(connections_key, connection_id)
        except Exception as e:
            print(f"WebSocket add error: {e}")
            return False
    
    @staticmethod
    async def remove_connection(user_id: str, connection_id: str) -> bool:
        """
        Remove WebSocket connection
        
        Args:
            user_id: User ID
            connection_id: Connection ID
            
        Returns:
            True if successful
        """
        try:
            client = get_redis()
            connections_key = f"ws_connections:{user_id}"
            return await client.srem(connections_key, connection_id)
        except Exception as e:
            print(f"WebSocket remove error: {e}")
            return False
    
    @staticmethod
    async def get_user_connections(user_id: str) -> List[str]:
        """
        Get all connections for a user
        
        Args:
            user_id: User ID
            
        Returns:
            List of connection IDs
        """
        try:
            client = get_redis()
            connections_key = f"ws_connections:{user_id}"
            connections = await client.smembers(connections_key)
            return list(connections)
        except Exception as e:
            print(f"WebSocket get connections error: {e}")
            return []


# Health check
async def health_check() -> dict:
    """
    Perform Redis health check
    
    Returns:
        Health check results
    """
    try:
        client = get_redis()
        await client.ping()
        
        # Get Redis info
        info = await client.info()
        
        return {
            "status": "healthy",
            "connection": "ok",
            "version": info.get("redis_version", "unknown"),
            "memory_usage": info.get("used_memory_human", "unknown"),
            "connected_clients": info.get("connected_clients", 0)
        }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "connection": "failed",
            "error": str(e)
        }
