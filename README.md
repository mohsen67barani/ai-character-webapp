# AI Character Webapp

A web application where users can discover AI characters, create new ones, and add them to their personal collection. Each character is an AI agent powered by open-source LLMs, with capabilities such as Retrieval-Augmented Generation (RAG), tool use, and storing its own images and metadata.

## Architecture Overview

This application follows a modular monolith architecture designed for self-sufficiency and resilience, prioritizing open-source, self-hostable technologies.

### Components

- **Frontend**: React SPA with modern UI/UX
- **Backend**: FastAPI-based modular monolith
- **Database**: PostgreSQL for structured data, Vector DB for RAG
- **AI Services**: Self-hosted LLM inference and image generation
- **Storage**: MinIO for object storage

## Project Structure

```
ai-character-webapp/
├── frontend/                 # React frontend application
├── backend/                  # Flask/FastAPI backend (template base)
├── database/                 # Database schemas and migrations
│   ├── migrations/          # Database migration files
│   └── schemas/             # Database schema definitions
├── docs/                    # Project documentation
├── scripts/                 # Deployment and utility scripts
└── README.md               # This file
```

## Quick Start

### Frontend Development
```bash
cd frontend
pnpm run dev
```

### Backend Development
```bash
cd backend
source venv/bin/activate
python src/main.py
```

## Features

- **Character Discovery**: Browse and search public AI characters
- **Character Creation**: Step-by-step wizard for creating new characters
- **Personal Collection**: Manage your own character collection
- **Real-time Chat**: Interactive messaging with AI characters
- **RAG Integration**: Characters can access their own knowledge base
- **Image Generation**: AI characters can generate and share images
- **Tool Integration**: Extensible tool system for character capabilities

## Technology Stack

### Frontend
- React 18 with Vite
- Tailwind CSS for styling
- shadcn/ui component library
- Lucide icons
- Framer Motion for animations
- React Router for navigation

### Backend
- FastAPI (Python)
- PostgreSQL database
- Redis for job queues
- WebSocket support for real-time chat
- JWT authentication

### AI & ML
- Text Generation Inference (TGI) or vLLM for LLM serving
- Stable Diffusion for image generation
- Milvus or Weaviate for vector database
- Sentence transformers for embeddings

### Infrastructure
- MinIO for object storage
- Docker for containerization
- Self-hosted deployment ready

## Development Status

This project structure provides the foundation for the AI Character Webapp. Key components are set up with placeholder implementations that need to be filled in according to the architecture specifications.

## License

[Add your license here]
