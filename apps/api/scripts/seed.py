"""Load synthetic development data only."""

import os
from datetime import UTC, datetime, timedelta

from pwdlib import PasswordHash

from app.database import SessionLocal
from app.models import (
    AlertaDesabastecimiento,
    CentroSalud,
    InventarioActual,
    Medicamento,
    PrediccionRiesgo,
    RegistroInventario,
    Usuario,
)

with SessionLocal() as db:
    demo_user = db.query(Usuario).filter_by(username="farmaceutico.demo").one_or_none()
    if demo_user is None:
        password = os.getenv("DEMO_PASSWORD")
        if not password:
            raise RuntimeError("Set DEMO_PASSWORD before running the seed.")
        db.add(
            Usuario(
                username="farmaceutico.demo",
                hashed_password=PasswordHash.recommended().hash(password),
                rol="farmaceutico",
            )
        )

    simple_demo_user = db.query(Usuario).filter_by(username="demo").one_or_none()
    if simple_demo_user is None:
        db.add(
            Usuario(
                username="demo",
                hashed_password=PasswordHash.recommended().hash("demo"),
                rol="farmaceutico",
            )
        )

    medicine_names = [
        "Amoxicilina 500mg",
        "Losartán 50mg",
        "Metformina 850mg",
        "Salbutamol 100mcg",
        "Paracetamol 500mg",
        "Omeprazol 20mg",
        "Cefalexina 500mg",
        "Insulina humana 100UI",
    ]
    center_names = [
        "Centro de Salud Juan Díaz",
        "Centro de Salud San Miguelito",
        "Centro de Salud Chilibre",
        "Centro de Salud Tocumen",
        "Centro de Salud Ancón",
    ]
    medicines = [
        db.query(Medicamento).filter_by(nombre=name).one_or_none()
        or Medicamento(nombre=name)
        for name in medicine_names
    ]
    centers = [
        db.query(CentroSalud).filter_by(nombre=name).one_or_none()
        or CentroSalud(nombre=name)
        for name in center_names
    ]
    db.add_all([item for item in medicines + centers if item.id is None])

    db.flush()
    for username in ("farmaceutico.demo", "demo"):
        user = db.query(Usuario).filter_by(username=username).one_or_none()
        if user is not None:
            for center in centers:
                if center not in user.centros:
                    user.centros.append(center)

    now = datetime.now(UTC)
    for index, center in enumerate(centers):
        for medicine_index, medicine in enumerate(medicines):
            stock = [72, 34, 18, 9, 55, 26, 6, 3][medicine_index]
            stock = max(0, stock + (index * 7) - (medicine_index * index))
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
                    periodo="2026-12",
                    actualizado_en=now - timedelta(days=(index + medicine_index) % 9),
                )
                db.add(inventory)
                db.flush()
            existing_prediction = (
                db.query(PrediccionRiesgo).filter_by(inventario_id=inventory.id).first()
            )
            if existing_prediction is None:
                level = "CRITICA" if stock < 10 else "MEDIA" if stock < 30 else "BAJA"
                probability = round(max(0.08, min(0.96, 1 - stock / 90)), 2)
                prediction = PrediccionRiesgo(
                    inventario_id=inventory.id,
                    probabilidad=probability,
                    nivel=level,
                    horizonte_dias=30,
                    modelo_version="demo-synthetic-v1",
                    generado_en=now - timedelta(days=(index + medicine_index) % 6),
                    dias_cobertura=round(max(1, stock / 2.5), 1),
                    limitaciones=["Datos sintéticos de demostración"],
                    origen="BASELINE_DETERMINISTA",
                    trace_id=f"demo-seed-{inventory.id}",
                )
                db.add(prediction)
                db.flush()
                if level in {"CRITICA", "MEDIA"}:
                    db.add(
                        AlertaDesabastecimiento(
                            inventario_id=inventory.id,
                            prediccion_id=prediction.id,
                            nivel=level,
                            estado="NUEVA",
                            creada_en=now
                            - timedelta(days=(index + medicine_index) % 5),
                        )
                    )
    db.commit()
    print("Synthetic development seed loaded: 8 medicines x 5 centers.")
