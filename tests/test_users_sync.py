import pytest
from fastapi.testclient import TestClient

from app.main import app, reset_users_store

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolate_store() -> None:
    reset_users_store()
    yield
    reset_users_store()


def test_create_user_returns_201() -> None:
    response = client.post("/users", json={"username": "alice", "age": 22})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "username": "alice", "age": 22}


def test_get_existing_user_returns_200() -> None:
    created = client.post("/users", json={"username": "bob", "age": 30}).json()

    response = client.get(f"/users/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_user_returns_404() -> None:
    response = client.get("/users/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_existing_user_returns_204() -> None:
    created = client.post("/users", json={"username": "kate", "age": 27}).json()

    response = client.delete(f"/users/{created['id']}")

    assert response.status_code == 204
    assert response.text == ""


def test_delete_missing_user_returns_404() -> None:
    response = client.delete("/users/1")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
