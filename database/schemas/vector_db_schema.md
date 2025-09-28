# Vector Database Schema for RAG Functionality

This document outlines the vector database schema used for Retrieval-Augmented Generation (RAG) capabilities in the AI Character Webapp.

## Overview

The vector database stores document embeddings that enable characters to access their knowledge base during conversations. We use **Milvus** as the primary vector database solution.

## Collections

### 1. Character Documents Collection

**Collection Name:** `character_documents`

**Purpose:** Store document embeddings for each character's knowledge base

**Schema:**
```python
{
    "collection_name": "character_documents",
    "dimension": 384,  # Using sentence-transformers/all-MiniLM-L6-v2
    "fields": [
        {
            "name": "id",
            "type": "VARCHAR",
            "max_length": 36,
            "is_primary": True,
            "description": "UUID of the document chunk"
        },
        {
            "name": "character_id", 
            "type": "VARCHAR",
            "max_length": 36,
            "description": "UUID of the character this document belongs to"
        },
        {
            "name": "document_id",
            "type": "VARCHAR", 
            "max_length": 36,
            "description": "UUID of the source document from PostgreSQL"
        },
        {
            "name": "chunk_index",
            "type": "INT64",
            "description": "Index of this chunk within the document"
        },
        {
            "name": "content",
            "type": "VARCHAR",
            "max_length": 2000,
            "description": "Text content of the document chunk"
        },
        {
            "name": "content_hash",
            "type": "VARCHAR",
            "max_length": 64,
            "description": "SHA-256 hash of the content for deduplication"
        },
        {
            "name": "metadata",
            "type": "JSON",
            "description": "Additional metadata about the chunk"
        },
        {
            "name": "embedding",
            "type": "FLOAT_VECTOR",
            "dimension": 384,
            "description": "Vector embedding of the content"
        },
        {
            "name": "created_at",
            "type": "INT64",
            "description": "Unix timestamp of creation"
        }
    ],
    "indexes": [
        {
            "field_name": "embedding",
            "index_type": "IVF_FLAT",
            "metric_type": "COSINE",
            "params": {"nlist": 1024}
        }
    ]
}
```

### 2. Character Conversations Collection (Optional)

**Collection Name:** `character_conversations`

**Purpose:** Store conversation history embeddings for context-aware responses

**Schema:**
```python
{
    "collection_name": "character_conversations",
    "dimension": 384,
    "fields": [
        {
            "name": "id",
            "type": "VARCHAR",
            "max_length": 36,
            "is_primary": True
        },
        {
            "name": "character_id",
            "type": "VARCHAR",
            "max_length": 36
        },
        {
            "name": "session_id",
            "type": "VARCHAR",
            "max_length": 36
        },
        {
            "name": "conversation_summary",
            "type": "VARCHAR",
            "max_length": 1000,
            "description": "Summary of conversation context"
        },
        {
            "name": "embedding",
            "type": "FLOAT_VECTOR",
            "dimension": 384
        },
        {
            "name": "created_at",
            "type": "INT64"
        }
    ],
    "indexes": [
        {
            "field_name": "embedding",
            "index_type": "IVF_FLAT", 
            "metric_type": "COSINE",
            "params": {"nlist": 512}
        }
    ]
}
```

## Embedding Model

**Model:** `sentence-transformers/all-MiniLM-L6-v2`
- **Dimension:** 384
- **Max Sequence Length:** 256 tokens
- **Language:** English (primary), multilingual support
- **Performance:** Good balance of speed and quality

## Document Processing Pipeline

### 1. Document Ingestion
```python
def process_document(character_id: str, document_path: str):
    """
    Process a document for a character's knowledge base
    
    Steps:
    1. Extract text from document (PDF, TXT, DOCX)
    2. Split into chunks (max 500 tokens with 50 token overlap)
    3. Generate embeddings for each chunk
    4. Store in vector database with metadata
    """
    pass
```

### 2. Text Chunking Strategy
- **Chunk Size:** 500 tokens (approximately 375 words)
- **Overlap:** 50 tokens between chunks
- **Method:** Recursive character splitting with sentence boundary preservation
- **Metadata:** Include source file, page numbers, section headers

### 3. Embedding Generation
```python
def generate_embeddings(text_chunks: List[str]) -> List[List[float]]:
    """
    Generate embeddings for text chunks using sentence-transformers
    """
    from sentence_transformers import SentenceTransformer
    
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = model.encode(text_chunks, convert_to_tensor=False)
    return embeddings.tolist()
```

## RAG Query Process

### 1. Query Embedding
```python
def embed_query(query: str) -> List[float]:
    """Convert user query to embedding vector"""
    model = SentenceTransformer('all-MiniLM-L6-v2')
    return model.encode([query])[0].tolist()
```

### 2. Similarity Search
```python
def search_character_knowledge(character_id: str, query_embedding: List[float], top_k: int = 5):
    """
    Search character's knowledge base for relevant information
    
    Returns:
    - List of relevant document chunks
    - Similarity scores
    - Source metadata
    """
    search_params = {
        "metric_type": "COSINE",
        "params": {"nprobe": 10}
    }
    
    results = collection.search(
        data=[query_embedding],
        anns_field="embedding",
        param=search_params,
        limit=top_k,
        expr=f"character_id == '{character_id}'"
    )
    
    return results
```

### 3. Context Assembly
```python
def assemble_rag_context(search_results, max_context_length: int = 2000):
    """
    Assemble retrieved chunks into context for LLM prompt
    
    - Rank by similarity score
    - Deduplicate similar content
    - Truncate to fit context window
    - Add source attribution
    """
    pass
```

## Performance Considerations

### Indexing Strategy
- **Index Type:** IVF_FLAT for balance of speed and accuracy
- **Metric:** COSINE similarity for semantic search
- **nlist Parameter:** 1024 for documents, 512 for conversations

### Scaling Considerations
- **Partitioning:** By character_id for multi-tenancy
- **Sharding:** Horizontal scaling across multiple Milvus nodes
- **Caching:** Redis cache for frequently accessed embeddings

### Memory Management
- **Batch Processing:** Process documents in batches of 100 chunks
- **Lazy Loading:** Load embeddings on-demand during search
- **Cleanup:** Regular cleanup of orphaned embeddings

## Backup and Recovery

### Data Backup
- **Vector Data:** Regular Milvus collection backups
- **Metadata Sync:** Ensure consistency with PostgreSQL
- **Incremental Backups:** Daily incremental, weekly full backups

### Disaster Recovery
- **Replication:** Multi-node Milvus cluster
- **Rebuild Process:** Ability to rebuild from source documents
- **Health Monitoring:** Automated health checks and alerts

## Security and Privacy

### Access Control
- **Character Isolation:** Strict filtering by character_id
- **User Permissions:** Respect character visibility settings
- **Data Encryption:** Encrypt sensitive document content

### Privacy Compliance
- **Data Retention:** Configurable retention policies
- **Right to Deletion:** Complete removal of character data
- **Audit Logging:** Track access to sensitive documents

## Monitoring and Metrics

### Performance Metrics
- **Search Latency:** Average query response time
- **Throughput:** Queries per second capacity
- **Index Efficiency:** Memory usage and build times

### Quality Metrics
- **Relevance Scores:** Distribution of similarity scores
- **Context Utilization:** How often retrieved context is used
- **User Feedback:** Implicit feedback on response quality
