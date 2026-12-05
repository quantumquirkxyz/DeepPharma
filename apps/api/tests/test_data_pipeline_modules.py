from fastapi import HTTPException

from app.data_pipeline import (
    DatasetError,
    DatasetRepository,
    DatasetSchema,
    DatasetState,
    PreprocessConfig,
    SchemaRegistry,
    dataset_hash,
    load_dataset,
    preprocess_dataset,
    validate_dataset,
)
from app.integrations import (
    IntegrationConfig,
    IntegrationRegistry,
    IntegrationState,
    InventoryStore,
    MockIntegrationAdapter,
    SynchronizationService,
    public_config,
)
from app.reports_data import report_csv, synchronization_report, validation_report

SCHEMA = DatasetSchema(
    version="inventory-1",
    required_fields=frozenset({"medicamento_id", "centro_salud_id", "stock_actual"}),
    field_types={"medicamento_id": int, "centro_salud_id": int, "stock_actual": int},
    unique_by=("medicamento_id", "centro_salud_id"),
    non_null=frozenset({"medicamento_id", "centro_salud_id", "stock_actual"}),
    ranges={"stock_actual": (0, None)},
)


def test_load_json_and_csv_are_bounded_and_safe() -> None:
    assert load_dataset('[{"id": 1}]', "json") == [{"id": 1}]
    assert load_dataset("id,stock\nA,2\n", "csv") == [{"id": "A", "stock": "2"}]
    try:
        load_dataset("{}", "xml")
    except DatasetError as error:
        assert error.code == "UNSUPPORTED_FORMAT"
    else:
        raise AssertionError("unsupported format accepted")


def test_versioned_validation_reports_duplicates_nulls_and_ranges() -> None:
    result = validate_dataset(
        [
            {"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": 4},
            {"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": -1},
        ],
        SCHEMA,
        trace_id="validation-trace",
    )
    assert result.state is DatasetState.REJECTED
    assert {issue.code for issue in result.issues} == {"DUPLICATE", "OUT_OF_RANGE"}
    assert validation_report(result)["trace_id"] == "validation-trace"


def test_preprocessing_is_reproducible_and_rejects_leakage() -> None:
    checked = validate_dataset(
        [{"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": 4}],
        SCHEMA,
        trace_id="prep-trace",
    )
    config = PreprocessConfig(version="clean-1", operations=("normalize_numeric",))
    first = preprocess_dataset(checked, config)
    second = preprocess_dataset(checked, config)
    assert first.output_hash == second.output_hash
    assert first.source_hash == dataset_hash(checked.records)
    assert first.trace_id == "prep-trace"
    leaked = preprocess_dataset(
        checked,
        PreprocessConfig(version="bad", leakage_fields=frozenset({"future_stock"})),
    )
    assert leaked.error == "INFORMATION_LEAKAGE"


def test_repository_keeps_registration_pending_then_validates() -> None:
    repository = DatasetRepository()
    pending = repository.register(
        "fixture",
        [{"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": 4}],
        SCHEMA,
    )
    assert pending.state is DatasetState.PENDING_VALIDATION
    assert repository.validate("fixture", SCHEMA).valid


def test_schema_registry_versions_are_immutable() -> None:
    registry = SchemaRegistry()
    registry.register(SCHEMA)
    try:
        registry.register(SCHEMA)
    except DatasetError as error:
        assert error.code == "SCHEMA_VERSION_EXISTS"
    else:
        raise AssertionError("duplicate schema version accepted")


def test_sync_applies_diff_atomically_and_marks_simulated_source() -> None:
    adapter = MockIntegrationAdapter(
        [{"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": 4}]
    )
    registry = IntegrationRegistry({"mock": adapter})
    registry.register(
        IntegrationConfig(
            "demo",
            "mock",
            "inventory-1",
            1,
            simulated=True,
            metadata={"label": "simulated"},
        ),
        activate=True,
    )
    store = InventoryStore()
    service = SynchronizationService(registry, store, {"inventory-1": SCHEMA})
    result = service.synchronize("demo", trace_id="sync-trace")
    assert result.state is IntegrationState.ACTIVE
    assert result.diff.added
    assert store.snapshot()[0]["stock_actual"] == 4
    report = synchronization_report(result)
    assert report["trace_id"] == "sync-trace"
    assert "secret" not in report_csv(report).lower()


def test_sync_failure_and_invalid_response_preserve_last_inventory() -> None:
    adapter = MockIntegrationAdapter(
        [{"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": 4}]
    )
    registry = IntegrationRegistry({"mock": adapter})
    registry.register(
        IntegrationConfig(
            "demo",
            "mock",
            "inventory-1",
            1,
            simulated=True,
            metadata={"label": "simulated"},
        ),
        activate=True,
    )
    store = InventoryStore()
    service = SynchronizationService(registry, store, {"inventory-1": SCHEMA})
    assert service.synchronize("demo").state is IntegrationState.ACTIVE
    before = store.snapshot()
    adapter.records = (
        {"medicamento_id": 1, "centro_salud_id": 2, "stock_actual": -99},
    )
    failed = service.synchronize("demo")
    assert failed.state is IntegrationState.FAILED
    assert store.snapshot() == before
    adapter.unavailable = True
    stale = service.synchronize("demo")
    assert stale.state is IntegrationState.STALE
    assert stale.fallback_used is True
    assert store.snapshot() == before


def test_failed_activation_does_not_replace_previous_config() -> None:
    adapter = MockIntegrationAdapter(unavailable=True)
    registry = IntegrationRegistry({"mock": adapter})
    registry.register(
        IntegrationConfig(
            "demo",
            "mock",
            "inventory-1",
            1,
            simulated=True,
            metadata={"label": "simulated"},
        )
    )
    try:
        registry.activate("demo")
    except ConnectionError:
        pass
    assert registry.current("demo").active is False
    assert registry.current("demo").version == 1


def test_public_config_for_unconfigured_integration_returns_controlled_404() -> None:
    try:
        public_config("demo", IntegrationRegistry())
    except HTTPException as error:
        assert error.status_code == 404
        assert error.detail == "Fuente no configurada"
        assert "secret" not in str(error.detail).lower()
    else:
        raise AssertionError("unconfigured integration was exposed")


def test_public_config_does_not_expose_internal_configuration_errors() -> None:
    class BrokenRegistry:
        def current(self, name: str) -> IntegrationConfig:
            raise DatasetError("CONFIGURATION_CONFLICT", "internal secret value")

    try:
        public_config("demo", BrokenRegistry())  # type: ignore[arg-type]
    except HTTPException as error:
        assert error.status_code == 409
        assert error.detail == "Configuración de integración no disponible"
        assert "internal secret value" not in str(error.detail)
    else:
        raise AssertionError("configuration error was ignored")
