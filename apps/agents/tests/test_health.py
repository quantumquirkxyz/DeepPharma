from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_agents_health() -> None:
    response = client.get("/api/v1/agents/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["X-Trace-Id"]
    assert response.headers["X-Correlation-Id"]


def test_agents_ready() -> None:
    response = client.get("/api/v1/agents/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_dataset_validation_requires_idempotency_key() -> None:
    response = client.post(
        "/api/v1/agents/dataset-validation",
        json={"version": "v1", "fuente": "test", "registros": []},
        headers={"Authorization": "Bearer test-token"},
    )

    assert response.status_code == 422
