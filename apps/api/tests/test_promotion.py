import os
from itertools import pairwise

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import create_access_token, password_hash
from app.database import Base, get_db
from app.main import app
from app.models import CentroSalud, Usuario

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
Session = sessionmaker(bind=engine)
Base.metadata.create_all(engine)


def override_get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    app.dependency_overrides[get_db] = override_get_db
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
    db = Session()
    db.add(
        Usuario(
            username="ml",
            hashed_password=password_hash.hash("pw"),
            rol="administrador_sistema",
            activo=True,
        )
    )
    db.commit()
    db.close()
    yield
    app.dependency_overrides.pop(get_db, None)


def headers(*scopes):
    return {"Authorization": f"Bearer {create_access_token('ml', list(scopes))}"}


def headers_for(username, *scopes):
    return {"Authorization": f"Bearer {create_access_token(username, list(scopes))}"}


def add_user(db, username, center):
    user = Usuario(
        username=username,
        hashed_password=password_hash.hash("pw"),
        rol="ingeniero_ml",
        activo=True,
        centros=[center],
    )
    db.add(user)
    db.commit()
    return user


def start_payload(**overrides):
    payload = {
        "model_version": "model-1",
        "dataset_version": "dataset-1",
        "metrics": {"accuracy": 0.92, "f1": 0.9},
        "required_columns": ["stock", "date"],
        "available_columns": ["stock", "date"],
        "influential_variables": ["stock"],
    }
    payload.update(overrides)
    return payload


def test_happy_path_requires_human_review_then_promotes_and_rolls_back():
    response = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(),
        headers=headers("inventory:read"),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDIENTE_REVISION"
    assert body["origin"] == "MODELO_ML"
    assert body["trace_id"]

    promoted = client.post(
        f"/api/v1/promotions/runs/{body['run_id']}/promote",
        json={"approved": True, "reason": "revisado por ingeniería"},
        headers=headers("models:promote"),
    )
    assert promoted.status_code == 200
    assert promoted.json()["status"] == "APROBADO"

    rolled_back = client.post(
        f"/api/v1/promotions/runs/{body['run_id']}/rollback",
        json={"reason": "degradación detectada"},
        headers=headers("models:promote"),
    )
    assert rolled_back.status_code == 200
    assert rolled_back.json()["status"] == "ROLLBACK"
    assert len(rolled_back.json()["history"]) >= 5


def test_list_promotions_returns_backend_contract():
    created = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(),
        headers=headers("inventory:read"),
    )
    assert created.status_code == 201

    response = client.get("/api/v1/promotions/runs", headers=headers("inventory:read"))
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["run_id"] == created.json()["run_id"]
    assert body[0]["model_version"] == "model-1"
    assert body[0]["actor"] == "ml"


def test_validation_rejection_is_durable():
    response = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(available_columns=["stock"]),
        headers=headers("inventory:read"),
    )
    assert response.status_code == 201
    assert response.json()["status"] == "RECHAZADO"
    assert "missing_required_columns" in response.json()["reason"]


def test_configured_fallback_is_explicit_and_reviewable():
    response = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(
            model_available=False, fallback_enabled=True, fallback_approved=True
        ),
        headers=headers("inventory:read"),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDIENTE_REVISION"
    assert body["origin"] == "FALLBACK_DETERMINISTA"
    assert body["result"]["metrics"] == {"baseline": 1.0}


def test_unconfigured_fallback_blocks_without_publishing():
    response = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(model_available=False),
        headers=headers("inventory:read"),
    )
    assert response.status_code == 201
    assert response.json()["status"] == "BLOQUEADO"
    assert response.json()["result"]["decision"] == "RECHAZAR"


def test_center_scope_hides_foreign_runs_and_rejects_foreign_start():
    db = Session()
    center_one = CentroSalud(id=1, nombre="Centro 1")
    center_two = CentroSalud(id=2, nombre="Centro 2")
    db.add_all([center_one, center_two])
    db.commit()
    ml_user = db.query(Usuario).filter_by(username="ml").one()
    ml_user.centros.append(center_one)
    add_user(db, "other", center_two)
    db.commit()

    created = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(records=[{"centro_salud_id": 1}]),
        headers=headers("inventory:read"),
    )
    assert created.status_code == 201
    run_id = created.json()["run_id"]

    assert (
        client.get(
            "/api/v1/promotions/runs", headers=headers_for("other", "inventory:read")
        ).json()
        == []
    )
    assert (
        client.get(
            f"/api/v1/promotions/runs/{run_id}",
            headers=headers_for("other", "inventory:read"),
        ).status_code
        == 404
    )
    denied = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(records=[{"centro_salud_id": 2}]),
        headers=headers("inventory:read"),
    )
    assert denied.status_code == 403
    db.close()


def test_approval_requires_mutation_scope_and_publish_is_separate():
    created = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(),
        headers=headers("inventory:read"),
    )
    run_id = created.json()["run_id"]
    assert (
        client.post(
            f"/api/v1/promotions/runs/{run_id}/approve",
            json={"approved": True, "reason": "ok"},
            headers=headers("inventory:read"),
        ).status_code
        == 403
    )
    approved = client.post(
        f"/api/v1/promotions/runs/{run_id}/approve",
        json={"approved": True, "reason": "ok"},
        headers=headers("models:promote"),
    )
    assert approved.json()["status"] == "APROBADO"
    published = client.post(
        f"/api/v1/promotions/runs/{run_id}/publish",
        json={"reason": "publicar"},
        headers=headers("models:promote"),
    )
    assert published.json()["status"] == "PROMOVIDO"
    assert published.json()["history"][-1]["node"] == "promotion"


def test_idempotency_replays_and_rejects_changed_start():
    key = "promotion-start-1"
    first = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(),
        headers={**headers("inventory:read"), "Idempotency-Key": key},
    )
    replay = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(),
        headers={**headers("inventory:read"), "Idempotency-Key": key},
    )
    conflict = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(model_version="other"),
        headers={**headers("inventory:read"), "Idempotency-Key": key},
    )
    assert first.status_code == replay.status_code == 201
    assert replay.json()["run_id"] == first.json()["run_id"]
    assert conflict.status_code == 409


def test_audit_history_is_hash_chained():
    created = client.post(
        "/api/v1/promotions/runs",
        json=start_payload(),
        headers=headers("inventory:read"),
    )
    run_id = created.json()["run_id"]
    approved = client.post(
        f"/api/v1/promotions/runs/{run_id}/approve",
        json={"approved": True, "reason": "ok"},
        headers=headers("models:promote"),
    )
    history = approved.json()["history"]
    assert all(event["event_hash"] for event in history)
    for previous, current in pairwise(history):
        assert current["previous_hash"] == previous["event_hash"]
