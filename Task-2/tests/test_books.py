"""Integration tests for the public API using an isolated SQLite database."""

import httpx
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_library.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


def api_client() -> httpx.AsyncClient:
    """Use HTTPX's current ASGI transport instead of deprecated TestClient."""
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    )


def book_payload(isbn: str = "9780132350884") -> dict:
    return {
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "isbn": isbn,
        "category": "Programming",
        "description": "A practical software development book.",
        "available": True,
    }


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


@pytest.mark.anyio
async def test_health_endpoint() -> None:
    async with api_client() as client:
        assert (await client.get("/health")).json() == {"status": "healthy"}


@pytest.mark.anyio
async def test_create_and_get_book() -> None:
    async with api_client() as client:
        created = await client.post("/api/v1/books", json=book_payload())
        assert created.status_code == 201
        assert created.json()["id"] == 1

        fetched = await client.get("/api/v1/books/1")
        assert fetched.status_code == 200
        assert fetched.json()["title"] == "Clean Code"


@pytest.mark.anyio
async def test_get_all_search_and_pagination() -> None:
    async with api_client() as client:
        await client.post("/api/v1/books", json=book_payload())
        await client.post("/api/v1/books", json=book_payload("9781492052203") | {"title": "Fluent Python"})

        assert len((await client.get("/api/v1/books?skip=0&limit=1")).json()) == 1
        result = await client.get("/api/v1/books?search=fluent")
        assert result.status_code == 200
        assert [item["title"] for item in result.json()] == ["Fluent Python"]


@pytest.mark.anyio
async def test_update_and_delete_book() -> None:
    async with api_client() as client:
        await client.post("/api/v1/books", json=book_payload())
        updated = await client.put("/api/v1/books/1", json={"title": "Clean Code Updated", "available": False})
        assert updated.status_code == 200
        assert updated.json()["available"] is False

        deleted = await client.delete("/api/v1/books/1")
        assert deleted.status_code == 204
        assert deleted.content == b""
        assert (await client.get("/api/v1/books/1")).status_code == 404


@pytest.mark.anyio
async def test_duplicate_isbn_and_invalid_input() -> None:
    async with api_client() as client:
        await client.post("/api/v1/books", json=book_payload())
        duplicate = await client.post("/api/v1/books", json=book_payload())
        assert duplicate.status_code == 409
        assert duplicate.json()["detail"] == "A book with this ISBN already exists."

        invalid = await client.post("/api/v1/books", json={"title": ""})
        assert invalid.status_code == 422


@pytest.mark.anyio
async def test_missing_book_returns_404() -> None:
    async with api_client() as client:
        assert (await client.get("/api/v1/books/999")).status_code == 404
