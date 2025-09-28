"""
Character management routes for the AI Character Webapp

This module handles character CRUD operations, discovery, and management.
"""

from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_async_session
from src.routes.auth import get_current_user

router = APIRouter()


# Pydantic models
class CharacterCreate(BaseModel):
    name: str
    description: str
    system_prompt: str
    personality: Optional[str] = None
    expertise: Optional[str] = None
    avatar: Optional[str] = None
    custom_avatar_url: Optional[str] = None
    category_id: str
    tags: List[str] = []
    is_public: bool = True
    allow_rating: bool = True
    allow_forking: bool = True


class CharacterUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    personality: Optional[str] = None
    expertise: Optional[str] = None
    avatar: Optional[str] = None
    custom_avatar_url: Optional[str] = None
    category_id: Optional[str] = None
    tags: Optional[List[str]] = None
    is_public: Optional[bool] = None
    allow_rating: Optional[bool] = None
    allow_forking: Optional[bool] = None


class CharacterResponse(BaseModel):
    id: str
    name: str
    description: str
    system_prompt: str
    personality: Optional[str]
    expertise: Optional[str]
    avatar: Optional[str]
    custom_avatar_url: Optional[str]
    category_id: str
    category_name: str
    creator_id: str
    creator_username: str
    tags: List[str]
    is_public: bool
    allow_rating: bool
    allow_forking: bool
    chat_count: int
    favorite_count: int
    rating_average: float
    rating_count: int
    version: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CharacterListResponse(BaseModel):
    id: str
    name: str
    description: str
    avatar: Optional[str]
    category_name: str
    creator_username: str
    tags: List[str]
    chat_count: int
    favorite_count: int
    rating_average: float
    is_public: bool
    created_at: datetime


class CharacterSearchResponse(BaseModel):
    characters: List[CharacterListResponse]
    total: int
    page: int
    per_page: int
    has_next: bool
    has_prev: bool


class CategoryResponse(BaseModel):
    id: str
    name: str
    description: str
    icon: str
    color: str
    character_count: int


class CharacterRating(BaseModel):
    rating: int  # 1-5
    review: Optional[str] = None


# Mock data and functions (to be implemented)
async def get_character_by_id(db: AsyncSession, character_id: str, user_id: str = None) -> Optional[dict]:
    """
    Get character by ID with permission checks
    
    TODO: Implement actual database query with:
    - Character lookup
    - Permission checks (public/private)
    - Creator information
    - Category information
    - Tags
    - Statistics
    """
    # Mock implementation
    return {
        "id": character_id,
        "name": "Elara the Wise",
        "description": "Ancient mage with vast knowledge of mystical arts",
        "system_prompt": "You are Elara, an ancient and wise mage...",
        "personality": "Wise, patient, mysterious",
        "expertise": "Magic, Spellcrafting, Ancient History",
        "avatar": "🧙‍♀️",
        "custom_avatar_url": None,
        "category_id": "cat-1",
        "category_name": "Roleplay",
        "creator_id": "user-1",
        "creator_username": "alice_creator",
        "tags": ["Magic", "Fantasy", "Wisdom"],
        "is_public": True,
        "allow_rating": True,
        "allow_forking": True,
        "chat_count": 1240,
        "favorite_count": 89,
        "rating_average": 4.8,
        "rating_count": 89,
        "version": 1,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


async def create_character(db: AsyncSession, character_data: CharacterCreate, creator_id: str) -> dict:
    """
    Create a new character
    
    TODO: Implement actual character creation with:
    - Database insertion
    - Tag creation/association
    - Validation
    - Permission checks
    """
    # Mock implementation
    return {
        "id": "new-char-id",
        "name": character_data.name,
        "description": character_data.description,
        "system_prompt": character_data.system_prompt,
        "personality": character_data.personality,
        "expertise": character_data.expertise,
        "avatar": character_data.avatar,
        "custom_avatar_url": character_data.custom_avatar_url,
        "category_id": character_data.category_id,
        "category_name": "Assistant",
        "creator_id": creator_id,
        "creator_username": "current_user",
        "tags": character_data.tags,
        "is_public": character_data.is_public,
        "allow_rating": character_data.allow_rating,
        "allow_forking": character_data.allow_forking,
        "chat_count": 0,
        "favorite_count": 0,
        "rating_average": 0.0,
        "rating_count": 0,
        "version": 1,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


async def search_characters(
    db: AsyncSession,
    query: str = None,
    category_id: str = None,
    tags: List[str] = None,
    creator_id: str = None,
    is_public: bool = None,
    sort_by: str = "popular",
    page: int = 1,
    per_page: int = 20
) -> dict:
    """
    Search and filter characters
    
    TODO: Implement actual search with:
    - Full-text search
    - Category filtering
    - Tag filtering
    - Sorting options
    - Pagination
    """
    # Mock implementation
    mock_characters = [
        {
            "id": "char-1",
            "name": "Elara the Wise",
            "description": "Ancient mage with vast knowledge of mystical arts",
            "avatar": "🧙‍♀️",
            "category_name": "Roleplay",
            "creator_username": "alice_creator",
            "tags": ["Magic", "Fantasy", "Wisdom"],
            "chat_count": 1240,
            "favorite_count": 89,
            "rating_average": 4.8,
            "is_public": True,
            "created_at": datetime.utcnow()
        },
        {
            "id": "char-2",
            "name": "Tech Guru Alex",
            "description": "AI assistant specialized in programming and technology",
            "avatar": "🤖",
            "category_name": "Assistant",
            "creator_username": "alice_creator",
            "tags": ["Programming", "Technology", "AI"],
            "chat_count": 2156,
            "favorite_count": 156,
            "rating_average": 4.9,
            "is_public": True,
            "created_at": datetime.utcnow()
        }
    ]
    
    return {
        "characters": mock_characters,
        "total": len(mock_characters),
        "page": page,
        "per_page": per_page,
        "has_next": False,
        "has_prev": False
    }


async def get_categories(db: AsyncSession) -> List[dict]:
    """
    Get all character categories
    
    TODO: Implement actual category query with character counts
    """
    # Mock implementation
    return [
        {
            "id": "cat-1",
            "name": "Assistant",
            "description": "Helpful AI assistants for various tasks",
            "icon": "🤖",
            "color": "#3B82F6",
            "character_count": 45
        },
        {
            "id": "cat-2",
            "name": "Creative",
            "description": "Artists, writers, and creative companions",
            "icon": "🎨",
            "color": "#8B5CF6",
            "character_count": 32
        },
        {
            "id": "cat-3",
            "name": "Educational",
            "description": "Teachers, tutors, and learning companions",
            "icon": "📚",
            "color": "#10B981",
            "character_count": 28
        }
    ]


# Character routes
@router.get("/", response_model=CharacterSearchResponse)
async def get_characters(
    query: Optional[str] = Query(None, description="Search query"),
    category_id: Optional[str] = Query(None, description="Category filter"),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    creator_id: Optional[str] = Query(None, description="Creator filter"),
    sort_by: str = Query("popular", description="Sort by: popular, newest, rating, name"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Search and list characters with filtering and pagination
    """
    try:
        tag_list = tags.split(",") if tags else None
        
        result = await search_characters(
            db=db,
            query=query,
            category_id=category_id,
            tags=tag_list,
            creator_id=creator_id,
            is_public=True,  # Only show public characters in general search
            sort_by=sort_by,
            page=page,
            per_page=per_page
        )
        
        return CharacterSearchResponse(**result)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search characters: {str(e)}"
        )


@router.get("/categories", response_model=List[CategoryResponse])
async def get_character_categories(
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get all character categories
    """
    try:
        categories = await get_categories(db)
        return [CategoryResponse(**cat) for cat in categories]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get categories: {str(e)}"
        )


@router.post("/", response_model=CharacterResponse)
async def create_new_character(
    character_data: CharacterCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Create a new character
    """
    try:
        # TODO: Validate character limits per user
        # TODO: Validate category exists
        # TODO: Process and validate system prompt
        
        character = await create_character(db, character_data, current_user["id"])
        return CharacterResponse(**character)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create character: {str(e)}"
        )


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(
    character_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get character by ID
    """
    try:
        character = await get_character_by_id(db, character_id, current_user["id"])
        
        if not character:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Character not found"
            )
        
        return CharacterResponse(**character)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get character: {str(e)}"
        )


@router.put("/{character_id}", response_model=CharacterResponse)
async def update_character(
    character_id: str,
    character_data: CharacterUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Update character (only by creator)
    """
    try:
        # TODO: Check if user is the creator
        # TODO: Implement character update logic
        # TODO: Handle version management
        
        # Mock implementation
        character = await get_character_by_id(db, character_id, current_user["id"])
        if not character:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Character not found"
            )
        
        # Update fields
        for field, value in character_data.dict(exclude_unset=True).items():
            character[field] = value
        
        character["updated_at"] = datetime.utcnow()
        character["version"] += 1
        
        return CharacterResponse(**character)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update character: {str(e)}"
        )


@router.delete("/{character_id}")
async def delete_character(
    character_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Delete character (only by creator)
    """
    try:
        # TODO: Check if user is the creator
        # TODO: Implement soft delete (set is_active = False)
        # TODO: Clean up associated data (chats, documents, etc.)
        
        character = await get_character_by_id(db, character_id, current_user["id"])
        if not character:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Character not found"
            )
        
        return {"message": "Character deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete character: {str(e)}"
        )


@router.post("/{character_id}/favorite")
async def add_to_favorites(
    character_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Add character to user's favorites
    """
    try:
        # TODO: Check if character exists and is public
        # TODO: Add to user_favorites table
        # TODO: Update character favorite_count
        
        return {"message": "Character added to favorites"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to add to favorites: {str(e)}"
        )


@router.delete("/{character_id}/favorite")
async def remove_from_favorites(
    character_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Remove character from user's favorites
    """
    try:
        # TODO: Remove from user_favorites table
        # TODO: Update character favorite_count
        
        return {"message": "Character removed from favorites"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to remove from favorites: {str(e)}"
        )


@router.post("/{character_id}/rate")
async def rate_character(
    character_id: str,
    rating_data: CharacterRating,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Rate a character
    """
    try:
        # TODO: Check if character exists and allows rating
        # TODO: Validate rating value (1-5)
        # TODO: Insert/update character_ratings table
        # TODO: Update character rating statistics
        
        return {"message": "Character rated successfully"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to rate character: {str(e)}"
        )


@router.get("/{character_id}/fork", response_model=CharacterResponse)
async def fork_character(
    character_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Fork (copy) a character
    """
    try:
        # TODO: Check if character exists and allows forking
        # TODO: Create new character based on original
        # TODO: Set current user as creator
        # TODO: Copy documents and knowledge base
        
        original_character = await get_character_by_id(db, character_id)
        if not original_character:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Character not found"
            )
        
        # Mock fork creation
        forked_character = original_character.copy()
        forked_character["id"] = "forked-char-id"
        forked_character["name"] = f"{original_character['name']} (Fork)"
        forked_character["creator_id"] = current_user["id"]
        forked_character["creator_username"] = current_user["username"]
        forked_character["created_at"] = datetime.utcnow()
        forked_character["updated_at"] = datetime.utcnow()
        forked_character["version"] = 1
        forked_character["chat_count"] = 0
        forked_character["favorite_count"] = 0
        forked_character["rating_average"] = 0.0
        forked_character["rating_count"] = 0
        
        return CharacterResponse(**forked_character)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fork character: {str(e)}"
        )
