from app.contracts import (
    MAX_PAGE_SIZE,
    AdapterOutcome,
    AlertState,
    DatasetState,
    RiskLevel,
)


def test_domain_states_are_distinct_and_serializable() -> None:
    assert DatasetState.INDETERMINATE != DatasetState.STALE
    assert DatasetState.ERROR != DatasetState.EMPTY
    assert RiskLevel.INDETERMINATE.value == "INDETERMINADO"
    assert AlertState.NEW.value == "NUEVA"


def test_adapter_outcomes_preserve_timeout_and_compatibility_failures() -> None:
    assert AdapterOutcome.TIMEOUT.value == "TIMEOUT"
    assert AdapterOutcome.INCOMPATIBLE.value == "INCOMPATIBLE"
    assert AdapterOutcome.ERROR.value != AdapterOutcome.REGISTERED.value
    assert AdapterOutcome.RECOVERED.value == "RECUPERADO"


def test_public_collection_limit_is_bounded() -> None:
    assert MAX_PAGE_SIZE == 100


def test_openapi_exposes_named_catalog_and_contract_headers() -> None:
    from app.main import app

    document = app.openapi()
    assert "CatalogItem" in document["components"]["schemas"]
    assert "/api/v1/catalog/medicamentos" in document["paths"]
    assert "/api/v1/datasets" in document["paths"]
    assert "Idempotency-Key" in str(document["paths"]["/api/v1/datasets"]["post"])
    assert "/api/v1/health" in document["paths"]
    assert "/ready" in document["paths"]
    assert "/health/readiness" in document["paths"]
    for path in ("/ready", "/health/readiness"):
        readiness_responses = document["paths"][path]["get"]["responses"]
        assert readiness_responses["503"]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/ErrorResponse"
        }
    assert "ErrorResponse" in document["components"]["schemas"]
