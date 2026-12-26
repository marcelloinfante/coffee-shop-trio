"""Application configuration management using Pydantic settings.

This module defines application settings loaded from environment variables
and provides configuration for database, authentication, and external services.
"""

from enum import Enum
from dotenv import load_dotenv
from pydantic import SecretStr
from pydantic_settings import BaseSettings

load_dotenv()


class EnvironmentEnum(str, Enum):
    """Enumeration of supported application environments.

    Attributes:
        PRODUCTION: Production environment with full security and optimizations.
        DEVELOPMENT: Development environment with debug features enabled.
    """

    PRODUCTION = "PRODUCTION"
    DEVELOPMENT = "DEVELOPMENT"


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    This class defines all configuration parameters for the application,
    including database connection, authentication secrets, CORS settings,
    and external service credentials.

    Attributes:
        secret_key: Secret key for JWT token signing.
        allow_origins: List of allowed origins for CORS.
        environment: Current application environment (PRODUCTION/DEVELOPMENT).
        database_url: Database connection string.
        hash_algorithm: Algorithm used for JWT token hashing.
        admin_secret_key: Secret key for admin authentication.
        access_token_expire_minutes: Token expiration time in minutes.
        google_client_id: Google OAuth client ID.
        google_client_secret: Google OAuth client secret.
        google_redirect_url: Callback URL for Google OAuth.
    """

    secret_key: SecretStr = SecretStr("123456789")
    allow_origins: list[str] = ["*"]
    environment: EnvironmentEnum = EnvironmentEnum.DEVELOPMENT
    database_url: str = "postgresql+asyncpg://coffeeshop:coffeeshop@db:5432/coffeeshop"
    hash_algorithm: str = "HS256"
    admin_secret_key: SecretStr = SecretStr("11111111111111111111111111111111")
    access_token_expire_minutes: int = 360
    google_client_id: SecretStr = SecretStr("")
    google_client_secret: SecretStr = SecretStr("")
    google_redirect_url: str = "http://localhost:8000/api/v1/auth/google"


settings = Settings()
