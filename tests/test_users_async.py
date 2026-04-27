import pytest
import pytest_asyncio
from faker import Faker
from httpx import ASGITransport, AsyncClient

from app.main import app, reset_users_store


@pytest.fixture(autouse=True)
def isolate_store() -> None:
    reset_users_store()
    yield
    reset_users_store()


@pytest.fixture
def fake() -> Faker:
    return Faker()


@pytest_asyncio.fixture
async def async_client() -> AsyncClient:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


@pytest.mark.asyncio
async def test_create_user_async_returns_201(
    async_client: AsyncClient, fake: Faker
) -> None:
    payload = {"username": fake.user_name(), "age": 18}

    response = await async_client.post("/users", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["username"] == payload["username"]
    assert body["age"] == payload["age"]


@pytest.mark.asyncio
async def test_get_existing_user_async_returns_200(
    async_client: AsyncClient, fake: Faker
) -> None:
    payload = {"username": fake.user_name(), "age": 45}
    created = (await async_client.post("/users", json=payload)).json()

    response = await async_client.get(f"/users/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


@pytest.mark.asyncio
async def test_get_non_existing_user_async_returns_404(
    async_client: AsyncClient,
) -> None:
    response = await async_client.get("/users/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


@pytest.mark.asyncio
async def test_delete_existing_user_async_returns_204(
    async_client: AsyncClient, fake: Faker
) -> None:
    payload = {"username": fake.user_name(), "age": 33}
    created = (await async_client.post("/users", json=payload)).json()

    response = await async_client.delete(f"/users/{created['id']}")

    assert response.status_code == 204
    assert response.text == ""


@pytest.mark.asyncio
async def test_repeated_delete_user_async_returns_404(
    async_client: AsyncClient, fake: Faker
) -> None:
    payload = {"username": fake.user_name(), "age": 24}
    created = (await async_client.post("/users", json=payload)).json()

    first_delete = await async_client.delete(f"/users/{created['id']}")
    second_delete = await async_client.delete(f"/users/{created['id']}")

    assert first_delete.status_code == 204
    assert second_delete.status_code == 404
    assert second_delete.json() == {"detail": "User not found"}
