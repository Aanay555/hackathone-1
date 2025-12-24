"""RAG (Retrieval-Augmented Generation) service for semantic search and citation retrieval."""

import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Citation:
    """Citation metadata from RAG retrieval."""

    source_id: str
    document_id: str
    title: str
    content: str
    source: str
    page: Optional[str] = None
    confidence: float = 0.85


@dataclass
class SearchResult:
    """Result from semantic search."""

    id: str
    score: float
    content: str
    metadata: Dict[str, Any]


class RAGService:
    """
    Retrieval-Augmented Generation service for semantic search.

    Integrates with Qdrant vector database for semantic similarity search
    and citation retrieval.
    """

    def __init__(self, qdrant_client, embeddings_model=None):
        """
        Initialize RAG service.

        Args:
            qdrant_client: Qdrant vector database client
            embeddings_model: Model for generating embeddings (optional)
        """
        self.qdrant = qdrant_client
        self.embeddings_model = embeddings_model
        self.collection_name = "robotics_textbooks"

    async def search_documents(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.75,
        chapter_id: str = None
    ) -> List[SearchResult]:
        """
        Semantic search for documents similar to query.

        Args:
            query: Search query text
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score (0-1)
            chapter_id: Optional chapter filter (for per-chapter RAG)

        Returns:
            List of SearchResult objects ordered by similarity
        """
        try:
            # Generate embedding for query
            query_embedding = self._embed_text(query)

            # Search in Qdrant with optional chapter filter
            search_results = await self._qdrant_search(
                query_embedding,
                top_k=top_k,
                threshold=similarity_threshold,
                chapter_id=chapter_id
            )

            # Convert to SearchResult objects
            results = []
            for result in search_results:
                results.append(
                    SearchResult(
                        id=result.get("id", ""),
                        score=result.get("score", 0.0),
                        content=result.get("payload", {}).get("content", ""),
                        metadata=result.get("payload", {})
                    )
                )

            logger.info(f"Found {len(results)} documents for query: {query[:50]} (chapter: {chapter_id})")
            return results

        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return []

    async def retrieve_citations(
        self,
        query: str,
        top_k: int = 3,
        chapter_id: str = None
    ) -> List[Citation]:
        """
        Retrieve citations from documents matching query.

        Args:
            query: Search query for relevant documents
            top_k: Number of citations to retrieve
            chapter_id: Optional chapter filter (for per-chapter context)

        Returns:
            List of Citation objects with source metadata
        """
        try:
            # Search for relevant documents
            search_results = await self.search_documents(query, top_k=top_k, chapter_id=chapter_id)

            citations = []
            for result in search_results:
                metadata = result.metadata

                citation = Citation(
                    source_id=metadata.get("source_id", result.id),
                    document_id=metadata.get("document_id", result.id),
                    title=metadata.get("title", "Unknown"),
                    content=result.content,
                    source=metadata.get("source", "Unknown"),
                    page=metadata.get("page", None),
                    confidence=result.score
                )
                citations.append(citation)

            logger.info(f"Retrieved {len(citations)} citations for query (chapter: {chapter_id})")
            return citations

        except Exception as e:
            logger.error(f"Citation retrieval error: {str(e)}")
            return []

    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of RAG service and Qdrant connection.

        Returns:
            Health status dictionary
        """
        try:
            # Check Qdrant connection
            info = await self._qdrant_info()

            return {
                "status": "ok",
                "service": "rag",
                "qdrant": {
                    "status": "ok",
                    "collection": self.collection_name,
                    "points_count": info.get("points_count", 0)
                }
            }

        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "status": "error",
                "service": "rag",
                "error": str(e)
            }

    async def upsert_documents(
        self,
        documents: List[Dict[str, Any]]
    ) -> bool:
        """
        Index documents into Qdrant vector database.

        Args:
            documents: List of document dictionaries with 'id', 'content', 'metadata'

        Returns:
            True if successful, False otherwise
        """
        try:
            points = []
            for doc in documents:
                # Generate embedding
                embedding = self._embed_text(doc.get("content", ""))

                # Create point for Qdrant
                point = {
                    "id": doc.get("id", ""),
                    "vector": embedding,
                    "payload": {
                        "content": doc.get("content", ""),
                        "title": doc.get("title", ""),
                        "source": doc.get("source", ""),
                        "page": doc.get("page", None),
                        "document_id": doc.get("id", ""),
                        "source_id": doc.get("id", "")
                    }
                }
                points.append(point)

            # Upsert to Qdrant
            await self._qdrant_upsert(points)

            logger.info(f"Indexed {len(documents)} documents")
            return True

        except Exception as e:
            logger.error(f"Upsert error: {str(e)}")
            return False

    # ===========================
    # Private Methods
    # ===========================

    def _embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector (1536 dimensions for typical models)
        """
        if self.embeddings_model:
            return self.embeddings_model.embed(text)

        # Return mock embedding (1536 dimensions)
        # In production, use actual embeddings model (e.g., OpenAI, Sentence Transformers)
        return [0.1] * 1536

    async def _qdrant_search(
        self,
        query_vector: List[float],
        top_k: int,
        threshold: float,
        chapter_id: str = None
    ) -> List[Dict[str, Any]]:
        """Search Qdrant vector database with optional chapter filter."""
        try:
            if hasattr(self.qdrant, "search"):
                # For real Qdrant client
                # Build filter if chapter_id provided
                query_filter = None
                if chapter_id:
                    from qdrant_client.models import Filter, FieldCondition, MatchValue
                    query_filter = Filter(
                        must=[
                            FieldCondition(
                                key="chapter_id",
                                match=MatchValue(value=chapter_id)
                            )
                        ]
                    )

                results = self.qdrant.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    limit=top_k,
                    score_threshold=threshold,
                    query_filter=query_filter
                )
                return results if results else []
            else:
                # For mock client
                return []
        except Exception as e:
            logger.error(f"Qdrant search error: {str(e)}")
            return []

    async def _qdrant_upsert(self, points: List[Dict[str, Any]]) -> bool:
        """Upsert points to Qdrant."""
        try:
            if hasattr(self.qdrant, "upsert"):
                self.qdrant.upsert(
                    collection_name=self.collection_name,
                    points=points
                )
                return True
            return False
        except Exception as e:
            logger.error(f"Qdrant upsert error: {str(e)}")
            return False

    async def _qdrant_info(self) -> Dict[str, Any]:
        """Get Qdrant collection info."""
        try:
            if hasattr(self.qdrant, "collection_info"):
                info = self.qdrant.collection_info(self.collection_name)
                return info if info else {}
            return {}
        except Exception as e:
            logger.error(f"Qdrant info error: {str(e)}")
            return {}
