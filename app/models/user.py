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
    JWT = "JWT"
    GOOGLE = "GOOGLE"


class RoleEnum(str, Enum):
    MANAGER = "manager"
    CUSTOMER = "customer"


class UserBase(BaseSQLModel):
    email: EmailStr = Field(index=True, sa_type=AutoString, max_length=255)
    first_name: str = Field(max_length=50)
    last_name: str = Field(max_length=50)


class User(UserBase, table=True):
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
    password: str


class UserLogin(BaseSQLModel):
    email: EmailStr
    password: str


class UserRead(UserBase):
    id: UUID

    role: RoleEnum
    auth_type: AuthTypeEnum

    created_at: datetime
    updated_at: datetime


class UserSession(BaseSQLModel):
    user: UserRead
    access_token: str


class UserToken(BaseModel):
    token_type: Literal["bearer"] = "bearer"
    access_token: str


class UserUpdate(BaseSQLModel):
    first_name: str | None = Field(default=None, max_length=50)
    last_name: str | None = Field(default=None, max_length=50)


class GoogleLogin(BaseSQLModel):
    url: str = (
        f"https://accounts.google.com/o/oauth2/auth?response_type=code&client_id={settings.google_client_id}&redirect_uri={settings.google_redirect_url}&scope=openid%20profile%20email&access_type=offline"
    )


class GoogleAuth(BaseModel):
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
