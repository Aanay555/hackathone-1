"""FastAPI dependency injection for authentication."""

import logging
from typing import Annotated, Optional

from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession

from textbook_agent.auth.auth_service import AuthService
from textbook_agent.db.database import get_db_manager
from textbook_agent.db.models import User

logger = logging.getLogger(__name__)


async def get_db_session() -> AsyncSession:
    """
    Get database session dependency.

    Yields:
        AsyncSession for database operations
    """
    db_manager = get_db_manager()
    async for session in db_manager.get_session():
        yield session


async def get_auth_service() -> AuthService:
    """
    Get auth service dependency.

    Returns:
        AuthService instance
    """
    from textbook_agent.core.config import get_settings

    settings = get_settings()
    config = AuthService.AuthConfig(
        secret_key=settings.secret_key,
        algorithm=settings.algorithm,
        access_token_expire_minutes=settings.access_token_expire_minutes,
    )
    return AuthService(config)


def _extract_token(authorization: Optional[str] = Header(None)) -> str:
    """
    Extract JWT token from Authorization header.

    Args:
        authorization: Authorization header value

    Returns:
        JWT token

    Raises:
        HTTPException: If header format is invalid
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError("Invalid auth scheme")
        return token
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Use 'Bearer <token>'",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    token: Annotated[str, Depends(_extract_token)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    """
    Get current authenticated user from JWT token.

    Args:
        token: JWT token from request header
        session: Database session
        auth_service: Authentication service

    Returns:
        User object

    Raises:
        HTTPException: If token is invalid or user not found
    """
    # Verify token
    payload = auth_service.verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user ID from token
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token claims",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    try:
        user_id = int(user_id)
        user = await auth_service.get_user_by_id(session, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token format",
            headers={"WWW-Authenticate": "Bearer"},
        )


# Convenient type annotation for current user dependency
CurrentUser = Annotated[User, Depends(get_current_user)]
