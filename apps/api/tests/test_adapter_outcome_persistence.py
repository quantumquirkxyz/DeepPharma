import os

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import create_access_token, password_hash
from app.database import Base, get_db
from app.main import app
from app.models import CentroSalud, Medicamento, PrediccionRiesgo, Usuario

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_risk_prediction_persists_adapter_outcome_for_later_reads(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db = TestingSession()
    medicine = Medicamento(id=1, nombre="Medicamento de prueba")
    center = CentroSalud(id=1, nombre="Centro de prueba")
    user = Usuario(
        username="test.user",
        hashed_password=password_hash.hash("test-password"),
        rol="farmaceutico",
    )
    user.centros.append(center)
    db.add_all([medicine, center, user])
    db.commit()
    db.close()

    headers = {
        "Authorization": (
            "Bearer "
            + create_access_token(
                "test.user", ["inventory:read", "inventory:write", "alerts:manage"]
            )
        )
    }
    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)
    created = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 1},
        headers=headers,
    )
    assert created.status_code == 201

    response = client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10&adapter_outcome=TIMEOUT",
        headers=headers,
    )
    assert response.status_code == 200
    prediction_id = response.json()[0]["id"]
    replay = client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10&adapter_outcome=TIMEOUT",
        headers=headers,
    )
    assert replay.status_code == 200
    assert replay.json()[0]["id"] == prediction_id

    db = TestingSession()
    prediction = db.get(PrediccionRiesgo, prediction_id)
    assert prediction is not None
    assert prediction.adapter_outcome == "TIMEOUT"
    db.close()
