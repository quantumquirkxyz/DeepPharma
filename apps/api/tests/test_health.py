import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import create_access_token, password_hash
from app.database import Base, get_db
from app.main import app
from app.models import (
    AuditoriaLecturaInventario,
    CentroSalud,
    Medicamento,
    Usuario,
    calculate_inventory_read_audit_hash,
)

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


def seed_reference_data() -> None:
    db = TestingSession()
    if db.get(Medicamento, 1) is None:
        db.add(Medicamento(id=1, nombre="Medicamento de prueba"))
    centro = db.get(CentroSalud, 1)
    if centro is None:
        centro = CentroSalud(id=1, nombre="Centro de prueba")
        db.add(centro)
    user = db.query(Usuario).filter_by(username="test.user").one_or_none()
    if user is None:
        user = Usuario(
            username="test.user",
            hashed_password=password_hash.hash("test-password"),
            rol="farmaceutico",
        )
        db.add(user)
        db.flush()
    if centro not in user.centros:
        user.centros.append(centro)
    db.commit()
    db.close()


def auth_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {create_access_token('test.user', ['inventory:read', 'inventory:write', 'alerts:manage'])}"
    }


def dataset_headers(key: str) -> dict[str, str]:
    return {**auth_headers(), "Idempotency-Key": key}


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "deeppharma-api"}


def test_readiness_endpoints_check_database(monkeypatch) -> None:
    monkeypatch.setattr("app.main.database_is_usable", lambda: True)

    for path in ("/ready", "/health/readiness"):
        response = client.get(path)

        assert response.status_code == 200
        assert response.json() == {"status": "ok", "service": "deeppharma-api"}


def test_readiness_endpoints_return_stable_redacted_failure(monkeypatch) -> None:
    monkeypatch.setattr("app.main.database_is_usable", lambda: False)

    for path in ("/ready", "/health/readiness"):
        response = client.get(path, headers={"X-Trace-Id": "readiness-failure"})

        assert response.status_code == 503
        assert response.json() == {
            "code": "READINESS_FAILED",
            "message": "Service dependencies unavailable",
            "details": [],
            "traceId": "readiness-failure",
        }


def test_health_endpoint_is_liveness_only(monkeypatch) -> None:
    monkeypatch.setattr("app.main.database_is_usable", lambda: False)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "deeppharma-api"}


def test_inventory_starts_with_explicit_empty_state() -> None:
    seed_reference_data()
    response = client.get("/api/v1/inventory", headers=auth_headers())

    assert response.status_code == 200
    assert response.json() == []
    db = TestingSession()
    audit = db.query(AuditoriaLecturaInventario).one()
    assert (audit.actor, audit.accion, audit.resultado, audit.centros_autorizados) == (
        "test.user",
        "LISTAR_INVENTARIO",
        "VACIO",
        [1],
    )
    assert audit.integrity_hash
    original_hash = calculate_inventory_read_audit_hash(audit)
    audit.leido_en = audit.leido_en.replace(year=2020)
    assert calculate_inventory_read_audit_hash(audit) != original_hash
    db.close()


def test_inventory_requires_an_explicit_center_scope() -> None:
    db = TestingSession()
    db.add(
        Usuario(
            username="unscoped.user",
            hashed_password=password_hash.hash("test-password"),
            rol="farmaceutico",
        )
    )
    db.commit()
    db.close()
    token = create_access_token(
        "unscoped.user", ["inventory:read", "inventory:write", "alerts:manage"]
    )

    response = client.get(
        "/api/v1/inventory",
        headers={"Authorization": f"Bearer {token}", "X-Trace-Id": "scope-denied"},
    )

    assert response.status_code == 403
    assert response.json()["traceId"] == "scope-denied"
    db = TestingSession()
    audit = db.query(AuditoriaLecturaInventario).one()
    assert (audit.actor, audit.accion, audit.resultado, audit.trace_id) == (
        "unscoped.user",
        "LISTAR_INVENTARIO",
        "DENEGADO_SIN_AMBITO",
        "scope-denied",
    )
    db.close()


def test_inventory_rejects_negative_stock() -> None:
    seed_reference_data()
    response = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": -1},
        headers=auth_headers(),
    )

    assert response.status_code == 422


def test_inventory_creates_valid_update() -> None:
    seed_reference_data()

    response = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 50,
            "periodo": "2026-12",
        },
        headers=auth_headers(),
    )

    assert response.status_code == 201
    assert response.json()["stock_actual"] == 50

    update = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 40,
            "expected_version": 1,
        },
        headers={**auth_headers(), "X-Trace-Id": "latest-inventory-history"},
    )
    assert update.status_code == 201

    current = client.get("/api/v1/inventory", headers=auth_headers())
    assert len(current.json()) == 1
    assert current.json()[0]["stock_actual"] == 40

    history = client.get("/api/v1/inventory/1/history", headers=auth_headers())
    assert history.status_code == 200
    assert [
        (entry["stock_anterior"], entry["stock_nuevo"]) for entry in history.json()
    ] == [
        (0, 50),
        (50, 40),
    ]
    assert {
        key: history.json()[-1][key]
        for key in (
            "medicamento_id",
            "centro_salud_id",
            "periodo",
            "version",
            "estado",
            "actualizado_en",
        )
    } == {
        "medicamento_id": 1,
        "centro_salud_id": 1,
        "periodo": "2026-12",
        "version": 2,
        "estado": "ACTUAL",
        "actualizado_en": history.json()[-1]["actualizado_en"],
    }
    current = client.get(
        "/api/v1/inventory",
        headers={**auth_headers(), "X-Trace-Id": "inventory-read"},
    )
    assert current.status_code == 200
    assert current.json()[0]["estado"] == "ACTUAL"
    assert current.json()[0]["provenance"]["fuente"] == "MANUAL"
    assert current.json()[0]["provenance"]["traceId"] == "latest-inventory-history"
    detail = client.get(
        "/api/v1/inventory/1",
        headers={**auth_headers(), "X-Trace-Id": "inventory-detail"},
    )
    assert detail.status_code == 200
    assert detail.json()["id"] == 1
    assert detail.json()["periodo"] == "2026-12"
    db = TestingSession()
    audit = (
        db.query(AuditoriaLecturaInventario)
        .filter_by(accion="DETALLE_INVENTARIO", trace_id="inventory-detail")
        .one()
    )
    assert audit.integrity_hash
    db.close()


def test_inventory_list_excludes_other_centers() -> None:
    seed_reference_data()
    db = TestingSession()
    other_center = CentroSalud(id=2, nombre="Centro no autorizado")
    db.add(other_center)
    db.flush()
    from app.models import InventarioActual

    db.add(InventarioActual(medicamento_id=1, centro_salud_id=1, stock_actual=10))
    db.add(InventarioActual(medicamento_id=1, centro_salud_id=2, stock_actual=99))
    db.commit()
    db.close()

    response = client.get("/api/v1/inventory", headers=auth_headers())

    assert response.status_code == 200
    assert [item["centro_salud_id"] for item in response.json()] == [1]


def test_inventory_marks_past_period_as_stale() -> None:
    seed_reference_data()

    response = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 50,
            "periodo": "2020-01",
        },
        headers=auth_headers(),
    )

    assert response.status_code == 201
    current = client.get("/api/v1/inventory", headers=auth_headers())
    assert current.status_code == 200
    assert current.json()[0]["estado"] == "DESACTUALIZADO"


def test_inventory_applies_query_filters() -> None:
    seed_reference_data()
    created = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 50,
            "periodo": "2020-01",
        },
        headers=auth_headers(),
    )
    assert created.status_code == 201

    filtered = client.get(
        "/api/v1/inventory",
        params={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "periodo": "2020-01",
            "estado": "DESACTUALIZADO",
        },
        headers=auth_headers(),
    )
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1

    invalid = client.get(
        "/api/v1/inventory",
        params={"estado": "INVALIDO"},
        headers=auth_headers(),
    )
    assert invalid.status_code == 422


def test_inventory_filter_rejects_unauthorized_center() -> None:
    seed_reference_data()

    response = client.get(
        "/api/v1/inventory",
        params={"centro_salud_id": 999},
        headers=auth_headers(),
    )

    assert response.status_code == 403


def test_inventory_rejects_unknown_reference() -> None:
    seed_reference_data()
    response = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 999, "centro_salud_id": 999, "stock_actual": 10},
        headers=auth_headers(),
    )

    assert response.status_code == 404


def test_catalog_lists_medicines_and_health_centers() -> None:
    seed_reference_data()

    medicines = client.get("/api/v1/catalog/medicamentos", headers=auth_headers())
    centers = client.get("/api/v1/catalog/centros-salud", headers=auth_headers())

    assert medicines.status_code == 200
    assert medicines.json()[-1]["nombre"] == "Medicamento de prueba"
    assert centers.status_code == 200
    assert centers.json()[-1]["nombre"] == "Centro de prueba"


def test_inventory_requires_authentication() -> None:
    response = client.get("/api/v1/inventory")

    assert response.status_code == 401


def test_token_endpoint_authenticates_demo_user() -> None:
    seed_reference_data()

    response = client.post(
        "/token",
        data={"username": "test.user", "password": "test-password"},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_token_scopes_follow_user_role() -> None:
    seed_reference_data()
    db = TestingSession()
    db.add(
        Usuario(
            username="ml.user",
            hashed_password=password_hash.hash("ml-password"),
            rol="ingeniero_ml",
        )
    )
    db.commit()
    db.close()

    token_response = client.post(
        "/token",
        data={"username": "ml.user", "password": "ml-password"},
    )
    assert token_response.status_code == 200

    response = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 5},
        headers={"Authorization": f"Bearer {token_response.json()['access_token']}"},
    )
    assert response.status_code == 403


def test_dataset_validation_persists_valid_source() -> None:
    seed_reference_data()
    response = client.post(
        "/api/v1/datasets/validate",
        json={
            "version": "fixture-2026-01",
            "fuente": "fixture-sintetico",
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 25}
            ],
        },
        headers=dataset_headers("dataset-valid-source-1"),
    )

    assert response.status_code == 200
    assert response.json()["estado"] == "VALIDO"
    assert response.json()["errores"] == []


def test_invalid_dataset_does_not_change_inventory() -> None:
    seed_reference_data()
    before = client.get("/api/v1/inventory", headers=auth_headers()).json()
    response = client.post(
        "/api/v1/datasets/validate",
        json={
            "version": "fixture-invalid",
            "fuente": "fixture-sintetico",
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": -2},
                {"medicamento_id": 999, "centro_salud_id": 1, "stock_actual": 5},
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 5},
            ],
        },
        headers=dataset_headers("dataset-invalid-source-1"),
    )

    assert response.status_code == 200
    assert response.json()["estado"] == "RECHAZADO"
    assert {issue["codigo"] for issue in response.json()["errores"]} == {
        "NEGATIVE_STOCK",
        "UNKNOWN_MEDICINE",
        "DUPLICATE_KEY",
    }
    assert client.get("/api/v1/inventory", headers=auth_headers()).json() == before


def test_risk_evaluation_creates_prediction_and_critical_alert() -> None:
    seed_reference_data()
    created = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 5},
        headers=auth_headers(),
    )
    assert created.status_code == 201

    evaluated = client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
        headers=auth_headers(),
    )
    assert evaluated.status_code == 200
    assert evaluated.json()[0]["nivel"] == "CRITICA"
    assert evaluated.json()[0]["modelo_version"] == "baseline-rules-1"
    assert evaluated.json()[0]["adapterOutcome"] == "SIMULADO_REGISTRADO"

    alerts = client.get("/api/v1/alerts", headers=auth_headers())
    assert alerts.status_code == 200
    assert alerts.json()[0]["nivel"] == "CRITICA"
    assert alerts.json()[0]["estado"] == "NUEVA"

    reevaluated = client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
        headers=auth_headers(),
    )
    assert reevaluated.status_code == 200
    assert len(client.get("/api/v1/alerts", headers=auth_headers()).json()) == 1

    alert_id = alerts.json()[0]["id"]
    updated = client.patch(
        f"/api/v1/alerts/{alert_id}",
        json={"estado": "RECONOCIDA", "comentario": "Revisada por farmacia"},
        headers=auth_headers(),
    )
    assert updated.status_code == 200
    assert updated.json()["estado"] == "RECONOCIDA"

    history = client.get(f"/api/v1/alerts/{alert_id}/history", headers=auth_headers())
    assert history.status_code == 200
    assert history.json()[0]["actor"] == "test.user"
    assert history.json()[0]["estado_anterior"] == "NUEVA"


def test_risk_evaluation_same_key_is_concurrent_and_replay_idempotent(tmp_path) -> None:
    from app.models import (
        AlertaDesabastecimiento,
        ApiIdempotency,
        CentroSalud,
        InventarioActual,
        Medicamento,
        NotificacionSimulada,
        PrediccionRiesgo,
        Usuario,
    )

    concurrent_engine = create_engine(
        f"sqlite:///{tmp_path / 'risk-concurrency.db'}",
        connect_args={"check_same_thread": False, "timeout": 30},
    )
    Base.metadata.create_all(concurrent_engine)
    concurrent_session = sessionmaker(bind=concurrent_engine)
    db = concurrent_session()
    center = CentroSalud(id=1, nombre="Centro concurrente")
    user = Usuario(
        username="test.user",
        hashed_password=password_hash.hash("test-password"),
        rol="farmaceutico",
        centros=[center],
    )
    db.add_all([Medicamento(id=1, nombre="Medicamento concurrente"), center, user])
    db.flush()
    db.add(InventarioActual(medicamento_id=1, centro_salud_id=1, stock_actual=5))
    db.commit()
    db.close()

    def override_concurrent_db():
        local_db = concurrent_session()
        try:
            yield local_db
        finally:
            local_db.close()

    previous_override = app.dependency_overrides[get_db]
    app.dependency_overrides[get_db] = override_concurrent_db
    try:
        headers = {
            **auth_headers(),
            "Idempotency-Key": "risk-concurrent-1",
            "X-Trace-Id": "risk-concurrent-trace",
        }
        url = "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10"
        start_latch = Barrier(8)

        def evaluate() -> tuple[int, object]:
            with TestClient(app) as concurrent_client:
                start_latch.wait()
                response = concurrent_client.post(url, headers=headers)
                return response.status_code, response.json()

        # SQLite exercises the same SQLAlchemy savepoint/replay path used by
        # PostgreSQL. No PostgreSQL integration service is configured here.
        with ThreadPoolExecutor(max_workers=8) as executor:
            responses = list(executor.map(lambda _: evaluate(), range(8)))

        assert {status for status, _ in responses} == {200}
        results = [payload for _, payload in responses]
        stable_fields = {
            "id",
            "inventario_id",
            "probabilidad",
            "nivel",
            "horizonte_dias",
            "modelo_version",
            "adapterOutcome",
        }
        assert all(results)
        assert all(payload == results[0] for payload in results)
        assert all(
            [{key: item[key] for key in stable_fields} for item in payload]
            == [{key: item[key] for key in stable_fields} for item in results[0]]
            for payload in results
        )

        db = concurrent_session()
        assert db.query(PrediccionRiesgo).count() == 1
        assert db.query(AlertaDesabastecimiento).count() == 1
        assert db.query(NotificacionSimulada).count() == 1
        assert (
            db.query(ApiIdempotency).filter_by(key=headers["Idempotency-Key"]).count()
            == 1
        )
        db.close()

        with TestClient(app) as concurrent_client:
            replay = concurrent_client.post(url, headers=headers)
        assert replay.status_code == 200
        assert replay.json() == results[0]
    finally:
        app.dependency_overrides[get_db] = previous_override
        concurrent_engine.dispose()


def test_risk_key_locks_are_released_after_each_request() -> None:
    from app import risk

    with risk._risk_key_locks_guard:
        risk._risk_key_locks.clear()

    for index in range(256):
        with risk._risk_evaluation_lock(f"attacker-controlled-{index}"):
            pass

    with risk._risk_key_locks_guard:
        assert risk._risk_key_locks == {}


def test_dataset_rejects_json_types_before_scope_check() -> None:
    seed_reference_data()
    for value in (True, 1.5, "not-an-id"):
        response = client.post(
            "/api/v1/datasets",
            json={
                "version": "bad",
                "fuente": "test",
                "registros": [
                    {"medicamento_id": 1, "centro_salud_id": value, "stock_actual": 1}
                ],
            },
            headers=dataset_headers(f"dataset-type-{value}"),
        )
        assert response.status_code == 422
        assert response.json()["traceId"]


def test_dataset_canonical_endpoints_and_trace_id() -> None:
    seed_reference_data()
    trace_id = "dataset-trace-1"
    created = client.post(
        "/api/v1/datasets",
        json={
            "version": "canonical",
            "fuente": "test",
            "limitaciones": ["synthetic"],
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 2}
            ],
        },
        headers={**dataset_headers("dataset-canonical-1"), "X-Trace-Id": trace_id},
    )
    assert created.status_code == 200
    assert created.headers["X-Trace-Id"] == trace_id
    assert created.json()["traceId"] == trace_id
    listed = client.get("/api/v1/datasets", headers=auth_headers())
    assert listed.status_code == 200
    assert listed.json()[-1]["datasetId"] == created.json()["dataset_id"]
    assert listed.json()[-1]["datos"] == [
        {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 2}
    ]
    assert listed.json()[-1]["limitaciones"] == ["synthetic"]


def test_risk_evaluation_honors_shared_collection_limit() -> None:
    seed_reference_data()
    evaluated = client.post("/api/v1/risk/evaluate?limit=1", headers=auth_headers())
    assert evaluated.status_code == 200
    assert len(evaluated.json()) == 0


def test_revision_alerta_is_append_only() -> None:
    seed_reference_data()
    client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 1},
        headers=auth_headers(),
    )
    client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
        headers=auth_headers(),
    )
    alerts = client.get("/api/v1/alerts", headers=auth_headers()).json()
    alert_id = next((item["id"] for item in alerts if item["estado"] == "NUEVA"), None)
    if alert_id is not None:
        assert (
            client.patch(
                f"/api/v1/alerts/{alert_id}",
                json={"estado": "RECONOCIDA", "observacion": "ok"},
                headers=auth_headers(),
            ).status_code
            == 200
        )
    else:
        alert_id = alerts[0]["id"]
    from sqlalchemy.exc import StatementError

    from app.models import RevisionAlerta

    db = TestingSession()
    revision = db.query(RevisionAlerta).filter_by(alerta_id=alert_id).one()
    revision.observacion = "tampered"
    try:
        db.commit()
        assert False, "append-only revision was mutated"
    except (ValueError, StatementError):
        db.rollback()
    db.delete(revision)
    try:
        db.commit()
        assert False, "append-only revision was deleted"
    except (ValueError, StatementError):
        db.rollback()
    try:
        db.query(RevisionAlerta).filter_by(id=revision.id).update(
            {"observacion": "bulk-tampered"}
        )
        assert False, "append-only revision bulk-updated"
    except ValueError:
        db.rollback()
    db.close()


def test_notification_duplicate_is_idempotent() -> None:
    from app.models import AlertaDesabastecimiento, NotificacionSimulada
    from app.notifications import SimulatedNotificationAdapter

    db = TestingSession()
    alert = db.query(AlertaDesabastecimiento).first()
    if alert is None:
        seed_reference_data()
        client.post(
            "/api/v1/inventory",
            json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 1},
            headers=auth_headers(),
        )
        client.post(
            "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
            headers=auth_headers(),
        )
        db.refresh(alert) if alert is not None else None
        alert = db.query(AlertaDesabastecimiento).first()
    first = SimulatedNotificationAdapter(db).publish_critical(
        alert_id=alert.id, trace_id="t1"
    )
    second = SimulatedNotificationAdapter(db).publish_critical(
        alert_id=alert.id, trace_id="t1"
    )
    assert first.id == second.id
    assert (
        db.query(NotificacionSimulada)
        .filter_by(idempotency_key=first.idempotency_key)
        .count()
        == 1
    )
    db.close()


def test_dataset_projection_never_leaks_another_center() -> None:
    seed_reference_data()
    db = TestingSession()
    other_center = CentroSalud(id=2, nombre="Centro restringido")
    db.add(other_center)
    db.flush()
    from app.models import ConjuntoDatos

    db.add(
        ConjuntoDatos(
            version="multi-center",
            fuente="test",
            estado="VALIDO",
            registros=2,
            errores=0,
            datos=[
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 10},
                {"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": 99},
            ],
        )
    )
    db.commit()
    db.close()

    response = client.get("/api/v1/datasets", headers=auth_headers())
    assert response.status_code == 200
    records = [record for dataset in response.json() for record in dataset["datos"]]
    assert records
    assert all(record["centro_salud_id"] == 1 for record in records)
    assert all(record["stock_actual"] != 99 for record in records)


def test_inventory_history_persists_generated_trace_id() -> None:
    seed_reference_data()
    created = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 7},
        headers=auth_headers(),
    )
    assert created.status_code == 201
    history = client.get("/api/v1/inventory/1/history", headers=auth_headers())
    assert history.status_code == 200
    assert history.json()[-1]["traceId"]


def test_notification_retry_with_new_trace_id_is_idempotent() -> None:
    from app.models import AlertaDesabastecimiento, NotificacionSimulada
    from app.notifications import SimulatedNotificationAdapter

    db = TestingSession()
    alert = db.query(AlertaDesabastecimiento).first()
    if alert is None:
        seed_reference_data()
        client.post(
            "/api/v1/inventory",
            json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 1},
            headers=auth_headers(),
        )
        client.post(
            "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
            headers=auth_headers(),
        )
        alert = db.query(AlertaDesabastecimiento).first()
    first = SimulatedNotificationAdapter(db).publish_critical(
        alert_id=alert.id, trace_id="retry-1"
    )
    second = SimulatedNotificationAdapter(db).publish_critical(
        alert_id=alert.id, trace_id="retry-2"
    )
    assert first.id == second.id
    assert db.query(NotificacionSimulada).filter_by(alerta_id=alert.id).count() == 1
    db.close()


def test_notification_adapter_persists_explicit_failure_outcome() -> None:
    from app.contracts import AdapterOutcome
    from app.models import AlertaDesabastecimiento, NotificacionSimulada
    from app.notifications import SimulatedNotificationAdapter

    db = TestingSession()
    alert = db.query(AlertaDesabastecimiento).first()
    if alert is None:
        seed_reference_data()
        client.post(
            "/api/v1/inventory",
            json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 1},
            headers=auth_headers(),
        )
        client.post(
            "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
            headers=auth_headers(),
        )
        alert = db.query(AlertaDesabastecimiento).first()
    notification = SimulatedNotificationAdapter(db).publish_critical(
        alert_id=alert.id,
        trace_id="timeout-1",
        correlation_id="timeout",
        outcome=AdapterOutcome.TIMEOUT,
    )
    assert notification.resultado == AdapterOutcome.TIMEOUT.value
    assert (
        db.query(NotificacionSimulada)
        .filter_by(id=notification.id, resultado=AdapterOutcome.TIMEOUT.value)
        .count()
        == 1
    )
    db.close()


def test_notification_idempotency_rejects_changed_outcome() -> None:
    from fastapi import HTTPException

    from app.contracts import AdapterOutcome
    from app.models import AlertaDesabastecimiento
    from app.notifications import SimulatedNotificationAdapter

    db = TestingSession()
    alert = db.query(AlertaDesabastecimiento).first()
    if alert is None:
        seed_reference_data()
        client.post(
            "/api/v1/inventory",
            json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 1},
            headers=auth_headers(),
        )
        client.post(
            "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
            headers=auth_headers(),
        )
        alert = db.query(AlertaDesabastecimiento).first()
    adapter = SimulatedNotificationAdapter(db)
    adapter.publish_critical(
        alert_id=alert.id, trace_id="conflict-1", correlation_id="same"
    )
    with pytest.raises(HTTPException):
        adapter.publish_critical(
            alert_id=alert.id,
            trace_id="conflict-2",
            correlation_id="same",
            outcome=AdapterOutcome.TIMEOUT,
        )
    db.close()


def test_cors_allows_real_patch_endpoint() -> None:
    response = client.options(
        "/api/v1/alerts/1",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "PATCH",
        },
    )
    assert response.status_code == 200
    assert "PATCH" in response.headers["access-control-allow-methods"]


def test_allowed_origins_trim_remove_empty_and_deduplicate() -> None:
    from app.main import _parse_allowed_origins

    assert _parse_allowed_origins(
        " https://one.example , ,https://two.example,https://one.example,  "
    ) == ["https://one.example", "https://two.example"]


def test_allowed_origins_does_not_broaden_explicit_values() -> None:
    from app.main import _parse_allowed_origins

    assert _parse_allowed_origins(
        " https://one.example/path , HTTPS://ONE.EXAMPLE "
    ) == [
        "https://one.example/path",
        "HTTPS://ONE.EXAMPLE",
    ]


def test_inventory_rejects_non_integer_center_contract() -> None:
    seed_reference_data()
    for value in (True, 1.0, " 1 ", "1"):
        response = client.post(
            "/api/v1/inventory",
            json={"medicamento_id": 1, "centro_salud_id": value, "stock_actual": 1},
            headers=auth_headers(),
        )
        assert response.status_code == 422


def test_invalid_alert_transition_does_not_mutate() -> None:
    from app.models import AlertaDesabastecimiento, RevisionAlerta

    seed_reference_data()
    client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 1},
        headers=auth_headers(),
    )
    client.post(
        "/api/v1/risk/evaluate?unidades_consumidas=10&dias_validos=10",
        headers=auth_headers(),
    )
    db = TestingSession()
    alert = (
        db.query(AlertaDesabastecimiento)
        .order_by(AlertaDesabastecimiento.id.desc())
        .first()
    )
    before = (
        alert.estado,
        db.query(RevisionAlerta).filter_by(alerta_id=alert.id).count(),
    )
    db.close()

    response = client.patch(
        f"/api/v1/alerts/{alert.id}",
        json={"estado": "RESUELTA", "observacion": "invalid from NUEVA"},
        headers=auth_headers(),
    )
    assert response.status_code == 409
    db = TestingSession()
    current = db.get(AlertaDesabastecimiento, alert.id)
    after = (
        current.estado,
        db.query(RevisionAlerta).filter_by(alerta_id=alert.id).count(),
    )
    db.close()
    assert after == before


def test_valid_dataset_applies_inventory_and_audit_atomically() -> None:
    from app.models import RegistroInventario

    seed_reference_data()
    trace_id = "dataset-apply-trace"
    response = client.post(
        "/api/v1/datasets",
        json={
            "version": "apply-2026-12",
            "fuente": "fixture-sintetico",
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 73}
            ],
        },
        headers={**dataset_headers("dataset-apply-1"), "X-Trace-Id": trace_id},
    )

    assert response.status_code == 200
    assert response.json()["estado"] == "VALIDO"
    inventory = client.get("/api/v1/inventory", headers=auth_headers()).json()
    assert inventory[-1]["stock_actual"] == 73
    db = TestingSession()
    history = (
        db.query(RegistroInventario).order_by(RegistroInventario.id.desc()).first()
    )
    assert history is not None
    assert (history.fuente, history.stock_nuevo, history.trace_id) == (
        "DATASET",
        73,
        trace_id,
    )
    db.close()


def test_dataset_scope_rejects_mixed_centers_before_any_inventory_write() -> None:
    from app.models import CentroSalud, InventarioActual

    seed_reference_data()
    db = TestingSession()
    if db.get(CentroSalud, 2) is None:
        db.add(CentroSalud(id=2, nombre="Centro restringido para dataset"))
        db.commit()
    before = (
        db.query(InventarioActual)
        .filter_by(medicamento_id=1, centro_salud_id=1)
        .one_or_none()
    )
    before_stock = before.stock_actual if before else None
    db.close()

    response = client.post(
        "/api/v1/datasets",
        json={
            "version": "mixed-centers",
            "fuente": "fixture-sintetico",
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 81},
                {"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": 99},
            ],
        },
        headers=dataset_headers("dataset-mixed-centers-1"),
    )

    assert response.status_code == 403
    db = TestingSession()
    after = (
        db.query(InventarioActual)
        .filter_by(medicamento_id=1, centro_salud_id=1)
        .one_or_none()
    )
    assert (after.stock_actual if after else None) == before_stock
    assert (
        db.query(InventarioActual)
        .filter_by(medicamento_id=1, centro_salud_id=2)
        .one_or_none()
        is None
    )
    db.close()


def test_dataset_apply_database_error_rolls_back_dataset_and_inventory(
    monkeypatch,
) -> None:
    from sqlalchemy.exc import SQLAlchemyError

    from app import datasets as datasets_module
    from app.models import ConjuntoDatos, InventarioActual

    seed_reference_data()
    db = TestingSession()
    before_stock = (
        db.query(InventarioActual)
        .filter_by(medicamento_id=1, centro_salud_id=1)
        .one_or_none()
    )
    before_stock_value = before_stock.stock_actual if before_stock else None
    before_datasets = db.query(ConjuntoDatos).count()
    db.close()
    original_apply = datasets_module._apply_valid_records

    def fail_after_apply(records, session, user, trace_id):
        original_apply(records, session, user, trace_id)
        raise SQLAlchemyError("simulated persistence failure")

    monkeypatch.setattr(datasets_module, "_apply_valid_records", fail_after_apply)
    response = client.post(
        "/api/v1/datasets",
        json={
            "version": "rollback-fixture",
            "fuente": "fixture-sintetico",
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 91}
            ],
        },
        headers=dataset_headers("dataset-rollback-1"),
    )

    assert response.status_code == 409
    assert response.json()["traceId"]
    db = TestingSession()
    after = (
        db.query(InventarioActual)
        .filter_by(medicamento_id=1, centro_salud_id=1)
        .one_or_none()
    )
    assert (after.stock_actual if after else None) == before_stock_value
    assert db.query(ConjuntoDatos).count() == before_datasets
    db.close()


def test_inventory_history_is_immutable_and_chain_verifies() -> None:
    from sqlalchemy.exc import StatementError

    from app.models import (
        RegistroInventario,
        calculate_inventory_integrity_hash,
        verify_inventory_chain,
    )

    seed_reference_data()
    response = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 12},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    db = TestingSession()
    record = db.query(RegistroInventario).order_by(RegistroInventario.id.desc()).first()
    assert (
        record is not None
        and record.integrity_hash == calculate_inventory_integrity_hash(record)
    )
    assert verify_inventory_chain(db)
    record.stock_nuevo = 99
    try:
        db.commit()
        assert False, "inventory history was mutated"
    except (ValueError, StatementError):
        db.rollback()
    try:
        db.delete(record)
        db.commit()
        assert False, "inventory history was deleted"
    except (ValueError, StatementError):
        db.rollback()
    try:
        db.query(RegistroInventario).filter_by(id=record.id).update({"stock_nuevo": 99})
        assert False, "inventory history bulk-updated"
    except ValueError:
        db.rollback()
    db.execute(
        text(
            "UPDATE registro_inventario SET integrity_hash = 'tampered' WHERE id = :id"
        ),
        {"id": record.id},
    )
    db.commit()
    assert not verify_inventory_chain(db)
    db.execute(
        text("UPDATE registro_inventario SET integrity_hash = :hash WHERE id = :id"),
        {"hash": calculate_inventory_integrity_hash(record), "id": record.id},
    )
    db.commit()
    assert verify_inventory_chain(db)
    db.close()


def test_inventory_update_requires_expected_version() -> None:
    seed_reference_data()
    created = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 20},
        headers=auth_headers(),
    )
    assert created.status_code == 201
    missing = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 21},
        headers=auth_headers(),
    )
    assert missing.status_code == 422
    assert (
        client.get("/api/v1/inventory", headers=auth_headers()).json()[0][
            "stock_actual"
        ]
        == 20
    )


def test_inventory_update_rejects_stale_version() -> None:
    seed_reference_data()
    created = client.post(
        "/api/v1/inventory",
        json={"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 20},
        headers=auth_headers(),
    )
    assert created.status_code == 201
    version = created.json()["version"]
    first = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 21,
            "expected_version": version,
        },
        headers=auth_headers(),
    )
    stale = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 22,
            "expected_version": version,
        },
        headers=auth_headers(),
    )
    assert first.status_code == 201
    assert stale.status_code == 409


def test_dataset_idempotency_key_replays_without_second_application() -> None:
    from app.models import ConjuntoDatos, RegistroInventario

    seed_reference_data()
    headers = {**auth_headers(), "Idempotency-Key": "dataset-replay-1"}
    payload = {
        "version": "idempotent",
        "fuente": "fixture",
        "registros": [{"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 33}],
    }
    first = client.post("/api/v1/datasets", json=payload, headers=headers)
    second = client.post("/api/v1/datasets", json=payload, headers=headers)
    assert first.status_code == second.status_code == 200
    assert first.json()["dataset_id"] == second.json()["dataset_id"]
    db = TestingSession()
    assert (
        db.query(ConjuntoDatos).filter_by(idempotency_key="dataset-replay-1").count()
        == 1
    )
    assert (
        db.query(RegistroInventario).filter_by(trace_id=first.json()["traceId"]).count()
        == 1
    )
    db.close()


def test_dataset_idempotency_key_rejects_changed_payload() -> None:
    seed_reference_data()
    headers = {**auth_headers(), "Idempotency-Key": "dataset-conflict-1"}
    first = client.post(
        "/api/v1/datasets",
        json={
            "version": "same-key",
            "fuente": "fixture",
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 2}
            ],
        },
        headers=headers,
    )
    second = client.post(
        "/api/v1/datasets",
        json={
            "version": "different-payload",
            "fuente": "fixture",
            "registros": [
                {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": 3}
            ],
        },
        headers=headers,
    )
    assert first.status_code == 200
    assert second.status_code == 409


def test_dataset_idempotency_replays_original_validation_errors() -> None:
    seed_reference_data()
    headers = {**auth_headers(), "Idempotency-Key": "dataset-errors-1"}
    payload = {
        "version": "invalid-replay",
        "fuente": "fixture",
        "registros": [{"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": -1}],
    }
    first = client.post("/api/v1/datasets", json=payload, headers=headers)
    second = client.post("/api/v1/datasets", json=payload, headers=headers)
    assert first.status_code == second.status_code == 200
    assert first.json()["errores"] == second.json()["errores"]


def test_inventory_history_denies_other_center() -> None:
    seed_reference_data()
    db = TestingSession()
    center = db.get(CentroSalud, 2)
    if center is None:
        center = CentroSalud(id=2, nombre="Centro privado")
        db.add(center)
        db.commit()
    from app.models import InventarioActual

    inventory = InventarioActual(medicamento_id=1, centro_salud_id=2, stock_actual=4)
    db.add(inventory)
    db.commit()
    inventory_id = inventory.id
    db.close()
    assert (
        client.get(
            f"/api/v1/inventory/{inventory_id}/history", headers=auth_headers()
        ).status_code
        == 403
    )
    db = TestingSession()
    audit = (
        db.query(AuditoriaLecturaInventario)
        .filter_by(resultado="DENEGADO_FUERA_DE_AMBITO")
        .one()
    )
    assert (audit.accion, audit.inventario_id, audit.integrity_hash) == (
        "HISTORIAL_INVENTARIO",
        None,
        audit.integrity_hash,
    )
    assert audit.integrity_hash
    db.close()


def test_inventory_history_denies_unscoped_before_lookup() -> None:
    seed_reference_data()
    db = TestingSession()
    db.add(
        Usuario(
            username="history-unscoped.user",
            hashed_password=password_hash.hash("test-password"),
            rol="farmaceutico",
        )
    )
    db.commit()
    db.close()
    token = create_access_token(
        "history-unscoped.user",
        ["inventory:read", "inventory:write", "alerts:manage"],
    )

    response = client.get(
        "/api/v1/inventory/999/history",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403
