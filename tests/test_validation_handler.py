from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_validate_user_success() -> None:
    payload = {
        "username": "valid_user",
        "age": 25,
        "email": "valid@example.com",
        "password": "superpass",
        "phone": "+79990000000",
    }

    response = client.post("/validate-user", json=payload)

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_validate_user_invalid_payload_returns_custom_422() -> None:
    payload = {
        "username": "bad_user",
        "age": 18,
        "email": "not-an-email",
        "password": "123",
    }

    response = client.post("/validate-user", json=payload)

    assert response.status_code == 422

    body = response.json()
    assert body["error"] == "Validation error"
    assert body["code"] == 422

    fields = {item["field"] for item in body["details"]}
    assert {"age", "email", "password"}.issubset(fields)
