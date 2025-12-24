"""Authentication service for user management and JWT tokens."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from textbook_agent.db.models import User

logger = logging.getLogger(__name__)

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthConfig:
    """Authentication configuration."""

    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
    ):
        """
        Initialize auth config.

        Args:
            secret_key: Secret key for JWT signing
            algorithm: JWT algorithm (default: HS256)
            access_token_expire_minutes: Token expiration time in minutes
        """
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class UserResponse(BaseModel):
    """User response model (no password)."""

    id: int
    email: str
    name: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AuthService:
    """Service for user authentication and JWT token management."""

    def __init__(self, config: AuthConfig):
        """
        Initialize auth service.

        Args:
            config: Authentication configuration
        """
        self.config = config

    # ===========================
    # Password Hashing
    # ===========================

    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash password using bcrypt.

        Args:
            password: Plain text password

        Returns:
            Hashed password
        """
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Verify password against hash.

        Args:
            plain_password: Plain text password
            hashed_password: Hashed password from database

        Returns:
            True if password matches
        """
        return pwd_context.verify(plain_password, hashed_password)

    # ===========================
    # JWT Token Management
    # ===========================

    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """
        Create JWT access token.

        Args:
            data: Claims to encode in token
            expires_delta: Custom expiration time (uses config default if not provided)

        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                minutes=self.config.access_token_expire_minutes
            )

        to_encode.update({"exp": expire})

        encoded_jwt = jwt.encode(
            to_encode,
            self.config.secret_key,
            algorithm=self.config.algorithm,
        )

        logger.debug(f"Created JWT token for user {data.get('sub')}")
        return encoded_jwt

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify and decode JWT token.

        Args:
            token: JWT token string

        Returns:
            Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token,
                self.config.secret_key,
                algorithms=[self.config.algorithm],
            )
            return payload
        except JWTError as e:
            logger.warning(f"Invalid token: {e}")
            return None

    # ===========================
    # User Management
    # ===========================

    async def register_user(
        self,
        session: AsyncSession,
        email: str,
        name: str,
        password: str,
    ) -> User:
        """
        Register new user.

        Args:
            session: Database session
            email: User email
            name: User name
            password: Plain text password

        Returns:
            Created User object

        Raises:
            ValueError: If email already exists
        """
        # Check if user exists
        result = await session.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise ValueError(f"User with email {email} already exists")

        # Create new user
        hashed_password = self.hash_password(password)
        new_user = User(
            email=email,
            name=name,
            hashed_password=hashed_password,
        )

        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)

        logger.info(f"User registered: {email}")
        return new_user

    async def authenticate_user(
        self,
        session: AsyncSession,
        email: str,
        password: str,
    ) -> Optional[User]:
        """
        Authenticate user with email and password.

        Args:
            session: Database session
            email: User email
            password: Plain text password

        Returns:
            User object if authenticated, None otherwise
        """
        result = await session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            logger.warning(f"Authentication failed: user not found ({email})")
            return None

        if not user.is_active:
            logger.warning(f"Authentication failed: user inactive ({email})")
            return None

        if not self.verify_password(password, user.hashed_password):
            logger.warning(f"Authentication failed: invalid password ({email})")
            return None

        # Update last login
        user.last_login = datetime.utcnow()
        await session.commit()
        await session.refresh(user)

        logger.info(f"User authenticated: {email}")
        return user

    async def get_user_by_email(
        self,
        session: AsyncSession,
        email: str,
    ) -> Optional[User]:
        """
        Get user by email.

        Args:
            session: Database session
            email: User email

        Returns:
            User object if found, None otherwise
        """
        result = await session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_user_by_id(
        self,
        session: AsyncSession,
        user_id: int,
    ) -> Optional[User]:
        """
        Get user by ID.

        Args:
            session: Database session
            user_id: User ID

        Returns:
            User object if found, None otherwise
        """
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
