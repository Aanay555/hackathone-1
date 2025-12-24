"""Service for indexing book chapters into Qdrant vector database."""

import logging
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import re

import yaml

logger = logging.getLogger(__name__)


@dataclass
class ContentChunk:
    """A chunk of content ready for indexing."""

    id: str
    chapter_id: str
    chapter_title: str
    section_title: str
    content: str
    content_type: str  # "prose", "code", "table", etc.
    page_number: Optional[int] = None
    metadata: Dict[str, Any] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Qdrant upsert."""
        return {
            "id": self.id,
            "content": self.content,
            "title": f"{self.chapter_title} - {self.section_title}",
            "chapter_id": self.chapter_id,
            "section_title": self.section_title,
            "content_type": self.content_type,
            "page": self.page_number,
            "source": self.chapter_id,
            **(self.metadata or {}),
        }


class IndexingService:
    """Service for indexing chapters into Qdrant vector database."""

    CHUNK_SIZE = 500  # Approximate tokens per chunk
    CHUNK_OVERLAP = 50  # Overlap between chunks

    def __init__(self, rag_service, embeddings_model=None):
        """
        Initialize indexing service.

        Args:
            rag_service: RAGService instance for upserting vectors
            embeddings_model: Model for generating embeddings (uses OpenAI if not provided)
        """
        self.rag_service = rag_service
        self.embeddings_model = embeddings_model

    async def index_chapter(
        self,
        chapter_path: Path,
        chapter_id: str,
    ) -> int:
        """
        Index a single chapter file.

        Args:
            chapter_path: Path to markdown file
            chapter_id: Unique chapter identifier

        Returns:
            Number of chunks indexed
        """
        try:
            # Read markdown file
            with open(chapter_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Parse YAML frontmatter
            chapter_title = chapter_id
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 2:
                    metadata = yaml.safe_load(parts[1])
                    chapter_title = metadata.get("title", chapter_id)
                    content = parts[2].strip()

            # Extract chunks from content
            chunks = self._extract_chunks(content, chapter_id, chapter_title)

            if not chunks:
                logger.warning(f"No content chunks extracted from {chapter_path}")
                return 0

            # Generate embeddings and upsert to Qdrant
            documents = [chunk.to_dict() for chunk in chunks]
            await self.rag_service.upsert_documents(documents)

            logger.info(f"Indexed {len(chunks)} chunks from chapter {chapter_id}")
            return len(chunks)

        except Exception as e:
            logger.error(f"Error indexing chapter {chapter_id}: {e}")
            return 0

    async def index_all_chapters(self, chapters_dir: Path) -> Dict[str, int]:
        """
        Index all chapters from a directory.

        Args:
            chapters_dir: Directory containing markdown files

        Returns:
            Dictionary with chapter ID to chunk count mapping
        """
        results = {}

        if not chapters_dir.exists():
            logger.error(f"Chapters directory not found: {chapters_dir}")
            return results

        # Find all markdown files
        md_files = sorted(chapters_dir.glob("*.md"))
        logger.info(f"Found {len(md_files)} markdown files to index")

        for i, md_file in enumerate(md_files, 1):
            if md_file.name == "index.md":
                continue

            chapter_id = md_file.stem
            logger.info(f"[{i}/{len(md_files)}] Indexing chapter: {chapter_id}")

            chunk_count = await self.index_chapter(md_file, chapter_id)
            results[chapter_id] = chunk_count

        return results

    def _extract_chunks(
        self,
        content: str,
        chapter_id: str,
        chapter_title: str,
    ) -> List[ContentChunk]:
        """
        Extract content chunks from markdown.

        Args:
            content: Markdown content
            chapter_id: Chapter identifier
            chapter_title: Chapter title

        Returns:
            List of ContentChunk objects
        """
        chunks = []
        lines = content.split("\n")
        current_section = "Introduction"
        current_content = []
        current_content_type = "prose"

        for line in lines:
            # Detect section headers
            if line.startswith("## "):
                # Save previous section if has content
                if current_content:
                    chunk = self._create_chunk(
                        "\n".join(current_content),
                        chapter_id,
                        chapter_title,
                        current_section,
                        current_content_type,
                    )
                    if chunk:
                        chunks.append(chunk)

                # Start new section
                current_section = line.replace("## ", "").strip()
                current_content = []
                current_content_type = "prose"

            elif line.startswith("```"):
                # Detect code blocks
                current_content_type = "code"
                current_content.append(line)

            else:
                current_content.append(line)

        # Save final section
        if current_content:
            chunk = self._create_chunk(
                "\n".join(current_content),
                chapter_id,
                chapter_title,
                current_section,
                current_content_type,
            )
            if chunk:
                chunks.append(chunk)

        return chunks

    def _create_chunk(
        self,
        content: str,
        chapter_id: str,
        chapter_title: str,
        section_title: str,
        content_type: str,
    ) -> Optional[ContentChunk]:
        """
        Create a ContentChunk from content string.

        Args:
            content: Content text
            chapter_id: Chapter identifier
            chapter_title: Chapter title
            section_title: Section title
            content_type: Type of content

        Returns:
            ContentChunk or None if content is empty
        """
        # Clean up content
        content = content.strip()
        if not content or len(content) < 50:
            return None

        # Generate unique ID
        chunk_id = self._generate_chunk_id(chapter_id, section_title, content)

        return ContentChunk(
            id=chunk_id,
            chapter_id=chapter_id,
            chapter_title=chapter_title,
            section_title=section_title,
            content=content,
            content_type=content_type,
            metadata={
                "indexed_at": "now",
            },
        )

    @staticmethod
    def _generate_chunk_id(chapter_id: str, section_title: str, content: str) -> str:
        """
        Generate unique chunk ID.

        Args:
            chapter_id: Chapter identifier
            section_title: Section title
            content: Content text

        Returns:
            Unique chunk ID (hash-based)
        """
        # Use hash of chapter + section + content prefix
        hash_input = f"{chapter_id}:{section_title}:{content[:100]}"
        hash_value = hashlib.md5(hash_input.encode()).hexdigest()
        # Convert hex to integer (Qdrant requires integer IDs)
        return int(hash_value[:8], 16)

    async def health_check(self) -> bool:
        """
        Check if indexing service is ready.

        Returns:
            True if service is healthy
        """
        try:
            await self.rag_service.health_check()
            return True
        except Exception as e:
            logger.error(f"Indexing service health check failed: {e}")
            return False
