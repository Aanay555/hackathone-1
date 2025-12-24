#!/usr/bin/env python
"""Script to index existing chapters into Qdrant vector database."""

import asyncio
import logging
import sys
from pathlib import Path

# Add backend src to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend" / "src"))

from textbook_agent.core.config import get_settings
from textbook_agent.services.indexing_service import IndexingService
from textbook_agent.services.rag_service import RAGService
from textbook_agent.utils.llm_client import LLMClient

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

DOCS_PATH = PROJECT_ROOT / "docs" / "chapters"


async def main():
    """Main indexing function."""
    logger.info("=" * 70)
    logger.info("📚 Chapter Indexing Script")
    logger.info("=" * 70)

    try:
        # Load configuration
        settings = get_settings()
        logger.info(f"Configuration loaded from environment")
        logger.info(f"  Qdrant URL: {settings.qdrant_url}")
        logger.info(f"  Collection: {settings.qdrant_collection_name}")
        logger.info(f"  Docs path: {DOCS_PATH}")

        # Verify docs path exists
        if not DOCS_PATH.exists():
            logger.error(f"❌ Docs path does not exist: {DOCS_PATH}")
            return False

        # List chapters
        md_files = sorted([f for f in DOCS_PATH.glob("*.md") if f.name != "index.md"])
        if not md_files:
            logger.warning(f"⚠️  No markdown files found in {DOCS_PATH}")
            return True

        logger.info(f"✓ Found {len(md_files)} chapter(s) to index")
        for md_file in md_files:
            logger.info(f"  - {md_file.name}")

        # Initialize services
        logger.info("\nInitializing services...")

        # Initialize LLM Client (needed for embeddings generation)
        llm_client = LLMClient(
            api_key=settings.claude_api_key,
            model=settings.model_id,
            max_tokens=settings.max_tokens
        )
        logger.info("✓ LLM Client initialized")

        # Initialize RAG Service (Qdrant Cloud)
        rag_service = RAGService(
            qdrant_url=settings.qdrant_url,
            qdrant_api_key=settings.qdrant_api_key,
            collection_name=settings.qdrant_collection_name,
            embedding_model=settings.embedding_model
        )
        logger.info("✓ RAG Service initialized")

        # Test Qdrant connection
        try:
            collections = rag_service.qdrant.get_collections()
            logger.info("✓ Qdrant connection verified")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Qdrant: {e}")
            return False

        # Initialize Indexing Service
        indexing_service = IndexingService(rag_service=rag_service)
        logger.info("✓ Indexing Service initialized")

        # Index chapters
        logger.info("\nIndexing chapters...")
        logger.info("-" * 70)

        total_chunks = 0
        failed_chapters = []

        for i, md_file in enumerate(md_files, 1):
            logger.info(f"\n[{i}/{len(md_files)}] Indexing: {md_file.name}")

            try:
                # Index the chapter
                chunks_count = await indexing_service.index_chapter(
                    file_path=str(md_file),
                    chapter_id=md_file.stem
                )

                if chunks_count is None:
                    logger.warning(f"  ⚠️  No chunks created for {md_file.name}")
                    failed_chapters.append(md_file.name)
                else:
                    total_chunks += chunks_count
                    logger.info(f"  ✓ Indexed {chunks_count} chunk(s)")

            except Exception as e:
                logger.error(f"  ❌ Failed to index {md_file.name}: {e}")
                failed_chapters.append(md_file.name)

        # Summary
        logger.info("\n" + "=" * 70)
        logger.info("📊 Indexing Summary")
        logger.info("=" * 70)
        logger.info(f"Total chapters processed: {len(md_files)}")
        logger.info(f"Total chunks indexed: {total_chunks}")

        if failed_chapters:
            logger.warning(f"⚠️  Failed chapters: {', '.join(failed_chapters)}")
            logger.info(f"Successfully indexed: {len(md_files) - len(failed_chapters)}/{len(md_files)}")
        else:
            logger.info("✅ All chapters indexed successfully!")

        logger.info("\n" + "=" * 70)
        logger.info("🎉 Indexing complete!")
        logger.info("=" * 70)

        return len(failed_chapters) == 0

    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    # Run async main function
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
