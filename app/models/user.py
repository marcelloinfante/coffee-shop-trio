"""User models for authentication and user management.

Defines database models and schemas for user accounts, authentication,
and user-related operations.
"""

from enum import Enum
from datetime import datetime

from uuid import UUID, uuid4
from typing import Literal

from pydantic import BaseModel, EmailStr
from sqlmodel import AutoString, Column, Field, Relationship
from sqlalchemy import UniqueConstraint, DateTime, func

from app.config import settings

from app.models.base import BaseSQLModel


class AuthTypeEnum(str, Enum):
    """Authentication type enumeration.
    
    Attributes:
        JWT: Standard JWT token authentication.
        GOOGLE: Google OAuth authentication.
    """
    JWT = "JWT"
    GOOGLE = "GOOGLE"


class RoleEnum(str, Enum):
    """User role enumeration.
    
    Attributes:
        MANAGER: Manager role with elevated permissions.
        CUSTOMER: Standard customer role.
    """
    MANAGER = "manager"
    CUSTOMER = "customer"


class UserBase(BaseSQLModel):
    """Base user model with common user fields.
    
    Attributes:
        email: User's email address (indexed for fast lookup).
        first_name: User's first name.
        last_name: User's last name.
    """
    email: EmailStr = Field(index=True, sa_type=AutoString, max_length=255)
    first_name: str = Field(max_length=50)
    last_name: str = Field(max_length=50)


class User(UserBase, table=True):
    """User database model.
    
    Represents a user account in the database with authentication credentials,
    role information, and relationships to orders.
    
    Attributes:
        id: Unique user identifier (UUID).
        role: User's role (CUSTOMER or MANAGER).
        hashed_password: Bcrypt hashed password (None for OAuth users).
        auth_type: Authentication method used (JWT or GOOGLE).
        orders: List of orders placed by this user.
        created_at: Timestamp when user was created.
        updated_at: Timestamp when user was last updated.
    """
    __table_args__ = (UniqueConstraint("email"),)

    id: UUID | None = Field(default_factory=uuid4, primary_key=True, unique=True)

    role: RoleEnum = RoleEnum.CUSTOMER
    hashed_password: str | None = None
    auth_type: AuthTypeEnum = AuthTypeEnum.JWT

    orders: list["Order"] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )

    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=True,
        ),
    )


class UserRegister(UserBase):
    """Schema for user registration.
    
    Attributes:
        password: Plain text password (will be hashed before storage).
    """
    password: str


class UserLogin(BaseSQLModel):
    """Schema for user login credentials.
    
    Attributes:
        email: User's email address.
        password: User's password.
    """
    email: EmailStr
    password: str


class UserRead(UserBase):
    """Schema for reading user data (API responses).
    
    Includes all user information except sensitive fields like password.
    
    Attributes:
        id: User's unique identifier.
        role: User's role.
        auth_type: Authentication type used.
        created_at: Account creation timestamp.
        updated_at: Last update timestamp.
    """
    id: UUID

    role: RoleEnum
    auth_type: AuthTypeEnum

    created_at: datetime
    updated_at: datetime


class UserSession(BaseSQLModel):
    """Schema for authenticated user session.
    
    Returned after successful login or registration.
    
    Attributes:
        user: User information.
        access_token: JWT access token for authentication.
    """
    user: UserRead
    access_token: str


class UserToken(BaseModel):
    """OAuth2-compatible token response.
    
    Attributes:
        token_type: Always 'bearer' for OAuth2.
        access_token: JWT access token.
    """
    token_type: Literal["bearer"] = "bearer"
    access_token: str


class UserUpdate(BaseSQLModel):
    """Schema for updating user profile.
    
    All fields are optional to allow partial updates.
    
    Attributes:
        first_name: Updated first name.
        last_name: Updated last name.
    """
    first_name: str | None = Field(default=None, max_length=50)
    last_name: str | None = Field(default=None, max_length=50)


class GoogleLogin(BaseSQLModel):
    """Schema for Google OAuth login URL.
    
    Attributes:
        url: Google OAuth authorization URL.
    """
    url: str = (
        f"https://accounts.google.com/o/oauth2/auth?response_type=code&client_id={settings.google_client_id}&redirect_uri={settings.google_redirect_url}&scope=openid%20profile%20email&access_type=offline"
    )


class GoogleAuth(BaseModel):
    """Schema for Google OAuth user information.
    
    Contains user data received from Google OAuth.
    
    Attributes:
        id: Google user ID.
        email: User's email from Google.
        given_name: User's first name from Google.
        family_name: User's last name from Google.
    """
    id: str
    email: EmailStr
    given_name: str
    family_name: str


from app.models.order import Order

User.model_rebuild()
UserBase.model_rebuild()
UserRead.model_rebuild()
UserUpdate.model_rebuild()
UserSession.model_rebuild()
UserRegister.model_rebuild()
