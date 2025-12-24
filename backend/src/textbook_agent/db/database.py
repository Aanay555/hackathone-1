"""Database connection and session management."""

import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connection and session lifecycle."""

    def __init__(self, database_url: str, echo: bool = False):
        """
        Initialize database manager.

        Args:
            database_url: PostgreSQL connection URL
            echo: Whether to echo SQL queries
        """
        # Convert postgresql:// to postgresql+asyncpg:// for async support
        async_url = database_url.replace("postgresql://", "postgresql+asyncpg://")

        self.engine = create_async_engine(
            async_url,
            echo=echo,
            pool_pre_ping=True,
            pool_recycle=3600,  # Recycle connections every hour
            # Use NullPool for serverless (Neon) to avoid connection pooling issues
            poolclass=NullPool if "neon" in database_url.lower() else None,
        )

        self.SessionLocal = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Get async database session.

        Yields:
            AsyncSession for database operations
        """
        async with self.SessionLocal() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                logger.error(f"Database session error: {e}")
                raise
            finally:
                await session.close()

    async def create_tables(self):
        """Create all database tables."""
        from textbook_agent.db.models import Base

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created successfully")

    async def drop_tables(self):
        """Drop all database tables (for testing)."""
        from textbook_agent.db.models import Base

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            logger.info("Database tables dropped")

    async def close(self):
        """Close database connection."""
        await self.engine.dispose()
        logger.info("Database connection closed")

    async def health_check(self) -> bool:
        """
        Check database connection health.

        Returns:
            True if connection is healthy
        """
        try:
            async with self.SessionLocal() as session:
                await session.execute("SELECT 1")
            logger.info("Database health check passed")
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False


# Global database manager instance
db_manager: DatabaseManager | None = None


def get_db_manager() -> DatabaseManager:
    """Get global database manager instance."""
    if db_manager is None:
        raise RuntimeError("Database manager not initialized. Call init_db() first.")
    return db_manager


async def init_db(database_url: str, echo: bool = False) -> DatabaseManager:
    """
    Initialize global database manager.

    Args:
        database_url: PostgreSQL connection URL
        echo: Whether to echo SQL queries

    Returns:
        Initialized DatabaseManager instance
    """
    global db_manager
    db_manager = DatabaseManager(database_url, echo=echo)
    await db_manager.create_tables()
    return db_manager
