"""Tests for authentication endpoints."""
import pytest
from httpx import AsyncClient, ASGITransport
from main import app
from database.db import init_db, engine, Base


@pytest.fixture(autouse=True)
async def setup_db():
    """Reset database for each test."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_register(client):
    res = await client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "test1234",
    })
    assert res.status_code == 201
    data = res.json()
    assert "access_token" in data
    assert data["user_name"] == "Test User"
    assert data["user_email"] == "test@example.com"


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    await client.post("/api/auth/register", json={
        "name": "User1", "email": "dup@test.com", "password": "pass123",
    })
    res = await client.post("/api/auth/register", json={
        "name": "User2", "email": "dup@test.com", "password": "pass456",
    })
    assert res.status_code == 409


@pytest.mark.asyncio
async def test_login(client):
    await client.post("/api/auth/register", json={
        "name": "Login User", "email": "login@test.com", "password": "pass123",
    })
    res = await client.post("/api/auth/login", json={
        "email": "login@test.com", "password": "pass123",
    })
    assert res.status_code == 200
    assert "access_token" in res.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/auth/register", json={
        "name": "User", "email": "wp@test.com", "password": "correct",
    })
    res = await client.post("/api/auth/login", json={
        "email": "wp@test.com", "password": "wrong",
    })
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_get_profile(client):
    reg = await client.post("/api/auth/register", json={
        "name": "Profile User", "email": "profile@test.com", "password": "pass123",
    })
    token = reg.json()["access_token"]
    res = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json()["name"] == "Profile User"


@pytest.mark.asyncio
async def test_protected_without_token(client):
    res = await client.get("/api/auth/me")
    assert res.status_code in [401, 403]
