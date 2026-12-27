from sqlalchemy import select
from test_health import TestingSession, seed_reference_data

from app.domain.inventory.ports import (
    InventoryPort,
    InventoryVersionConflictError,
)
from app.infrastructure.inventory.repository import SqlAlchemyInventoryRepository
from app.models import InventarioActual, RegistroInventario


def test_sqlalchemy_adapter_implements_combined_inventory_port() -> None:
    assert isinstance(SqlAlchemyInventoryRepository(TestingSession()), InventoryPort)


def test_write_port_reuses_session_and_appends_caller_sourced_history() -> None:
    seed_reference_data()
    db = TestingSession()
    repository: InventoryPort = SqlAlchemyInventoryRepository(db)

    created = repository.upsert_with_history(
        db,
        medicamento_id=1,
        centro_salud_id=1,
        stock_actual=50,
        expected_version=None,
        fuente="DATASET",
        actor="dataset.worker",
        trace_id="dataset-create",
    )
    updated = repository.upsert_with_history(
        db,
        medicamento_id=1,
        centro_salud_id=1,
        stock_actual=40,
        expected_version=created.version,
        fuente="DATASET",
        actor="dataset.worker",
        trace_id="dataset-update",
    )

    history = list(
        db.scalars(
            select(RegistroInventario)
            .where(RegistroInventario.inventario_id == created.inventory_id)
            .order_by(RegistroInventario.id)
        )
    )
    assert updated.version == 2
    assert [
        (item.stock_anterior, item.stock_nuevo, item.fuente) for item in history
    ] == [
        (0, 50, "DATASET"),
        (50, 40, "DATASET"),
    ]
    assert db.get(InventarioActual, created.inventory_id).stock_actual == 40

    db.rollback()
    db.close()
    verification = TestingSession()
    assert verification.query(InventarioActual).count() == 0
    verification.close()


def test_write_port_raises_version_conflict_without_replacing_history() -> None:
    seed_reference_data()
    db = TestingSession()
    repository = SqlAlchemyInventoryRepository(db)

    created = repository.upsert_with_history(
        db,
        medicamento_id=1,
        centro_salud_id=1,
        stock_actual=50,
        expected_version=None,
        fuente="DATASET",
        actor="dataset.worker",
        trace_id="dataset-create",
    )
    try:
        repository.upsert_with_history(
            db,
            medicamento_id=1,
            centro_salud_id=1,
            stock_actual=40,
            expected_version=99,
            fuente="DATASET",
            actor="dataset.worker",
            trace_id="dataset-conflict",
        )
    except InventoryVersionConflictError:
        pass
    else:
        raise AssertionError("expected a version conflict")

    db.rollback()
    db.close()
    assert created.version == 1


def test_read_port_returns_scoped_dto_and_join_keys() -> None:
    seed_reference_data()
    db = TestingSession()
    repository: InventoryPort = SqlAlchemyInventoryRepository(db)
    created = repository.upsert_with_history(
        db,
        medicamento_id=1,
        centro_salud_id=1,
        stock_actual=25,
        expected_version=None,
        fuente="DATASET",
        actor="dataset.worker",
        trace_id="dataset-read",
    )

    scoped = repository.scoped_inventory(db, {1})
    join_keys = repository.inventory_join_keys(db, {1})

    assert scoped == join_keys
    assert scoped[0].inventory_id == created.inventory_id
    assert scoped[0].stock_actual == 25
    assert scoped[0].centro_salud_id == 1
    assert repository.scoped_inventory(db, {999}) == []
    db.rollback()
    db.close()
