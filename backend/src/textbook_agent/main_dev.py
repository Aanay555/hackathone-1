"""FastAPI application entrypoint for textbook generation backend (DEVELOPMENT MODE)."""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from textbook_agent.db.database import DatabaseManager
from textbook_agent.utils.llm_client import LLMClient, GenerationConfig
from textbook_agent.core.config import get_settings
from textbook_agent.routers import auth, chat

logger = logging.getLogger(__name__)

# Get project root and docs path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
DOCS_PATH = PROJECT_ROOT / "docs" / "chapters"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    logger.info("🚀 Textbook Generation Backend Starting (DEVELOPMENT MODE)")
    logger.info("⚠️  RAG and Redis services are DISABLED for development")

    try:
        # Initialize configuration
        settings = get_settings()
        logger.info(f"Config loaded: environment={settings.environment}")

        # Initialize database connection
        db_manager = DatabaseManager(settings.database_url)
        logger.info("✓ Database connection initialized")

        # Create database tables
        await db_manager.create_tables()
        logger.info("✓ Database tables created/verified")

        # Initialize LLM Client
        llm_config = GenerationConfig(
            model=settings.model_id,
            max_tokens=settings.max_tokens,
            temperature=settings.llm_temperature
        )
        llm_client = LLMClient(
            api_key=settings.claude_api_key,
            config=llm_config
        )
        logger.info(f"✓ LLM Client initialized (model={settings.model_id})")

        # Store services in app state for access in routes
        app.state.db_manager = db_manager
        app.state.rag_service = None  # Disabled in development
        app.state.chat_service = None  # Will use basic chat without RAG
        app.state.llm_client = llm_client

        logger.info("✅ Development services initialized successfully")
        logger.info("📝 NOTE: RAG search, Redis cache, and Qdrant are DISABLED")
        logger.info("💡 For production, install Redis and Qdrant")

    except Exception as e:
        logger.error(f"❌ Failed to initialize services: {e}")
        raise

    yield

    # Shutdown
    logger.info("🛑 Shutting down backend")


# Create FastAPI app
app = FastAPI(
    title="Textbook Generation Backend",
    description="AI-powered textbook generation with RAG search and multilingual support",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


# Basic endpoints
@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "message": "Textbook Generation Backend",
        "version": "1.0.0",
        "mode": "development",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": "development",
        "database": "postgresql",
        "rag_enabled": False,
        "redis_enabled": False,
    }


@app.get("/api/chapters")
async def list_chapters():
    """List available chapters (mock data for development)."""
    return {
        "chapters": [
            {
                "id": "1",
                "title": "Introduction to Robot Kinematics",
                "difficulty": "Beginner",
                "estimated_read_time": "15 minutes"
            },
            {
                "id": "2",
                "title": "Motion Planning and Collision Avoidance",
                "difficulty": "Intermediate",
                "estimated_read_time": "25 minutes"
            },
            {
                "id": "3",
                "title": "Sensor Technology and Fusion",
                "difficulty": "Advanced",
                "estimated_read_time": "30 minutes"
            }
        ]
    }


@app.get("/api/chapters/{chapter_id}")
async def get_chapter(chapter_id: str):
    """Get chapter details (mock data for development)."""
    chapters = {
        "1": {
            "id": "1",
            "title": "Introduction to Robot Kinematics",
            "content": "# Robot Kinematics\n\nThis is a sample chapter about robot kinematics...",
            "difficulty": "Beginner",
            "estimated_read_time": "15 minutes"
        },
        "2": {
            "id": "2",
            "title": "Motion Planning and Collision Avoidance",
            "content": "# Motion Planning\n\nThis chapter covers motion planning algorithms...",
            "difficulty": "Intermediate",
            "estimated_read_time": "25 minutes"
        },
        "3": {
            "id": "3",
            "title": "Sensor Technology and Fusion",
            "content": "# Sensor Technology\n\nThis chapter discusses various sensors used in robotics...",
            "difficulty": "Advanced",
            "estimated_read_time": "30 minutes"
        }
    }
    return chapters.get(chapter_id, {"error": "Chapter not found"})


if __name__ == "__main__":
    uvicorn.run(
        "textbook_agent.main_dev:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
