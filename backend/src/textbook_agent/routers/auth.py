"""Authentication API endpoints."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from textbook_agent.auth.auth_service import AuthService, TokenResponse, UserResponse
from textbook_agent.auth.dependencies import (
    get_auth_service,
    get_current_user,
    get_db_session,
    CurrentUser,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["authentication"])


# ===========================
# Request/Response Models
# ===========================


class SignupRequest(BaseModel):
    """User signup request."""

    email: EmailStr
    name: str
    password: str

    class Config:
        example = {
            "email": "user@example.com",
            "name": "John Doe",
            "password": "securepassword123",
        }


class LoginRequest(BaseModel):
    """User login request."""

    email: EmailStr
    password: str

    class Config:
        example = {
            "email": "user@example.com",
            "password": "securepassword123",
        }


# ===========================
# Endpoints
# ===========================


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    request: SignupRequest,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    """
    Register a new user.

    Args:
        request: Signup request with email, name, and password
        session: Database session
        auth_service: Authentication service

    Returns:
        JWT access token

    Raises:
        HTTPException: If email already exists or validation fails
    """
    try:
        # Register user
        user = await auth_service.register_user(
            session,
            email=request.email,
            name=request.name,
            password=request.password,
        )

        # Create JWT token
        token = auth_service.create_access_token(data={"sub": str(user.id)})

        logger.info(f"User registered successfully: {request.email}")

        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=auth_service.config.access_token_expire_minutes * 60,
        )

    except ValueError as e:
        logger.warning(f"Signup failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register user",
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    """
    Authenticate user and get JWT token.

    Args:
        request: Login request with email and password
        session: Database session
        auth_service: Authentication service

    Returns:
        JWT access token

    Raises:
        HTTPException: If credentials are invalid
    """
    try:
        # Authenticate user
        user = await auth_service.authenticate_user(
            session,
            email=request.email,
            password=request.password,
        )

        if not user:
            logger.warning(f"Login failed for email: {request.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        # Create JWT token
        token = auth_service.create_access_token(data={"sub": str(user.id)})

        logger.info(f"User logged in: {request.email}")

        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=auth_service.config.access_token_expire_minutes * 60,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to authenticate user",
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: CurrentUser,
):
    """
    Get current authenticated user information.

    Args:
        current_user: Current user from authentication

    Returns:
        User information (without password)
    """
    return UserResponse.from_orm(current_user)
