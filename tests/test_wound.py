"""Tests for wound dressing endpoints."""
import pytest
from httpx import AsyncClient, ASGITransport
from main import app
from database.db import engine, Base


@pytest.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def auth_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        reg = await c.post("/api/auth/register", json={
            "name": "Test", "email": "wound@test.com", "password": "pass123",
        })
        token = reg.json()["access_token"]
        c.headers["Authorization"] = f"Bearer {token}"
        yield c


@pytest.mark.asyncio
async def test_predict_wound(auth_client):
    res = await auth_client.post("/api/wound/predict", json={
        "polymer_type": "alginate",
        "polymer_ratio": 0.5,
        "plasticizer_content": 15.0,
        "film_thickness": 1.0,
    })
    assert res.status_code == 200
    data = res.json()
    assert "mechanical_strength" in data
    assert "swelling_ratio" in data
    assert "degradation_rate" in data
    assert "recommendation" in data
    assert data["mechanical_strength"] > 0


@pytest.mark.asyncio
async def test_predict_wound_invalid_polymer(auth_client):
    res = await auth_client.post("/api/wound/predict", json={
        "polymer_type": "unknown",
        "polymer_ratio": 0.5,
        "plasticizer_content": 15.0,
        "film_thickness": 1.0,
    })
    assert res.status_code == 400


@pytest.mark.asyncio
async def test_optimize_wound(auth_client):
    res = await auth_client.post("/api/wound/optimize", json={
        "polymer_type": "chitosan",
        "target": "balanced",
    })
    assert res.status_code == 200
    data = res.json()
    assert "best_formulation" in data
    assert "all_results" in data
    assert len(data["all_results"]) > 0


@pytest.mark.asyncio
async def test_wound_history(auth_client):
    # First make a prediction
    await auth_client.post("/api/wound/predict", json={
        "polymer_type": "cellulose",
        "polymer_ratio": 0.7,
        "plasticizer_content": 20.0,
        "film_thickness": 2.0,
    })
    res = await auth_client.get("/api/wound/history")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    assert data[0]["polymer_type"] == "cellulose"
