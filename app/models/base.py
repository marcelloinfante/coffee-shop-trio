"""Base model classes for SQLModel entities.

Provides common configuration for all database models including
CamelCase serialization for API responses.
"""

from typing import Any

from sqlmodel import SQLModel

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class OpenAPIDocMixin:
    """Shared helpers for request and response OpenAPI examples."""

    @classmethod
    def openapi_example(cls) -> Any:
        raise NotImplementedError(f"{cls.__name__} must implement openapi_example()")

    @classmethod
    def openapi_examples(
        cls,
        *,
        summary: str = "Example",
        description: str | None = None,
        name: str = "default",
    ) -> dict[str, Any]:
        example = {"summary": summary, "value": cls.openapi_example()}

        if description is not None:
            example["description"] = description

        return {name: example}

    @classmethod
    def openapi_response(
        cls,
        description: str,
        *,
        example: Any | None = None,
    ) -> dict[str, Any]:
        return {
            "description": description,
            "content": {
                "application/json": {
                    "example": cls.openapi_example() if example is None else example
                }
            },
        }


class ErrorResponse(OpenAPIDocMixin, BaseModel):
    """Generic error response payload."""

    detail: str

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {"detail": "Unexpected error"}

    @classmethod
    def openapi_response_with_detail(
        cls, description: str, detail: str
    ) -> dict[str, Any]:
        return cls.openapi_response(description, example={"detail": detail})


class ValidationErrorResponse(OpenAPIDocMixin, BaseModel):
    """FastAPI validation error response payload."""

    detail: list[dict[str, Any]]

    @classmethod
    def openapi_example(cls) -> dict[str, list[dict[str, Any]]]:
        return {
            "detail": [
                {
                    "type": "missing",
                    "loc": ["body", "password"],
                    "msg": "Field required",
                    "input": {"email": "customer@example.com"},
                }
            ]
        }


class BaseSQLModel(OpenAPIDocMixin, SQLModel):
    """Base SQLModel with common configuration.

    Configures all models to:
    - Generate CamelCase aliases for JSON serialization
    - Accept both snake_case and CamelCase field names
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
