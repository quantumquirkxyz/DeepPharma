import hashlib
import json
from datetime import UTC, datetime

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    UniqueConstraint,
    event,
    func,
    select,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm import Session as OrmSession

from .contracts import AdapterOutcome
from .database import Base

usuario_centro = Table(
    "usuarios_centros",
    Base.metadata,
    Column("usuario_id", ForeignKey("usuarios.id"), primary_key=True),
    Column("centro_salud_id", ForeignKey("centros_salud.id"), primary_key=True),
)


class Medicamento(Base):
    __tablename__ = "medicamentos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(200), unique=True, index=True)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(50))
    activo: Mapped[bool] = mapped_column(default=True)
    centros: Mapped[list["CentroSalud"]] = relationship(
        secondary=usuario_centro, back_populates="usuarios"
    )


class ConjuntoDatos(Base):
    __tablename__ = "conjuntos_datos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version: Mapped[str] = mapped_column(String(80))
    fuente: Mapped[str] = mapped_column(String(200))
    estado: Mapped[str] = mapped_column(String(30))
    registros: Mapped[int] = mapped_column(Integer)
    errores: Mapped[int] = mapped_column(Integer)
    datos: Mapped[list[dict[str, object]]] = mapped_column(JSON)
    trace_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    idempotency_key: Mapped[str | None] = mapped_column(
        String(160), nullable=True, unique=True
    )
    idempotency_fingerprint: Mapped[str | None] = mapped_column(
        String(64), nullable=True
    )
    idempotency_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    idempotency_scope: Mapped[str | None] = mapped_column(String(500), nullable=True)
    idempotency_operation: Mapped[str | None] = mapped_column(String(80), nullable=True)
    error_details: Mapped[list[dict[str, object]] | None] = mapped_column(
        JSON, nullable=True
    )
    limitaciones: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    recibido_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class CentroSalud(Base):
    __tablename__ = "centros_salud"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    usuarios: Mapped[list[Usuario]] = relationship(
        secondary=usuario_centro, back_populates="centros"
    )


class InventarioActual(Base):
    __tablename__ = "inventario_actual"
    __table_args__ = (
        UniqueConstraint(
            "medicamento_id", "centro_salud_id", name="uq_inventario_medicamento_centro"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    medicamento_id: Mapped[int] = mapped_column(ForeignKey("medicamentos.id"))
    centro_salud_id: Mapped[int] = mapped_column(ForeignKey("centros_salud.id"))
    stock_actual: Mapped[int] = mapped_column(Integer)
    periodo: Mapped[str | None] = mapped_column(String(80), nullable=True)
    version: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, server_default="1"
    )
    actualizado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    idempotency_key: Mapped[str | None] = mapped_column(
        String(160), nullable=True, unique=True
    )
    idempotency_fingerprint: Mapped[str | None] = mapped_column(
        String(64), nullable=True
    )
    idempotency_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    idempotency_scope: Mapped[str | None] = mapped_column(String(500), nullable=True)
    idempotency_operation: Mapped[str | None] = mapped_column(String(80), nullable=True)

    medicamento: Mapped[Medicamento] = relationship()
    centro_salud: Mapped[CentroSalud] = relationship()
    historial: Mapped[list["RegistroInventario"]] = relationship(
        back_populates="inventario", order_by="RegistroInventario.registrado_en"
    )


class RegistroInventario(Base):
    __tablename__ = "registro_inventario"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    inventario_id: Mapped[int] = mapped_column(ForeignKey("inventario_actual.id"))
    stock_anterior: Mapped[int] = mapped_column(Integer)
    stock_nuevo: Mapped[int] = mapped_column(Integer)
    fuente: Mapped[str] = mapped_column(String(30), default="MANUAL")
    actor: Mapped[str] = mapped_column(String(120))
    registrado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    trace_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    previous_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    integrity_hash: Mapped[str | None] = mapped_column(
        String(64), nullable=True, default=""
    )
    periodo: Mapped[str | None] = mapped_column(String(80), nullable=True)
    version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    estado: Mapped[str | None] = mapped_column(String(30), nullable=True)
    actualizado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    inventario: Mapped[InventarioActual] = relationship(back_populates="historial")


class AuditoriaLecturaInventario(Base):
    __tablename__ = "auditoria_lectura_inventario"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor: Mapped[str] = mapped_column(String(120))
    centros_autorizados: Mapped[list[int]] = mapped_column(JSON)
    accion: Mapped[str] = mapped_column(String(40))
    resultado: Mapped[str] = mapped_column(String(40))
    inventario_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    trace_id: Mapped[str] = mapped_column(String(100))
    leido_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    integrity_hash: Mapped[str] = mapped_column(String(64), default="")


class AccessDeniedAudit(Base):
    """Append-only evidence for rejected protected HTTP requests."""

    __tablename__ = "access_denied_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor: Mapped[str | None] = mapped_column(String(120), nullable=True)
    path: Mapped[str] = mapped_column(String(500))
    method: Mapped[str] = mapped_column(String(16))
    reason: Mapped[str] = mapped_column(String(120))
    trace_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class PrediccionRiesgo(Base):
    __tablename__ = "predicciones_riesgo"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    inventario_id: Mapped[int] = mapped_column(ForeignKey("inventario_actual.id"))
    probabilidad: Mapped[float] = mapped_column(Float)
    nivel: Mapped[str] = mapped_column(String(30))
    horizonte_dias: Mapped[int] = mapped_column(Integer)
    modelo_version: Mapped[str] = mapped_column(String(80))
    generado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    dias_cobertura: Mapped[float | None] = mapped_column(Float, nullable=True)
    limitaciones: Mapped[list[str]] = mapped_column(JSON, default=list)
    origen: Mapped[str | None] = mapped_column(
        String(40), default="BASELINE_DETERMINISTA"
    )
    trace_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    adapter_outcome: Mapped[AdapterOutcome | None] = mapped_column(
        Enum(
            AdapterOutcome,
            native_enum=False,
            values_callable=lambda values: [item.value for item in values],
            length=30,
        ),
        nullable=True,
    )
    idempotency_key: Mapped[str | None] = mapped_column(
        String(160), nullable=True, index=True
    )
    idempotency_fingerprint: Mapped[str | None] = mapped_column(
        String(64), nullable=True
    )
    idempotency_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    inventario: Mapped[InventarioActual] = relationship()


class ApiIdempotency(Base):
    __tablename__ = "api_idempotency"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(String(160), unique=True)
    fingerprint: Mapped[str] = mapped_column(String(64))
    user_id: Mapped[int] = mapped_column(Integer)
    operation: Mapped[str] = mapped_column(String(80))
    resource_ids: Mapped[list[int]] = mapped_column(JSON)
    creado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class AlertaDesabastecimiento(Base):
    __tablename__ = "alertas_desabastecimiento"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    inventario_id: Mapped[int] = mapped_column(ForeignKey("inventario_actual.id"))
    prediccion_id: Mapped[int] = mapped_column(ForeignKey("predicciones_riesgo.id"))
    nivel: Mapped[str] = mapped_column(String(30))
    estado: Mapped[str] = mapped_column(String(30), default="NUEVA")
    creada_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    inventario: Mapped[InventarioActual] = relationship()
    prediccion: Mapped[PrediccionRiesgo] = relationship()
    revisiones: Mapped[list["RevisionAlerta"]] = relationship(
        back_populates="alerta", order_by="RevisionAlerta.fecha"
    )


class RevisionAlerta(Base):
    __tablename__ = "revision_alerta"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    alerta_id: Mapped[int] = mapped_column(ForeignKey("alertas_desabastecimiento.id"))
    estado_anterior: Mapped[str] = mapped_column(String(30))
    estado_nuevo: Mapped[str] = mapped_column(String(30))
    actor: Mapped[str] = mapped_column(String(120))
    observacion: Mapped[str | None] = mapped_column(String(500), nullable=True)
    fecha: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    trace_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    correlation_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    previous_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    integrity_hash: Mapped[str | None] = mapped_column(
        String(64), nullable=True, default=""
    )

    alerta: Mapped[AlertaDesabastecimiento] = relationship(back_populates="revisiones")


class NotificacionSimulada(Base):
    __tablename__ = "notificaciones_simuladas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    alerta_id: Mapped[int] = mapped_column(ForeignKey("alertas_desabastecimiento.id"))
    destinatario: Mapped[str] = mapped_column(String(200))
    evento: Mapped[str] = mapped_column(String(80))
    intento: Mapped[int] = mapped_column(Integer)
    resultado: Mapped[str] = mapped_column(String(30))
    error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    idempotency_key: Mapped[str] = mapped_column(String(160), unique=True)
    trace_id: Mapped[str] = mapped_column(String(100))
    correlation_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    creado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


def _timestamp(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _inventory_payload(record: RegistroInventario) -> str:
    return "|".join(
        str(value) if value is not None else ""
        for value in (
            record.id,
            _timestamp(record.registrado_en),
            record.inventario_id,
            record.stock_anterior,
            record.stock_nuevo,
            record.fuente,
            record.actor,
            record.trace_id,
            record.periodo,
            record.version,
            record.estado,
            _timestamp(record.actualizado_en),
            record.previous_hash,
        )
    )


def calculate_inventory_integrity_hash(record: RegistroInventario) -> str:
    return hashlib.sha256(_inventory_payload(record).encode()).hexdigest()


def _inventory_read_audit_payload(record: AuditoriaLecturaInventario) -> str:
    return "|".join(
        str(value) if value is not None else ""
        for value in (
            record.actor,
            json.dumps(record.centros_autorizados, separators=(",", ":")),
            record.accion,
            record.resultado,
            record.inventario_id,
            record.trace_id,
            _timestamp(record.leido_en),
        )
    )


def calculate_inventory_read_audit_hash(record: AuditoriaLecturaInventario) -> str:
    return hashlib.sha256(_inventory_read_audit_payload(record).encode()).hexdigest()


def verify_inventory_chain(
    session: OrmSession, inventory_id: int | None = None
) -> bool:
    query = select(RegistroInventario).order_by(RegistroInventario.id)
    previous_hash = None
    for record in session.scalars(query):
        valid = (
            record.previous_hash == previous_hash
            and record.integrity_hash == calculate_inventory_integrity_hash(record)
        )
        if (inventory_id is None or record.inventario_id == inventory_id) and not valid:
            return False
        previous_hash = record.integrity_hash
    return True


def _revision_payload(revision: RevisionAlerta) -> str:
    return "|".join(
        str(value) if value is not None else ""
        for value in (
            revision.id,
            _timestamp(revision.fecha),
            revision.alerta_id,
            revision.estado_anterior,
            revision.estado_nuevo,
            revision.actor,
            revision.observacion,
            revision.trace_id,
            revision.correlation_id,
            revision.previous_hash,
        )
    )


@event.listens_for(AuditoriaLecturaInventario, "before_insert")
def _inventory_read_audit_before_insert(
    mapper, connection, target: AuditoriaLecturaInventario
) -> None:
    target.leido_en = target.leido_en or datetime.now(UTC)
    target.integrity_hash = calculate_inventory_read_audit_hash(target)


@event.listens_for(AuditoriaLecturaInventario, "before_update")
def _inventory_read_audit_before_update(
    mapper, connection, target: AuditoriaLecturaInventario
) -> None:
    raise ValueError("AuditoriaLecturaInventario es append-only; no se puede modificar")


@event.listens_for(AuditoriaLecturaInventario, "before_delete")
def _inventory_read_audit_before_delete(
    mapper, connection, target: AuditoriaLecturaInventario
) -> None:
    raise ValueError("AuditoriaLecturaInventario es append-only; no se puede eliminar")


@event.listens_for(AccessDeniedAudit, "before_update")
def _access_denied_audit_before_update(
    mapper, connection, target: AccessDeniedAudit
) -> None:
    raise ValueError("AccessDeniedAudit es append-only; no se puede modificar")


@event.listens_for(AccessDeniedAudit, "before_delete")
def _access_denied_audit_before_delete(
    mapper, connection, target: AccessDeniedAudit
) -> None:
    raise ValueError("AccessDeniedAudit es append-only; no se puede eliminar")


@event.listens_for(RegistroInventario, "before_insert")
def _inventory_before_insert(mapper, connection, target: RegistroInventario) -> None:
    if not target.previous_hash:
        target.previous_hash = connection.scalar(
            select(RegistroInventario.integrity_hash)
            .where(RegistroInventario.integrity_hash != "")
            .order_by(RegistroInventario.id.desc())
            .limit(1)
        )
    target.integrity_hash = ""


@event.listens_for(RegistroInventario, "after_insert")
def _inventory_after_insert(mapper, connection, target: RegistroInventario) -> None:
    target.registrado_en = connection.execute(
        select(RegistroInventario.registrado_en).where(
            RegistroInventario.id == target.id
        )
    ).scalar_one()
    target.integrity_hash = calculate_inventory_integrity_hash(target)
    connection.execute(
        RegistroInventario.__table__.update()
        .where(RegistroInventario.id == target.id)
        .values(integrity_hash=target.integrity_hash)
    )


@event.listens_for(RegistroInventario, "before_update")
def _inventory_before_update(mapper, connection, target: RegistroInventario) -> None:
    raise ValueError(
        "RegistroInventario es append-only; use un nuevo registro compensatorio"
    )


@event.listens_for(RegistroInventario, "before_delete")
def _inventory_before_delete(mapper, connection, target: RegistroInventario) -> None:
    raise ValueError("RegistroInventario es append-only; no se puede eliminar")


@event.listens_for(RevisionAlerta, "before_insert")
def _revision_before_insert(mapper, connection, target: RevisionAlerta) -> None:
    if not target.previous_hash:
        target.previous_hash = connection.scalar(
            select(RevisionAlerta.integrity_hash)
            .where(RevisionAlerta.integrity_hash != "")
            .order_by(RevisionAlerta.id.desc())
            .limit(1)
        )
    target.integrity_hash = ""


@event.listens_for(RevisionAlerta, "after_insert")
def _revision_after_insert(mapper, connection, target: RevisionAlerta) -> None:
    target.fecha = connection.execute(
        select(RevisionAlerta.fecha).where(RevisionAlerta.id == target.id)
    ).scalar_one()
    target.integrity_hash = hashlib.sha256(
        _revision_payload(target).encode()
    ).hexdigest()
    connection.execute(
        RevisionAlerta.__table__.update()
        .where(RevisionAlerta.id == target.id)
        .values(integrity_hash=target.integrity_hash)
    )


@event.listens_for(RevisionAlerta, "before_update")
def _revision_before_update(mapper, connection, target: RevisionAlerta) -> None:
    raise ValueError("RevisionAlerta es append-only; use un nuevo evento")


@event.listens_for(RevisionAlerta, "before_delete")
def _revision_before_delete(mapper, connection, target: RevisionAlerta) -> None:
    raise ValueError("RevisionAlerta es append-only; no se puede eliminar")


@event.listens_for(OrmSession, "do_orm_execute")
def _reject_revision_bulk_mutation(state) -> None:
    statement = state.statement
    table = getattr(statement, "table", None)
    if (
        table is not None
        and table.name
        in {
            RevisionAlerta.__tablename__,
            RegistroInventario.__tablename__,
            AuditoriaLecturaInventario.__tablename__,
            AccessDeniedAudit.__tablename__,
        }
        and (state.is_update or state.is_delete)
    ):
        raise ValueError(f"{table.name} es append-only; use un nuevo evento")
