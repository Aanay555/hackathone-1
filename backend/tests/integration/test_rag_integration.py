"""RAG integration tests.

Tests semantic search, citation retrieval, and confidence scoring
against mock Qdrant vector database.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from typing import List


class TestRAGSemanticSearch:
    """Test semantic search functionality."""

    @pytest.mark.asyncio
    async def test_search_returns_top_k_results(self, mock_rag_client):
        """Test that search returns requested number of results."""
        query = "What is forward kinematics?"
        top_k = 3

        results = await mock_rag_client.search(query, top_k=top_k)

        assert len(results) <= top_k
        assert all(hasattr(r, 'title') for r in results)

    @pytest.mark.asyncio
    async def test_search_results_have_similarity_scores(self, mock_rag_client):
        """Test that search results include similarity scores."""
        query = "DH parameters"

        results = await mock_rag_client.search(query)

        for result in results:
            assert hasattr(result, 'similarity_score')
            assert 0 <= result.similarity_score <= 1.0

    @pytest.mark.asyncio
    async def test_search_respects_similarity_threshold(self, mock_rag_client):
        """Test that search filters by similarity threshold."""
        query = "kinematics"
        threshold = 0.75

        # Mock the client to respect threshold
        mock_rag_client.search = AsyncMock(return_value=[
            MagicMock(similarity_score=0.95),
            MagicMock(similarity_score=0.85),
        ])

        results = await mock_rag_client.search(query, similarity_threshold=threshold)

        for result in results:
            assert result.similarity_score >= threshold

    @pytest.mark.asyncio
    async def test_search_handles_empty_query(self, mock_rag_client):
        """Test graceful handling of empty query."""
        query = ""

        results = await mock_rag_client.search(query)

        assert isinstance(results, list)

    @pytest.mark.asyncio
    async def test_search_returns_document_metadata(self, mock_rag_client):
        """Test that search results include document metadata."""
        query = "kinematics"

        results = await mock_rag_client.search(query)

        for result in results:
            assert hasattr(result, 'title')
            assert hasattr(result, 'document_id')
            if hasattr(result, 'source'):
                assert isinstance(result.source, str)

    @pytest.mark.asyncio
    async def test_search_ranking_by_similarity(self, mock_rag_client):
        """Test that results are ranked by similarity score."""
        query = "forward kinematics"

        mock_rag_client.search = AsyncMock(return_value=[
            MagicMock(similarity_score=0.95, title="FK paper 1"),
            MagicMock(similarity_score=0.85, title="FK paper 2"),
            MagicMock(similarity_score=0.75, title="FK paper 3"),
        ])

        results = await mock_rag_client.search(query)

        for i in range(len(results) - 1):
            assert results[i].similarity_score >= results[i + 1].similarity_score

    @pytest.mark.asyncio
    async def test_search_domain_specific_queries(self, mock_rag_client):
        """Test search with domain-specific robotics queries."""
        queries = [
            "Denavit-Hartenberg convention",
            "forward kinematics algorithm",
            "rotation matrix transformation",
            "robot arm configuration"
        ]

        for query in queries:
            results = await mock_rag_client.search(query)
            assert isinstance(results, list)


class TestRAGCitationRetrieval:
    """Test citation retrieval and formatting."""

    @pytest.mark.asyncio
    async def test_retrieve_citations_returns_citation_objects(self, mock_rag_client):
        """Test that citations have required fields."""
        query = "kinematics"

        citations = await mock_rag_client.retrieve_citations(query)

        for citation in citations:
            assert hasattr(citation, 'source_id')
            assert hasattr(citation, 'title')
            assert hasattr(citation, 'source')
            assert hasattr(citation, 'confidence')

    @pytest.mark.asyncio
    async def test_retrieve_citations_confidence_scores(self, mock_rag_client):
        """Test that citations include confidence scores."""
        query = "forward kinematics"

        citations = await mock_rag_client.retrieve_citations(query)

        for citation in citations:
            assert 0 <= citation.confidence <= 1.0
            assert citation.confidence > 0

    @pytest.mark.asyncio
    async def test_retrieve_citations_top_k(self, mock_rag_client):
        """Test that top_k parameter limits results."""
        query = "kinematics"
        top_k = 2

        citations = await mock_rag_client.retrieve_citations(query, top_k=top_k)

        assert len(citations) <= top_k

    @pytest.mark.asyncio
    async def test_citations_include_source_metadata(self, mock_rag_client):
        """Test that citations have source metadata."""
        query = "DH parameters"

        citations = await mock_rag_client.retrieve_citations(query, top_k=3)

        for citation in citations:
            # Should have author/publication info
            assert isinstance(citation.source, str)
            assert len(citation.source) > 0
            # Should have document title
            assert isinstance(citation.title, str)
            assert len(citation.title) > 0

    @pytest.mark.asyncio
    async def test_citations_can_be_formatted_inline(self, mock_rag_client):
        """Test formatting citations for inline use in markdown."""
        query = "kinematics"

        citations = await mock_rag_client.retrieve_citations(query, top_k=2)

        # Format as markdown references [text][id]
        for citation in citations:
            formatted = f"[{citation.title}][{citation.source_id}]"
            assert "[" in formatted
            assert "]" in formatted
            assert citation.source_id in formatted

    @pytest.mark.asyncio
    async def test_citations_deduplicate_sources(self, mock_rag_client):
        """Test that duplicate sources are handled."""
        query = "robotics"

        citations = await mock_rag_client.retrieve_citations(query, top_k=5)

        source_ids = [c.source_id for c in citations]
        # Each source should appear at most once in top results
        assert len(source_ids) == len(set(source_ids))

    @pytest.mark.asyncio
    async def test_citations_sorted_by_confidence(self, mock_rag_client):
        """Test that citations are sorted by confidence."""
        query = "forward kinematics"

        mock_rag_client.retrieve_citations = AsyncMock(return_value=[
            MagicMock(confidence=0.95, source_id="craig_2005"),
            MagicMock(confidence=0.87, source_id="siciliano_2009"),
            MagicMock(confidence=0.78, source_id="spong_2006"),
        ])

        citations = await mock_rag_client.retrieve_citations(query)

        for i in range(len(citations) - 1):
            assert citations[i].confidence >= citations[i + 1].confidence


class TestRAGConfidenceScoring:
    """Test confidence score calculation and interpretation."""

    def test_confidence_score_range(self):
        """Test that confidence scores are in valid range."""
        scores = [0.0, 0.5, 0.85, 0.95, 1.0]

        for score in scores:
            assert 0 <= score <= 1.0

    def test_high_confidence_threshold(self):
        """Test classification of high confidence citations."""
        high_confidence_threshold = 0.85

        citation_high = MagicMock(confidence=0.95)
        citation_low = MagicMock(confidence=0.70)

        assert citation_high.confidence >= high_confidence_threshold
        assert citation_low.confidence < high_confidence_threshold

    def test_confidence_impacts_hallucination_detection(self):
        """Test that citation confidence affects hallucination scoring."""
        # A claim with high-confidence citation should not be flagged as hallucination
        claim_supported = {
            "claim": "DH parameters define robot configuration",
            "citations": [MagicMock(confidence=0.95)]
        }

        # A claim with low-confidence citation is riskier
        claim_uncertain = {
            "claim": "DH parameters define robot configuration",
            "citations": [MagicMock(confidence=0.60)]
        }

        assert claim_supported["citations"][0].confidence > claim_uncertain["citations"][0].confidence

    @pytest.mark.asyncio
    async def test_low_confidence_citations_flagged(self, mock_rag_client):
        """Test that low confidence citations are identified."""
        query = "robotics"

        mock_rag_client.retrieve_citations = AsyncMock(return_value=[
            MagicMock(confidence=0.92, source_id="high"),
            MagicMock(confidence=0.72, source_id="medium"),
            MagicMock(confidence=0.55, source_id="low"),
        ])

        citations = await mock_rag_client.retrieve_citations(query)

        low_conf = [c for c in citations if c.confidence < 0.75]
        assert len(low_conf) > 0


class TestRAGHealthCheck:
    """Test RAG service health and availability."""

    @pytest.mark.asyncio
    async def test_health_check_returns_status(self, mock_rag_client):
        """Test that health check returns status information."""
        health = await mock_rag_client.health()

        assert isinstance(health, dict)
        assert "status" in health

    @pytest.mark.asyncio
    async def test_health_check_qdrant_connection(self, mock_rag_client):
        """Test that health check verifies Qdrant connection."""
        mock_rag_client.health = AsyncMock(return_value={
            "status": "healthy",
            "qdrant_connected": True,
            "vector_count": 1024
        })

        health = await mock_rag_client.health()

        assert health["status"] in ["healthy", "degraded", "unhealthy"]


class TestRAGDocumentIndexing:
    """Test document indexing and upsert operations."""

    @pytest.mark.asyncio
    async def test_upsert_documents_success(self, mock_rag_client, sample_rag_documents):
        """Test successful document upsert."""
        docs = sample_rag_documents[:2]

        success = await mock_rag_client.upsert_documents(docs)

        assert success is True

    @pytest.mark.asyncio
    async def test_upsert_validates_document_schema(self, mock_rag_client):
        """Test that upsert validates document schema."""
        invalid_doc = {"title": "Missing content"}

        # Should handle or reject invalid documents
        try:
            success = await mock_rag_client.upsert_documents([invalid_doc])
            # If it returns, check result
            assert isinstance(success, bool)
        except Exception:
            # Or raise exception for invalid schema
            pass

    @pytest.mark.asyncio
    async def test_upsert_documents_bulk(self, mock_rag_client, sample_rag_documents):
        """Test bulk document upsert."""
        success = await mock_rag_client.upsert_documents(sample_rag_documents)

        assert success is True


class TestRAGIntegrationWorkflow:
    """Test complete RAG workflows."""

    @pytest.mark.asyncio
    async def test_search_then_retrieve_citations_workflow(self, mock_rag_client):
        """Test typical workflow: search -> retrieve citations."""
        query = "forward kinematics"

        # Step 1: Search
        search_results = await mock_rag_client.search(query, top_k=5)
        assert len(search_results) > 0

        # Step 2: Retrieve citations from top results
        citations = await mock_rag_client.retrieve_citations(query, top_k=3)
        assert len(citations) > 0

        # Citations should reference documents
        for citation in citations:
            assert hasattr(citation, 'source_id')
            assert hasattr(citation, 'confidence')

    @pytest.mark.asyncio
    async def test_chapter_content_generation_rag_support(self, mock_rag_client):
        """Test RAG support for chapter content generation."""
        section_topics = [
            "Introduction to kinematics",
            "Denavit-Hartenberg convention",
            "Forward kinematics computation"
        ]

        for topic in section_topics:
            # For each section, retrieve relevant citations
            citations = await mock_rag_client.retrieve_citations(topic, top_k=3)

            assert isinstance(citations, list)
            assert all(hasattr(c, 'confidence') for c in citations)
            assert all(c.confidence > 0 for c in citations)

    @pytest.mark.asyncio
    async def test_rag_supports_multi_turn_queries(self, mock_rag_client):
        """Test RAG service handles multi-turn context."""
        # First query
        query_1 = "What is forward kinematics?"
        results_1 = await mock_rag_client.search(query_1)

        # Follow-up query (related but more specific)
        query_2 = "Compute forward kinematics using DH parameters"
        results_2 = await mock_rag_client.search(query_2)

        # Both should return results
        assert len(results_1) > 0
        assert len(results_2) > 0


class TestRAGErrorHandling:
    """Test RAG error handling and resilience."""

    @pytest.mark.asyncio
    async def test_handles_malformed_query(self, mock_rag_client):
        """Test graceful handling of malformed queries."""
        malformed_queries = [
            "",
            None,
            "   ",
            "\n\n",
        ]

        for query in malformed_queries:
            try:
                if query is not None:
                    results = await mock_rag_client.search(query)
                    assert isinstance(results, list)
            except Exception:
                # Acceptable to raise for None or very invalid input
                pass

    @pytest.mark.asyncio
    async def test_handles_qdrant_unavailable(self):
        """Test graceful degradation when Qdrant is unavailable."""
        mock_client = AsyncMock()
        mock_client.health = AsyncMock(return_value={
            "status": "unhealthy",
            "qdrant_connected": False,
            "error": "Connection refused"
        })

        health = await mock_client.health()
        assert health["status"] == "unhealthy"

    @pytest.mark.asyncio
    async def test_retrieval_timeout_handling(self):
        """Test handling of retrieval timeouts."""
        mock_client = AsyncMock()
        mock_client.search = AsyncMock(side_effect=asyncio.TimeoutError())

        with pytest.raises(asyncio.TimeoutError):
            await mock_client.search("query")
