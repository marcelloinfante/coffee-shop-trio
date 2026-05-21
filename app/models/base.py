"""Base model classes for SQLModel entities.

Provides common configuration for all database models including
CamelCase serialization for API responses.
"""

from sqlmodel import SQLModel

from pydantic import ConfigDict
from pydantic.alias_generators import to_camel


class BaseSQLModel(SQLModel):
    """Base SQLModel with common configuration.
    
    Configures all models to:
    - Generate CamelCase aliases for JSON serialization
    - Accept both snake_case and CamelCase field names
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
