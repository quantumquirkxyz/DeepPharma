import pytest
from test_health import (
    TestingSession,
    auth_headers,
    client,
    override_get_db,
    reset_database,  # noqa: F401
    seed_reference_data,
)

from app.database import get_db
from app.main import app
from app.models import CentroSalud, InventarioActual, Medicamento


@pytest.fixture(autouse=True)
def use_health_database():
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.pop(get_db, None)


@pytest.mark.usefixtures("reset_database")
def test_cu03_manual_run_tracks_states_and_indeterminate_result():
    seed_reference_data()
    created = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 5},
        headers=auth_headers(),
    )
    assert created.status_code == 201

    response = client.post(
        "/api/v1/risk/runs",
        json={"origin": "MANUAL", "unidades_consumidas": None, "dias_validos": None},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["run_state"] == "COMPLETADO"
    assert body["origin"] == "MANUAL"
    assert body["indeterminados"] == 1
    assert body["resultados"][0]["risk_level"] == "INDETERMINADO"
    assert body["resultados"][0]["risk_result_state"] == "INDETERMINADO"

    fetched = client.get(f"/api/v1/risk/runs/{body['run_id']}", headers=auth_headers())
    assert fetched.status_code == 200
    assert fetched.json()["resultados"][0]["risk_result_state"] == "INDETERMINADO"


@pytest.mark.usefixtures("reset_database")
def test_cu04_dashboard_filters_prioritize_and_has_explicit_empty_state():
    seed_reference_data()
    assert (
        client.post(
            "/api/v1/inventory",
            json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 5},
            headers=auth_headers(),
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
            headers=auth_headers(),
        ).status_code
        == 200
    )

    dashboard = client.get(
        "/api/v1/alerts/dashboard?nivel=CRITICO", headers=auth_headers()
    )
    assert dashboard.status_code == 200
    assert dashboard.json()["estado"] == "DATOS"
    assert dashboard.json()["items"][0]["risk_level"] == "CRITICO"
    assert dashboard.json()["items"][0]["accion_sugerida"].find("compra") >= 0

    empty = client.get("/api/v1/alerts/dashboard?nivel=OK", headers=auth_headers())
    assert empty.status_code == 200
    assert empty.json()["estado"] == "VACIO"


@pytest.mark.usefixtures("reset_database")
def test_cu04_critical_query_is_prioritized_and_detail_is_auditable():
    seed_reference_data()
    db = TestingSession()
    db.add(Medicamento(id=2, nombre="Segundo medicamento"))
    db.commit()
    db.close()
    for medication_id, stock in ((1, 5), (2, 20)):
        assert (
            client.post(
                "/api/v1/inventory",
                json={
                    "medicamento_id": medication_id,
                    "centro_salud_id": 1,
                    "stock_actual": stock,
                },
                headers=auth_headers(),
            ).status_code
            == 201
        )
    assert (
        client.post(
            "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
            headers=auth_headers(),
        ).status_code
        == 200
    )

    response = client.get("/api/v1/alerts?nivel=CRITICO", headers=auth_headers())
    assert response.status_code == 200
    assert response.json()[0]["risk_level"] == "CRITICO"
    alert_id = response.json()[0]["id"]
    detail = client.get(f"/api/v1/alerts/{alert_id}", headers=auth_headers())
    assert detail.status_code == 200
    assert {
        "risk_level",
        "risk_origin",
        "dias_cobertura",
        "vigencia",
        "accion_sugerida",
    } <= detail.json().keys()


@pytest.mark.usefixtures("reset_database")
def test_cu04_valid_and_invalid_review_are_audited_without_invalid_mutation():
    seed_reference_data()
    client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 5},
        headers=auth_headers(),
    )
    client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
        headers=auth_headers(),
    )
    alert_id = client.get("/api/v1/alerts", headers=auth_headers()).json()[0]["id"]

    valid = client.patch(
        f"/api/v1/alerts/{alert_id}",
        json={
            "estado": "RECONOCIDA",
            "observacion": "Contexto validado",
            "correlation_id": "review-1",
        },
        headers=auth_headers(),
    )
    assert valid.status_code == 200
    assert valid.json()["estado"] == "RECONOCIDA"
    invalid = client.patch(
        f"/api/v1/alerts/{alert_id}",
        json={"estado": "RESUELTA", "observacion": "Salta transición"},
        headers=auth_headers(),
    )
    assert invalid.status_code == 409
    history = client.get(f"/api/v1/alerts/{alert_id}/history", headers=auth_headers())
    assert len(history.json()) == 1
    assert history.json()[0]["estado_nuevo"] == "RECONOCIDA"


@pytest.mark.usefixtures("reset_database")
def test_cu04_empty_report_is_not_query_error_and_explicit_medium_filter_works():
    seed_reference_data()
    empty = client.get("/api/v1/reports/alerts", headers=auth_headers())
    assert empty.status_code == 200
    assert empty.json()["status"] == "VACIO"
    error = client.get("/api/v1/reports/not-a-report", headers=auth_headers())
    assert error.status_code == 404
    assert error.json()["code"] == "HTTP_ERROR"
    assert error.json()["message"] != "VACIO"

    client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 20},
        headers=auth_headers(),
    )
    client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
        headers=auth_headers(),
    )
    medium = client.get("/api/v1/alerts?nivel=MEDIO", headers=auth_headers())
    assert medium.status_code == 200
    assert medium.json()[0]["risk_level"] == "MEDIO"


@pytest.mark.usefixtures("reset_database")
def test_cu04_center_scope_hides_foreign_center_and_rejects_foreign_run():
    seed_reference_data()
    db = TestingSession()
    db.add(CentroSalud(id=2, nombre="Centro restringido"))
    db.commit()
    db.add(InventarioActual(medicamento_id=1, centro_salud_id=2, stock_actual=5))
    db.commit()
    db.close()

    assert (
        client.get("/api/v1/alerts?centro_salud_id=2", headers=auth_headers()).json()
        == []
    )
    denied = client.post(
        "/api/v1/risk/runs",
        json={"origin": "MANUAL", "centro_salud_id": 2},
        headers=auth_headers(),
    )
    assert denied.status_code == 403


@pytest.mark.usefixtures("reset_database")
def test_cu03_failed_run_preserves_previous_prediction_as_outdated():
    seed_reference_data()
    client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 5},
        headers=auth_headers(),
    )
    first = client.post(
        "/api/v1/risk/runs",
        json={"origin": "MANUAL", "unidades_consumidas": 10, "dias_validos": 10},
        headers=auth_headers(),
    )
    assert first.status_code == 201
    failed = client.post(
        "/api/v1/risk/runs",
        json={"origin": "MANUAL", "model_available": False},
        headers=auth_headers(),
    )
    assert failed.status_code == 201
    body = failed.json()
    assert body["run_state"] == "FALLIDO"
    assert body["resultados"][0]["vigencia"] == "DESACTUALIZADO"
    assert body["resultados"][0]["inventory_state"] == "DESACTUALIZADO"
    assert (
        body["resultados"][0]["prediccion_id"]
        == first.json()["resultados"][0]["prediccion_id"]
    )
