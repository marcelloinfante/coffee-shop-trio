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

from app.models.base import BaseSQLModel, OpenAPIDocMixin


class AuthTypeEnum(str, Enum):
    """Authentication type enumeration."""

    JWT = "JWT"
    GOOGLE = "GOOGLE"


class RoleEnum(str, Enum):
    """User role enumeration."""

    MANAGER = "manager"
    CUSTOMER = "customer"


class UserBase(BaseSQLModel):
    """Base user model with common user fields."""

    email: EmailStr = Field(
        index=True,
        sa_type=AutoString,
        max_length=255,
        description="User email address.",
    )
    first_name: str = Field(max_length=50, description="User first name.")
    last_name: str = Field(max_length=50, description="User last name.")


class User(UserBase, table=True):
    """User database model.

    Represents a user account in the database with authentication credentials,
    role information, and relationships to orders.
    """

    __table_args__ = (UniqueConstraint("email"),)

    id: UUID | None = Field(
        default_factory=uuid4,
        primary_key=True,
        unique=True,
        description="Unique user identifier.",
    )

    role: RoleEnum = Field(
        default=RoleEnum.CUSTOMER,
        description="User role.",
    )
    hashed_password: str | None = Field(
        default=None,
        description="Bcrypt hashed password. OAuth users may not have one.",
    )
    auth_type: AuthTypeEnum = Field(
        default=AuthTypeEnum.JWT,
        description="Authentication method used by the user.",
    )

    orders: list["Order"] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )

    created_at: datetime | None = Field(
        default=None,
        description="Timestamp when the user was created.",
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        description="Timestamp when the user was last updated.",
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=datetime.now,
            nullable=True,
        ),
    )


class UserRegister(UserBase):
    """Schema for user registration."""

    password: str = Field(
        description="Plain text password. It is hashed before storage."
    )

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "email": "customer@example.com",
            "firstName": "Ada",
            "lastName": "Lovelace",
            "password": "strong-password-123",
        }


class UserLogin(BaseSQLModel):
    """Schema for user login credentials."""

    email: EmailStr = Field(description="User email address.")
    password: str = Field(description="User password.")

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "email": "customer@example.com",
            "password": "strong-password-123",
        }


class UserRead(UserBase):
    """Schema for reading user data (API responses).

    Includes all user information except sensitive fields like password.
    """

    id: UUID = Field(description="Unique user identifier.")

    role: RoleEnum = Field(description="User role.")
    auth_type: AuthTypeEnum = Field(description="Authentication type used.")

    created_at: datetime = Field(description="Timestamp when the account was created.")
    updated_at: datetime = Field(description="Timestamp when the account was last updated.")

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "id": "0f1b2c3d-4e5f-4678-9abc-def012345678",
            "email": "customer@example.com",
            "firstName": "Ada",
            "lastName": "Lovelace",
            "role": "customer",
            "authType": "JWT",
            "createdAt": "2026-05-21T09:30:00Z",
            "updatedAt": "2026-05-21T09:30:00Z",
        }


class UserSession(BaseSQLModel):
    """Schema for authenticated user session.

    Returned after successful login or registration.
    """

    user: UserRead = Field(description="Authenticated user information.")
    access_token: str = Field(description="JWT access token for authentication.")

    @classmethod
    def openapi_example(cls) -> dict[str, object]:
        return {
            "user": UserRead.openapi_example(),
            "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.example.payload",
        }


class UserTokenRequest(OpenAPIDocMixin, BaseModel):
    """Documentation-only schema for the OAuth2 password form body."""

    username: EmailStr = Field(description="User email address.")
    password: str = Field(description="User password.")

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "username": "customer@example.com",
            "password": "strong-password-123",
        }

    @classmethod
    def openapi_request_body(cls) -> dict[str, object]:
        return {
            "required": True,
            "content": {
                "application/x-www-form-urlencoded": {
                    "example": cls.openapi_example()
                }
            },
        }


class UserToken(OpenAPIDocMixin, BaseModel):
    """OAuth2-compatible token response."""

    token_type: Literal["bearer"] = Field(
        default="bearer",
        description="OAuth2 token type.",
    )
    access_token: str = Field(description="JWT access token.")

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "token_type": "bearer",
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.example.payload",
        }


class UserUpdate(BaseSQLModel):
    """Schema for updating user profile.

    All fields are optional to allow partial updates.
    """

    first_name: str | None = Field(
        default=None,
        max_length=50,
        description="Updated first name.",
    )
    last_name: str | None = Field(
        default=None,
        max_length=50,
        description="Updated last name.",
    )

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "firstName": "Grace",
            "lastName": "Hopper",
        }


class GoogleLogin(BaseSQLModel):
    """Schema for Google OAuth login URL."""

    url: str = Field(
        default=(
            f"https://accounts.google.com/o/oauth2/auth?response_type=code&client_id={settings.google_client_id.get_secret_value()}&redirect_uri={settings.google_redirect_url}&scope=openid%20profile%20email&access_type=offline"
        ),
        description="Google OAuth authorization URL.",
    )

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {"url": cls().url}


class GoogleAuth(OpenAPIDocMixin, BaseModel):
    """Schema for Google OAuth user information.

    Contains user data received from Google OAuth.
    """

    id: str = Field(description="Google user identifier.")
    email: EmailStr = Field(description="User email returned by Google OAuth.")
    given_name: str = Field(description="User first name returned by Google OAuth.")
    family_name: str = Field(description="User last name returned by Google OAuth.")

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "id": "google-oauth-subject-id",
            "email": "customer@example.com",
            "given_name": "Ada",
            "family_name": "Lovelace",
        }


from app.models.order import Order

User.model_rebuild()
UserBase.model_rebuild()
UserRead.model_rebuild()
UserUpdate.model_rebuild()
UserSession.model_rebuild()
UserRegister.model_rebuild()
