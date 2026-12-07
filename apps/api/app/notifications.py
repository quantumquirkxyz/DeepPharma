"""MVP notification port: records intent only, never sends externally."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException

from .contracts import AdapterOutcome
from .models import NotificacionSimulada

NOTIFICATION_EVENT = "CONDICION_CRITICA_PERSISTIDA"
NOTIFICATION_VERSION = "v1"


def notification_idempotency_key(
    alert_id: int, correlation_id: str | None = None
) -> str:
    """Build identity from stable business facts, never retry-varying trace IDs."""
    suffix = correlation_id or NOTIFICATION_VERSION
    return f"alert:{alert_id}:{NOTIFICATION_EVENT}:{suffix}"


class SimulatedNotificationAdapter:
    def __init__(self, db: Session):
        self.db = db

    def publish_critical(
        self,
        *,
        alert_id: int,
        trace_id: str,
        correlation_id: str | None = None,
        attempt: int = 1,
        error: str | None = None,
        outcome: AdapterOutcome | None = None,
    ) -> NotificacionSimulada:
        key = notification_idempotency_key(alert_id, correlation_id)
        requested_outcome = (
            outcome or (AdapterOutcome.ERROR if error else AdapterOutcome.REGISTERED)
        ).value
        existing = (
            self.db.query(NotificacionSimulada)
            .filter_by(idempotency_key=key)
            .one_or_none()
        )
        if existing:
            if (
                existing.alerta_id != alert_id
                or existing.resultado != requested_outcome
                or existing.error != error
                or existing.intento != attempt
                or existing.correlation_id != correlation_id
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency-Key ya usado para otro resultado de adaptador",
                )
            return existing
        notification = NotificacionSimulada(
            alerta_id=alert_id,
            destinatario="scope-assigned-operators",
            evento=NOTIFICATION_EVENT,
            intento=attempt,
            resultado=requested_outcome,
            error=error,
            idempotency_key=key,
            trace_id=trace_id,
            correlation_id=correlation_id,
        )
        self.db.add(notification)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            existing = (
                self.db.query(NotificacionSimulada).filter_by(idempotency_key=key).one()
            )
            if (
                existing.resultado != requested_outcome
                or existing.error != error
                or existing.intento != attempt
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency-Key ya usado para otro resultado de adaptador",
                )
            return existing
        self.db.refresh(notification)
        return notification
