"""Metadata enhancement service for enriching chapter information.

Enhances:
- Keywords and tags
- Learning outcomes
- Difficulty assessment
- Prerequisite validation
- Content classification
"""

import logging
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from backend.src.textbook_agent.core.models import Metadata, DifficultyLevel

logger = logging.getLogger(__name__)


class MetadataField(str, Enum):
    """Metadata fields that can be enhanced."""
    KEYWORDS = "keywords"
    TAGS = "tags"
    DIFFICULTY = "difficulty"
    PREREQUISITES = "prerequisites"
    LEARNING_OBJECTIVES = "learning_objectives"
    ESTIMATED_READ_TIME = "estimated_read_time"
    ESTIMATED_WORD_COUNT = "estimated_word_count"
    CONTENT_TYPES = "content_types"
    SOURCES = "sources"


@dataclass
class MetadataEnhancementConfig:
    """Configuration for metadata enhancement."""
    extract_keywords: bool = True
    validate_difficulty: bool = True
    infer_prerequisites: bool = True
    generate_tags: bool = True
    calculate_metrics: bool = True
    min_keywords: int = 5
    max_keywords: int = 20
    keyword_min_length: int = 3


class MetadataEnhancer:
    """Enhance and validate chapter metadata."""

    def __init__(
        self,
        glossary_service=None,
        llm_client=None,
        config: Optional[MetadataEnhancementConfig] = None
    ):
        """Initialize metadata enhancer.

        Args:
            glossary_service: Glossary service for term validation
            llm_client: LLM client for content analysis
            config: Enhancement configuration
        """
        self.glossary_service = glossary_service
        self.llm_client = llm_client
        self.config = config or MetadataEnhancementConfig()

        # Keyword extraction patterns
        self.technical_terms = [
            r'\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\b',  # CamelCase
            r'\b(?:algorithm|framework|architecture|pattern|method|technique)\b'
        ]

        # Difficulty mapping
        self.difficulty_keywords = {
            DifficultyLevel.BEGINNER: [
                "introduction", "basics", "fundamentals", "start", "simple",
                "overview", "getting started", "first", "basic"
            ],
            DifficultyLevel.INTERMEDIATE: [
                "advanced", "intermediate", "core", "practical", "implementation",
                "detailed", "deep dive", "hands-on"
            ],
            DifficultyLevel.ADVANCED: [
                "expert", "advanced", "optimization", "complex", "best practices",
                "specialized", "performance", "enterprise"
            ]
        }

    async def enhance_metadata(
        self,
        metadata: Metadata,
        chapter_content: str,
        section_titles: List[str],
        fields_to_enhance: Optional[List[MetadataField]] = None
    ) -> Metadata:
        """Enhance metadata with extracted and inferred information.

        Args:
            metadata: Original metadata
            chapter_content: Full chapter content
            section_titles: List of section titles
            fields_to_enhance: Specific fields to enhance (all if None)

        Returns:
            Enhanced metadata
        """
        logger.debug(f"Enhancing metadata for: {metadata.topic}")

        # Default to enhancing all fields
        if fields_to_enhance is None:
            fields_to_enhance = list(MetadataField)

        try:
            # Extract and enhance keywords
            if MetadataField.KEYWORDS in fields_to_enhance:
                logger.debug("Extracting keywords")
                keywords = await self._extract_and_enhance_keywords(
                    chapter_content, section_titles, metadata.keywords
                )
                metadata.keywords = keywords

            # Generate tags
            if MetadataField.TAGS in fields_to_enhance and self.config.generate_tags:
                logger.debug("Generating tags")
                tags = self._generate_tags(metadata.topic, chapter_content, metadata.keywords)
                metadata.tags = tags

            # Validate and enhance difficulty
            if MetadataField.DIFFICULTY in fields_to_enhance:
                logger.debug("Validating difficulty")
                difficulty = self._assess_difficulty(
                    chapter_content, metadata.difficulty, section_titles
                )
                metadata.difficulty = difficulty

            # Infer and validate prerequisites
            if MetadataField.PREREQUISITES in fields_to_enhance:
                logger.debug("Inferring prerequisites")
                prerequisites = await self._infer_prerequisites(
                    metadata.topic, chapter_content, metadata.prerequisites
                )
                metadata.prerequisites = prerequisites

            # Enhance learning objectives
            if MetadataField.LEARNING_OBJECTIVES in fields_to_enhance:
                logger.debug("Enhancing learning objectives")
                objectives = await self._enhance_learning_objectives(
                    metadata.learning_objectives, chapter_content, section_titles
                )
                metadata.learning_objectives = objectives

            logger.debug("Metadata enhancement complete")

        except Exception as e:
            logger.error(f"Metadata enhancement failed: {e}")

        return metadata

    async def _extract_and_enhance_keywords(
        self,
        content: str,
        section_titles: List[str],
        existing_keywords: Optional[List[str]] = None
    ) -> List[str]:
        """Extract and enhance keywords from content.

        Args:
            content: Chapter content
            section_titles: Section titles
            existing_keywords: Existing keywords to enhance

        Returns:
            Enhanced keyword list
        """
        keywords = set(existing_keywords or [])

        # Extract from section titles
        for title in section_titles:
            words = title.split()
            for word in words:
                if len(word) >= self.config.keyword_min_length:
                    keywords.add(word.lower())

        # Extract technical terms
        for pattern in self.technical_terms:
            matches = re.findall(pattern, content)
            keywords.update([m.lower() for m in matches])

        # Extract common technical keywords
        technical_keywords = re.findall(
            r'\b(?:algorithm|framework|pattern|method|architecture|system|protocol|model)\b',
            content,
            re.IGNORECASE
        )
        keywords.update([kw.lower() for kw in technical_keywords])

        # Limit to max keywords
        keywords_list = sorted(list(keywords))
        keywords_list = keywords_list[:self.config.max_keywords]

        # Ensure minimum keywords
        while len(keywords_list) < self.config.min_keywords and content:
            # Extract first significant words from content
            words = content.split()
            for word in words:
                clean_word = re.sub(r'[^a-zA-Z0-9]', '', word).lower()
                if len(clean_word) >= self.config.keyword_min_length:
                    if clean_word not in keywords_list:
                        keywords_list.append(clean_word)
                        break

        return keywords_list

    def _generate_tags(
        self,
        topic: str,
        content: str,
        keywords: List[str]
    ) -> List[str]:
        """Generate content tags for categorization.

        Args:
            topic: Chapter topic
            content: Chapter content
            keywords: Extracted keywords

        Returns:
            List of tags
        """
        tags = set()

        # Topic-based tags
        tags.add(topic.lower().replace(" ", "-"))

        # Content type tags
        content_lower = content.lower()
        if "code" in content_lower or "implementation" in content_lower:
            tags.add("code-heavy")
        if "diagram" in content_lower or "figure" in content_lower:
            tags.add("visual")
        if "example" in content_lower or "case-study" in content_lower:
            tags.add("practical")
        if "math" in content_lower or "equation" in content_lower:
            tags.add("mathematical")

        # Length-based tag
        word_count = len(content.split())
        if word_count > 5000:
            tags.add("comprehensive")
        elif word_count > 2000:
            tags.add("detailed")
        else:
            tags.add("concise")

        # Extract top keywords as tags
        for keyword in keywords[:5]:
            tags.add(keyword.replace(" ", "-"))

        return sorted(list(tags))

    def _assess_difficulty(
        self,
        content: str,
        current_difficulty: DifficultyLevel,
        section_titles: List[str]
    ) -> DifficultyLevel:
        """Assess and validate chapter difficulty.

        Args:
            content: Chapter content
            current_difficulty: Current difficulty level
            section_titles: Section titles

        Returns:
            Assessed difficulty level
        """
        content_lower = content.lower()
        section_titles_lower = " ".join(section_titles).lower()
        combined_text = content_lower + " " + section_titles_lower

        # Count difficulty indicators
        difficulty_scores = {
            DifficultyLevel.BEGINNER: 0,
            DifficultyLevel.INTERMEDIATE: 0,
            DifficultyLevel.ADVANCED: 0
        }

        for difficulty, keywords in self.difficulty_keywords.items():
            for keyword in keywords:
                count = combined_text.count(keyword)
                difficulty_scores[difficulty] += count

        # Find max score
        if max(difficulty_scores.values()) == 0:
            return current_difficulty

        assessed_difficulty = max(
            difficulty_scores.items(),
            key=lambda x: x[1]
        )[0]

        return assessed_difficulty

    async def _infer_prerequisites(
        self,
        topic: str,
        content: str,
        existing_prerequisites: Optional[List[str]] = None
    ) -> List[str]:
        """Infer prerequisites from topic and content.

        Args:
            topic: Chapter topic
            content: Chapter content
            existing_prerequisites: Existing prerequisites

        Returns:
            Inferred prerequisites
        """
        prerequisites = set(existing_prerequisites or [])

        # Topic-based prerequisites
        topic_lower = topic.lower()

        if any(kw in topic_lower for kw in ["advanced", "optimization", "performance"]):
            prerequisites.add("Programming fundamentals")

        if any(kw in topic_lower for kw in ["algorithm", "data structure"]):
            prerequisites.add("Basic programming")
            prerequisites.add("Mathematics fundamentals")

        if any(kw in topic_lower for kw in ["machine learning", "neural", "ai"]):
            prerequisites.add("Linear algebra")
            prerequisites.add("Probability and statistics")
            prerequisites.add("Programming")

        if any(kw in topic_lower for kw in ["database", "sql"]):
            prerequisites.add("Database concepts")
            prerequisites.add("SQL basics")

        if any(kw in topic_lower for kw in ["distributed", "cloud", "microservice"]):
            prerequisites.add("Systems design fundamentals")
            prerequisites.add("Network protocols")

        # Content-based prerequisites
        content_lower = content.lower()

        if "mathematics" in content_lower or "equation" in content_lower:
            prerequisites.add("Mathematics fundamentals")

        if "linear algebra" in content_lower:
            prerequisites.add("Linear algebra")

        if "calculus" in content_lower:
            prerequisites.add("Calculus")

        if "programming" in content_lower and "algorithm" in content_lower:
            prerequisites.add("Basic programming")

        return sorted(list(prerequisites))

    async def _enhance_learning_objectives(
        self,
        objectives: List[str],
        content: str,
        section_titles: List[str]
    ) -> List[str]:
        """Enhance learning objectives.

        Args:
            objectives: Existing learning objectives
            content: Chapter content
            section_titles: Section titles

        Returns:
            Enhanced learning objectives
        """
        enhanced = list(objectives)

        # Add section-based objectives
        for title in section_titles:
            if title not in enhanced:
                # Format as learning objective
                objective = f"Understand {title.lower()}"
                if objective not in enhanced:
                    enhanced.append(objective)

        # Add practical objectives if code is present
        if "code" in content.lower() or "implement" in content.lower():
            impl_obj = "Implement practical solutions"
            if impl_obj not in enhanced:
                enhanced.append(impl_obj)

        # Add analytical objectives if complex content
        if len(content) > 5000:
            analysis_obj = "Analyze and evaluate concepts"
            if analysis_obj not in enhanced:
                enhanced.append(analysis_obj)

        return enhanced[:10]  # Limit to 10 objectives

    def validate_metadata_completeness(
        self,
        metadata: Metadata
    ) -> Tuple[bool, List[str]]:
        """Validate metadata completeness.

        Args:
            metadata: Metadata to validate

        Returns:
            Tuple of (is_complete, issues)
        """
        issues = []

        # Required fields
        if not metadata.topic:
            issues.append("topic is empty")

        if not metadata.difficulty or metadata.difficulty not in DifficultyLevel:
            issues.append("difficulty is invalid")

        if not metadata.learning_objectives:
            issues.append("learning_objectives is empty")

        # Recommended fields
        if not metadata.keywords or len(metadata.keywords) < 3:
            issues.append("keywords insufficient (should have 5+)")

        if not metadata.prerequisites and metadata.difficulty != DifficultyLevel.BEGINNER:
            issues.append("prerequisites missing for non-beginner content")

        if not metadata.sources and metadata.difficulty != DifficultyLevel.BEGINNER:
            issues.append("sources/citations missing")

        return len(issues) == 0, issues

    def get_metadata_stats(self, metadata: Metadata) -> Dict[str, Any]:
        """Get statistics about metadata.

        Args:
            metadata: Metadata to analyze

        Returns:
            Dictionary with metadata statistics
        """
        return {
            "topic": metadata.topic,
            "difficulty": metadata.difficulty.value if metadata.difficulty else None,
            "num_keywords": len(metadata.keywords or []),
            "num_prerequisites": len(metadata.prerequisites or []),
            "num_learning_objectives": len(metadata.learning_objectives or []),
            "num_sources": len(metadata.sources or []),
            "estimated_word_count": metadata.estimated_word_count or 0,
            "estimated_read_time": metadata.estimated_read_time or "Unknown"
        }
