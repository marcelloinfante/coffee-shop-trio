from enum import Enum
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class EnvironmentEnum(str, Enum):
    PRODUCTION = "PRODUCTION"
    DEVELOPMENT = "DEVELOPMENT"


class Settings(BaseSettings):
    secret_key: str = "123456789"
    allow_origins: list[str] = ["*"]
    environment: EnvironmentEnum = EnvironmentEnum.DEVELOPMENT
    database_url: str = "postgresql+asyncpg://starship:starship@db:5432/starship"
    hash_algorithm: str = "HS256"
    admin_secret_key: str = "360"
    access_token_expire_minutes: int = 360
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_url: str = "http://localhost:8000/api/v1/auth/google"


settings = Settings()
