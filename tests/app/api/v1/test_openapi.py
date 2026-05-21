from app.api.v1 import app


def test_login_route_openapi_examples():
    app.openapi_schema = None
    schema = app.openapi()

    login_operation = schema["paths"]["/auth/login"]["post"]
    request_example = login_operation["requestBody"]["content"]["application/json"][
        "examples"
    ]["default"]["value"]
    success_example = login_operation["responses"]["200"]["content"][
        "application/json"
    ]["example"]
    error_example = login_operation["responses"]["401"]["content"]["application/json"][
        "example"
    ]

    assert login_operation["summary"] == "Login with email and password"
    assert request_example == {
        "email": "customer@example.com",
        "password": "strong-password-123",
    }
    assert (
        success_example["accessToken"]
        == "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.example.payload"
    )
    assert success_example["user"]["authType"] == "JWT"
    assert error_example == {"detail": "Incorrect username or password"}


def test_create_order_route_openapi_examples():
    app.openapi_schema = None
    schema = app.openapi()

    create_order_operation = schema["paths"]["/orders"]["post"]
    request_example = create_order_operation["requestBody"]["content"][
        "application/json"
    ]["examples"]["default"]["value"]
    response_example = create_order_operation["responses"]["201"]["content"][
        "application/json"
    ]["example"]

    assert create_order_operation["summary"] == "Create a new order"
    assert request_example == {
        "items": [
            {
                "productId": "11111111-1111-1111-1111-111111111111",
                "variationId": "22222222-2222-2222-2222-222222222222",
            }
        ]
    }
    assert response_example["totalPrice"] == 5.75
    assert response_example["items"][0]["product"]["name"] == "Latte"
    assert response_example["items"][0]["variation"]["name"] == "Large"
