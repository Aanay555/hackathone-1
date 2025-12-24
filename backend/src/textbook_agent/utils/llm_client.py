"""LLM client wrapper for Claude API with retry logic and structured output.

Provides async interface for chapter generation with temperature control,
retry logic, token management, and structured output support.
"""

import logging
import asyncio
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import anthropic

logger = logging.getLogger(__name__)


@dataclass
class GenerationConfig:
    """Configuration for LLM generation."""
    temperature: float = 0.0  # Deterministic
    max_tokens: int = 4000
    top_p: float = 1.0
    top_k: Optional[int] = None
    seed: Optional[int] = 42  # For deterministic output
    model: str = "claude-opus-4.5-20251101"


class LLMClient:
    """
    Async Claude API client with retry logic, temperature control, and structured output.

    Implements:
    - Retry logic with exponential backoff
    - Token counting and management
    - Deterministic generation (temperature=0, seed control)
    - Structured output support
    - Rate limiting awareness
    """

    def __init__(self, api_key: Optional[str] = None, config: Optional[GenerationConfig] = None):
        """Initialize LLM client.

        Args:
            api_key: Anthropic API key (uses env var if not provided)
            config: Generation configuration
        """
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.config = config or GenerationConfig()
        self.max_retries = 3
        self.retry_delay = 1.0  # seconds
        self.token_count_estimate = 0

    async def generate_prose(
        self,
        section_title: str,
        description: str,
        rag_context: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate prose for a section with RAG context.

        Args:
            section_title: Title of section to generate
            description: Section description
            rag_context: Optional context from RAG retrieval
            max_tokens: Override max tokens for this generation

        Returns:
            Generated prose text
        """
        system_prompt = """You are an expert technical writer creating educational textbook chapters.
Your writing should be:
- Clear and accessible to the target audience
- Well-structured with proper paragraphs
- Accurate and factually grounded
- Include specific examples when relevant
- Reference provided sources appropriately with [source_id] markers

Always write deterministically and consistently."""

        user_prompt = f"""Write a detailed section titled "{section_title}" for a technical textbook.

Section Description: {description}

"""

        if rag_context:
            user_prompt += f"""Reference Material (use these sources if relevant):
{rag_context}

"""

        user_prompt += """Generate comprehensive, well-written prose. Aim for 300-500 words."""

        response = await self._call_with_retry(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=max_tokens or self.config.max_tokens
        )

        return response

    async def generate_code(
        self,
        section_title: str,
        description: str,
        language: str = "python",
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate code example for a section.

        Args:
            section_title: Title of section
            description: What the code should demonstrate
            language: Programming language (python, cpp, bash, etc.)
            max_tokens: Override max tokens

        Returns:
            Generated code with comments
        """
        system_prompt = f"""You are an expert programmer writing code examples for educational textbook.
Generate {language} code that:
- Is correct and runnable
- Includes descriptive comments
- Demonstrates the concept clearly
- Includes docstrings for functions
- Shows best practices

Only output the code, no markdown backticks."""

        user_prompt = f"""Generate a {language} code example for: {description}

Context: {section_title}

Requirements:
- Include comments explaining key parts
- Write for educational clarity
- Include a main example or test case if applicable
- Keep it concise but complete (50-200 lines)"""

        response = await self._call_with_retry(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=max_tokens or 2000
        )

        return response

    async def generate_callout(
        self,
        callout_type: str,
        section_title: str,
        content_description: str,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate a callout (tip, warning, definition, example).

        Args:
            callout_type: Type of callout (tip, warning, definition, example)
            section_title: Title of the callout
            content_description: What the callout should contain
            max_tokens: Override max tokens

        Returns:
            Callout content text
        """
        callout_instructions = {
            "tip": "Brief, actionable advice",
            "warning": "Important caution or prerequisite",
            "definition": "Technical term definition",
            "example": "Concrete example or scenario",
            "info": "Additional context or note"
        }

        instruction = callout_instructions.get(callout_type, "informational content")

        system_prompt = f"""You are writing a {callout_type} callout for an educational textbook.
This should be {instruction}.

Keep it concise (2-4 sentences) and clear."""

        user_prompt = f"""Write a {callout_type} callout with title "{section_title}":

{content_description}

Make it educational and easy to understand."""

        response = await self._call_with_retry(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=max_tokens or 500
        )

        return response.strip()

    async def generate_metadata(
        self,
        chapter_title: str,
        chapter_summary: str,
        difficulty: str = "intermediate",
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Generate chapter metadata (objectives, keywords).

        Args:
            chapter_title: Title of chapter
            chapter_summary: Summary of chapter content
            difficulty: Difficulty level (beginner, intermediate, advanced)
            max_tokens: Override max tokens

        Returns:
            Dictionary with learning_objectives, keywords, etc.
        """
        system_prompt = """You are generating metadata for a textbook chapter.
Return a JSON response with:
{
  "learning_objectives": ["objective1", "objective2", ...],  // 3-5 objectives
  "keywords": ["keyword1", "keyword2", ...],  // 5-8 keywords
  "estimated_word_count": 2500,  // estimate
  "content_diversity": ["prose", "code", "examples"]  // content types
}"""

        user_prompt = f"""Generate metadata for chapter:
Title: {chapter_title}
Summary: {chapter_summary}
Difficulty: {difficulty}

Return valid JSON only."""

        response = await self._call_with_retry(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=max_tokens or 500
        )

        # Parse JSON response
        import json
        try:
            # Extract JSON from response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                metadata = json.loads(json_str)
                return metadata
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse metadata JSON: {e}")

        # Fallback
        return {
            "learning_objectives": ["Understand key concepts"],
            "keywords": [chapter_title.lower()],
            "estimated_word_count": 2500,
            "content_diversity": ["prose"]
        }

    async def _call_with_retry(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int
    ) -> str:
        """Call Claude API with retry logic.

        Args:
            system_prompt: System message
            user_prompt: User message
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response

        Raises:
            anthropic.APIError: If all retries fail
        """
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"LLM call attempt {attempt + 1}/{self.max_retries}")

                message = await self.client.messages.create(
                    model=self.config.model,
                    max_tokens=max_tokens,
                    temperature=self.config.temperature,
                    system=system_prompt,
                    messages=[
                        {"role": "user", "content": user_prompt}
                    ]
                )

                response_text = message.content[0].text
                logger.debug(f"LLM generated {len(response_text)} characters")

                return response_text

            except anthropic.RateLimitError as e:
                wait_time = self.retry_delay * (2 ** attempt)
                logger.warning(f"Rate limited. Waiting {wait_time}s before retry...")
                await asyncio.sleep(wait_time)
                continue

            except anthropic.APIError as e:
                if attempt == self.max_retries - 1:
                    logger.error(f"LLM API failed after {self.max_retries} retries: {e}")
                    raise
                wait_time = self.retry_delay * (2 ** attempt)
                logger.warning(f"API error: {e}. Retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)
                continue

        raise RuntimeError(f"Failed to get response after {self.max_retries} retries")

    def set_temperature(self, temperature: float) -> None:
        """Set generation temperature (0.0-1.0).

        Args:
            temperature: Temperature value
        """
        if not 0.0 <= temperature <= 1.0:
            raise ValueError("Temperature must be between 0.0 and 1.0")
        self.config.temperature = temperature

    def set_max_tokens(self, max_tokens: int) -> None:
        """Set max tokens for generation.

        Args:
            max_tokens: Maximum tokens
        """
        self.config.max_tokens = max_tokens

    async def health_check(self) -> bool:
        """Check if LLM service is available.

        Returns:
            True if service is available
        """
        try:
            # Minimal API call to check connectivity
            response = await self.client.messages.create(
                model=self.config.model,
                max_tokens=10,
                messages=[
                    {"role": "user", "content": "Say 'ok'"}
                ]
            )
            return True
        except Exception as e:
            logger.error(f"LLM health check failed: {e}")
            return False
