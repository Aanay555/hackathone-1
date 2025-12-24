"""FastAPI application entrypoint for textbook generation backend."""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import yaml

from textbook_agent.db.database import DatabaseManager
from textbook_agent.services.rag_service import RAGService
from textbook_agent.services.chat_service import ChatService
from textbook_agent.utils.llm_client import LLMClient
from textbook_agent.core.config import get_settings
from textbook_agent.routers import auth, chat

logger = logging.getLogger(__name__)

# Get project root and docs path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
DOCS_PATH = PROJECT_ROOT / "docs" / "chapters"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    logger.info("🚀 Textbook Generation Backend Starting")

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
        llm_client = LLMClient(
            api_key=settings.claude_api_key,
            model=settings.model_id,
            max_tokens=settings.max_tokens
        )
        logger.info(f"✓ LLM Client initialized (model={settings.model_id})")

        # Initialize RAG Service (Qdrant Cloud)
        rag_service = RAGService(
            qdrant_url=settings.qdrant_url,
            qdrant_api_key=settings.qdrant_api_key,
            collection_name=settings.qdrant_collection_name,
            embedding_model=settings.embedding_model
        )
        logger.info(f"✓ RAG Service initialized (Qdrant Cloud: {settings.qdrant_url})")

        # Initialize Chat Service
        chat_service = ChatService(
            db_manager=db_manager,
            rag_service=rag_service,
            llm_client=llm_client
        )
        logger.info("✓ Chat Service initialized")

        # Store services in app state for access in routes
        app.state.db_manager = db_manager
        app.state.rag_service = rag_service
        app.state.chat_service = chat_service
        app.state.llm_client = llm_client

        logger.info("✅ All services initialized successfully")

    except Exception as e:
        logger.error(f"❌ Failed to initialize services: {e}")
        raise

    yield

    logger.info("🛑 Textbook Generation Backend Shutting Down")

    try:
        # Cleanup database connections
        if hasattr(app.state, 'db_manager'):
            await app.state.db_manager.close()
            logger.info("✓ Database connections closed")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


app = FastAPI(
    title="Textbook Generation API",
    description="AI-powered textbook chapter generation with RAG, translation, and personalization",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware for frontend access
# Get CORS origins from settings
settings = get_settings()
cors_origins = [origin.strip() for origin in settings.cors_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint with service status."""
    health_status = {
        "status": "ok",
        "service": "textbook-generation-backend",
        "version": "0.1.0",
        "services": {
            "database": "unknown",
            "rag": "unknown",
            "llm": "unknown",
        }
    }

    try:
        # Check database
        if hasattr(app.state, 'db_manager'):
            await app.state.db_manager.health_check()
            health_status["services"]["database"] = "ok"
        else:
            health_status["services"]["database"] = "not_initialized"
    except Exception as e:
        health_status["services"]["database"] = f"error: {str(e)}"

    try:
        # Check RAG service (Qdrant)
        if hasattr(app.state, 'rag_service'):
            # Try a simple health check query
            collections = app.state.rag_service.qdrant.get_collections()
            health_status["services"]["rag"] = "ok"
        else:
            health_status["services"]["rag"] = "not_initialized"
    except Exception as e:
        health_status["services"]["rag"] = f"error: {str(e)}"

    try:
        # Check LLM service
        if hasattr(app.state, 'llm_client'):
            health_status["services"]["llm"] = "ok"
        else:
            health_status["services"]["llm"] = "not_initialized"
    except Exception as e:
        health_status["services"]["llm"] = f"error: {str(e)}"

    return health_status


@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Textbook Generation API",
        "docs": "/docs",
        "version": "0.1.0",
    }


@app.get("/api/chapters", tags=["chapters"])
async def list_chapters():
    """List all available chapters."""
    if not DOCS_PATH.exists():
        return {"chapters": []}

    chapters = []
    for md_file in sorted(DOCS_PATH.glob("*.md")):
        if md_file.name == "index.md":
            continue

        try:
            with open(md_file, "r", encoding="utf-8") as f:
                content = f.read()
                # Parse YAML frontmatter
                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 2:
                        metadata = yaml.safe_load(parts[1])
                        chapters.append({
                            "id": md_file.stem,
                            "filename": md_file.name,
                            **metadata
                        })
        except Exception as e:
            logger.error(f"Error reading chapter {md_file.name}: {e}")

    return {"chapters": chapters}


@app.get("/api/chapters/{chapter_id}", tags=["chapters"])
async def get_chapter(chapter_id: str):
    """Get a specific chapter by ID."""
    # Sanitize chapter_id to prevent directory traversal
    if ".." in chapter_id or "/" in chapter_id:
        raise HTTPException(status_code=400, detail="Invalid chapter ID")

    chapter_file = DOCS_PATH / f"{chapter_id}.md"

    if not chapter_file.exists():
        raise HTTPException(status_code=404, detail="Chapter not found")

    try:
        with open(chapter_file, "r", encoding="utf-8") as f:
            content = f.read()

            # Parse YAML frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    metadata = yaml.safe_load(parts[1])
                    body = parts[2].strip()

                    return {
                        "id": chapter_id,
                        "filename": chapter_file.name,
                        "metadata": metadata,
                        "content": body
                    }

        raise HTTPException(status_code=500, detail="Could not parse chapter")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reading chapter {chapter_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/chapters/{chapter_id}/raw", tags=["chapters"])
async def get_chapter_raw(chapter_id: str):
    """Get chapter as raw markdown file for download."""
    # Sanitize chapter_id to prevent directory traversal
    if ".." in chapter_id or "/" in chapter_id:
        raise HTTPException(status_code=400, detail="Invalid chapter ID")

    chapter_file = DOCS_PATH / f"{chapter_id}.md"

    if not chapter_file.exists():
        raise HTTPException(status_code=404, detail="Chapter not found")

    return FileResponse(
        path=chapter_file,
        filename=chapter_file.name,
        media_type="text/markdown"
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "textbook_agent.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
