"""Authentication module."""

from textbook_agent.auth.auth_service import (
    AuthService,
    AuthConfig,
    TokenResponse,
    UserResponse,
)
from textbook_agent.auth.dependencies import (
    get_db_session,
    get_auth_service,
    get_current_user,
    CurrentUser,
)

__all__ = [
    "AuthService",
    "AuthConfig",
    "TokenResponse",
    "UserResponse",
    "get_db_session",
    "get_auth_service",
    "get_current_user",
    "CurrentUser",
]
