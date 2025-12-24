"""Service for managing chat sessions and generating responses."""

import logging
import json
from typing import List, Optional, Dict, Any
from datetime import datetime

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from textbook_agent.db.models import ChatSession, ChatMessage, User
from textbook_agent.auth.auth_service import AuthService
from textbook_agent.services.rag_service import RAGService

logger = logging.getLogger(__name__)


class ChatService:
    """Service for managing chat sessions and generating responses."""

    def __init__(self, llm_client, rag_service: RAGService, auth_service: AuthService):
        """
        Initialize chat service.

        Args:
            llm_client: LLM client for generating responses
            rag_service: RAG service for retrieving context
            auth_service: Auth service for user operations
        """
        self.llm_client = llm_client
        self.rag_service = rag_service
        self.auth_service = auth_service

    # ===========================
    # Session Management
    # ===========================

    async def create_session(
        self,
        session: AsyncSession,
        user_id: int,
        chapter_id: str,
        title: Optional[str] = None,
    ) -> ChatSession:
        """
        Create a new chat session.

        Args:
            session: Database session
            user_id: User ID
            chapter_id: Chapter ID
            title: Optional session title

        Returns:
            Created ChatSession object
        """
        if not title:
            title = f"Chat - {chapter_id}"

        chat_session = ChatSession(
            user_id=user_id,
            chapter_id=chapter_id,
            title=title,
        )

        session.add(chat_session)
        await session.commit()
        await session.refresh(chat_session)

        logger.info(f"Created chat session: {chat_session.id} (user: {user_id}, chapter: {chapter_id})")
        return chat_session

    async def get_or_create_session(
        self,
        session: AsyncSession,
        user_id: int,
        chapter_id: str,
    ) -> ChatSession:
        """
        Get existing session or create new one.

        Args:
            session: Database session
            user_id: User ID
            chapter_id: Chapter ID

        Returns:
            ChatSession object
        """
        # Try to find existing active session
        result = await session.execute(
            select(ChatSession).where(
                and_(
                    ChatSession.user_id == user_id,
                    ChatSession.chapter_id == chapter_id,
                    ChatSession.is_archived == False,
                )
            )
        )
        existing_session = result.scalar_one_or_none()

        if existing_session:
            return existing_session

        # Create new session
        return await self.create_session(session, user_id, chapter_id)

    async def get_session(
        self,
        session: AsyncSession,
        session_id: int,
        user_id: int,
    ) -> Optional[ChatSession]:
        """
        Get chat session by ID (verify user ownership).

        Args:
            session: Database session
            session_id: Chat session ID
            user_id: User ID (for ownership check)

        Returns:
            ChatSession or None if not found/unauthorized
        """
        result = await session.execute(
            select(ChatSession).where(
                and_(
                    ChatSession.id == session_id,
                    ChatSession.user_id == user_id,
                )
            )
        )
        return result.scalar_one_or_none()

    async def archive_session(
        self,
        session: AsyncSession,
        session_id: int,
        user_id: int,
    ) -> bool:
        """
        Archive a chat session.

        Args:
            session: Database session
            session_id: Chat session ID
            user_id: User ID (for ownership check)

        Returns:
            True if successful, False otherwise
        """
        chat_session = await self.get_session(session, session_id, user_id)
        if not chat_session:
            return False

        chat_session.is_archived = True
        await session.commit()
        logger.info(f"Archived chat session: {session_id}")
        return True

    # ===========================
    # Message Management
    # ===========================

    async def get_session_history(
        self,
        session: AsyncSession,
        session_id: int,
        limit: int = 10,
    ) -> List[ChatMessage]:
        """
        Get chat history for a session.

        Args:
            session: Database session
            session_id: Chat session ID
            limit: Maximum number of messages to retrieve

        Returns:
            List of ChatMessage objects
        """
        result = await session.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
        )
        messages = result.scalars().all()
        return list(reversed(messages))  # Return in chronological order

    async def add_message(
        self,
        session: AsyncSession,
        session_id: int,
        role: str,  # "user" or "assistant"
        content: str,
        selected_text: Optional[str] = None,
        sources: Optional[List[Dict[str, Any]]] = None,
    ) -> ChatMessage:
        """
        Add a message to chat session.

        Args:
            session: Database session
            session_id: Chat session ID
            role: Message role ("user" or "assistant")
            content: Message content
            selected_text: Optional text selected by user
            sources: Optional list of source citations

        Returns:
            Created ChatMessage object
        """
        sources_json = json.dumps(sources) if sources else None

        message = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            selected_text=selected_text,
            sources=sources_json,
        )

        session.add(message)
        await session.commit()
        await session.refresh(message)

        logger.debug(f"Added message to session {session_id}: {role}")
        return message

    # ===========================
    # Response Generation
    # ===========================

    async def generate_response(
        self,
        session: AsyncSession,
        chat_session: ChatSession,
        user_message: str,
        selected_text: Optional[str] = None,
    ) -> tuple[str, List[Dict[str, Any]]]:
        """
        Generate response to user message using LLM + RAG.

        Args:
            session: Database session
            chat_session: ChatSession object
            user_message: User's question/message
            selected_text: Optional text selected by user

        Returns:
            Tuple of (response_text, sources_list)
        """
        try:
            # Retrieve RAG context for this chapter
            citations = await self.rag_service.retrieve_citations(
                query=user_message,
                top_k=5,
                chapter_id=chat_session.chapter_id,
            )

            # Get chat history for context
            history = await self.get_session_history(session, chat_session.id, limit=10)

            # Build system prompt
            system_prompt = """You are a helpful assistant answering questions about a textbook chapter.

Instructions:
- Provide accurate answers based on the provided context
- Use the reference material to support your answers
- If information is not in the context, acknowledge the limitation
- Be concise and educational
- Include relevant examples when helpful"""

            # Build user prompt with context
            user_prompt = self._build_user_prompt(
                user_message=user_message,
                selected_text=selected_text,
                citations=citations,
                history=history,
            )

            # Generate response using LLM
            response = await self.llm_client.generate_prose(
                section_title="Chat Response",
                description=user_message,
                rag_context=self._format_rag_context(citations),
                max_tokens=1000,
            )

            # Format sources
            sources = [
                {
                    "title": c.title,
                    "content": c.content,
                    "source": c.source,
                    "confidence": c.confidence,
                }
                for c in citations
            ]

            logger.info(f"Generated response for session {chat_session.id}")
            return response, sources

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    def _build_user_prompt(
        self,
        user_message: str,
        selected_text: Optional[str],
        citations,
        history: List[ChatMessage],
    ) -> str:
        """Build user prompt with context."""
        parts = []

        # Add chat history if exists
        if history:
            parts.append("Recent conversation:\n")
            for msg in history[-5:]:  # Last 5 messages
                prefix = "User" if msg.role == "user" else "Assistant"
                parts.append(f"{prefix}: {msg.content[:200]}...\n")
            parts.append("\n")

        # Add selected text context
        if selected_text:
            parts.append(f"Selected text from chapter:\n\"{selected_text}\"\n\n")

        # Add user question
        parts.append(f"User's question: {user_message}\n\n")

        # Add RAG context
        if citations:
            parts.append("Reference material:\n")
            for i, citation in enumerate(citations, 1):
                parts.append(f"{i}. {citation.title}:\n{citation.content}\n\n")

        return "".join(parts)

    @staticmethod
    def _format_rag_context(citations) -> str:
        """Format RAG citations for LLM context."""
        if not citations:
            return ""

        parts = ["Reference Material:\n"]
        for i, citation in enumerate(citations, 1):
            parts.append(f"\n[{i}] {citation.title}\n")
            parts.append(f"Content: {citation.content}\n")
            parts.append(f"Source: {citation.source}\n")

        return "".join(parts)
