"""
Vector Database client for RAG functionality

This module provides Milvus connectivity for:
- Document embeddings storage and retrieval
- Semantic search for character knowledge bases
- Vector similarity operations
"""

import asyncio
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from pymilvus import (
    connections, 
    Collection, 
    CollectionSchema, 
    FieldSchema, 
    DataType,
    utility
)

from src.core.config import settings

# Global collections
character_documents_collection: Optional[Collection] = None


async def init_vector_db():
    """
    Initialize Milvus connection and create collections
    """
    global character_documents_collection
    
    # Connect to Milvus
    connections.connect(
        alias="default",
        host=settings.VECTOR_DB_HOST,
        port=settings.VECTOR_DB_PORT
    )
    
    # Create character documents collection
    character_documents_collection = await _create_character_documents_collection()
    
    print("✅ Vector database initialized")


async def close_vector_db():
    """
    Close vector database connections
    """
    try:
        connections.disconnect("default")
        print("✅ Vector database connection closed")
    except Exception as e:
        print(f"❌ Error closing vector database: {e}")


async def _create_character_documents_collection() -> Collection:
    """
    Create character documents collection if it doesn't exist
    
    Returns:
        Collection instance
    """
    collection_name = "character_documents"
    
    # Check if collection exists
    if utility.has_collection(collection_name):
        collection = Collection(collection_name)
        collection.load()
        return collection
    
    # Define schema
    fields = [
        FieldSchema(
            name="id",
            dtype=DataType.VARCHAR,
            max_length=36,
            is_primary=True,
            description="UUID of the document chunk"
        ),
        FieldSchema(
            name="character_id",
            dtype=DataType.VARCHAR,
            max_length=36,
            description="UUID of the character"
        ),
        FieldSchema(
            name="document_id",
            dtype=DataType.VARCHAR,
            max_length=36,
            description="UUID of the source document"
        ),
        FieldSchema(
            name="chunk_index",
            dtype=DataType.INT64,
            description="Index of this chunk within the document"
        ),
        FieldSchema(
            name="content",
            dtype=DataType.VARCHAR,
            max_length=2000,
            description="Text content of the chunk"
        ),
        FieldSchema(
            name="content_hash",
            dtype=DataType.VARCHAR,
            max_length=64,
            description="SHA-256 hash of the content"
        ),
        FieldSchema(
            name="embedding",
            dtype=DataType.FLOAT_VECTOR,
            dim=384,  # sentence-transformers/all-MiniLM-L6-v2 dimension
            description="Vector embedding of the content"
        ),
        FieldSchema(
            name="created_at",
            dtype=DataType.INT64,
            description="Unix timestamp of creation"
        )
    ]
    
    schema = CollectionSchema(
        fields=fields,
        description="Character document embeddings for RAG"
    )
    
    # Create collection
    collection = Collection(
        name=collection_name,
        schema=schema,
        using="default"
    )
    
    # Create index for vector field
    index_params = {
        "metric_type": "COSINE",
        "index_type": "IVF_FLAT",
        "params": {"nlist": 1024}
    }
    
    collection.create_index(
        field_name="embedding",
        index_params=index_params
    )
    
    # Load collection
    collection.load()
    
    return collection


class VectorDBManager:
    """
    Vector database manager for document operations
    """
    
    @staticmethod
    async def insert_document_chunks(
        character_id: str,
        document_id: str,
        chunks: List[Dict[str, Any]]
    ) -> bool:
        """
        Insert document chunks into vector database
        
        Args:
            character_id: Character ID
            document_id: Document ID
            chunks: List of chunk data with embeddings
            
        Returns:
            True if successful
        """
        try:
            collection = character_documents_collection
            if not collection:
                raise RuntimeError("Vector database not initialized")
            
            # Prepare data for insertion
            ids = []
            character_ids = []
            document_ids = []
            chunk_indices = []
            contents = []
            content_hashes = []
            embeddings = []
            created_ats = []
            
            for i, chunk in enumerate(chunks):
                ids.append(chunk["id"])
                character_ids.append(character_id)
                document_ids.append(document_id)
                chunk_indices.append(i)
                contents.append(chunk["content"])
                content_hashes.append(chunk["content_hash"])
                embeddings.append(chunk["embedding"])
                created_ats.append(chunk["created_at"])
            
            # Insert data
            data = [
                ids,
                character_ids,
                document_ids,
                chunk_indices,
                contents,
                content_hashes,
                embeddings,
                created_ats
            ]
            
            collection.insert(data)
            collection.flush()
            
            return True
        
        except Exception as e:
            print(f"Vector DB insert error: {e}")
            return False
    
    @staticmethod
    async def search_character_knowledge(
        character_id: str,
        query_embedding: List[float],
        top_k: int = 5,
        score_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        Search character's knowledge base
        
        Args:
            character_id: Character ID
            query_embedding: Query vector embedding
            top_k: Number of results to return
            score_threshold: Minimum similarity score
            
        Returns:
            List of relevant document chunks
        """
        try:
            collection = character_documents_collection
            if not collection:
                raise RuntimeError("Vector database not initialized")
            
            # Search parameters
            search_params = {
                "metric_type": "COSINE",
                "params": {"nprobe": 10}
            }
            
            # Perform search with character filter
            results = collection.search(
                data=[query_embedding],
                anns_field="embedding",
                param=search_params,
                limit=top_k,
                expr=f"character_id == '{character_id}'",
                output_fields=["content", "document_id", "chunk_index", "content_hash"]
            )
            
            # Process results
            relevant_chunks = []
            for hits in results:
                for hit in hits:
                    if hit.score >= score_threshold:
                        relevant_chunks.append({
                            "id": hit.id,
                            "content": hit.entity.get("content"),
                            "document_id": hit.entity.get("document_id"),
                            "chunk_index": hit.entity.get("chunk_index"),
                            "similarity_score": hit.score,
                            "content_hash": hit.entity.get("content_hash")
                        })
            
            return relevant_chunks
        
        except Exception as e:
            print(f"Vector DB search error: {e}")
            return []
    
    @staticmethod
    async def delete_character_documents(character_id: str) -> bool:
        """
        Delete all documents for a character
        
        Args:
            character_id: Character ID
            
        Returns:
            True if successful
        """
        try:
            collection = character_documents_collection
            if not collection:
                raise RuntimeError("Vector database not initialized")
            
            # Delete by character_id
            expr = f"character_id == '{character_id}'"
            collection.delete(expr)
            collection.flush()
            
            return True
        
        except Exception as e:
            print(f"Vector DB delete error: {e}")
            return False
    
    @staticmethod
    async def delete_document(document_id: str) -> bool:
        """
        Delete specific document chunks
        
        Args:
            document_id: Document ID
            
        Returns:
            True if successful
        """
        try:
            collection = character_documents_collection
            if not collection:
                raise RuntimeError("Vector database not initialized")
            
            # Delete by document_id
            expr = f"document_id == '{document_id}'"
            collection.delete(expr)
            collection.flush()
            
            return True
        
        except Exception as e:
            print(f"Vector DB delete document error: {e}")
            return False
    
    @staticmethod
    async def get_character_document_count(character_id: str) -> int:
        """
        Get number of document chunks for a character
        
        Args:
            character_id: Character ID
            
        Returns:
            Number of chunks
        """
        try:
            collection = character_documents_collection
            if not collection:
                raise RuntimeError("Vector database not initialized")
            
            # Query count
            expr = f"character_id == '{character_id}'"
            result = collection.query(
                expr=expr,
                output_fields=["id"],
                limit=16384  # Max limit for counting
            )
            
            return len(result)
        
        except Exception as e:
            print(f"Vector DB count error: {e}")
            return 0
    
    @staticmethod
    async def check_document_exists(document_id: str) -> bool:
        """
        Check if document exists in vector database
        
        Args:
            document_id: Document ID
            
        Returns:
            True if document exists
        """
        try:
            collection = character_documents_collection
            if not collection:
                raise RuntimeError("Vector database not initialized")
            
            expr = f"document_id == '{document_id}'"
            result = collection.query(
                expr=expr,
                output_fields=["id"],
                limit=1
            )
            
            return len(result) > 0
        
        except Exception as e:
            print(f"Vector DB exists check error: {e}")
            return False


class EmbeddingManager:
    """
    Embedding generation and management
    """
    
    @staticmethod
    async def generate_embeddings(texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for text chunks
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        try:
            # TODO: Implement actual embedding generation
            # This would use sentence-transformers or call an embedding service
            
            # Mock implementation - replace with actual embedding model
            embeddings = []
            for text in texts:
                # Generate random embedding for demonstration
                # In production, use: model.encode([text])[0].tolist()
                embedding = np.random.rand(384).tolist()
                embeddings.append(embedding)
            
            return embeddings
        
        except Exception as e:
            print(f"Embedding generation error: {e}")
            return []
    
    @staticmethod
    async def generate_query_embedding(query: str) -> List[float]:
        """
        Generate embedding for search query
        
        Args:
            query: Search query text
            
        Returns:
            Query embedding vector
        """
        try:
            # TODO: Implement actual embedding generation
            # This would use the same model as document embeddings
            
            # Mock implementation - replace with actual embedding model
            # In production, use: model.encode([query])[0].tolist()
            embedding = np.random.rand(384).tolist()
            
            return embedding
        
        except Exception as e:
            print(f"Query embedding error: {e}")
            return []


class RAGPipeline:
    """
    Complete RAG pipeline for character knowledge retrieval
    """
    
    @staticmethod
    async def process_document_for_rag(
        character_id: str,
        document_id: str,
        document_text: str
    ) -> bool:
        """
        Process document for RAG by chunking and embedding
        
        Args:
            character_id: Character ID
            document_id: Document ID
            document_text: Full document text
            
        Returns:
            True if successful
        """
        try:
            # 1. Split document into chunks
            chunks = await RAGPipeline._chunk_document(document_text)
            
            # 2. Generate embeddings for chunks
            chunk_texts = [chunk["content"] for chunk in chunks]
            embeddings = await EmbeddingManager.generate_embeddings(chunk_texts)
            
            # 3. Prepare chunks with embeddings
            processed_chunks = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                processed_chunks.append({
                    "id": f"{document_id}_{i}",
                    "content": chunk["content"],
                    "content_hash": chunk["content_hash"],
                    "embedding": embedding,
                    "created_at": int(chunk["created_at"].timestamp())
                })
            
            # 4. Insert into vector database
            success = await VectorDBManager.insert_document_chunks(
                character_id=character_id,
                document_id=document_id,
                chunks=processed_chunks
            )
            
            return success
        
        except Exception as e:
            print(f"RAG processing error: {e}")
            return False
    
    @staticmethod
    async def retrieve_context(
        character_id: str,
        query: str,
        max_context_length: int = 2000
    ) -> str:
        """
        Retrieve relevant context for a query
        
        Args:
            character_id: Character ID
            query: User query
            max_context_length: Maximum context length in characters
            
        Returns:
            Assembled context string
        """
        try:
            # 1. Generate query embedding
            query_embedding = await EmbeddingManager.generate_query_embedding(query)
            
            # 2. Search for relevant chunks
            relevant_chunks = await VectorDBManager.search_character_knowledge(
                character_id=character_id,
                query_embedding=query_embedding,
                top_k=settings.RAG_TOP_K
            )
            
            # 3. Assemble context
            context_parts = []
            current_length = 0
            
            for chunk in relevant_chunks:
                content = chunk["content"]
                if current_length + len(content) <= max_context_length:
                    context_parts.append(f"[Score: {chunk['similarity_score']:.2f}] {content}")
                    current_length += len(content)
                else:
                    break
            
            return "\n\n".join(context_parts)
        
        except Exception as e:
            print(f"Context retrieval error: {e}")
            return ""
    
    @staticmethod
    async def _chunk_document(text: str) -> List[Dict[str, Any]]:
        """
        Split document into chunks
        
        Args:
            text: Document text
            
        Returns:
            List of text chunks with metadata
        """
        import hashlib
        from datetime import datetime
        
        # Simple chunking implementation
        # TODO: Implement more sophisticated chunking with sentence boundaries
        
        chunk_size = settings.RAG_CHUNK_SIZE
        overlap = settings.RAG_CHUNK_OVERLAP
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            # Create content hash
            content_hash = hashlib.sha256(chunk_text.encode()).hexdigest()
            
            chunks.append({
                "content": chunk_text,
                "content_hash": content_hash,
                "created_at": datetime.utcnow()
            })
            
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks


# Health check
async def health_check() -> dict:
    """
    Perform vector database health check
    
    Returns:
        Health check results
    """
    try:
        # Check connection
        if not utility.has_collection("character_documents"):
            return {
                "status": "unhealthy",
                "connection": "ok",
                "error": "Character documents collection not found"
            }
        
        collection = Collection("character_documents")
        
        # Get collection statistics
        stats = collection.get_stats()
        
        return {
            "status": "healthy",
            "connection": "ok",
            "collection": "character_documents",
            "row_count": stats.row_count if hasattr(stats, 'row_count') else 0,
            "index_status": "loaded" if collection.has_index() else "not_loaded"
        }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "connection": "failed",
            "error": str(e)
        }
