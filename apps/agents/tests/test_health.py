from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_agents_health() -> None:
    response = client.get("/api/v1/agents/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_agents_ready() -> None:
    response = client.get("/api/v1/agents/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
