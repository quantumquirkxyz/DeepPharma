from test_health import auth_headers, client, seed_reference_data


def test_prediction_and_alert_reads_use_inventory_port_projection() -> None:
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
    inventory_id = evaluated.json()[0]["inventario_id"]

    predictions = client.get("/api/v1/predictions", headers=auth_headers())
    alerts = client.get("/api/v1/alerts", headers=auth_headers())

    assert predictions.status_code == 200
    assert [item["inventario_id"] for item in predictions.json()] == [inventory_id]
    assert alerts.status_code == 200
    assert [item["inventario_id"] for item in alerts.json()] == [inventory_id]
