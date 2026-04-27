"""Tests for cardiac fibrosis endpoints."""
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
            "name": "Test", "email": "cardiac@test.com", "password": "pass123",
        })
        token = reg.json()["access_token"]
        c.headers["Authorization"] = f"Bearer {token}"
        yield c


@pytest.mark.asyncio
async def test_predict_cardiac(auth_client):
    res = await auth_client.post("/api/cardiac/predict", json={
        "collagen_volume_fraction": 15.0,
        "tgf_beta": 50.0,
        "mmp2_level": 200.0,
        "timp1_level": 150.0,
        "arsenic_exposure_years": 5.0,
        "ejection_fraction": 55.0,
        "lv_mass_index": 95.0,
        "e_a_ratio": 1.2,
    })
    assert res.status_code == 200
    data = res.json()
    assert data["risk_level"] in ["Low", "Moderate", "High"]
    assert 0 <= data["confidence_score"] <= 100
    assert "feature_importances" in data
    assert "explanation" in data


@pytest.mark.asyncio
async def test_predict_cardiac_high_risk(auth_client):
    """Test with high-risk parameters."""
    res = await auth_client.post("/api/cardiac/predict", json={
        "collagen_volume_fraction": 55.0,
        "tgf_beta": 350.0,
        "mmp2_level": 700.0,
        "timp1_level": 600.0,
        "arsenic_exposure_years": 30.0,
        "ejection_fraction": 25.0,
        "lv_mass_index": 200.0,
        "e_a_ratio": 2.3,
    })
    assert res.status_code == 200
    data = res.json()
    assert data["risk_level"] in ["Moderate", "High"]


@pytest.mark.asyncio
async def test_cardiac_history(auth_client):
    await auth_client.post("/api/cardiac/predict", json={
        "collagen_volume_fraction": 15.0,
        "tgf_beta": 50.0,
        "mmp2_level": 200.0,
        "timp1_level": 150.0,
        "arsenic_exposure_years": 5.0,
        "ejection_fraction": 55.0,
        "lv_mass_index": 95.0,
        "e_a_ratio": 1.2,
    })
    res = await auth_client.get("/api/cardiac/history")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
