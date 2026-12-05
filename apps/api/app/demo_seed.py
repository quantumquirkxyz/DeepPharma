"""Deterministic synthetic data for explicitly enabled local development."""

import os

from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from .models import (
    CentroSalud,
    InventarioActual,
    Medicamento,
    PrediccionRiesgo,
    Usuario,
)

DEMO_USERNAME = "farmaceutico.demo"
DEMO_DEFAULT_PASSWORD = "demo-password"
DEMO_CENTER_NAME = "Centro de Salud Demo"
DEMO_MEDICINES = (
    ("Amoxicilina 500mg", 5),
    ("Losartan 50mg", 20),
    ("Paracetamol 500mg", 50),
)


def dev_mode_enabled() -> bool:
    return os.getenv("DEV_MODE", "false").strip().lower() in {"1", "true", "yes"}


def demo_password() -> str:
    """Return the local-only password, allowing operators to override it."""
    return os.getenv("DEMO_PASSWORD", DEMO_DEFAULT_PASSWORD)


def seed_demo_data(db: Session, password: str | None = None) -> dict[str, object]:
    """Create the demo user, scope and CU03/CU04 fixtures idempotently."""
    from .risk import evaluate_inventory

    password = password or demo_password()
    user = db.query(Usuario).filter_by(username=DEMO_USERNAME).one_or_none()
    if user is None:
        user = Usuario(
            username=DEMO_USERNAME,
            hashed_password=PasswordHash.recommended().hash(password),
            rol="farmaceutico",
        )
        db.add(user)
    else:
        # The reserved demo identity is owned by this explicit local-only seed.
        user.hashed_password = PasswordHash.recommended().hash(password)

    center = db.query(CentroSalud).filter_by(nombre=DEMO_CENTER_NAME).one_or_none()
    if center is None:
        center = CentroSalud(nombre=DEMO_CENTER_NAME)
        db.add(center)
    db.flush()
    if center not in user.centros:
        user.centros.append(center)

    inventory_rows = 0
    prediction_rows = 0
    alert_rows = 0
    for medicine_name, stock in DEMO_MEDICINES:
        medicine = db.query(Medicamento).filter_by(nombre=medicine_name).one_or_none()
        if medicine is None:
            medicine = Medicamento(nombre=medicine_name)
            db.add(medicine)
            db.flush()
        inventory = (
            db.query(InventarioActual)
            .filter_by(medicamento_id=medicine.id, centro_salud_id=center.id)
            .one_or_none()
        )
        if inventory is None:
            inventory = InventarioActual(
                medicamento_id=medicine.id,
                centro_salud_id=center.id,
                stock_actual=stock,
            )
            db.add(inventory)
            db.flush()
            inventory_rows += 1

        has_prediction = (
            db.query(PrediccionRiesgo)
            .filter_by(inventario_id=inventory.id)
            .first()
            is not None
        )
        if not has_prediction:
            _prediction, alert = evaluate_inventory(
                db,
                inventory,
                trace_id="demo-seed-cu03-cu04",
                unidades_consumidas=10,
                dias_validos=10,
                risk_origin="FALLBACK_DETERMINISTA",
            )
            prediction_rows += 1
            alert_rows += int(alert is not None)

    db.commit()
    return {
        "username": DEMO_USERNAME,
        "password": password,
        "center": center.nombre,
        "inventory_rows": inventory_rows,
        "prediction_rows": prediction_rows,
        "alert_rows": alert_rows,
    }
