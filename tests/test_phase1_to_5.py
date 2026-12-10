import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_placeholder():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
