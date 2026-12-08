"""Refresh synthetic development values so charts exercise varied states."""

import random
from datetime import UTC, datetime, timedelta

from app.database import SessionLocal
from app.models import AlertaDesabastecimiento, InventarioActual, PrediccionRiesgo


def risk_level(probability: float) -> str:
    if probability >= 0.7:
        return "CRITICA"
    if probability >= 0.4:
        return "MEDIA"
    return "BAJA"


with SessionLocal() as db:
    rng = random.Random()
    now = datetime.now(UTC)
    inventories = db.query(InventarioActual).all()
    predictions = {
        prediction.inventario_id: prediction
        for prediction in db.query(PrediccionRiesgo).all()
    }

    for inventory in inventories:
        inventory.stock_actual = rng.randint(0, 120)
        inventory.periodo = rng.choice(["2026-10", "2026-11", "2026-12", "2027-01"])
        inventory.actualizado_en = now - timedelta(days=rng.randint(0, 28))
        prediction = predictions.get(inventory.id)
        if prediction is None:
            continue
        prediction.probabilidad = round(rng.uniform(0.04, 0.96), 2)
        prediction.nivel = risk_level(prediction.probabilidad)
        prediction.horizonte_dias = rng.choice([7, 14, 30, 60])
        prediction.dias_cobertura = round(rng.uniform(1, 120), 1)
        prediction.generado_en = now - timedelta(days=rng.randint(0, 14))

    db.flush()
    existing_alerts = {
        alert.inventario_id: alert for alert in db.query(AlertaDesabastecimiento).all()
    }
    for inventory_id, prediction in predictions.items():
        if prediction.nivel == "BAJA":
            alert = existing_alerts.get(inventory_id)
            if alert is not None:
                alert.estado = "DESCARTADA"
            continue
        alert = existing_alerts.get(inventory_id)
        if alert is None:
            db.add(
                AlertaDesabastecimiento(
                    inventario_id=inventory_id,
                    prediccion_id=prediction.id,
                    nivel=prediction.nivel,
                    estado="NUEVA",
                    creada_en=prediction.generado_en,
                )
            )
        else:
            alert.nivel = prediction.nivel
            if alert.estado == "DESCARTADA":
                alert.estado = "NUEVA"

    db.commit()
    print(f"Randomized {len(inventories)} synthetic inventory records.")
