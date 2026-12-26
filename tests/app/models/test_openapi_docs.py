import pytest

from app.models.base import BaseSQLModel, ErrorResponse, ValidationErrorResponse
from app.models.user import GoogleAuth


def test_base_sql_model_openapi_example_requires_implementation():
    with pytest.raises(
        NotImplementedError, match=r"BaseSQLModel must implement openapi_example\(\)"
    ):
        BaseSQLModel.openapi_example()


def test_openapi_examples_includes_optional_description():
    examples = ValidationErrorResponse.openapi_examples(
        summary="Invalid request",
        description="A required field is missing.",
        name="validation-error",
    )

    assert examples == {
        "validation-error": {
            "summary": "Invalid request",
            "description": "A required field is missing.",
            "value": ValidationErrorResponse.openapi_example(),
        }
    }


def test_error_response_openapi_response_uses_default_example():
    response = ErrorResponse.openapi_response("Unexpected failure")

    assert response == {
        "description": "Unexpected failure",
        "content": {
            "application/json": {
                "example": {"detail": "Unexpected error"},
            }
        },
    }


def test_google_auth_openapi_example_returns_expected_payload():
    assert GoogleAuth.openapi_example() == {
        "id": "google-oauth-subject-id",
        "email": "customer@example.com",
        "given_name": "Ada",
        "family_name": "Lovelace",
    }
