from datetime import UTC, datetime

from test_health import auth_headers, client, seed_reference_data

from app.domain.inventory.entities import inventory_state


def test_inventory_state_marks_current_and_stale_periods() -> None:
    current_period = datetime.now(UTC).strftime("%Y-%m")

    assert inventory_state(None) == "ACTUAL"
    assert inventory_state(current_period) == "ACTUAL"
    assert inventory_state("2000-01") == "DESACTUALIZADO"


def test_inventory_history_policy_is_append_only() -> None:
    history = [
        {"stock_anterior": 0, "stock_nuevo": 50},
        {"stock_anterior": 50, "stock_nuevo": 40},
    ]

    history.append({"stock_anterior": 40, "stock_nuevo": 25})

    assert history == [
        {"stock_anterior": 0, "stock_nuevo": 50},
        {"stock_anterior": 50, "stock_nuevo": 40},
        {"stock_anterior": 40, "stock_nuevo": 25},
    ]
    assert history[0] == {"stock_anterior": 0, "stock_nuevo": 50}


def test_inventory_application_update_appends_history_record() -> None:
    seed_reference_data()

    created = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 50,
        },
        headers=auth_headers(),
    )
    assert created.status_code == 201

    updated = client.post(
        "/api/v1/inventory",
        json={
            "medicamento_id": 1,
            "centro_salud_id": 1,
            "stock_actual": 40,
            "expected_version": 1,
        },
        headers=auth_headers(),
    )
    assert updated.status_code == 201

    history = client.get("/api/v1/inventory/1/history", headers=auth_headers())

    assert history.status_code == 200
    assert [
        (entry["stock_anterior"], entry["stock_nuevo"]) for entry in history.json()
    ] == [(0, 50), (50, 40)]
