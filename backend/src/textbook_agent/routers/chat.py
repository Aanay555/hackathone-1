"""Chat API endpoints."""

import logging
from typing import Annotated, Optional, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from textbook_agent.auth.dependencies import (
    CurrentUser,
    get_db_session,
    get_auth_service,
)
from textbook_agent.services.chat_service import ChatService
from textbook_agent.db.models import User, ChatSession, ChatMessage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


# ===========================
# Request/Response Models
# ===========================


class ChatSessionResponse(BaseModel):
    """Chat session response."""

    id: int
    user_id: int
    chapter_id: str
    title: str
    created_at: str
    updated_at: str
    is_archived: bool

    class Config:
        from_attributes = True


class ChatMessageResponse(BaseModel):
    """Chat message response."""

    id: int
    session_id: int
    role: str  # "user" or "assistant"
    content: str
    selected_text: Optional[str] = None
    sources: Optional[List[dict]] = None
    created_at: str

    class Config:
        from_attributes = True


class SendMessageRequest(BaseModel):
    """Send message request."""

    message: str
    selected_text: Optional[str] = None

    class Config:
        example = {
            "message": "What is the main concept in this section?",
            "selected_text": "The key idea is...",
        }


class SendMessageResponse(BaseModel):
    """Send message response."""

    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse


# ===========================
# Helper Functions
# ===========================


async def get_chat_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    auth_service: Annotated[object, Depends(get_auth_service)],
) -> ChatService:
    """Get chat service dependency."""
    # Import here to avoid circular imports
    from textbook_agent.utils.llm_client import LLMClient
    from textbook_agent.services.rag_service import RAGService
    from textbook_agent.core.config import get_settings

    settings = get_settings()

    # Initialize LLM client
    llm_client = LLMClient(api_key=settings.claude_api_key)

    # Initialize RAG service (mock for now)
    rag_service = RAGService(qdrant_client=None)

    return ChatService(llm_client, rag_service, auth_service)


# ===========================
# Endpoints
# ===========================


@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    chapter_id: str,
    current_user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """
    Create a new chat session for a chapter.

    Args:
        chapter_id: Chapter ID
        current_user: Current authenticated user
        session: Database session
        chat_service: Chat service

    Returns:
        Created ChatSession
    """
    try:
        chat_session = await chat_service.create_session(
            session=session,
            user_id=current_user.id,
            chapter_id=chapter_id,
        )
        return chat_session
    except Exception as e:
        logger.error(f"Error creating chat session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create chat session",
        )


@router.get("/chapters/{chapter_id}/session", response_model=ChatSessionResponse)
async def get_or_create_session(
    chapter_id: str,
    current_user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """
    Get existing session for chapter or create new one.

    Args:
        chapter_id: Chapter ID
        current_user: Current authenticated user
        session: Database session
        chat_service: Chat service

    Returns:
        ChatSession
    """
    try:
        chat_session = await chat_service.get_or_create_session(
            session=session,
            user_id=current_user.id,
            chapter_id=chapter_id,
        )
        return chat_session
    except Exception as e:
        logger.error(f"Error getting/creating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get or create session",
        )


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(
    session_id: int,
    current_user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """
    Get chat session by ID.

    Args:
        session_id: Chat session ID
        current_user: Current authenticated user
        session: Database session
        chat_service: Chat service

    Returns:
        ChatSession

    Raises:
        HTTPException: If session not found or unauthorized
    """
    try:
        chat_session = await chat_service.get_session(
            session=session,
            session_id=session_id,
            user_id=current_user.id,
        )

        if not chat_session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found",
            )

        return chat_session
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get session",
        )


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_session_messages(
    session_id: int,
    current_user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """
    Get chat history for a session.

    Args:
        session_id: Chat session ID
        current_user: Current authenticated user
        session: Database session
        chat_service: Chat service

    Returns:
        List of ChatMessage objects

    Raises:
        HTTPException: If session not found or unauthorized
    """
    try:
        # Verify session ownership
        chat_session = await chat_service.get_session(
            session=session,
            session_id=session_id,
            user_id=current_user.id,
        )

        if not chat_session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found",
            )

        # Get messages
        messages = await chat_service.get_session_history(
            session=session,
            session_id=session_id,
        )

        return messages
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session messages: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get messages",
        )


@router.post("/sessions/{session_id}/messages", response_model=SendMessageResponse)
async def send_message(
    session_id: int,
    request: SendMessageRequest,
    current_user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """
    Send a message to chat session and get AI response.

    Args:
        session_id: Chat session ID
        request: Message request
        current_user: Current authenticated user
        session: Database session
        chat_service: Chat service

    Returns:
        User and assistant messages

    Raises:
        HTTPException: If session not found or error occurs
    """
    try:
        # Verify session ownership
        chat_session = await chat_service.get_session(
            session=session,
            session_id=session_id,
            user_id=current_user.id,
        )

        if not chat_session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found",
            )

        # Save user message
        user_message = await chat_service.add_message(
            session=session,
            session_id=session_id,
            role="user",
            content=request.message,
            selected_text=request.selected_text,
        )

        # Generate AI response
        response_text, sources = await chat_service.generate_response(
            session=session,
            chat_session=chat_session,
            user_message=request.message,
            selected_text=request.selected_text,
        )

        # Save assistant message
        assistant_message = await chat_service.add_message(
            session=session,
            session_id=session_id,
            role="assistant",
            content=response_text,
            sources=sources,
        )

        return SendMessageResponse(
            user_message=user_message,
            assistant_message=assistant_message,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message",
        )


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def archive_session(
    session_id: int,
    current_user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """
    Archive a chat session.

    Args:
        session_id: Chat session ID
        current_user: Current authenticated user
        session: Database session
        chat_service: Chat service

    Raises:
        HTTPException: If session not found or unauthorized
    """
    try:
        success = await chat_service.archive_session(
            session=session,
            session_id=session_id,
            user_id=current_user.id,
        )

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found",
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error archiving session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to archive session",
        )
