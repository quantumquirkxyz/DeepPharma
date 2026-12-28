"""Focused tests for the auditable risk and alert lifecycle (issue #66).

Covers acceptance criteria:
1. Low-stock input yields durable run with origin/version/limitations/traceId.
2. Transition records actor/reason/previous-new state and immutable history.
3. Invalid/unauthorized requests make no state change.
4. Dashboard/detail distinguish operational baseline from clinical/institutional claims.
5. Focused tests pass.

Shares the SQLite TestClient and database session from test_health.py so both
modules operate against the same in-memory database when run together.
"""

import os

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

import pytest
from test_health import (
    TestingSession,
    auth_headers,
    client,
    seed_reference_data,
)

from app.auth import create_access_token, password_hash
from app.models import (
    AlertaDesabastecimiento,
    CentroSalud,
    PrediccionRiesgo,
    RevisionAlerta,
    Usuario,
)


def run_risk_evaluation(
    *,
    stock: int,
    headers: dict[str, str] | None = None,
    query: str = "unidades_consumidas=10&dias_validos=10",
):
    request_headers = headers or auth_headers()
    seed_reference_data()
    created = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": stock},
        headers=request_headers,
    )
    assert created.status_code == 201
    evaluated = client.post(
        f"/api/v1/risk/evaluate?{query}",
        headers=request_headers,
    )
    assert evaluated.status_code == 200
    return evaluated


# --- AC1: Low-stock input yields durable run with origin/version/limitations/traceId ---


def test_low_stock_yields_durable_run_with_origin_version_coverage_traceid() -> None:
    evaluated = run_risk_evaluation(stock=5)
    prediction = evaluated.json()[0]
    assert prediction["nivel"] == "CRITICA"
    assert prediction["modelo_version"] == "baseline-rules-1"
    assert (
        prediction["modelCardRef"]
        == "docs/architecture/model-cards.md#baseline-rules-1"
    )
    assert prediction["origen"] == "BASELINE_DETERMINISTA"
    assert prediction["traceId"]
    # dias_cobertura is the coverage limitation; present and > 0 when consumption data exists
    assert prediction["dias_cobertura"] is not None
    assert prediction["dias_cobertura"] > 0
    assert prediction["limitaciones"] == []

    db = TestingSession()
    persisted = db.get(PrediccionRiesgo, prediction["id"])
    assert persisted is not None
    assert (
        persisted.trace_id == prediction["traceId"]
        and persisted.origen == "BASELINE_DETERMINISTA"
        and persisted.modelo_version == "baseline-rules-1"
        and persisted.dias_cobertura == prediction["dias_cobertura"]
    )
    db.close()

    # Durable: a CRITICAL alert was persisted
    alerts = client.get("/api/v1/alerts", headers=auth_headers())
    assert alerts.status_code == 200
    assert alerts.json()[0]["nivel"] == "CRITICA"
    assert alerts.json()[0]["estado"] == "NUEVA"


def test_missing_consumption_records_indeterminate_limitation() -> None:
    evaluated = run_risk_evaluation(stock=5, query="")
    prediction = evaluated.json()[0]
    # Without consumption data coverage is indeterminate: a declared limitation
    assert prediction["nivel"] == "INDETERMINADO"
    assert prediction["dias_cobertura"] is None
    assert prediction["limitaciones"] == [
        "Cobertura indeterminada: faltan unidades_consumidas o dias_validos"
    ]
    assert prediction["origen"] == "BASELINE_DETERMINISTA"
    assert prediction["traceId"]


# --- AC2: Transition records actor/reason/previous-new state and immutable history ---


def test_alert_transition_records_actor_reason_and_immutable_history() -> None:
    run_risk_evaluation(stock=1)
    alerts = client.get("/api/v1/alerts", headers=auth_headers()).json()
    alert_id = next(item["id"] for item in alerts if item["estado"] == "NUEVA")

    updated = client.patch(
        f"/api/v1/alerts/{alert_id}",
        json={"estado": "RECONOCIDA", "observacion": "Revisada por farmacia"},
        headers=auth_headers(),
    )
    assert updated.status_code == 200
    assert updated.json()["estado"] == "RECONOCIDA"

    history = client.get(f"/api/v1/alerts/{alert_id}/history", headers=auth_headers())
    assert history.status_code == 200
    revision = history.json()[0]
    assert revision["actor"] == "test.user"
    assert revision["estado_anterior"] == "NUEVA"
    assert revision["estado_nuevo"] == "RECONOCIDA"
    assert revision["observacion"] == "Revisada por farmacia"
    assert revision["traceId"]
    assert revision["previous_hash"] is None
    assert revision["integrity_hash"]

    db = TestingSession()
    stored_revision = db.get(RevisionAlerta, revision["id"])
    stored_revision.observacion = "tampered"
    with pytest.raises(ValueError):
        db.commit()
    db.rollback()
    with pytest.raises(ValueError):
        db.delete(stored_revision)
        db.commit()
    db.rollback()
    db.close()


# --- AC3: Invalid/unauthorized requests make no state change ---


def test_invalid_transition_makes_no_state_change() -> None:
    run_risk_evaluation(stock=1)
    db = TestingSession()
    alert = (
        db.query(AlertaDesabastecimiento)
        .order_by(AlertaDesabastecimiento.id.desc())
        .first()
    )
    before_state = alert.estado
    before_count = db.query(RevisionAlerta).filter_by(alerta_id=alert.id).count()
    db.close()

    # NUEVA -> RESUELTA is not a permitted transition
    response = client.patch(
        f"/api/v1/alerts/{alert.id}",
        json={"estado": "RESUELTA", "observacion": "invalid from NUEVA"},
        headers=auth_headers(),
    )
    assert response.status_code == 409

    db = TestingSession()
    current = db.get(AlertaDesabastecimiento, alert.id)
    after_state = current.estado
    after_count = db.query(RevisionAlerta).filter_by(alerta_id=alert.id).count()
    db.close()
    assert after_state == before_state
    assert after_count == before_count


def test_unauthorized_alert_transition_makes_no_state_change() -> None:
    seed_reference_data()
    db = TestingSession()
    centro = db.get(CentroSalud, 1)
    if centro is None:
        centro = CentroSalud(id=1, nombre="Centro de prueba")
        db.add(centro)
        db.flush()
    unauthorized_user = Usuario(
        username="no-alerts.user",
        hashed_password=password_hash.hash("test-password"),
        rol="administrador_farmacia",
    )
    unauthorized_user.centros.append(centro)
    db.add(unauthorized_user)
    db.commit()
    db.close()
    token = create_access_token("no-alerts.user", ["inventory:read", "inventory:write"])

    unauthorized_headers = {"Authorization": f"Bearer {token}"}
    run_risk_evaluation(stock=1, headers=unauthorized_headers)
    alerts = client.get("/api/v1/alerts", headers=unauthorized_headers).json()
    alert_id = next(item["id"] for item in alerts if item["estado"] == "NUEVA")

    response = client.patch(
        f"/api/v1/alerts/{alert_id}",
        json={"estado": "RECONOCIDA", "observacion": "unauthorized"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403

    db = TestingSession()
    current = db.get(AlertaDesabastecimiento, alert_id)
    assert current.estado == "NUEVA"
    assert db.query(RevisionAlerta).filter_by(alerta_id=alert_id).count() == 0
    db.close()


def test_invalid_alert_payload_and_related_unauthorized_reads_do_not_mutate() -> None:
    evaluated = run_risk_evaluation(stock=1)
    alert_id = client.get("/api/v1/alerts", headers=auth_headers()).json()[0]["id"]
    invalid = client.patch(
        f"/api/v1/alerts/{alert_id}",
        json={"estado": "RECONOCIDA", "observacion": ""},
        headers=auth_headers(),
    )
    assert invalid.status_code == 422
    assert (
        client.get("/api/v1/alerts", headers=auth_headers()).json()[0]["estado"]
        == "NUEVA"
    )
    assert evaluated.json()[0]["nivel"] == "CRITICA"

    token = create_access_token("unscoped", ["inventory:read"])
    response = client.get(
        f"/api/v1/alerts/{alert_id}/history",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code in {401, 404}


# --- AC4: Dashboard/detail distinguish operational baseline from clinical/institutional claims ---


def test_prediction_exposes_baseline_origin_not_clinical_claim() -> None:
    evaluated = run_risk_evaluation(stock=5)
    prediction = evaluated.json()[0]
    # Operational baseline origin; not a clinical or institutional claim
    assert prediction["origen"] == "BASELINE_DETERMINISTA"
    assert "clinico" not in prediction["origen"].lower()
    assert "institucional" not in prediction["origen"].lower()
    assert prediction["modelo_version"] == "baseline-rules-1"
    assert prediction["traceId"]


# --- AC5: Focused tests pass (end-to-end lifecycle) ---


def test_full_risk_alert_lifecycle_end_to_end() -> None:
    """End-to-end: low stock -> prediction -> alert -> transition -> history -> immutable."""
    evaluated = run_risk_evaluation(stock=3)
    assert evaluated.json()[0]["nivel"] == "CRITICA"

    alerts = client.get("/api/v1/alerts", headers=auth_headers()).json()
    alert_id = alerts[0]["id"]
    assert alerts[0]["estado"] == "NUEVA"

    updated = client.patch(
        f"/api/v1/alerts/{alert_id}",
        json={"estado": "RECONOCIDA", "observacion": "Revisada"},
        headers=auth_headers(),
    )
    assert updated.status_code == 200

    history = client.get(f"/api/v1/alerts/{alert_id}/history", headers=auth_headers())
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["integrity_hash"]
