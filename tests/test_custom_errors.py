from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_custom_exception_a_handler() -> None:
    response = client.get("/exceptions/a", params={"value": -1})

    assert response.status_code == 409
    assert response.json() == {
        "error": "Value must be greater than or equal to 0",
        "code": 409,
    }


def test_custom_exception_b_handler() -> None:
    response = client.get("/exceptions/b/999")

    assert response.status_code == 404
    assert response.json() == {
        "error": "Resource with id=999 was not found",
        "code": 404,
    }
