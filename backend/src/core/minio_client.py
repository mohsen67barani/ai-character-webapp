"""
MinIO client for object storage

This module provides MinIO connectivity for:
- User uploaded files (avatars, documents)
- Generated images from AI characters
- Static assets and media files
"""

import os
import asyncio
from typing import Optional, BinaryIO, Dict, Any
from datetime import datetime, timedelta
import minio
from minio import Minio
from minio.error import S3Error

from src.core.config import settings

# Global MinIO client
minio_client: Optional[Minio] = None


async def init_minio():
    """
    Initialize MinIO client and create buckets
    """
    global minio_client
    
    minio_client = Minio(
        settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_USE_SSL
    )
    
    # Create bucket if it doesn't exist
    try:
        if not minio_client.bucket_exists(settings.MINIO_BUCKET_NAME):
            minio_client.make_bucket(settings.MINIO_BUCKET_NAME)
            print(f"✅ Created MinIO bucket: {settings.MINIO_BUCKET_NAME}")
        
        # Set bucket policy for public read access to certain paths
        await _set_bucket_policy()
        
    except S3Error as e:
        print(f"❌ MinIO initialization error: {e}")
        raise


async def _set_bucket_policy():
    """
    Set bucket policy for public access to certain paths
    """
    # TODO: Implement bucket policy for public access to avatars and generated images
    # This would allow direct access to public images without authentication
    pass


def get_minio() -> Minio:
    """
    Get MinIO client instance
    """
    if not minio_client:
        raise RuntimeError("MinIO not initialized")
    return minio_client


class MinIOManager:
    """
    MinIO manager for file operations
    """
    
    # File type categories
    AVATARS_PREFIX = "avatars/"
    DOCUMENTS_PREFIX = "documents/"
    GENERATED_IMAGES_PREFIX = "generated/"
    TEMP_PREFIX = "temp/"
    
    @staticmethod
    async def upload_file(
        file_data: BinaryIO,
        object_name: str,
        content_type: str = "application/octet-stream",
        metadata: Optional[Dict[str, str]] = None
    ) -> bool:
        """
        Upload file to MinIO
        
        Args:
            file_data: File data stream
            object_name: Object name in bucket
            content_type: MIME type of the file
            metadata: Additional metadata
            
        Returns:
            True if successful
        """
        try:
            client = get_minio()
            
            # Get file size
            file_data.seek(0, 2)  # Seek to end
            file_size = file_data.tell()
            file_data.seek(0)  # Reset to beginning
            
            # Upload file
            result = client.put_object(
                bucket_name=settings.MINIO_BUCKET_NAME,
                object_name=object_name,
                data=file_data,
                length=file_size,
                content_type=content_type,
                metadata=metadata or {}
            )
            
            return True
        
        except S3Error as e:
            print(f"MinIO upload error: {e}")
            return False
    
    @staticmethod
    async def download_file(object_name: str) -> Optional[bytes]:
        """
        Download file from MinIO
        
        Args:
            object_name: Object name in bucket
            
        Returns:
            File data or None if not found
        """
        try:
            client = get_minio()
            
            response = client.get_object(
                bucket_name=settings.MINIO_BUCKET_NAME,
                object_name=object_name
            )
            
            data = response.read()
            response.close()
            response.release_conn()
            
            return data
        
        except S3Error as e:
            print(f"MinIO download error: {e}")
            return None
    
    @staticmethod
    async def delete_file(object_name: str) -> bool:
        """
        Delete file from MinIO
        
        Args:
            object_name: Object name in bucket
            
        Returns:
            True if successful
        """
        try:
            client = get_minio()
            
            client.remove_object(
                bucket_name=settings.MINIO_BUCKET_NAME,
                object_name=object_name
            )
            
            return True
        
        except S3Error as e:
            print(f"MinIO delete error: {e}")
            return False
    
    @staticmethod
    async def file_exists(object_name: str) -> bool:
        """
        Check if file exists in MinIO
        
        Args:
            object_name: Object name in bucket
            
        Returns:
            True if file exists
        """
        try:
            client = get_minio()
            
            client.stat_object(
                bucket_name=settings.MINIO_BUCKET_NAME,
                object_name=object_name
            )
            
            return True
        
        except S3Error:
            return False
    
    @staticmethod
    async def get_file_info(object_name: str) -> Optional[Dict[str, Any]]:
        """
        Get file information
        
        Args:
            object_name: Object name in bucket
            
        Returns:
            File information or None if not found
        """
        try:
            client = get_minio()
            
            stat = client.stat_object(
                bucket_name=settings.MINIO_BUCKET_NAME,
                object_name=object_name
            )
            
            return {
                "object_name": stat.object_name,
                "size": stat.size,
                "etag": stat.etag,
                "content_type": stat.content_type,
                "last_modified": stat.last_modified,
                "metadata": stat.metadata
            }
        
        except S3Error as e:
            print(f"MinIO stat error: {e}")
            return None
    
    @staticmethod
    async def generate_presigned_url(
        object_name: str,
        expires: timedelta = timedelta(hours=1),
        method: str = "GET"
    ) -> Optional[str]:
        """
        Generate presigned URL for file access
        
        Args:
            object_name: Object name in bucket
            expires: URL expiration time
            method: HTTP method (GET, PUT, etc.)
            
        Returns:
            Presigned URL or None if error
        """
        try:
            client = get_minio()
            
            url = client.presigned_url(
                method=method,
                bucket_name=settings.MINIO_BUCKET_NAME,
                object_name=object_name,
                expires=expires
            )
            
            return url
        
        except S3Error as e:
            print(f"MinIO presigned URL error: {e}")
            return None
    
    @staticmethod
    async def list_files(prefix: str = "", max_keys: int = 1000) -> list:
        """
        List files in bucket
        
        Args:
            prefix: Object name prefix filter
            max_keys: Maximum number of keys to return
            
        Returns:
            List of file information
        """
        try:
            client = get_minio()
            
            objects = client.list_objects(
                bucket_name=settings.MINIO_BUCKET_NAME,
                prefix=prefix,
                recursive=True
            )
            
            files = []
            count = 0
            for obj in objects:
                if count >= max_keys:
                    break
                
                files.append({
                    "object_name": obj.object_name,
                    "size": obj.size,
                    "etag": obj.etag,
                    "last_modified": obj.last_modified,
                    "is_dir": obj.is_dir
                })
                count += 1
            
            return files
        
        except S3Error as e:
            print(f"MinIO list error: {e}")
            return []


class FileUploadManager:
    """
    Specialized manager for different file types
    """
    
    @staticmethod
    async def upload_avatar(
        user_id: str,
        file_data: BinaryIO,
        file_extension: str,
        content_type: str
    ) -> Optional[str]:
        """
        Upload user avatar
        
        Args:
            user_id: User ID
            file_data: File data stream
            file_extension: File extension
            content_type: MIME type
            
        Returns:
            Object name if successful, None otherwise
        """
        object_name = f"{MinIOManager.AVATARS_PREFIX}{user_id}.{file_extension}"
        
        metadata = {
            "user_id": user_id,
            "file_type": "avatar",
            "uploaded_at": datetime.utcnow().isoformat()
        }
        
        success = await MinIOManager.upload_file(
            file_data=file_data,
            object_name=object_name,
            content_type=content_type,
            metadata=metadata
        )
        
        return object_name if success else None
    
    @staticmethod
    async def upload_document(
        character_id: str,
        document_id: str,
        file_data: BinaryIO,
        filename: str,
        content_type: str
    ) -> Optional[str]:
        """
        Upload character document
        
        Args:
            character_id: Character ID
            document_id: Document ID
            file_data: File data stream
            filename: Original filename
            content_type: MIME type
            
        Returns:
            Object name if successful, None otherwise
        """
        # Use document_id as filename to avoid conflicts
        file_extension = filename.split('.')[-1] if '.' in filename else 'txt'
        object_name = f"{MinIOManager.DOCUMENTS_PREFIX}{character_id}/{document_id}.{file_extension}"
        
        metadata = {
            "character_id": character_id,
            "document_id": document_id,
            "original_filename": filename,
            "file_type": "document",
            "uploaded_at": datetime.utcnow().isoformat()
        }
        
        success = await MinIOManager.upload_file(
            file_data=file_data,
            object_name=object_name,
            content_type=content_type,
            metadata=metadata
        )
        
        return object_name if success else None
    
    @staticmethod
    async def upload_generated_image(
        character_id: str,
        image_id: str,
        file_data: BinaryIO,
        content_type: str = "image/png"
    ) -> Optional[str]:
        """
        Upload generated image
        
        Args:
            character_id: Character ID
            image_id: Image ID
            file_data: Image data stream
            content_type: MIME type
            
        Returns:
            Object name if successful, None otherwise
        """
        object_name = f"{MinIOManager.GENERATED_IMAGES_PREFIX}{character_id}/{image_id}.png"
        
        metadata = {
            "character_id": character_id,
            "image_id": image_id,
            "file_type": "generated_image",
            "generated_at": datetime.utcnow().isoformat()
        }
        
        success = await MinIOManager.upload_file(
            file_data=file_data,
            object_name=object_name,
            content_type=content_type,
            metadata=metadata
        )
        
        return object_name if success else None


# Health check
async def health_check() -> dict:
    """
    Perform MinIO health check
    
    Returns:
        Health check results
    """
    try:
        client = get_minio()
        
        # Check if bucket exists
        bucket_exists = client.bucket_exists(settings.MINIO_BUCKET_NAME)
        
        if bucket_exists:
            # Try to list objects (limited)
            objects = list(client.list_objects(
                bucket_name=settings.MINIO_BUCKET_NAME,
                recursive=False
            ))
            
            return {
                "status": "healthy",
                "connection": "ok",
                "bucket": settings.MINIO_BUCKET_NAME,
                "bucket_exists": True,
                "object_count": len(objects)
            }
        else:
            return {
                "status": "unhealthy",
                "connection": "ok",
                "bucket": settings.MINIO_BUCKET_NAME,
                "bucket_exists": False,
                "error": "Bucket does not exist"
            }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "connection": "failed",
            "error": str(e)
        }
