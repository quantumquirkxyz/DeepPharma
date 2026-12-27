from sqlalchemy import select
from test_health import (
    TestingSession,
    client,
    dataset_headers,
    seed_reference_data,
)

from app.models import RegistroInventario


def _dataset_payload(
    stock: int, expected_version: int | None = None
) -> dict[str, object]:
    record: dict[str, object] = {
        "medicamento_id": 1,
        "centro_salud_id": 1,
        "stock_actual": stock,
    }
    if expected_version is not None:
        record["expected_version"] = expected_version
    return {
        "version": f"dataset-{stock}",
        "fuente": "fixture-sintetico",
        "registros": [record],
    }


def test_dataset_path_uses_port_and_appends_history_on_versioned_update() -> None:
    seed_reference_data()

    created = client.post(
        "/api/v1/datasets",
        json=_dataset_payload(50),
        headers=dataset_headers("dataset-port-create"),
    )
    updated = client.post(
        "/api/v1/datasets",
        json=_dataset_payload(40, expected_version=1),
        headers=dataset_headers("dataset-port-update"),
    )

    assert created.status_code == 200
    assert updated.status_code == 200
    db = TestingSession()
    history = list(
        db.scalars(select(RegistroInventario).order_by(RegistroInventario.id))
    )
    assert [
        (item.stock_anterior, item.stock_nuevo, item.fuente) for item in history
    ] == [
        (0, 50, "DATASET"),
        (50, 40, "DATASET"),
    ]
    db.close()


def test_dataset_path_preserves_version_conflict_and_history() -> None:
    seed_reference_data()

    created = client.post(
        "/api/v1/datasets",
        json=_dataset_payload(50),
        headers=dataset_headers("dataset-port-conflict-create"),
    )
    conflict = client.post(
        "/api/v1/datasets",
        json=_dataset_payload(40, expected_version=99),
        headers=dataset_headers("dataset-port-conflict-update"),
    )

    assert created.status_code == 200
    assert conflict.status_code == 409
    db = TestingSession()
    history = db.query(RegistroInventario).all()
    assert [(item.stock_anterior, item.stock_nuevo) for item in history] == [(0, 50)]
    db.close()
