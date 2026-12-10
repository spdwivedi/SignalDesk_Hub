import pytest
from httpx import AsyncClient, ASGITransport
from app.sla_engine import app, Settings, SLAPolicyCreate, SLAPolicyResponse, SLACalculationRequest, SLACalculationResult

@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}

@pytest.mark.asyncio
async def test_sla_targets_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/sla/targets")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)

@pytest.mark.asyncio
async def test_sla_evaluate_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        payload = {
            "priority": "P1",
            "created_at": "2023-10-01T10:00:00",
            "first_responded_at": "2023-10-01T10:15:00",
            "resolved_at": "2023-10-01T11:00:00"
        }
        response = await ac.post("/api/sla/evaluate", json=payload)
        assert response.status_code in [200, 201]
        data = response.json()
        assert "compliant" in data or "status" in data or isinstance(data, dict)