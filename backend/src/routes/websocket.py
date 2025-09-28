"""
WebSocket routes for real-time chat functionality

This module handles WebSocket connections for real-time messaging between users and AI characters.
"""

import json
import asyncio
from typing import Dict, Set
from datetime import datetime
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from pydantic import BaseModel, ValidationError

from src.core.redis_client import WebSocketManager
from src.routes.auth import verify_token

router = APIRouter()


# WebSocket message models
class WebSocketMessage(BaseModel):
    type: str  # message, typing, image_request, etc.
    session_id: str
    character_id: str
    content: str = ""
    metadata: dict = {}


class WebSocketResponse(BaseModel):
    type: str  # message, typing, image_generated, error, etc.
    session_id: str
    character_id: str
    content: str = ""
    message_id: str = ""
    metadata: dict = {}
    timestamp: datetime


# Connection manager
class ConnectionManager:
    """
    Manages WebSocket connections for real-time chat
    """
    
    def __init__(self):
        # Active connections: {user_id: {connection_id: websocket}}
        self.active_connections: Dict[str, Dict[str, WebSocket]] = {}
        # Session to connections mapping: {session_id: set(connection_ids)}
        self.session_connections: Dict[str, Set[str]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str, connection_id: str):
        """
        Accept WebSocket connection and register it
        """
        await websocket.accept()
        
        # Add to active connections
        if user_id not in self.active_connections:
            self.active_connections[user_id] = {}
        
        self.active_connections[user_id][connection_id] = websocket
        
        # Register in Redis for distributed systems
        await WebSocketManager.add_connection(user_id, connection_id)
        
        print(f"✅ WebSocket connected: user={user_id}, connection={connection_id}")
    
    def disconnect(self, user_id: str, connection_id: str):
        """
        Remove WebSocket connection
        """
        if user_id in self.active_connections:
            if connection_id in self.active_connections[user_id]:
                del self.active_connections[user_id][connection_id]
            
            # Clean up empty user entries
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        # Remove from session connections
        for session_id, connections in self.session_connections.items():
            connections.discard(connection_id)
        
        # Remove from Redis
        asyncio.create_task(WebSocketManager.remove_connection(user_id, connection_id))
        
        print(f"❌ WebSocket disconnected: user={user_id}, connection={connection_id}")
    
    async def send_personal_message(self, message: str, user_id: str, connection_id: str = None):
        """
        Send message to specific user connection
        """
        if user_id not in self.active_connections:
            return False
        
        if connection_id:
            # Send to specific connection
            if connection_id in self.active_connections[user_id]:
                websocket = self.active_connections[user_id][connection_id]
                try:
                    await websocket.send_text(message)
                    return True
                except Exception as e:
                    print(f"Error sending message to {user_id}:{connection_id}: {e}")
                    self.disconnect(user_id, connection_id)
                    return False
        else:
            # Send to all user connections
            success_count = 0
            for conn_id, websocket in list(self.active_connections[user_id].items()):
                try:
                    await websocket.send_text(message)
                    success_count += 1
                except Exception as e:
                    print(f"Error sending message to {user_id}:{conn_id}: {e}")
                    self.disconnect(user_id, conn_id)
            
            return success_count > 0
        
        return False
    
    async def send_to_session(self, message: str, session_id: str):
        """
        Send message to all connections in a chat session
        """
        if session_id not in self.session_connections:
            return 0
        
        success_count = 0
        for connection_id in list(self.session_connections[session_id]):
            # Find user_id for this connection
            user_id = None
            for uid, connections in self.active_connections.items():
                if connection_id in connections:
                    user_id = uid
                    break
            
            if user_id:
                success = await self.send_personal_message(message, user_id, connection_id)
                if success:
                    success_count += 1
        
        return success_count
    
    def join_session(self, session_id: str, connection_id: str):
        """
        Add connection to a chat session
        """
        if session_id not in self.session_connections:
            self.session_connections[session_id] = set()
        
        self.session_connections[session_id].add(connection_id)
    
    def leave_session(self, session_id: str, connection_id: str):
        """
        Remove connection from a chat session
        """
        if session_id in self.session_connections:
            self.session_connections[session_id].discard(connection_id)
            
            # Clean up empty sessions
            if not self.session_connections[session_id]:
                del self.session_connections[session_id]
    
    def get_connection_count(self) -> int:
        """
        Get total number of active connections
        """
        return sum(len(connections) for connections in self.active_connections.values())
    
    def get_user_connection_count(self, user_id: str) -> int:
        """
        Get number of connections for a specific user
        """
        return len(self.active_connections.get(user_id, {}))


# Global connection manager
manager = ConnectionManager()


async def authenticate_websocket(websocket: WebSocket) -> dict:
    """
    Authenticate WebSocket connection using token from query params
    """
    try:
        # Get token from query parameters
        token = websocket.query_params.get("token")
        if not token:
            await websocket.close(code=4001, reason="Missing authentication token")
            return None
        
        # Verify token
        user_data = await verify_token(token)
        if not user_data:
            await websocket.close(code=4001, reason="Invalid authentication token")
            return None
        
        return user_data
    
    except Exception as e:
        await websocket.close(code=4000, reason=f"Authentication error: {str(e)}")
        return None


async def process_ai_message(message: WebSocketMessage, user_id: str) -> WebSocketResponse:
    """
    Process message and generate AI response
    
    TODO: Implement actual AI integration with:
    - LLM service communication
    - RAG context retrieval
    - Tool execution
    - Streaming responses
    """
    # Mock AI response
    ai_content = f"Thank you for your message: '{message.content}'. This is a mock AI response from character {message.character_id}."
    
    # Simulate processing delay
    await asyncio.sleep(1)
    
    return WebSocketResponse(
        type="message",
        session_id=message.session_id,
        character_id=message.character_id,
        content=ai_content,
        message_id=f"ai-msg-{datetime.utcnow().timestamp()}",
        metadata={"ai_generated": True},
        timestamp=datetime.utcnow()
    )


async def handle_image_generation(message: WebSocketMessage, user_id: str) -> WebSocketResponse:
    """
    Handle image generation request
    
    TODO: Implement actual image generation with:
    - Queue job creation
    - Progress updates
    - Result delivery
    """
    # Mock image generation
    await asyncio.sleep(3)  # Simulate generation time
    
    return WebSocketResponse(
        type="image_generated",
        session_id=message.session_id,
        character_id=message.character_id,
        content="Image generated successfully",
        message_id=f"img-{datetime.utcnow().timestamp()}",
        metadata={
            "image_url": "https://example.com/generated-image.png",
            "prompt": message.content,
            "generation_time": 3.2
        },
        timestamp=datetime.utcnow()
    )


@router.websocket("/chat")
async def websocket_chat_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time chat
    """
    user_data = await authenticate_websocket(websocket)
    if not user_data:
        return
    
    user_id = user_data["id"]
    connection_id = f"conn-{user_id}-{datetime.utcnow().timestamp()}"
    
    await manager.connect(websocket, user_id, connection_id)
    
    try:
        # Send welcome message
        welcome_message = WebSocketResponse(
            type="connected",
            session_id="",
            character_id="",
            content="WebSocket connection established",
            metadata={"connection_id": connection_id},
            timestamp=datetime.utcnow()
        )
        
        await websocket.send_text(welcome_message.json())
        
        # Message handling loop
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            try:
                # Parse message
                message_data = json.loads(data)
                message = WebSocketMessage(**message_data)
                
                # Join session if specified
                if message.session_id:
                    manager.join_session(message.session_id, connection_id)
                
                # Handle different message types
                if message.type == "message":
                    # Send typing indicator
                    typing_response = WebSocketResponse(
                        type="typing",
                        session_id=message.session_id,
                        character_id=message.character_id,
                        content="Character is typing...",
                        timestamp=datetime.utcnow()
                    )
                    await websocket.send_text(typing_response.json())
                    
                    # Process AI message
                    ai_response = await process_ai_message(message, user_id)
                    await websocket.send_text(ai_response.json())
                
                elif message.type == "image_request":
                    # Handle image generation
                    # Send processing indicator
                    processing_response = WebSocketResponse(
                        type="image_processing",
                        session_id=message.session_id,
                        character_id=message.character_id,
                        content="Generating image...",
                        timestamp=datetime.utcnow()
                    )
                    await websocket.send_text(processing_response.json())
                    
                    # Generate image
                    image_response = await handle_image_generation(message, user_id)
                    await websocket.send_text(image_response.json())
                
                elif message.type == "join_session":
                    # Join chat session
                    manager.join_session(message.session_id, connection_id)
                    
                    join_response = WebSocketResponse(
                        type="session_joined",
                        session_id=message.session_id,
                        character_id=message.character_id,
                        content=f"Joined session {message.session_id}",
                        timestamp=datetime.utcnow()
                    )
                    await websocket.send_text(join_response.json())
                
                elif message.type == "leave_session":
                    # Leave chat session
                    manager.leave_session(message.session_id, connection_id)
                    
                    leave_response = WebSocketResponse(
                        type="session_left",
                        session_id=message.session_id,
                        character_id=message.character_id,
                        content=f"Left session {message.session_id}",
                        timestamp=datetime.utcnow()
                    )
                    await websocket.send_text(leave_response.json())
                
                elif message.type == "ping":
                    # Handle ping/pong for connection health
                    pong_response = WebSocketResponse(
                        type="pong",
                        session_id="",
                        character_id="",
                        content="pong",
                        timestamp=datetime.utcnow()
                    )
                    await websocket.send_text(pong_response.json())
                
                else:
                    # Unknown message type
                    error_response = WebSocketResponse(
                        type="error",
                        session_id=message.session_id,
                        character_id=message.character_id,
                        content=f"Unknown message type: {message.type}",
                        timestamp=datetime.utcnow()
                    )
                    await websocket.send_text(error_response.json())
            
            except ValidationError as e:
                # Invalid message format
                error_response = WebSocketResponse(
                    type="error",
                    session_id="",
                    character_id="",
                    content=f"Invalid message format: {str(e)}",
                    timestamp=datetime.utcnow()
                )
                await websocket.send_text(error_response.json())
            
            except json.JSONDecodeError:
                # Invalid JSON
                error_response = WebSocketResponse(
                    type="error",
                    session_id="",
                    character_id="",
                    content="Invalid JSON format",
                    timestamp=datetime.utcnow()
                )
                await websocket.send_text(error_response.json())
    
    except WebSocketDisconnect:
        print(f"WebSocket disconnected: {user_id}")
    
    except Exception as e:
        print(f"WebSocket error for user {user_id}: {e}")
    
    finally:
        manager.disconnect(user_id, connection_id)


@router.websocket("/notifications")
async def websocket_notifications_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for general notifications (not chat-specific)
    """
    user_data = await authenticate_websocket(websocket)
    if not user_data:
        return
    
    user_id = user_data["id"]
    connection_id = f"notif-{user_id}-{datetime.utcnow().timestamp()}"
    
    await manager.connect(websocket, user_id, connection_id)
    
    try:
        # Send welcome message
        welcome_message = {
            "type": "connected",
            "message": "Notifications WebSocket connected",
            "timestamp": datetime.utcnow().isoformat()
        }
        await websocket.send_text(json.dumps(welcome_message))
        
        # Keep connection alive and handle notifications
        while True:
            # Wait for ping or send periodic heartbeat
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                
                # Handle ping/pong
                if data == "ping":
                    await websocket.send_text("pong")
            
            except asyncio.TimeoutError:
                # Send heartbeat
                heartbeat = {
                    "type": "heartbeat",
                    "timestamp": datetime.utcnow().isoformat()
                }
                await websocket.send_text(json.dumps(heartbeat))
    
    except WebSocketDisconnect:
        print(f"Notifications WebSocket disconnected: {user_id}")
    
    except Exception as e:
        print(f"Notifications WebSocket error for user {user_id}: {e}")
    
    finally:
        manager.disconnect(user_id, connection_id)


# WebSocket utility endpoints
@router.get("/connections/stats")
async def get_websocket_stats():
    """
    Get WebSocket connection statistics (admin only)
    """
    return {
        "total_connections": manager.get_connection_count(),
        "active_users": len(manager.active_connections),
        "active_sessions": len(manager.session_connections),
        "connections_by_user": {
            user_id: len(connections) 
            for user_id, connections in manager.active_connections.items()
        }
    }


async def broadcast_to_all_users(message: dict):
    """
    Broadcast message to all connected users (for system announcements)
    """
    message_json = json.dumps(message)
    
    for user_id in list(manager.active_connections.keys()):
        await manager.send_personal_message(message_json, user_id)


async def send_notification_to_user(user_id: str, notification: dict):
    """
    Send notification to specific user
    """
    notification_json = json.dumps(notification)
    return await manager.send_personal_message(notification_json, user_id)
