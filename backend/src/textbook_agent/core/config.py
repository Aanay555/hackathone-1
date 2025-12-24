"""Application settings and configuration."""

import logging
from typing import Optional

from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    environment: str = "development"
    debug_mode: bool = True

    # Database
    database_url: str = "postgresql://textbook:textbook@localhost:5432/textbook_gen"

    # JWT / Authentication
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    # OpenAI (for embeddings)
    openai_api_key: Optional[str] = None

    # Qdrant Vector Store
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: Optional[str] = None
    qdrant_collection_name: str = "textbook_chapters"
    qdrant_vector_size: int = 1536

    # Claude API (LLM)
    claude_api_key: str = "sk-ant-xxx-replace-with-your-key"
    claude_model: str = "claude-opus-4.5-20251101"
    llm_temperature: float = 0.0
    llm_max_tokens: int = 4000

    # Aliases for model initialization (for compatibility)
    @property
    def model_id(self) -> str:
        """Alias for claude_model."""
        return self.claude_model

    @property
    def max_tokens(self) -> int:
        """Alias for llm_max_tokens."""
        return self.llm_max_tokens

    # RAG Configuration
    rag_chunk_size: int = 500
    rag_chunk_overlap: int = 50
    rag_top_k: int = 5
    rag_similarity_threshold: float = 0.75
    embedding_model: str = "text-embedding-ada-002"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Chat Configuration
    chat_history_max_messages: int = 10
    chat_response_timeout_seconds: int = 30

    # CORS Configuration
    cors_origins: str = "http://localhost:3000,http://localhost:3001"

    class Config:
        env_file = ".env"
        case_sensitive = False

    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"

    def is_development(self) -> bool:
        """Check if running in development."""
        return self.environment == "development"


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Get global settings instance.

    Returns:
        Settings instance
    """
    global _settings
    if _settings is None:
        _settings = Settings()
        logger.info(f"Loaded settings for environment: {_settings.environment}")
    return _settings


def reload_settings() -> Settings:
    """
    Reload settings from environment variables.

    Returns:
        New Settings instance
    """
    global _settings
    _settings = Settings()
    logger.info(f"Reloaded settings for environment: {_settings.environment}")
    return _settings
