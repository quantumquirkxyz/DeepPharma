"""Ports and adapters for CU-09/CU-19 external inventory integrations."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Protocol
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from .data_pipeline import DatasetError, DatasetSchema, dataset_hash, validate_dataset


class IntegrationState(StrEnum):
    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    FAILED = "FAILED"
    STALE = "STALE"


@dataclass(frozen=True, slots=True)
class IntegrationConfig:
    name: str
    adapter: str
    schema_version: str
    version: int
    simulated: bool = False
    secret_ref: str | None = None
    frequency: str = "manual"
    active: bool = False
    contract_version: str = "1"
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def public(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "adapter": self.adapter,
            "schema_version": self.schema_version,
            "version": self.version,
            "simulated": self.simulated,
            "secret_ref": self.secret_ref,
            "frequency": self.frequency,
            "active": self.active,
            "contract_version": self.contract_version,
            "metadata": dict(self.metadata),
        }


@dataclass(frozen=True, slots=True)
class AdapterResponse:
    records: tuple[dict[str, Any], ...]
    source_version: str
    cursor: str | None = None
    simulated: bool = False


class IntegrationAdapter(Protocol):
    def fetch(
        self, config: IntegrationConfig, *, cursor: str | None = None
    ) -> AdapterResponse: ...
    def test(self, config: IntegrationConfig) -> None: ...


class MockIntegrationAdapter:
    def __init__(
        self,
        records: Sequence[Mapping[str, Any]] = (),
        *,
        source_version: str = "mock-1",
        unavailable: bool = False,
        incompatible: bool = False,
    ) -> None:
        self.records = tuple(dict(row) for row in records)
        self.source_version = source_version
        self.unavailable = unavailable
        self.incompatible = incompatible

    def test(self, config: IntegrationConfig) -> None:
        if self.unavailable:
            raise ConnectionError("source unavailable")
        if self.incompatible:
            raise DatasetError(
                "INCOMPATIBLE_CONTRACT", "El contrato de la fuente no es compatible"
            )

    def fetch(
        self, config: IntegrationConfig, *, cursor: str | None = None
    ) -> AdapterResponse:
        self.test(config)
        rows = self.records
        if cursor is not None:
            rows = tuple(row for row in rows if str(row.get("_cursor", "")) > cursor)
        return AdapterResponse(
            rows, self.source_version, str(len(self.records)), simulated=True
        )


class IntegrationRegistry:
    def __init__(
        self, adapters: Mapping[str, IntegrationAdapter] | None = None
    ) -> None:
        self.adapters = dict(adapters or {})
        self._versions: dict[str, list[IntegrationConfig]] = {}

    def register(
        self, config: IntegrationConfig, *, activate: bool = False
    ) -> IntegrationConfig:
        if config.adapter not in self.adapters:
            raise DatasetError("ADAPTER_NOT_FOUND", "No existe un adapter autorizado")
        if not config.name or config.version < 1 or not config.schema_version:
            raise DatasetError(
                "INVALID_CONFIGURATION", "Configuración de integración inválida"
            )
        if config.simulated and not str(config.metadata.get("label", "")).strip():
            raise DatasetError(
                "INVALID_CONFIGURATION", "La fuente simulada debe estar identificada"
            )
        previous = self._versions.get(config.name, [])
        if previous and config.version <= previous[-1].version:
            raise DatasetError("CONFIG_VERSION_INVALID", "La versión debe aumentar")
        candidate = config
        if activate:
            self.adapters[config.adapter].test(config)
            candidate = IntegrationConfig(**{**config.public(), "active": True})
        self._versions.setdefault(config.name, []).append(candidate)
        return candidate

    def current(self, name: str) -> IntegrationConfig:
        try:
            return self._versions[name][-1]
        except (KeyError, IndexError) as exc:
            raise DatasetError(
                "INTEGRATION_NOT_FOUND", "Fuente no configurada"
            ) from exc

    def activate(self, name: str) -> IntegrationConfig:
        current = self.current(name)
        self.adapters[current.adapter].test(current)
        return self.register(
            IntegrationConfig(
                **{**current.public(), "version": current.version + 1, "active": True}
            ),
            activate=False,
        )

    def deactivate(self, name: str) -> IntegrationConfig:
        current = self.current(name)
        return self.register(
            IntegrationConfig(
                **{**current.public(), "version": current.version + 1, "active": False}
            ),
            activate=False,
        )

    def test(self, name: str) -> dict[str, Any]:
        current = self.current(name)
        try:
            self.adapters[current.adapter].test(current)
        except Exception:
            return {
                "ok": False,
                "name": name,
                "version": current.version,
                "state": IntegrationState.FAILED,
            }
        return {
            "ok": True,
            "name": name,
            "version": current.version,
            "state": IntegrationState.PENDING,
        }


@dataclass(frozen=True, slots=True)
class InventoryDiff:
    added: tuple[dict[str, Any], ...]
    changed: tuple[dict[str, Any], ...]
    removed: tuple[dict[str, Any], ...]
    conflicts: tuple[dict[str, Any], ...] = ()


class InventoryStore:
    """Atomic in-memory port; production callers can replace it with a transaction adapter."""

    def __init__(
        self,
        records: Sequence[Mapping[str, Any]] = (),
        *,
        key_fields: tuple[str, ...] = ("medicamento_id", "centro_salud_id"),
    ) -> None:
        self.key_fields = key_fields
        self._records = {self._key(row): dict(row) for row in records}

    def _key(self, row: Mapping[str, Any]) -> tuple[Any, ...]:
        return tuple(row.get(field) for field in self.key_fields)

    def snapshot(self) -> tuple[dict[str, Any], ...]:
        return tuple(dict(row) for row in self._records.values())

    def diff(self, incoming: Sequence[Mapping[str, Any]]) -> InventoryDiff:
        target = {self._key(row): dict(row) for row in incoming}
        added = tuple(target[key] for key in target.keys() - self._records.keys())
        removed = tuple(
            self._records[key] for key in self._records.keys() - target.keys()
        )
        changed = tuple(
            target[key]
            for key in target.keys() & self._records.keys()
            if target[key] != self._records[key]
        )
        return InventoryDiff(added, changed, removed)

    def apply_atomically(self, incoming: Sequence[Mapping[str, Any]]) -> InventoryDiff:
        candidate = {self._key(row): dict(row) for row in incoming}
        if any(None in key for key in candidate):
            raise DatasetError(
                "INCOMPATIBLE_RESPONSE", "La respuesta contiene claves incompletas"
            )
        diff = self.diff(incoming)
        self._records = candidate
        return diff


@dataclass(frozen=True, slots=True)
class SyncResult:
    state: IntegrationState
    trace_id: str
    source: str
    config_version: int
    source_version: str | None
    cursor: str | None
    dataset_hash: str | None
    diff: InventoryDiff
    error: str | None = None
    fallback_used: bool = False


class SynchronizationService:
    def __init__(
        self,
        registry: IntegrationRegistry,
        store: InventoryStore,
        schemas: Mapping[str, DatasetSchema],
    ) -> None:
        self.registry, self.store, self.schemas = registry, store, schemas
        self._last_success: dict[str, AdapterResponse] = {}

    def synchronize(
        self, name: str, *, incremental: bool = False, trace_id: str | None = None
    ) -> SyncResult:
        trace = trace_id or str(uuid4())
        config = self.registry.current(name)
        if not config.active:
            return SyncResult(
                IntegrationState.INACTIVE,
                trace,
                name,
                config.version,
                None,
                None,
                None,
                InventoryDiff((), (), ()),
                "INTEGRATION_INACTIVE",
            )
        adapter = self.registry.adapters[config.adapter]
        cursor = (
            self._last_success.get(name).cursor
            if incremental and name in self._last_success
            else None
        )
        try:
            response = adapter.fetch(config, cursor=cursor)
            schema = self.schemas[config.schema_version]
            checked = validate_dataset(response.records, schema, trace_id=trace)
            if not checked.valid:
                return SyncResult(
                    IntegrationState.FAILED,
                    trace,
                    name,
                    config.version,
                    response.source_version,
                    response.cursor,
                    checked.dataset_hash,
                    InventoryDiff((), (), ()),
                    "INCOMPATIBLE_RESPONSE",
                )
            diff = self.store.apply_atomically(checked.records)
            self._last_success[name] = response
            return SyncResult(
                IntegrationState.ACTIVE,
                trace,
                name,
                config.version,
                response.source_version,
                response.cursor,
                checked.dataset_hash,
                diff,
                fallback_used=False,
            )
        except (ConnectionError, TimeoutError):
            previous = self._last_success.get(name)
            return SyncResult(
                IntegrationState.STALE,
                trace,
                name,
                config.version,
                previous.source_version if previous else None,
                previous.cursor if previous else None,
                dataset_hash(previous.records) if previous else None,
                InventoryDiff((), (), ()),
                "SOURCE_UNAVAILABLE",
                fallback_used=previous is not None,
            )
        except (DatasetError, KeyError) as exc:
            return SyncResult(
                IntegrationState.FAILED,
                trace,
                name,
                config.version,
                None,
                None,
                None,
                InventoryDiff((), (), ()),
                getattr(exc, "code", "SYNC_FAILED"),
            )


integrations_router = APIRouter(prefix="/api/v1/integrations", tags=["integrations"])
_default_registry = IntegrationRegistry()


def get_integration_registry() -> IntegrationRegistry:
    return _default_registry


@integrations_router.get("/{name}/public")
def public_config(
    name: str, registry: IntegrationRegistry = Depends(get_integration_registry)
) -> dict[str, Any]:
    try:
        return registry.current(name).public()
    except DatasetError as exc:
        status_code = 404 if exc.code == "INTEGRATION_NOT_FOUND" else 409
        detail = (
            "Fuente no configurada"
            if status_code == 404
            else "Configuración de integración no disponible"
        )
        raise HTTPException(status_code=status_code, detail=detail) from exc


__all__ = [
    "AdapterResponse",
    "IntegrationAdapter",
    "IntegrationConfig",
    "IntegrationRegistry",
    "IntegrationState",
    "InventoryDiff",
    "InventoryStore",
    "MockIntegrationAdapter",
    "SyncResult",
    "SynchronizationService",
    "integrations_router",
]
