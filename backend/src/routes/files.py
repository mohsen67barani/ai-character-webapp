"""
File management routes for the AI Character Webapp

This module handles file uploads, document processing, and file-related operations.
"""

import os
import hashlib
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_async_session
from src.core.minio_client import FileUploadManager, MinIOManager
from src.core.redis_client import JobQueue
from src.core.config import settings
from src.routes.auth import get_current_user

router = APIRouter()


# Pydantic models
class FileResponse(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    mime_type: str
    file_url: str
    character_id: Optional[str]
    is_processed: bool
    processing_status: str  # pending, processing, completed, failed
    created_at: datetime


class DocumentProcessingStatus(BaseModel):
    document_id: str
    status: str  # pending, processing, completed, failed
    progress: int  # 0-100
    chunks_created: int
    error_message: Optional[str]
    processing_started_at: Optional[datetime]
    processing_completed_at: Optional[datetime]


# Mock functions (to be implemented)
async def save_file_metadata(
    db: AsyncSession,
    user_id: str,
    filename: str,
    original_filename: str,
    file_size: int,
    file_type: str,
    mime_type: str,
    file_url: str,
    character_id: str = None
) -> dict:
    """
    Save file metadata to database
    
    TODO: Implement actual database insertion
    """
    # Mock implementation
    return {
        "id": f"file-{datetime.utcnow().timestamp()}",
        "filename": filename,
        "original_filename": original_filename,
        "file_size": file_size,
        "file_type": file_type,
        "mime_type": mime_type,
        "file_url": file_url,
        "character_id": character_id,
        "is_processed": False,
        "processing_status": "pending",
        "created_at": datetime.utcnow()
    }


async def get_user_files(db: AsyncSession, user_id: str, character_id: str = None) -> List[dict]:
    """
    Get user's uploaded files
    
    TODO: Implement actual file query
    """
    # Mock implementation
    return [
        {
            "id": "file-1",
            "filename": "character_background.pdf",
            "original_filename": "Elara's Background Story.pdf",
            "file_size": 1024000,
            "file_type": "pdf",
            "mime_type": "application/pdf",
            "file_url": "https://example.com/files/character_background.pdf",
            "character_id": "char-1",
            "is_processed": True,
            "processing_status": "completed",
            "created_at": datetime.utcnow()
        }
    ]


def validate_file(file: UploadFile) -> tuple[bool, str]:
    """
    Validate uploaded file
    
    Args:
        file: Uploaded file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check file size
    if file.size > settings.max_file_size_bytes:
        return False, f"File size exceeds maximum limit of {settings.MAX_FILE_SIZE_MB}MB"
    
    # Check file type
    file_extension = file.filename.split('.')[-1].lower() if '.' in file.filename else ''
    if file_extension not in settings.ALLOWED_FILE_TYPES:
        return False, f"File type '{file_extension}' not allowed. Allowed types: {', '.join(settings.ALLOWED_FILE_TYPES)}"
    
    # Check filename
    if not file.filename or len(file.filename) > 255:
        return False, "Invalid filename"
    
    return True, ""


def get_file_hash(file_content: bytes) -> str:
    """
    Generate SHA-256 hash of file content
    """
    return hashlib.sha256(file_content).hexdigest()


async def process_document_for_rag(file_id: str, character_id: str, file_content: bytes, filename: str):
    """
    Process document for RAG (asynchronously)
    
    TODO: Implement actual document processing with:
    - Text extraction
    - Chunking
    - Embedding generation
    - Vector database insertion
    """
    # Add to processing queue
    job_data = {
        "id": f"doc-proc-{file_id}",
        "type": "document_processing",
        "file_id": file_id,
        "character_id": character_id,
        "filename": filename,
        "created_at": datetime.utcnow()
    }
    
    await JobQueue.enqueue_job(
        queue_name=JobQueue.DOCUMENT_PROCESSING_QUEUE,
        job_data=job_data,
        priority=1
    )


# File routes
@router.post("/upload", response_model=FileResponse)
async def upload_file(
    file: UploadFile = File(...),
    character_id: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Upload a file (document, image, etc.)
    """
    try:
        # Validate file
        is_valid, error_message = validate_file(file)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # Read file content
        file_content = await file.read()
        file_hash = get_file_hash(file_content)
        
        # Determine file type and upload path
        file_extension = file.filename.split('.')[-1].lower()
        file_type = file_extension
        
        # Upload to MinIO
        if character_id:
            # Upload as character document
            object_name = await FileUploadManager.upload_document(
                character_id=character_id,
                document_id=file_hash,
                file_data=file_content,
                filename=file.filename,
                content_type=file.content_type
            )
        else:
            # Upload as general file
            object_name = f"uploads/{current_user['id']}/{file_hash}.{file_extension}"
            success = await MinIOManager.upload_file(
                file_data=file_content,
                object_name=object_name,
                content_type=file.content_type,
                metadata={
                    "user_id": current_user["id"],
                    "original_filename": file.filename,
                    "file_hash": file_hash
                }
            )
            
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to upload file to storage"
                )
        
        # Generate file URL
        file_url = await MinIOManager.generate_presigned_url(object_name)
        
        # Save metadata to database
        file_metadata = await save_file_metadata(
            db=db,
            user_id=current_user["id"],
            filename=object_name,
            original_filename=file.filename,
            file_size=len(file_content),
            file_type=file_type,
            mime_type=file.content_type,
            file_url=file_url,
            character_id=character_id
        )
        
        # Process document for RAG if it's a text document and associated with a character
        if character_id and file_type in ['pdf', 'txt', 'docx']:
            await process_document_for_rag(
                file_id=file_metadata["id"],
                character_id=character_id,
                file_content=file_content,
                filename=file.filename
            )
        
        return FileResponse(**file_metadata)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload file: {str(e)}"
        )


@router.get("/", response_model=List[FileResponse])
async def get_files(
    character_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get user's uploaded files
    """
    try:
        files = await get_user_files(db, current_user["id"], character_id)
        return [FileResponse(**file) for file in files]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get files: {str(e)}"
        )


@router.get("/{file_id}", response_model=FileResponse)
async def get_file(
    file_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get file by ID
    """
    try:
        # TODO: Implement actual file query with permission check
        
        # Mock implementation
        file_data = {
            "id": file_id,
            "filename": "character_background.pdf",
            "original_filename": "Elara's Background Story.pdf",
            "file_size": 1024000,
            "file_type": "pdf",
            "mime_type": "application/pdf",
            "file_url": "https://example.com/files/character_background.pdf",
            "character_id": "char-1",
            "is_processed": True,
            "processing_status": "completed",
            "created_at": datetime.utcnow()
        }
        
        return FileResponse(**file_data)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get file: {str(e)}"
        )


@router.delete("/{file_id}")
async def delete_file(
    file_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Delete a file
    """
    try:
        # TODO: Implement actual file deletion with:
        # - Permission check
        # - MinIO file deletion
        # - Database record deletion
        # - Vector database cleanup (if document)
        
        return {"message": "File deleted successfully"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to delete file: {str(e)}"
        )


@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Download a file
    """
    try:
        # TODO: Implement actual file download with:
        # - Permission check
        # - Generate presigned download URL
        # - Track download statistics
        
        # Mock implementation
        download_url = f"https://example.com/download/{file_id}"
        
        return {
            "download_url": download_url,
            "expires_in": 3600  # 1 hour
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate download link: {str(e)}"
        )


@router.get("/{file_id}/processing-status", response_model=DocumentProcessingStatus)
async def get_processing_status(
    file_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get document processing status
    """
    try:
        # TODO: Implement actual processing status query
        
        # Mock implementation
        status_data = {
            "document_id": file_id,
            "status": "completed",
            "progress": 100,
            "chunks_created": 25,
            "error_message": None,
            "processing_started_at": datetime.utcnow(),
            "processing_completed_at": datetime.utcnow()
        }
        
        return DocumentProcessingStatus(**status_data)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get processing status: {str(e)}"
        )


@router.post("/{file_id}/reprocess")
async def reprocess_document(
    file_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Reprocess a document for RAG
    """
    try:
        # TODO: Implement document reprocessing with:
        # - Permission check
        # - Clear existing embeddings
        # - Re-queue for processing
        
        return {"message": "Document reprocessing initiated"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to reprocess document: {str(e)}"
        )


@router.get("/statistics/usage")
async def get_file_usage_statistics(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get file usage statistics for the user
    """
    try:
        # TODO: Implement actual statistics calculation
        
        # Mock statistics
        stats = {
            "total_files": 15,
            "total_size_bytes": 52428800,  # 50MB
            "total_size_mb": 50.0,
            "files_by_type": {
                "pdf": 8,
                "txt": 4,
                "docx": 2,
                "png": 1
            },
            "processed_documents": 12,
            "pending_processing": 1,
            "failed_processing": 0,
            "storage_limit_mb": 1000,
            "storage_used_percentage": 5.0
        }
        
        return stats
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get file statistics: {str(e)}"
        )
