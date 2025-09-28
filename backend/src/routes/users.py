"""
User management routes for the AI Character Webapp

This module handles user profile management, preferences, and user-related operations.
"""

from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_async_session
from src.routes.auth import get_current_user

router = APIRouter()


# Pydantic models
class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


class UserPreferences(BaseModel):
    theme: str = "light"  # light, dark, auto
    language: str = "en"
    notifications_enabled: bool = True
    email_notifications: bool = True
    chat_sound_enabled: bool = True
    auto_save_chats: bool = True
    default_character_visibility: str = "public"  # public, private


class UserStatsResponse(BaseModel):
    characters_created: int
    characters_favorited: int
    total_chats: int
    total_messages: int
    account_age_days: int
    last_active: datetime
    most_used_character: Optional[dict]


class UserActivityResponse(BaseModel):
    date: str
    characters_created: int
    messages_sent: int
    chats_started: int


# Mock functions (to be implemented)
async def get_user_profile(db: AsyncSession, user_id: str) -> dict:
    """
    Get complete user profile
    
    TODO: Implement actual user profile query
    """
    # Mock implementation
    return {
        "id": user_id,
        "username": "demo_user",
        "email": "demo@example.com",
        "full_name": "Demo User",
        "bio": "AI enthusiast and character creator",
        "avatar_url": None,
        "is_verified": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "last_login_at": datetime.utcnow()
    }


async def update_user_profile(db: AsyncSession, user_id: str, profile_data: UserProfileUpdate) -> dict:
    """
    Update user profile
    
    TODO: Implement actual profile update
    """
    # Mock implementation
    profile = await get_user_profile(db, user_id)
    
    # Update fields
    for field, value in profile_data.dict(exclude_unset=True).items():
        if value is not None:
            profile[field] = value
    
    profile["updated_at"] = datetime.utcnow()
    return profile


async def get_user_preferences(db: AsyncSession, user_id: str) -> dict:
    """
    Get user preferences
    
    TODO: Implement actual preferences query
    """
    # Mock implementation
    return {
        "theme": "light",
        "language": "en",
        "notifications_enabled": True,
        "email_notifications": True,
        "chat_sound_enabled": True,
        "auto_save_chats": True,
        "default_character_visibility": "public"
    }


async def update_user_preferences(db: AsyncSession, user_id: str, preferences: UserPreferences) -> dict:
    """
    Update user preferences
    
    TODO: Implement actual preferences update
    """
    # Mock implementation
    return preferences.dict()


async def get_user_statistics(db: AsyncSession, user_id: str) -> dict:
    """
    Get user statistics
    
    TODO: Implement actual statistics calculation
    """
    # Mock implementation
    return {
        "characters_created": 12,
        "characters_favorited": 7,
        "total_chats": 48,
        "total_messages": 1234,
        "account_age_days": 45,
        "last_active": datetime.utcnow(),
        "most_used_character": {
            "id": "char-1",
            "name": "Elara the Wise",
            "message_count": 89
        }
    }


async def get_user_activity(db: AsyncSession, user_id: str, days: int = 30) -> List[dict]:
    """
    Get user activity over time
    
    TODO: Implement actual activity tracking
    """
    # Mock implementation
    import random
    from datetime import timedelta
    
    activities = []
    base_date = datetime.utcnow() - timedelta(days=days)
    
    for i in range(days):
        date = base_date + timedelta(days=i)
        activities.append({
            "date": date.strftime("%Y-%m-%d"),
            "characters_created": random.randint(0, 2),
            "messages_sent": random.randint(0, 20),
            "chats_started": random.randint(0, 3)
        })
    
    return activities


# User routes
@router.get("/profile")
async def get_profile(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get current user's profile
    """
    try:
        profile = await get_user_profile(db, current_user["id"])
        return profile
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get profile: {str(e)}"
        )


@router.put("/profile")
async def update_profile(
    profile_data: UserProfileUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Update current user's profile
    """
    try:
        updated_profile = await update_user_profile(db, current_user["id"], profile_data)
        return updated_profile
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to update profile: {str(e)}"
        )


@router.post("/avatar")
async def upload_avatar(
    avatar: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Upload user avatar
    """
    try:
        # TODO: Validate file type and size
        # TODO: Upload to MinIO
        # TODO: Update user profile with avatar URL
        
        # Mock implementation
        return {
            "message": "Avatar uploaded successfully",
            "avatar_url": f"https://example.com/avatars/{current_user['id']}.jpg"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to upload avatar: {str(e)}"
        )


@router.get("/preferences", response_model=UserPreferences)
async def get_preferences(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get user preferences
    """
    try:
        preferences = await get_user_preferences(db, current_user["id"])
        return UserPreferences(**preferences)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get preferences: {str(e)}"
        )


@router.put("/preferences", response_model=UserPreferences)
async def update_preferences(
    preferences: UserPreferences,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Update user preferences
    """
    try:
        updated_preferences = await update_user_preferences(db, current_user["id"], preferences)
        return UserPreferences(**updated_preferences)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to update preferences: {str(e)}"
        )


@router.get("/statistics", response_model=UserStatsResponse)
async def get_statistics(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get user statistics
    """
    try:
        stats = await get_user_statistics(db, current_user["id"])
        return UserStatsResponse(**stats)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.get("/activity", response_model=List[UserActivityResponse])
async def get_activity(
    days: int = 30,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get user activity over time
    """
    try:
        if days > 365:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 365 days of activity data"
            )
        
        activity = await get_user_activity(db, current_user["id"], days)
        return [UserActivityResponse(**item) for item in activity]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get activity: {str(e)}"
        )


@router.delete("/account")
async def delete_account(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Delete user account (soft delete)
    """
    try:
        # TODO: Implement account deletion with:
        # - Soft delete user account
        # - Anonymize or delete personal data
        # - Handle character ownership transfer
        # - Clean up sessions and tokens
        
        return {"message": "Account deletion initiated. This action cannot be undone."}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete account: {str(e)}"
        )


@router.post("/export-data")
async def export_user_data(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Export user data (GDPR compliance)
    """
    try:
        # TODO: Implement data export with:
        # - User profile data
        # - Character data
        # - Chat history
        # - Generated content
        # - Activity logs
        
        return {
            "message": "Data export initiated. You will receive an email when ready.",
            "estimated_time": "24-48 hours"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initiate data export: {str(e)}"
        )


@router.get("/notifications")
async def get_notifications(
    page: int = 1,
    per_page: int = 20,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get user notifications
    """
    try:
        # TODO: Implement notification system
        
        # Mock notifications
        notifications = [
            {
                "id": "notif-1",
                "type": "character_rated",
                "title": "Your character received a new rating",
                "message": "Elara the Wise received a 5-star rating from user123",
                "is_read": False,
                "created_at": datetime.utcnow()
            },
            {
                "id": "notif-2",
                "type": "new_follower",
                "title": "New follower",
                "message": "alice_creator started following you",
                "is_read": True,
                "created_at": datetime.utcnow()
            }
        ]
        
        return {
            "notifications": notifications,
            "total": len(notifications),
            "unread_count": sum(1 for n in notifications if not n["is_read"])
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get notifications: {str(e)}"
        )


@router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Mark notification as read
    """
    try:
        # TODO: Implement notification read status update
        
        return {"message": "Notification marked as read"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to mark notification as read: {str(e)}"
        )
