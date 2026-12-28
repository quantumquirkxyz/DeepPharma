import json
from pathlib import Path

ROOT = Path(__file__).parents[3]
API_SCHEMA = ROOT / "packages/ts-sdk/openapi.json"
AGENTS_SCHEMA = ROOT / "packages/agents-contract/openapi.json"


def test_client_surface_is_present_in_api_openapi() -> None:
    schema = json.loads(API_SCHEMA.read_text())
    paths = schema["paths"]

    assert "/api/v1/token" in paths
    assert paths["/api/v1/token"]["post"]["requestBody"]["content"][
        "application/x-www-form-urlencoded"
    ]
    assert "/api/v1/predictions" in paths
    assert "/api/v1/alerts" in paths
    assert "/api/v1/datasets/validate" in paths
    assert "PredictionRead" in schema["components"]["schemas"]
    assert "AlertRead" in schema["components"]["schemas"]
    assert "DatasetValidationResult" in schema["components"]["schemas"]


def test_client_surface_is_present_in_agents_openapi() -> None:
    schema = json.loads(AGENTS_SCHEMA.read_text())
    assert "/api/v1/agents/health" in schema["paths"]
    assert "/api/v1/agents/ready" in schema["paths"]
    assert "/api/v1/agents/dataset-validation" in schema["paths"]
